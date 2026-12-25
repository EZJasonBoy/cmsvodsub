# XPTV 自维护订阅

本目录独立维护一份可直接导入 **XPTV (iOS)** 的订阅， Crawl 并整合以下两个上游仓库，加本仓库已测活的 CMS 接口作为补充：

- `fangkuia/XPTV`
- `Yswag/xptv-extensions`

> 仅改动/新增 `xptv/` 内的文件；仓库根目录的 CMSPlayer 订阅文件保持原样不动。

## 订阅地址

在 XPTV 中导入订阅 URL（任选其一）：

| 版本 | 地址 | 说明 |
| --- | --- | --- |
| 主订阅（推荐配合代理） | `https://raw.githubusercontent.com/EZJasonBoy/cmsvodsub/main/xptv/subscription.json` | ext 走 raw.githubusercontent.com |
| 国内直连 | `https://raw.githubusercontent.com/EZJasonBoy/cmsvodsub/main/xptv/subscription-cn.json` | ext 走 `ghp.xptvhelper.link` 代理（XPTV 指南推荐） |
| CDN 版 | `https://raw.githubusercontent.com/EZJasonBoy/cmsvodsub/main/xptv/subscription-cdn.json` | ext 走 `cdn.jsdelivr.net` |
| 严格联通版 | `https://raw.githubusercontent.com/EZJasonBoy/cmsvodsub/main/xptv/subscription-strict.json` | 仅保留当前网络实测响应的目标站与搜索可用的 CMS 接口 |

raw 直连不畅时可套加速前缀，例如：

```
https://ghfast.top/https://raw.githubusercontent.com/EZJasonBoy/cmsvodsub/main/xptv/subscription.json
```

## 数据构成

订阅为标准 XPTV 格式：

```json
{
  "sites": [
    { "name": "红牛|点播", "type": 1, "api": "https://www.hongniuzy2.com/api.php/provide/vod/" },
    { "name": "哔滴影视", "type": 3, "api": "csp_bde4", "ext": "https://raw.githubusercontent.com/EZJasonBoy/cmsvodsub/main/xptv/js/fk_bdys.js" }
  ]
}
```

- `type: 1` — maccms/CMS 采集接口，逐条 `?ac=list` 测活并做词库搜索验证后写入。
- `type: 3` — VOD/PAN 扩展脚本，两个上游的 `js/*.js` 全部克隆到 `xptv/js/` 自维护，`node --check` 校验语法，探测目标站连通性并按结果排序；`api` 沿用上游订阅中的 `csp_*` 标识。

所有 `ext` 指向本仓库的镜像脚本，不再依赖上游仓库的可用性和 `ghp.xptvhelper.link` 单一代理。

## 更新机制

- GitHub Actions 每 12 小时（北京时间 08:47 / 20:47）运行一次 `.github/workflows/update-xptv.yml`，也可在 Actions 页面手动 `Run workflow`。
- 流程：下载两个上游仓库zip（避开 GitHub API 限流）→ 解析订阅 JSON → 爬取 `js/*.js` 并做语法/连通校验 → 镜像到 `xptv/js/` → 测活 CMS → 排序写出各版本订阅 → 生成 `report.md` 与 `history/` 快照。
- 内置安全阈值：若本轮站点数低于上一版的 60%，判定为网络异常并保留上一版订阅不覆盖。
- 仅依赖 Python 标准库；JS 语法校验在有 Node.js 时自动启用，无 Node.js 时跳过。

## 本地运行

```bash
python3 xptv/build_xptv.py
```

查看 `xptv/report.md` 了解本轮各源状态。

> 本仓库只维护第三方公开接口地址索引与脚本镜像，不托管任何媒体内容；请仅访问已获授权的资源。
