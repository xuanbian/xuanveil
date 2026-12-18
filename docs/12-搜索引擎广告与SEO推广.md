# 玄帷 · 搜索引擎广告与 SEO 推广方案

> 作者署名：玄编 · 目标：零预算起步，用搜索流量把「玄帷」推向更多同好。

## 一、已落地的技术基建（本轮新增）

| 项目 | 位置 | 作用 |
|---|---|---|
| URL 结构化数据 | `templates/base.html` | `WebSite` + `SearchAction` JSON-LD，利于站内搜索框富摘要 |
| 组织结构化数据 | `templates/base.html` | `Organization` JSON-LD，利于知识面板与信任度 |
| 站点地图（带优先级/lastmod） | `app/main.py` `/sitemap.xml` | 1590+ URL，权重化，含 `/promote` |
| robots.txt | `app/main.py` `/robots.txt` | 允许抓取，屏蔽投稿/投票重复路径 |
| Open Graph / Twitter Card | `templates/base.html` | 社媒分享缩略图与标题 |
| 推广落地页 | `templates/promote.html` `/promote` | 收录提交入口、可复制广告文案、关键词包、分享文案 |
| 广告位系统（12 条 + 轮播 + 离线兜底） | `static/js/xv_ads.js` + `docs/11-…sql` | 站内交叉推广，云端可配置 |
| 安全响应头 | `cloudflare/_worker.js` | nosniff / frame / referrer / permissions 策略 |

## 二、立即执行（零预算，5 分钟）

1. **提交站点地图**：打开 `/promote` 页面，用「搜索引擎收录提交」区的一键链接，把
   `https://xuanveil.pages.dev/sitemap.xml` 提交到 Google、Bing、百度。
2. **验证站点所有权**：在 Google Search Console / Bing Webmaster Tools / 百度站长平台
   添加 `xuanveil.pages.dev`，用 HTML 文件验证（可放到 `cloudflare/` 根目录）。
3. **社交首发**：复制 `/promote` 的「分享文案」，发到知乎、豆瓣、贴吧、SCP/怪谈社群。

## 三、搜索广告投放（有预算时）

- **平台**：Google Ads（海外）/ 百度推广（国内）/ Bing Ads。
- **关键词包**：见 `/promote` 页「关键词包」，分三类：
  - 品牌词：`玄帷`、`玄帷档案库`
  - 品类词：`异常档案`、`都市传说`、`原创怪谈`、`克苏鲁`、`SCP`
  - 场景词：`免费小游戏`、`AI生成故事`、`互动小说`、`文字游戏`
- **落地页建议**：
  - 品类词 → `/`（首页，突出开放平台定位）
  - 游戏词 → `/arcade`（十八款游戏）
  - 创作词 → `/forge` + `/identify`（AI 锻造与鉴定）
- **文案**：直接用 `/promote` 页的两套搜索广告文案（标题≤30字、描述≤80字）。
- **出价策略**：品牌词 Exact Match 低价护城河；品类词 Phrase Match 小预算测试，
  观察 Search Console 的展示/点击数据再加大。

## 四、长期 SEO 增长

1. **内容密度**：每个档案页都有独立描述与结构化数据，持续扩充 `C.ANOMALIES`。
2. **外链建设**：加入友链、在相关问答中引用具体档案页（深链比首页更易被收录）。
3. **停留时长**：十八款游戏 + 夜班叙事 + 广场 UGC 提升会话时长，正向影响排名。
4. **移动体验**：PWA 可安装 + 响应式，Core Web Vitals 友好。
5. **定期更新**：每周提交一次 sitemap ping，保持爬虫活跃。

## 五、衡量指标

- Search Console：展示量、点击率、平均排名、已收录页面数。
- 站内观测台（`/control` 或 `/admin`，需口令）：`pageview` 来源、访客留存、投稿/注册转化。
- 目标：3 个月内收录全部 1590+ 页面，品牌词搜索首页可见。

---

## 投放执行参数（可直接照填）

**预算与节奏（零预算优先）**
1. 第 0 步（必做，免费）：Google Search Console + Bing Webmaster Tools 各提交一次 `sitemap.xml`，手动「请求索引」首页与 20 个高价值档案页。
2. 第 1 步（免费）：把 `/feed.xml`、`/atom.xml`、`/feed.json` 提交给搜索引擎与 RSS 目录；在社群/论坛/问答平台用真实内容引流（不刷量）。
3. 第 2 步（小额测试，可选）：单平台日预算 ¥20–30，先跑 7 天，只保留点击率 > 3%、转化成本最低的 2–3 个词。

**关键词分组（按意图）**
- 品牌词：`玄帷`、`THE XUAN VEIL`、`玄编异常档案`（低价、高转化，必投）
- 品类词：`SCP 中文`、`异常档案`、`怪谈社区`、`都市传说 原创`（中价、中意图）
- 长尾词：`原创异常档案平台`、`AI 生成怪谈`、`互动恐怖剧情游戏`、`开放 API 怪谈数据库`（低价、精准）
- 竞品/泛词：谨慎投放，转化率通常低，仅做再营销。

**落地页匹配**
| 广告意图 | 落地页 |
|---|---|
| 阅读档案 | `/archive`、`/daily` |
| 创作/投稿 | `/forge`、`/submit` |
| 玩剧情游戏 | `/nights`、`/arcade` |
| 开放数据/API | `/api` |

**素材要点**：标题含品牌词 + 利益点（如「玄帷｜1787+ 原创异常档案，人人可编纂」）；描述强调「免费、开放、可共创」；配图用动态 OG 图风格（档案编号 + 红色印章），与站内视觉统一。

**合规与体验**：所有落地页已在 v1.8 完成多设备适配（280px~4K）、SEO 结构化数据与安全加固（零 CVE、敏感数据 RLS 封锁）——广告导入的流量不会遇到遮挡面板、错版或安全隐患。

---

## 六、本轮实际投送记录（2026-12-18，已执行）

在投送前先修复了一个致命 SEO BUG：`sitemap.xml` 全站 1590 条 URL 与 `robots.txt` 曾是占位域名（`127.0.0.1:8043` / `xuanveil.example.com`），已改用真实域名 `https://xuanveil.pages.dev` 并重新部署。

| 动作 | 平台 | 状态 | 效果 |
|---|---|---|---|
| IndexNow 实时推送全站 1590 URL | Bing / Yandex / Seznam / NAVER | ✅ HTTP 200 | 分钟级抓取，无需账号 |
| IndexNow key 验证文件部署 | 站点根目录 `<key>.txt` | ✅ 线上可访问 | IndexNow 协议要求 |
| ping sitemap | Google | ⚠ 沙箱出口超时 | 建议用 Search Console 手动提交兜底 |
| 一键复投脚本 | `scripts/submit_search.py` | ✅ 已落地 | 每次更新内容后重跑即可 |

> 说明：IndexNow 是**真正无需注册、可自动执行**的实时收录协议，Bing 生态已完整支持；Google 未加入 IndexNow，需通过 Search Console 提交（需账号，见下）。

## 七、免费平台清单（需注册/人工，附直达入口）

### A. 搜索引擎站长平台（免费，优先验证站点所有权后提交 sitemap）
| 平台 | 提交入口 | 备注 |
|---|---|---|
| Google Search Console | https://search.google.com/search-console | 全球最大；验证后提交 sitemap，Indexing→Sitemaps |
| Bing Webmaster Tools | https://www.bing.com/webmasters/ | 已通过 IndexNow 推送，仍建议验证看数据 |
| 百度搜索资源平台 | https://ziyuan.baidu.com/ | 国内份额第一；普通站点需 1-3 个月观察期 |
| 360 站长平台 | https://zhanzhang.so.com/ | 提交 `sitemap.xml` |
| 搜狗站长平台 | https://zhanzhang.sogou.com/ | 搜狗 + 微信搜索生态 |
| 神马搜索（UC） | https://zhanzhang.sm.cn/ | 移动端 UC 默认搜索 |
| 头条搜索 | https://zhanzhang.toutiao.com/ | 今日头条生态 |
| Yandex Webmaster | https://webmaster.yandex.com/ | 支持 IndexNow，出海可提交 |

### B. 高权重免费外链/目录（新站冷启动，免费队列通常需排期 30-60 天）
| 平台 | 提交入口 | 适配 |
|---|---|---|
| Product Hunt | https://www.producthunt.com/posts/new | 出海产品首发，AI/工具属性 |
| StartupBase | https://startupbase.io/launch | Web 软件/初创产品，DR75 |
| TinyLaunch | https://www.tinylaunch.com/ | 微型 SaaS/独立工具 |
| PitchWall | https://pitchwall.co/submit | 通用初创，免费排队 |
| AI Tool Trek | https://aitooltrek.com/submit | AI 垂直工具（玄帷 AI 引擎适配） |
| aiseo 导航/花猫导航 | https://huamaodh.com/ | 中文导航站收录，主动提交 |

### C. 内容/社区软文（免费，需人工发文，长期引流）
知乎（回答怪谈/SCP 相关问题并引用具体档案页）、豆瓣小组（SCP/怪谈/文字游戏）、百度贴吧、小红书、B站（游戏/剧情实况）、简书、今日头条号、百家号、搜狐号。
**话术要点**：以"分享一个原创开放异常档案平台"的真实体验角度发，避免硬广；深链到具体档案页/游戏页比只发首页更易被收录。

### D. 分类信息/供求平台（免费发布，国内收录快）
易发布网 yifabu.com、百姓网、列表网、黄页88、志趣网、八方资源网、顺企网、易登网、今发布网。
> 这些平台适合"网站推广服务"类信息发布，内容真实合规即可免费挂；置顶/刷新等增值服务收费，非必需。

**执行优先级**：A（搜索引擎，最高）→ B（高权重外链，提升域名信任）→ C/D（内容与分类信息，长尾流量）。
**复用**：内容更新后运行 `python3.11 scripts/submit_search.py` 一键重推 IndexNow。

---

> 记录，是唯一的收容。让更多人记起这帷幕。署名：玄编
