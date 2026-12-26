# XPTV 订阅构建报告

- 更新时间: 2026-12-26 06:39 (Asia/Shanghai)
- 主订阅: `https://raw.githubusercontent.com/EZJasonBoy/cmsvodsub/main/xptv/subscription.json`
- 国内直连: `https://raw.githubusercontent.com/EZJasonBoy/cmsvodsub/main/xptv/subscription-cn.json`
- CDN 版: `https://raw.githubusercontent.com/EZJasonBoy/cmsvodsub/main/xptv/subscription-cdn.json`
- 严格联通版: `https://raw.githubusercontent.com/EZJasonBoy/cmsvodsub/main/xptv/subscription-strict.json`
- 实际写入: 234 个站点 (CMS 114 + JS 120)
- 严格联通版: 179 个站点 (CMS 搜索可用 101 + JS 目标站有响应 78)
- 镜像脚本: `xptv/js/` 共 120 个，语法校验通过 120 个
- 主订阅 ext 抽样: 本地镜像 OK | 远端 OK

## 上游状态

| 上游 | 状态 | JSON 文件 / 条目 |
| --- | --- | --- |
| fangkuia/XPTV | OK | 19 / 440 |
| Yswag/xptv-extensions | OK | 7 / 42 |
| 本仓库 sources.json (只读) | OK | 1 / 80 |

## JS 目标站探测分布

- HTTP200: 51
- FAIL: 24
- NOSITE: 18
- HTTP403: 16
- HTTP404: 8
- HTTP503: 2
- HTTP522: 1

## 搜索可用的 CMS 接口

- 1080资源库 — `https://api.1080zyku.com/inc/api_mac10.php/`
- 155 — `https://155api.com/api.php/provide/vod/`
- 360|点播 — `https://360zy.com/api.php/provide/vod/`
- 360资源 — `https://360zy5.com/api.php/provide/vod/`
- 360资源(镜像) — `https://360zyzz.com/api.php/provide/vod/`
- 91md|AV — `https://91md.me/api.php/provide/vod/from/mdm3u8/`
- 91麻豆|AV — `https://91md.me/api.php/provide/vod/`
- DD┃资源 — `https://dd.jzcbed.xyz/api.php/provide/vod/`
- JKUN资源站 — `https://jkunzyapi.com/api.php/provide/vod/`
- U酷|点播 — `https://api.ukuapi.com/api.php/provide/vod/`
- U酷┃资源 — `https://api.ukuapi88.com/api.php/provide/vod/`
- baofeng2 — `https://app.bfzyapi.com/api.php/provide/vod/`
- ck资源 — `https://ckzy.me/api.php/provide/vod/`
- csp_xml_ikun — `https://ikunzyapi.com/api.php/provide/vod/from/ikm3u8/at/json/`
- ikun|点播 — `https://ikunzyapi.com/api.php/provide/vod/`
- itv_03 — `https://api.ukuapi88.com/api.php/provide/vod/from/ukm3u8/`
- jinyingzy金鹰 — `http://jinyingzy.com/provide/vod/`
- wujinapi无尽 — `https://api.wujinapi.cc/api.php/provide/vod/`
- 乐播资源站 — `https://lbapi9.com/api.php/provide/vod/`
- 优质┃采集 — `https://api.yyzy-tv.vip/inc/apijson.php/`
- 光速资源 — `https://api.guangsuapi.com/api.php/provide/vod/`
- 光速资源(hls) — `http://api.guangsuapi.com/api.php/provide/vod/from/gsm3u8/`
- 厂长┃二号 — `https://api.changzhang.tv/api.php/provide/vod/`
- 墨斗|点播 — `https://www.mdzyapi.com/api.php/provide/vod/`
- 大X子资源站 — `https://apidanaizi.com/api.php/provide/vod/`
- 天堂 — `http://caiji.dyttzyapi.com/api.php/provide/vod/from/dyttm3u8/at/m3u8/`
- 天堂┃弹幕 — `http://dyttzy5.tv/api.php/provide/vod/`
- 如意资源 — `https://cj.rycjapi.com/api.php/provide/vod/`
- 小鸡资源站 — `https://api.xiaojizy.live/provide/vod/`
- 巨量┃资源 — `http://caiji.jjzyapi.com/api.php/provide/vod/`
- 巨量资源 — `https://api.juliang.live/api/provide/vod/`
- 影视 | 非凡[直连] — `http://ffzy.tv/api.php/provide/vod/`
- 新4K采集 — `http://cmsyun2.qijiyun.vip/api.php/provide/vod/`
- 新极品资源站 — `https://jipinvip1.com/api.php/provide/vod/`
- 新浪|点播 — `https://api.xinlangapi.com/xinlangapi.php/provide/vod/`
- 无尽|点播 — `https://api.wujinapi.com/api.php/provide/vod/`
- 无尽资源 — `https://api.wujinapi.net/api.php/provide/vod/`
- 无尽采集2 — `https://api.wujinapi.me/api.php/provide/vod/`
- 暴风|点播 — `https://bfzyapi.com/api.php/provide/vod/`
- 暴风┃镜像 — `https://bfzy2.tv/api.php/provide/vod/`
- 最大|点播 — `http://zuidazy.me/api.php/provide/vod/`
- 最大资源 — `https://api.zuidapi.com/api.php/provide/vod/`
- 杏吧资源站 — `https://json.xingba222.com/api.php/provide/vod/`
- 极速|点播 — `https://jszyapi.com/api.php/provide/vod`
- 极速┃二号 — `http://www.jisuziyuan.com/api.php/provide/vod/`
- 桃花资源站 — `https://thzy1.me/api.php/provide/vod/`
- 森林资源|AV — `https://slapibf.com/api.php/provide/vod/`
- 母鸡资源 — `https://mujiziyuan00.com/api.php/provide/vod/`
- 母鸡资源(主站) — `https://mujiziyuan.com/api.php/provide/vod/`
- 母鸡资源(镜像) — `https://mujiziyuan01.com/api.php/provide/vod/`
- 滴滴 — `https://api.ddapi.cc/api.php/provide/vod/`
- 爱奇艺资源站 — `https://iqiyizyapi.com/api.php/provide/vod/`
- 玉兔资源|AV — `https://apiyutu.com/api.php/provide/vod/`
- 电影天堂 — `http://caiji.dyttzyapi.com/api.php/provide/vod/from/dyttm3u8/at/json/`
- 番号资源|AV — `http://fhapi9.com/api.php/provide/vod/`
- 番茄资源站 — `https://fqzy.me/api.php/provide/vod/`
- 百度云资源 — `https://api.apibdzy.com/api.php/provide/vod/`
- 神马云 — `https://api.1080zyku.com/inc/apijson.php/`
- 秒播资源 — `https://api.zeqaht.com/api.php/provide/vod/`
- 精品资源|AV — `https://www.jingpinx.com/api.php/provide/vod/`
- 紅牛資源 — `http://hongniuzy2.com/api.php/provide/vod/from/hnm3u8/`
- 红牛|点播 — `https://www.hongniuzy2.com/api.php/provide/vod/`
- 红牛资源(hls) — `https://www.hongniuzy2.com/api.php/provide/vod/from/hnm3u8/`
- 红牛资源③ — `https://www.hongniuzy3.com/api.php/provide/vod/`
- 红牛资源站 — `http://hongniuzy2.com/api.php/provide/vod/`
- 老色逼资源|AV — `https://apilsbzy1.com/api.php/provide/vod/`
- 艾旦影视 — `https://lovedan.net/api.php/provide/vod/`
- 虎牙 — `https://www.huyaapi.com/api.php/provide/vod/from/hym3u8/`
- 虎牙|点播 — `https://www.huyaapi.com/api.php/provide/vod/`
- 虎牙┃资源 — `https://huyazy.net/api.php/provide/vod/`
- 虎牙资源 — `https://huyazy.com/api.php/provide/vod/`
- 豪华|点播 — `https://hhzyapi.com/api.php/provide/vod`
- 豪华资源站 — `https://haohuazy.com/api.php/provide/vod/`
- 越南资源站 — `https://api.vnzyz.com/api.php/provide/vod/`
- 辣椒资源|AV — `https://apilj.com/api.php/provide/vod/`
- 速博|点播 — `https://subocaiji.com/api.php/provide/vod/`
- 速播┃资源 — `https://subocj.com/api.php/provide/vod/`
- 量子|点播 — `https://cj.lziapi.com/api.php/provide/vod/`
- 量子┃二号 — `https://lzizy8.com/api.php/provide/vod/`
- 量子資源 — `http://cj.lziapi.com/api.php/provide/vod/from/lzm3u8/`
- 金鹰|点播 — `https://jinyingzy.com/api.php/provide/vod/`
- 金鹰┃资源 — `https://jyzyapi.com/provide/vod/`
- 金鹰资源 — `https://jyzyapi.com/provide/vod/from/jinyingm3u8/`
- 金鹰资源 — `https://jyzyapi.com/api.php/provide/vod/`
- 金鹰资源 — `https://jyzyapi.com/provide/vod/from/jinyingm3u8/at/json/`
- 非凡|点播 — `http://cj.ffzyapi.com/api.php/provide/vod/`
- 非凡资源 — `https://api.ffzyapi.com/api.php/provide/vod/`
- 非凡资源 — `http://ffzy1.tv/api.php/provide/vod/`
- 飞飞资源 — `https://ffzy5.tv/api.php/provide/vod/`
- 高清资源 — `https://api.yzzy-api.com/inc/apijson.php/`
- 魔都|点播 — `https://caiji.moduapi.cc/api.php/provide/vod/`
- 魔都资源(b) — `https://mdzyapi.com/api.php/provide/vod/`
- 鲨鱼资源|AV — `https://shayuapi.com/api.php/provide/vod/`
- 麻豆视频|AV — `http://www.madouse.la/api.php/provide/vod/`
- 黄色仓库资源 — `https://hsckzy888.com/api.php/provide/vod/`
- 黑料资源站 — `https://heiliaozyapi.com/api.php/provide/vod/`
- ️天堂┃采集 — `http://caiji.dyttzyapi.com/api.php/provide/vod/at/m3u8/`
- 🍀┃天堂┃资源 — `https://api.dyttcj.com/api.php/provide/vod/`
- 🎬电影天堂 — `http://caiji.dyttzyapi.com/api.php/provide/vod/`
- 🎬量子资源 — `https://cj.lzcaiji.com/api.php/provide/vod/`
- 🎬金鹰点播 — `https://jyzyapi.com/provide/vod/from/jinyingyun/at/json/`

## 仅连通的 CMS 接口

- 丫丫|点播 — `https://cj.yayazy.net/api.php/provide/vod/`
- 天涯影视资源站 — `https://tyyszyapi.com/api.php/provide/vod/`
- 天涯资源 — `https://tyyszy.com/api.php/provide/vod/`
- 奥斯卡资源|AV — `https://aosikazy.com/api.php/provide/vod/`
- 奶香香|AV — `https://Naixxzy.com/api.php/provide/vod/`
- 樱花|点播 — `https://m3u8.apiyhzy.com/api.php/provide/vod/`
- 牛牛|点播 — `https://api.niuniuzy.me/api.php/provide/vod/`
- 索尼|点播 — `https://suoniapi.com/api.php/provide/vod/`
- 索尼采集站 — `https://suonizy.net/api.php/provide/vod/`
- 茅台资源站 — `https://mtzy5.com/api.php/provide/vod/`
- 闪电|点播 — `http://sdzyapi.com/api.php/provide/vod/`
- 魔都动漫 — `https://caiji.moduapi.cc/api.php/provide/vod/from/mdm3u8/`
- 🎬茅台资源 — `https://caiji.maotaizy.cc/api.php/provide/vod/`
