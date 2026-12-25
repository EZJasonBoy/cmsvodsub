# XPTV 订阅构建报告

- 更新时间: 2026-12-25 14:36 (Asia/Shanghai)
- 主订阅: `https://raw.githubusercontent.com/EZJasonBoy/cmsvodsub/main/xptv/subscription.json`
- 国内直连: `https://raw.githubusercontent.com/EZJasonBoy/cmsvodsub/main/xptv/subscription-cn.json`
- CDN 版: `https://raw.githubusercontent.com/EZJasonBoy/cmsvodsub/main/xptv/subscription-cdn.json`
- 严格联通版: `https://raw.githubusercontent.com/EZJasonBoy/cmsvodsub/main/xptv/subscription-strict.json`
- 实际写入: 201 个站点 (CMS 81 + JS 120)
- 严格联通版: 126 个站点 (CMS 搜索可用 66 + JS 目标站有响应 60)
- 镜像脚本: `xptv/js/` 共 120 个，语法校验通过 120 个
- 主订阅 ext 抽样: 本地镜像 OK | 远端 OK

## 上游状态

| 上游 | 状态 | JSON 文件 / 条目 |
| --- | --- | --- |
| fangkuia/XPTV | OK | 15 / 408 |
| Yswag/xptv-extensions | OK | 7 / 42 |
| 本仓库 sources.json (只读) | OK | 1 / 79 |

## JS 目标站探测分布

- FAIL: 42
- HTTP200: 37
- NOSITE: 18
- HTTP403: 10
- HTTP404: 8
- HTTP503: 4
- HTTP522: 1

## 搜索可用的 CMS 接口

- 155 — `https://155api.com/api.php/provide/vod/`
- 360资源(镜像) — `https://360zyzz.com/api.php/provide/vod/`
- DD┃资源 — `https://dd.jzcbed.xyz/api.php/provide/vod/`
- JKUN资源站 — `https://jkunzyapi.com/api.php/provide/vod/`
- U酷┃资源 — `https://api.ukuapi88.com/api.php/provide/vod/`
- baofeng2 — `https://app.bfzyapi.com/api.php/provide/vod/`
- itv_03 — `https://api.ukuapi88.com/api.php/provide/vod/from/ukm3u8/`
- jinyingzy金鹰 — `http://jinyingzy.com/provide/vod/`
- 乐播资源站 — `https://lbapi9.com/api.php/provide/vod/`
- 优质┃采集 — `https://api.yyzy-tv.vip/inc/apijson.php/`
- 光速资源 — `https://api.guangsuapi.com/api.php/provide/vod/`
- 光速资源(hls) — `http://api.guangsuapi.com/api.php/provide/vod/from/gsm3u8/`
- 厂长┃二号 — `https://api.changzhang.tv/api.php/provide/vod/`
- 墨斗|点播 — `https://www.mdzyapi.com/api.php/provide/vod/`
- 大X子资源站 — `https://apidanaizi.com/api.php/provide/vod/`
- 天堂 — `http://caiji.dyttzyapi.com/api.php/provide/vod/from/dyttm3u8/at/m3u8/`
- 天堂┃弹幕 — `http://dyttzy5.tv/api.php/provide/vod/`
- 小鸡资源站 — `https://api.xiaojizy.live/provide/vod/`
- 巨量┃资源 — `http://caiji.jjzyapi.com/api.php/provide/vod/`
- 巨量资源 — `https://api.juliang.live/api/provide/vod/`
- 影视 | 非凡[直连] — `http://ffzy.tv/api.php/provide/vod/`
- 新4K采集 — `http://cmsyun2.qijiyun.vip/api.php/provide/vod/`
- 新极品资源站 — `https://jipinvip1.com/api.php/provide/vod/`
- 新浪|点播 — `https://api.xinlangapi.com/xinlangapi.php/provide/vod/`
- 无尽|点播 — `https://api.wujinapi.com/api.php/provide/vod/`
- 暴风┃镜像 — `https://bfzy2.tv/api.php/provide/vod/`
- 最大|点播 — `http://zuidazy.me/api.php/provide/vod/`
- 最大资源 — `https://api.zuidapi.com/api.php/provide/vod/`
- 极速┃二号 — `http://www.jisuziyuan.com/api.php/provide/vod/`
- 森林资源|AV — `https://slapibf.com/api.php/provide/vod/`
- 母鸡资源 — `https://mujiziyuan00.com/api.php/provide/vod/`
- 母鸡资源(主站) — `https://mujiziyuan.com/api.php/provide/vod/`
- 母鸡资源(镜像) — `https://mujiziyuan01.com/api.php/provide/vod/`
- 爱奇艺资源站 — `https://iqiyizyapi.com/api.php/provide/vod/`
- 电影天堂 — `http://caiji.dyttzyapi.com/api.php/provide/vod/from/dyttm3u8/at/json/`
- 百度云资源 — `https://api.apibdzy.com/api.php/provide/vod/`
- 秒播资源 — `https://api.zeqaht.com/api.php/provide/vod/`
- 紅牛資源 — `http://hongniuzy2.com/api.php/provide/vod/from/hnm3u8/`
- 红牛|点播 — `https://www.hongniuzy2.com/api.php/provide/vod/`
- 红牛资源(hls) — `https://www.hongniuzy2.com/api.php/provide/vod/from/hnm3u8/`
- 红牛资源③ — `https://www.hongniuzy3.com/api.php/provide/vod/`
- 红牛资源站 — `http://hongniuzy2.com/api.php/provide/vod/`
- 艾旦影视 — `https://lovedan.net/api.php/provide/vod/`
- 虎牙 — `https://www.huyaapi.com/api.php/provide/vod/from/hym3u8/`
- 虎牙|点播 — `https://www.huyaapi.com/api.php/provide/vod/`
- 虎牙┃资源 — `https://huyazy.net/api.php/provide/vod/`
- 豪华|点播 — `https://hhzyapi.com/api.php/provide/vod`
- 豪华资源站 — `https://haohuazy.com/api.php/provide/vod/`
- 速播┃资源 — `https://subocj.com/api.php/provide/vod/`
- 量子┃二号 — `https://lzizy8.com/api.php/provide/vod/`
- 量子資源 — `http://cj.lziapi.com/api.php/provide/vod/from/lzm3u8/`
- 金鹰|点播 — `https://jinyingzy.com/api.php/provide/vod/`
- 金鹰┃资源 — `https://jyzyapi.com/provide/vod/`
- 金鹰资源 — `https://jyzyapi.com/provide/vod/from/jinyingm3u8/`
- 金鹰资源 — `https://jyzyapi.com/api.php/provide/vod/`
- 金鹰资源 — `https://jyzyapi.com/provide/vod/from/jinyingm3u8/at/json/`
- 非凡资源 — `https://api.ffzyapi.com/api.php/provide/vod/`
- 魔都|点播 — `https://caiji.moduapi.cc/api.php/provide/vod/`
- 魔都资源(b) — `https://mdzyapi.com/api.php/provide/vod/`
- 麻豆视频|AV — `http://www.madouse.la/api.php/provide/vod/`
- 黄色仓库资源 — `https://hsckzy888.com/api.php/provide/vod/`
- 黑料资源站 — `https://heiliaozyapi.com/api.php/provide/vod/`
- ️天堂┃采集 — `http://caiji.dyttzyapi.com/api.php/provide/vod/at/m3u8/`
- 🍀┃天堂┃资源 — `https://api.dyttcj.com/api.php/provide/vod/`
- 🎬电影天堂 — `http://caiji.dyttzyapi.com/api.php/provide/vod/`
- 🎬金鹰点播 — `https://jyzyapi.com/provide/vod/from/jinyingyun/at/json/`

## 仅连通的 CMS 接口

- 1080资源库 — `https://api.1080zyku.com/inc/api_mac10.php/`
- wujinapi无尽 — `https://api.wujinapi.cc/api.php/provide/vod/`
- 丫丫|点播 — `https://cj.yayazy.net/api.php/provide/vod/`
- 华为吧|点播 — `https://hw8.live/api.php/provide/vod/`
- 天涯资源 — `https://tyyszy.com/api.php/provide/vod/`
- 无尽资源 — `https://api.wujinapi.net/api.php/provide/vod/`
- 无尽采集2 — `https://api.wujinapi.me/api.php/provide/vod/`
- 极速|点播 — `https://jszyapi.com/api.php/provide/vod`
- 索尼采集站 — `https://suonizy.net/api.php/provide/vod/`
- 老色逼资源|AV — `https://apilsbzy1.com/api.php/provide/vod/`
- 茅台资源站 — `https://mtzy5.com/api.php/provide/vod/`
- 辣椒资源|AV — `https://apilj.com/api.php/provide/vod/`
- 闪电|点播 — `http://sdzyapi.com/api.php/provide/vod/`
- 非凡|点播 — `http://cj.ffzyapi.com/api.php/provide/vod/`
- 魔都动漫 — `https://caiji.moduapi.cc/api.php/provide/vod/from/mdm3u8/`
