# CMSPlayer 自动更新订阅源

面向 iOS/macOS/tvOS **CMSPlayer** 的自动维护订阅：聚合多个持续更新的 CMS 采集源仓库，转换为 CMSPlayer 格式，自行逐条测活后输出固定地址。

## 订阅地址

```
https://raw.githubusercontent.com/EZJasonBoy/cmsvodsub/main/sources.json
```

CMSPlayer →「从 JSON 导入资源站」→ 粘贴上面的 URL → 确定。订阅地址永久不变，以后只需在 App 内点「更新」即可拿到最新清单。

raw 直连不畅时可用加速前缀：

```
https://ghfast.top/https://raw.githubusercontent.com/EZJasonBoy/cmsvodsub/main/sources.json
https://cdn.jsdelivr.net/gh/EZJasonBoy/cmsvodsub@main/sources.json
```

## 格式

严格遵循 CMSPlayer 规范，每项只含 `name`、`api`、`note` 三个键：

```json
[
  { "name": "红牛资源", "api": "https://www.hongniuzy2.com/api.php/provide/vod/", "note": "2026-12-25 实测OK(搜索可用)" }
]
```

搜索可用的源排在前面，仅连通的排后面并标注。

## 更新机制

- GitHub Actions 每 12 小时（北京时间 08:17 / 20:17）跑一次，也可在 Actions 页面手动点 `Run workflow`。
- 流程：拉取上游 → 格式归一化（兼容 TVBox / LibreTV / CMSPlayer / api_site）→ 去重 → 逐条测活（`?ac=list` + 词库搜索回退，失败重试）→ 排序写入 `sources.json`。
- 内置安全阈值：若本轮可用数低于上一版的 60%，判定为网络异常，保留上一版文件不覆盖。
- `seed.json` 为初始种子（从实测可用的导出清单合并而来），`report.md` 为每次构建报告，`history/` 保留最近 14 天快照。

## 上游清单

见 `build_sources.py` 中的 `UPSTREAMS`。新增上游只需往列表里加一行 `(标签, raw URL)`，解析器会自动识别格式。

## 本地运行

```bash
python3 build_sources.py
```

仅依赖 Python 标准库，无需安装任何包。

> 本仓库只维护第三方公开接口地址索引，不托管任何媒体内容；请仅访问已获授权的资源。
