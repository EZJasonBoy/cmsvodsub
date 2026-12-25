#!/usr/bin/env python3
"""聚合持续维护的 CMS 点播源仓库，转换为 CMSPlayer 订阅格式并逐条测活。

输出:
  sources.json  CMSPlayer 可导入格式: [{"name":..., "api":..., "note":...}]
  report.md     本轮运行报告
  history/      最近 14 天快照

用法:
  python3 build_sources.py            # 正常构建
  python3 build_sources.py --no-test  # 跳过测活(仅转换, 不推荐)
"""

import argparse
import concurrent.futures
import datetime
import json
import os
import re
import ssl
import sys
import time
import urllib.parse
import urllib.request

UA = {
    "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1",
    "Accept": "application/json, text/plain, */*",
}
CTX = ssl.create_default_context()

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_FILE = os.path.join(HERE, "sources.json")
SEED_FILE = os.path.join(HERE, "seed.json")
REPORT_FILE = os.path.join(HERE, "report.md")
HISTORY_DIR = os.path.join(HERE, "history")

# 持续维护 / 自动更新的上游，按可靠性排序
UPSTREAMS = [
    ("WDXwang/maccms-source-checker (tvbox)", "https://raw.githubusercontent.com/WDXwang/maccms-source-checker/main/output/tvbox.json"),
    ("WDXwang/maccms-source-checker (libretv)", "https://raw.githubusercontent.com/WDXwang/maccms-source-checker/main/output/libretv_apis.json"),
    ("allvinhsw/tvbox-vod (vod)", "https://raw.githubusercontent.com/allvinhsw/tvbox-vod/main/vod.json"),
    ("allvinhsw/tvbox-vod (vod_all)", "https://raw.githubusercontent.com/allvinhsw/tvbox-vod/main/vod_all.json"),
    ("loloshilele/libretv-sources", "https://loloshilele.github.io/libretv-sources/libretv-sources.json"),
    ("erxuw196/libretv-sources", "https://raw.githubusercontent.com/erxuw196/libretv-sources/main/libretv-sources.json"),
    ("xinyicang/xinyi-box", "https://raw.githubusercontent.com/xinyicang/xinyi-box/main/xinyi.json"),
    ("haojun19980728-prog/libretv-source-list", "https://raw.githubusercontent.com/haojun19980728-prog/libretv-source-list/main/libretv-sources.json"),
    ("rss1126/libretv-sources", "https://cdn.jsdelivr.net/gh/rss1126/libretv-sources@main/libretv-sources.json"),
    ("ljfbin2/tv-sources", "https://raw.githubusercontent.com/ljfbin2/tv-sources/main/sources.json"),
]

SEARCH_WORDS = ["爱情", "三体", "斗罗", "风云", "青春", "西游记"]
TIMEOUT = 9
WORKERS = 12


def http_get(url, timeout=TIMEOUT):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout, context=CTX) as r:
        return r.status, r.read(2 * 1024 * 1024)


def normalize_api(api):
    """把任意形态的采集接口归一成 https://host/.../provide/vod/ 形式。"""
    if not isinstance(api, str):
        return ""
    api = api.strip()
    if not api.startswith(("http://", "https://")):
        return ""
    base = api.split("?", 1)[0].strip()
    base = base.replace("provide//vod", "provide/vod")
    base = base.replace("/prodao/vod", "/provide/vod")
    # 去掉尾部查询或锚点残留，保留路径
    base = base.split("#", 1)[0].rstrip("?")
    if not base.endswith("/"):
        base += "/"
    return base


def dedup_key(api):
    p = urllib.parse.urlparse(api)
    return (p.netloc.lower(), p.path.rstrip("/").lower())


def extract_entries(obj):
    """递归识别 CMSPlayer / TVBox / LibreTV / apis / data 等格式，返回 [(name, api)]."""
    out = []
    if isinstance(obj, list):
        for item in obj:
            out.extend(extract_entries(item))
        return out
    if not isinstance(obj, dict):
        return out

    # 直接是单条接口对象
    api = obj.get("api") or obj.get("url") or obj.get("link")
    norm = normalize_api(api)
    if norm and ("provide" in norm.lower() or "apijson" in norm.lower() or "api_mac" in norm.lower()):
        name = str(obj.get("name") or obj.get("title") or urllib.parse.urlparse(norm).netloc).strip()
        out.append((name, norm))
        return out

    # api_site 字典: {"名称": "https://..."}
    for key in ("api_site",):
        val = obj.get(key)
        if isinstance(val, dict):
            for name, link in val.items():
                norm = normalize_api(link)
                if norm:
                    out.append((str(name).strip(), norm))
            return out

    # 常见容器字段
    for key in ("sources", "sites", "apis", "data", "list", "items", "vod", "site", "sourceList", "api_sites"):
        val = obj.get(key)
        if isinstance(val, (list, dict)):
            out.extend(extract_entries(val))
    return out


def check_list(base):
    """阶段1: ?ac=list 必须返回 200 且含 list/class 字段。"""
    for _ in range(2):  # 单次重试，容忍偶发抖动
        try:
            status, body = http_get(base + "?ac=list")
            if status == 200 and (b'"list"' in body or b'"class"' in body):
                return True
        except Exception:
            continue
    return False


def check_search(base):
    """阶段2: 词库回退搜索，要求返回非空 list。"""
    for ac in ("detail", "videolist"):
        for w in SEARCH_WORDS:
            try:
                url = "%s?ac=%s&wd=%s" % (base, ac, urllib.parse.quote(w))
                status, body = http_get(url, timeout=TIMEOUT + 2)
                if status != 200:
                    continue
                d = json.loads(body.decode("utf-8", "ignore"))
                if isinstance(d, dict) and isinstance(d.get("list"), list) and len(d["list"]) > 0:
                    return True
            except Exception:
                continue
    return False


def test_entry(item):
    base = item["api"]
    if not check_list(base):
        return item, "FAIL", "无法连通或非CMS接口"
    if check_search(base):
        return item, "OK", "搜索可用"
    return item, "WEAK", "仅连通(搜索无结果)"


def mirror_urls(url):
    """为 GitHub 托管的上游生成镜像候选，应对 raw 503 与国内网络波动。"""
    candidates = [url]
    m = re.match(r"^https://raw\.githubusercontent\.com/([^/]+)/([^/]+)/([^/]+)/(.+)$", url)
    if m:
        user, repo, branch, path = m.groups()
        candidates += [
            "https://ghfast.top/" + url,
            "https://gh-proxy.com/" + url,
            "https://cdn.jsdelivr.net/gh/%s/%s@%s/%s" % (user, repo, branch, path),
        ]
    elif m2 := re.match(r"^https://([^.]+)\.github\.io/([^/]+)/(.+)$", url):
        user, repo, path = m2.groups()
        candidates.append("https://raw.githubusercontent.com/%s/%s/main/%s" % (user, repo, path))
    return candidates


def fetch_upstream(url, label):
    """带重试与镜像回退地拉取上游 JSON。"""
    last_err = None
    for candidate in mirror_urls(url):
        for attempt in range(2):
            try:
                status, body = http_get(candidate, timeout=20)
                if status != 200:
                    raise RuntimeError("HTTP %d" % status)
                return json.loads(body.decode("utf-8", "ignore"))
            except Exception as e:
                last_err = e
                time.sleep(0.6)
    raise last_err


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-test", action="store_true", help="跳过测活")
    args = ap.parse_args()

    today = datetime.date.today().isoformat()
    upstream_report = []
    candidates = {}

    # 1. 本地种子 + 上一版 sources.json (保证冷启动与上游异常时的兜底)
    for label, path in (("seed.json", SEED_FILE), ("上一版 sources.json", OUT_FILE)):
        if not os.path.exists(path):
            continue
        try:
            with open(path, encoding="utf-8") as f:
                entries = extract_entries(json.load(f))
            for name, api in entries:
                candidates.setdefault(dedup_key(api), {"name": name, "api": api})
            upstream_report.append((label, "OK", len(entries)))
        except Exception as e:
            upstream_report.append((label, "FAIL: %s" % type(e).__name__, 0))

    # 2. 拉取各上游 (带重试 + 镜像回退，避免 raw 503 丢源)
    for label, url in UPSTREAMS:
        try:
            entries = extract_entries(fetch_upstream(url, label))
            for name, api in entries:
                candidates.setdefault(dedup_key(api), {"name": name, "api": api})
            upstream_report.append((label, "OK", len(entries)))
            print("上游 OK  %-45s %d 条" % (label, len(entries)))
        except Exception as e:
            upstream_report.append((label, "FAIL: %s" % type(e).__name__, 0))
            print("上游失败 %-45s %s" % (label, e), file=sys.stderr)

    items = list(candidates.values())
    print("候选去重后 %d 条" % len(items))

    if args.no_test:
        results = [(i, "WEAK", "未测活") for i in items]
    else:
        with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as ex:
            results = list(ex.map(test_entry, items))

    ok_items = [{"name": i["name"], "api": i["api"], "note": "%s 实测OK(搜索可用)" % today}
                for i, level, _ in results if level == "OK"]
    weak_items = [{"name": i["name"], "api": i["api"], "note": "%s 连通OK" % today}
                  for i, level, _ in results if level == "WEAK"]
    fail_items = [{"name": i["name"], "api": i["api"], "note": "%s 不可用" % today}
                  for i, level, _ in results if level == "FAIL"]
    ok_items.sort(key=lambda x: x["name"])
    weak_items.sort(key=lambda x: x["name"])
    final = ok_items + weak_items

    # 3. 安全阈值: 本轮可用数骤降则保留上一版，避免网络抖动清空订阅
    skipped = False
    if os.path.exists(OUT_FILE):
        try:
            with open(OUT_FILE, encoding="utf-8") as f:
                prev = json.load(f)
            prev_ok = len([e for e in prev if "实测OK" in e.get("note", "")])
            if prev_ok > 5 and len(ok_items) < prev_ok * 0.6:
                skipped = True
                print("警告: 本轮可用 %d < 上一版 %d 的 60%%，保留上一版 sources.json" %
                      (len(ok_items), prev_ok), file=sys.stderr)
        except Exception:
            pass

    if not skipped:
        with open(OUT_FILE, "w", encoding="utf-8") as f:
            json.dump(final, f, ensure_ascii=False, indent=2)
        os.makedirs(HISTORY_DIR, exist_ok=True)
        with open(os.path.join(HISTORY_DIR, "%s.json" % today), "w", encoding="utf-8") as f:
            json.dump(final, f, ensure_ascii=False, indent=2)
        # 清理 14 天前的历史快照
        for fn in os.listdir(HISTORY_DIR):
            if fn.endswith(".json") and fn[:-5] < (datetime.date.today() - datetime.timedelta(days=14)).isoformat():
                os.remove(os.path.join(HISTORY_DIR, fn))

    # 4. 报告
    lines = [
        "# CMSPlayer 订阅源构建报告",
        "",
        "- 更新时间: %s %s (Asia/Shanghai)" % (today, datetime.datetime.now().strftime("%H:%M")),
        "- 订阅地址: `https://raw.githubusercontent.com/EZJasonBoy/cmsvodsub/main/sources.json`",
        "- 候选接口: %d | 搜索可用: **%d** | 仅连通: %d | 不可用: %d" %
        (len(results), len(ok_items), len(weak_items), len(fail_items)),
        "- 实际写入: %s" % ("保留上一版(本轮异常)" if skipped else "%d 条" % len(final)),
        "",
        "## 上游状态",
        "",
        "| 上游 | 状态 | 提取条数 |",
        "| --- | --- | --- |",
    ]
    for label, status, count in upstream_report:
        lines.append("| %s | %s | %d |" % (label, status, count))
    lines += ["", "## 搜索可用接口", ""]
    for e in ok_items:
        lines.append("- %s — `%s`" % (e["name"], e["api"]))
    if weak_items:
        lines += ["", "## 仅连通接口", ""]
        for e in weak_items:
            lines.append("- %s — `%s`" % (e["name"], e["api"]))
    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print("\n完成: 搜索可用 %d | 仅连通 %d | 不可用 %d | 写入 %s" %
          (len(ok_items), len(weak_items), len(fail_items), "跳过(保留上一版)" if skipped else len(final)))


if __name__ == "__main__":
    main()
