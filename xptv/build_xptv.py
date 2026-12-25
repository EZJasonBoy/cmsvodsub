#!/usr/bin/env python3
"""XPTV 订阅自动维护：爬取上游仓库 -> 校验 -> 落地脚本 -> 输出 XPTV 订阅。

上游:
  - fangkuia/XPTV
  - Yswag/xptv-extensions
  - 本仓库根目录 sources.json (只读，补充已测活的 CMS 接口)

输出 (全部位于 xptv/ 目录):
  subscription.json       主订阅 (ext 走 raw.githubusercontent.com)
  subscription-cn.json    国内直连版 (ext 走 ghp.xptvhelper.link 代理)
  subscription-cdn.json   CDN 版 (ext 走 cdn.jsdelivr.net)
  subscription-strict.json 严格联通版 (仅当前网络实测连通的源)
  js/                     从两个上游镜像并校验过的 VOD 扩展脚本
  report.md               本轮构建报告
  history/                最近 14 天快照

用法:
  python3 xptv/build_xptv.py
"""

import concurrent.futures
import datetime
import hashlib
import io
import json
import os
import re
import shutil
import ssl
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
JS_DIR = os.path.join(HERE, "js")
HISTORY_DIR = os.path.join(HERE, "history")
REPORT_FILE = os.path.join(HERE, "report.md")
MAIN_SUB = os.path.join(HERE, "subscription.json")
STRICT_SUB = os.path.join(HERE, "subscription-strict.json")
SEED_ROOT_SOURCES = os.path.join(ROOT, "sources.json")

# 订阅中 ext 的地址前缀，指向本仓库镜像的 js/ 目录
EXT_BASES = {
    "raw": "https://raw.githubusercontent.com/EZJasonBoy/cmsvodsub/main/xptv/js",
    "cn": "https://ghp.xptvhelper.link/https://raw.githubusercontent.com/EZJasonBoy/cmsvodsub/main/xptv/js",
    "cdn": "https://cdn.jsdelivr.net/gh/EZJasonBoy/cmsvodsub@main/xptv/js",
}

UPSTREAMS = [
    ("fangkuia/XPTV", "fk", "https://codeload.github.com/fangkuia/XPTV/zip/refs/heads/main"),
    ("Yswag/xptv-extensions", "ys", "https://codeload.github.com/Yswag/xptv-extensions/zip/refs/heads/main"),
]

UA = {
    "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1",
    "Accept": "application/json, text/plain, */*",
}
CTX_STRICT = ssl.create_default_context()
CTX_LOOSE = ssl.create_default_context()
CTX_LOOSE.check_hostname = False
CTX_LOOSE.verify_mode = ssl.CERT_NONE

TIMEOUT = 9
PROBE_TIMEOUT = 6
WORKERS = 16
SEARCH_WORDS = ["爱情", "三体", "斗罗", "青春"]


def http_get(url, timeout=TIMEOUT, loose_ssl=False):
    req = urllib.request.Request(url, headers=UA)
    ctx = CTX_LOOSE if loose_ssl else CTX_STRICT
    with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
        return r.status, r.read()


def mirror_urls(url):
    candidates = [url]
    if "codeload.github.com" in url:
        candidates.append("https://ghfast.top/" + url)
    return candidates


def fetch_zip(url, label):
    last_err = None
    for candidate in mirror_urls(url):
        for _ in range(2):
            try:
                status, body = http_get(candidate, timeout=40)
                if status != 200:
                    raise RuntimeError("HTTP %d" % status)
                return body
            except Exception as e:
                last_err = e
                time.sleep(0.5)
    raise RuntimeError("%s 下载失败: %s" % (label, last_err))


def extract_zip(body, dest):
    with zipfile.ZipFile(io.BytesIO(body)) as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            name = info.filename
            if name.startswith("/") or ".." in name.split("/"):
                continue
            target = os.path.join(dest, name)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with zf.open(info) as src, open(target, "wb") as dst:
                shutil.copyfileobj(src, dst)


def list_files(root, suffix):
    out = []
    for dirpath, _, filenames in os.walk(root):
        for fn in filenames:
            if fn.lower().endswith(suffix):
                out.append(os.path.join(dirpath, fn))
    return sorted(out)


def parse_sites(obj):
    """识别 {"sites": [...]} 和直接 list 两种订阅格式。"""
    if isinstance(obj, list):
        return [x for x in obj if isinstance(x, dict)]
    if isinstance(obj, dict):
        val = obj.get("sites")
        if isinstance(val, list):
            return [x for x in val if isinstance(x, dict)]
    return []


def normalize_cms(api):
    if not isinstance(api, str):
        return ""
    api = api.strip()
    if not api.startswith(("http://", "https://")):
        return ""
    base = api.split("?", 1)[0].split("#", 1)[0].strip()
    base = base.replace("provide//vod", "provide/vod").replace("/prodao/vod", "/provide/vod")
    return base


def dedup_key(api):
    p = urllib.parse.urlparse(api)
    return (p.netloc.lower(), p.path.rstrip("/").lower())


def stem_from_ext(ext):
    if not isinstance(ext, str):
        return ""
    m = re.search(r"/([^/?#]+\.js)(?:\?|$)", ext, re.I)
    return m.group(1)[:-3] if m else ""


def sanitize_api_id(api_id):
    api_id = re.sub(r"[^A-Za-z0-9_]", "_", str(api_id))
    return api_id if api_id.startswith("csp_") else "csp_" + api_id


def safe_name(name, fallback):
    name = re.sub(r"[\r\n\t]+", " ", str(name or "")).strip()
    return name[:80] if name else fallback


def node_check(path):
    if not shutil.which("node"):
        return None
    try:
        r = subprocess.run(["node", "--check", path], capture_output=True, text=True, timeout=15)
        return r.returncode == 0
    except Exception:
        return None


def guess_field(text, key):
    m = re.search(r"\b%s\s*:\s*['\"]([^'\"]{4,300})['\"]" % re.escape(key), text)
    return m.group(1).strip() if m else ""


def probe_site(url):
    """粗略探测脚本目标站是否网络可达；HTTP 4xx/5xx 也视为有响应(反爬常见)。"""
    if not url or not url.startswith(("http://", "https://")):
        return "NOSITE"
    try:
        status, _ = http_get(url, timeout=PROBE_TIMEOUT, loose_ssl=True)
        return "HTTP%d" % status
    except urllib.error.HTTPError as e:
        return "HTTP%d" % e.code
    except Exception as e:
        return "FAIL:" + type(e).__name__


def check_cms_list(api):
    """CMS 接口测活：?ac=list 返回 200 且含 list/class 字段。"""
    for _ in range(2):
        try:
            status, body = http_get(api + "?ac=list", timeout=TIMEOUT, loose_ssl=True)
            if status == 200 and (b'"list"' in body or b'"class"' in body):
                return True
        except Exception:
            time.sleep(0.3)
    return False


def check_cms_search(api):
    for w in SEARCH_WORDS:
        try:
            url = "%s?ac=detail&wd=%s" % (api, urllib.parse.quote(w))
            status, body = http_get(url, timeout=TIMEOUT + 2, loose_ssl=True)
            if status != 200:
                continue
            d = json.loads(body.decode("utf-8", "ignore"))
            if isinstance(d, dict) and isinstance(d.get("list"), list) and d["list"]:
                return True
        except Exception:
            continue
    return False


def test_cms(item):
    api = item["api"]
    if not check_cms_list(api):
        return item, "FAIL", "无法连通或非CMS接口"
    if check_cms_search(api):
        return item, "OK", "搜索可用"
    return item, "WEAK", "仅连通(搜索无结果)"


def check_ext_url(url):
    """校验本仓库的 ext 地址可用（容忍 raw 偶发 503，回退 curl / CDN）。"""
    candidates = [url]
    if "/raw.githubusercontent.com/" in url:
        candidates.append(url.replace("raw.githubusercontent.com/EZJasonBoy/cmsvodsub/main",
                                      "cdn.jsdelivr.net/gh/EZJasonBoy/cmsvodsub@main"))
    for candidate in candidates:
        for _ in range(2):
            try:
                status, body = http_get(candidate, timeout=12)
                if status == 200 and len(body) > 200 and b"<!DOCTYPE" not in body[:200].upper():
                    return True
            except Exception:
                pass
            time.sleep(0.4)
        if shutil.which("curl"):
            try:
                r = subprocess.run(["curl", "-fsSL", "--max-time", "12", "-r", "0-2047", candidate],
                                   capture_output=True, timeout=15)
                if r.returncode == 0 and len(r.stdout) > 200:
                    return True
            except Exception:
                pass
    return False


def write_if_changed(path, content):
    if os.path.exists(path):
        with open(path, "rb") as f:
            if f.read() == content:
                return False
    with open(path, "wb") as f:
        f.write(content)
    return True


def main():
    today = datetime.date.today().isoformat()
    now = datetime.datetime.now().strftime("%H:%M")
    print("=== XPTV 订阅构建 %s %s ===" % (today, now))
    upstream_report = []
    api_map = {}       # (prefix, stem) -> (api_id, name)
    cms_map = {}       # dedup_key -> {"name", "api"}
    script_jobs = []   # 待处理的 JS 脚本

    with tempfile.TemporaryDirectory(prefix="xptv_build_") as tmp:
        # 1. 下载并解压两个上游仓库
        roots = {}
        for label, prefix, zip_url in UPSTREAMS:
            try:
                body = fetch_zip(zip_url, label)
                dest = os.path.join(tmp, prefix)
                os.makedirs(dest, exist_ok=True)
                extract_zip(body, dest)
                top = [os.path.join(dest, x) for x in os.listdir(dest)
                       if os.path.isdir(os.path.join(dest, x))]
                if not top:
                    raise RuntimeError("解压后未找到仓库目录")
                roots[prefix] = (label, top[0])
                print("上游 OK  %-28s %d bytes" % (label, len(body)))
            except Exception as e:
                upstream_report.append((label, "FAIL: %s" % e, 0, 0))
                print("上游失败 %-28s %s" % (label, e), file=sys.stderr)

        # 2. 解析所有订阅 JSON，建立 api -> JS 文件名映射 + CMS 接口表
        for prefix, (label, root) in roots.items():
            json_files = list_files(root, ".json")
            site_count = 0
            for jp in json_files:
                try:
                    with open(jp, encoding="utf-8", errors="ignore") as f:
                        sites = parse_sites(json.load(f))
                except Exception:
                    continue
                for s in sites:
                    site_count += 1
                    ext = s.get("ext")
                    stem = stem_from_ext(ext)
                    if stem and str(s.get("type")) == "3":
                        # 同名脚本在两仓库都有时，按 ext 指向的仓库归属
                        owner = "ys" if "Yswag/xptv-extensions" in str(ext) else (
                            "fk" if "fangkuia/XPTV" in str(ext) else prefix)
                        api_map.setdefault((owner, stem),
                                           (sanitize_api_id(s.get("api") or "csp_" + stem),
                                            safe_name(s.get("name"), stem)))
                    elif str(s.get("type")) == "1" or (not ext and str(s.get("api", "")).startswith("http")):
                        api = normalize_cms(s.get("api"))
                        if api:
                            k = dedup_key(api)
                            if k not in cms_map:
                                cms_map[k] = {"name": safe_name(s.get("name"), urllib.parse.urlparse(api).netloc),
                                              "api": api}
            upstream_report.append((label, "OK", len(json_files), site_count))

        # 3. 只读补充本仓库根目录 sources.json 中已测活的 CMS 接口
        if os.path.exists(SEED_ROOT_SOURCES):
            extra = 0
            try:
                with open(SEED_ROOT_SOURCES, encoding="utf-8") as f:
                    for s in parse_sites(json.load(f)):
                        api = normalize_cms(s.get("api"))
                        if not api:
                            continue
                        k = dedup_key(api)
                        if k not in cms_map:
                            cms_map[k] = {"name": safe_name(s.get("name"), urllib.parse.urlparse(api).netloc),
                                          "api": api}
                            extra += 1
                upstream_report.append(("本仓库 sources.json (只读)", "OK", 1, extra))
            except Exception as e:
                upstream_report.append(("本仓库 sources.json (只读)", "FAIL: %s" % type(e).__name__, 0, 0))

        # 4. 收集所有 JS 脚本
        stems = {}
        for prefix, (label, root) in roots.items():
            for jp in list_files(os.path.join(root, "js"), ".js"):
                stem = os.path.basename(jp)[:-3]
                stems.setdefault(stem, set()).add(prefix)
                script_jobs.append((prefix, stem, jp))

        print("发现 JS 脚本 %d 个 | CMS 候选 %d 个" % (len(script_jobs), len(cms_map)))

        # 5. 校验 JS 语法、探测目标站、镜像到 xptv/js/
        os.makedirs(JS_DIR, exist_ok=True)
        def process_script(job):
            prefix, stem, path = job
            local_name = "%s_%s.js" % (prefix, stem) if len(stems[stem]) > 1 else "%s.js" % stem
            with open(path, "rb") as f:
                raw = f.read()
            text = raw.decode("utf-8", "ignore")
            if len(raw) < 100 or "<!DOCTYPE" in text[:200].upper():
                return None, "空文件或HTML"
            syntax = node_check(path)
            if syntax is False:
                return None, "语法校验失败"
            sha = hashlib.sha256(raw).hexdigest()[:10]
            write_if_changed(os.path.join(JS_DIR, local_name), raw)
            api_id, upstream_name = api_map.get((prefix, stem), (None, None))
            title = guess_field(text, "title")
            site = guess_field(text, "site")
            probe = probe_site(site) if site else "NOSITE"
            name = safe_name(upstream_name or title or stem, stem)
            return {
                "name": name,
                "type": 3,
                "api": sanitize_api_id(api_id or ("csp_%s_%s" % (prefix, stem))),
                "file": local_name,
                "upstream": prefix,
                "probe": probe,
                "sha": sha,
                "syntax": "OK" if syntax is True else "未校验",
            }, "OK"

        js_results = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as ex:
            for entry, status in ex.map(process_script, script_jobs):
                if entry:
                    js_results.append(entry)
                else:
                    upstream_report.append(("JS:" + status, "跳过", 0, 1))

        # 清理已经不在上游的镜像脚本
        keep_files = {e["file"] for e in js_results}
        for fn in os.listdir(JS_DIR):
            if fn.endswith(".js") and fn not in keep_files:
                os.remove(os.path.join(JS_DIR, fn))

        # 6. CMS 接口测活
        cms_items = list(cms_map.values())
        with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as ex:
            cms_results = list(ex.map(test_cms, cms_items))

        # 7. 排序、组装订阅
        # 连通性分级：HTTP 2xx/3xx > HTTP 4xx/5xx(可达但有响应) > NOSITE > FAIL
        def rank(e):
            p = e["probe"]
            if p.startswith("HTTP2") or p.startswith("HTTP3"):
                return 0
            if p.startswith("HTTP"):
                return 1
            if p == "NOSITE":
                return 2
            return 3

        js_results.sort(key=lambda e: (rank(e), e["name"]))
        # 保证 csp_* 标识全局唯一（两仓库同名脚本可能沿用同一个上游 api）
        used_api = set()
        for e in js_results:
            api_id = e["api"]
            if api_id in used_api:
                suffix = "_" + e["upstream"]
                base = api_id
                n = 2
                while (base + suffix) in used_api:
                    suffix = "_%s%d" % (e["upstream"], n)
                    n += 1
                api_id = base + suffix
                e["api"] = api_id
            used_api.add(api_id)
        ok_cms = [dict(name=i["name"], type=1, api=i["api"], search=lv == "OK")
                  for i, lv, _ in cms_results if lv in ("OK", "WEAK")]
        ok_cms.sort(key=lambda x: (not x["search"], x["name"]))

        def build_sites(js_entries, cms_entries, ext_base):
            sites = [{"name": c["name"], "type": 1, "api": c["api"]} for c in cms_entries]
            for e in js_entries:
                sites.append({"name": e["name"], "type": 3, "api": e["api"],
                              "ext": "%s/%s" % (ext_base, e["file"])})
            return {"sites": sites}

        js_all = js_results
        js_strict = [e for e in js_results if e["probe"].startswith(("HTTP2", "HTTP3", "HTTP4", "HTTP5"))]
        cms_strict = [c for c in ok_cms if c["search"]]

        variants = {
            MAIN_SUB: build_sites(js_all, ok_cms, EXT_BASES["raw"]),
            os.path.join(HERE, "subscription-cn.json"): build_sites(js_all, ok_cms, EXT_BASES["cn"]),
            os.path.join(HERE, "subscription-cdn.json"): build_sites(js_all, ok_cms, EXT_BASES["cdn"]),
            STRICT_SUB: build_sites(js_strict, cms_strict, EXT_BASES["raw"]),
        }

        # 8. 安全阈值：本轮站点数骤降则保留上一版
        skipped = False
        if os.path.exists(MAIN_SUB):
            try:
                with open(MAIN_SUB, encoding="utf-8") as f:
                    prev = len(parse_sites(json.load(f)))
                cur = len(variants[MAIN_SUB]["sites"])
                if prev > 20 and cur < prev * 0.6:
                    skipped = True
                    print("警告: 本轮 %d < 上一版 %d 的 60%%，保留上一版订阅" % (cur, prev), file=sys.stderr)
            except Exception:
                pass

        if not skipped:
            for path, obj in variants.items():
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(obj, f, ensure_ascii=False, indent=2)
            os.makedirs(HISTORY_DIR, exist_ok=True)
            with open(os.path.join(HISTORY_DIR, "%s.json" % today), "w", encoding="utf-8") as f:
                json.dump(variants[MAIN_SUB], f, ensure_ascii=False, indent=2)
            cutoff = (datetime.date.today() - datetime.timedelta(days=14)).isoformat()
            for fn in os.listdir(HISTORY_DIR):
                if fn.endswith(".json") and fn[:-5] < cutoff:
                    os.remove(os.path.join(HISTORY_DIR, fn))

        # 9. ext 地址校验（本地镜像必检，远端用于确认已推送生效）
        sample_entry = js_all[0] if js_all else None
        local_ok = bool(sample_entry and os.path.exists(os.path.join(JS_DIR, sample_entry["file"])))
        remote_ok = False
        if sample_entry:
            sample = EXT_BASES["raw"] + "/" + sample_entry["file"]
            remote_ok = check_ext_url(sample)
            print("ext 抽样: 本地镜像=%s | 远端=%s (%s)" %
                  ("OK" if local_ok else "FAIL", "OK" if remote_ok else "待推送/FAIL", sample))

        # 10. 报告
        probe_stat = {}
        for e in js_all:
            key = e["probe"].split(":")[0]
            probe_stat[key] = probe_stat.get(key, 0) + 1
        lines = [
            "# XPTV 订阅构建报告",
            "",
            "- 更新时间: %s %s (Asia/Shanghai)" % (today, now),
            "- 主订阅: `https://raw.githubusercontent.com/EZJasonBoy/cmsvodsub/main/xptv/subscription.json`",
            "- 国内直连: `https://raw.githubusercontent.com/EZJasonBoy/cmsvodsub/main/xptv/subscription-cn.json`",
            "- CDN 版: `https://raw.githubusercontent.com/EZJasonBoy/cmsvodsub/main/xptv/subscription-cdn.json`",
            "- 严格联通版: `https://raw.githubusercontent.com/EZJasonBoy/cmsvodsub/main/xptv/subscription-strict.json`",
            "- 实际写入: %s" % ("保留上一版(本轮异常)" if skipped else
                              "%d 个站点 (CMS %d + JS %d)" % (len(variants[MAIN_SUB]["sites"]),
                                                            len(ok_cms), len(js_all))),
            "- 严格联通版: %d 个站点 (CMS 搜索可用 %d + JS 目标站有响应 %d)" %
            (len(variants[STRICT_SUB]["sites"]), len(cms_strict), len(js_strict)),
            "- 镜像脚本: `xptv/js/` 共 %d 个，语法校验通过 %d 个" %
            (len(js_all), sum(1 for e in js_all if e["syntax"] == "OK")),
            "- 主订阅 ext 抽样: 本地镜像 %s | 远端 %s" %
            ("OK" if local_ok else "FAIL", "OK" if remote_ok else "待推送生效"),
            "",
            "## 上游状态",
            "",
            "| 上游 | 状态 | JSON 文件 / 条目 |",
            "| --- | --- | --- |",
        ]
        for label, status, jf, sc in upstream_report:
            lines.append("| %s | %s | %d / %d |" % (label, status, jf, sc))
        lines += ["", "## JS 目标站探测分布", ""]
        for k, v in sorted(probe_stat.items(), key=lambda x: -x[1]):
            lines.append("- %s: %d" % (k, v))
        lines += ["", "## 搜索可用的 CMS 接口", ""]
        for c in cms_strict:
            lines.append("- %s — `%s`" % (c["name"], c["api"]))
        lines += ["", "## 仅连通的 CMS 接口", ""]
        for c in [x for x in ok_cms if not x["search"]]:
            lines.append("- %s — `%s`" % (c["name"], c["api"]))
        with open(REPORT_FILE, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")

        print("\n完成: CMS %d (搜索可用 %d) | JS %d (目标站有响应 %d) | 写入 %s" %
              (len(ok_cms), len(cms_strict), len(js_all), len(js_strict),
               "跳过" if skipped else len(variants[MAIN_SUB]["sites"])))


if __name__ == "__main__":
    main()
