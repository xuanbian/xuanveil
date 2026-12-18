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
- 站内观测台（`/control`，需口令）：`pageview` 来源、访客留存、投稿/注册转化。
- 目标：3 个月内收录全部 1590+ 页面，品牌词搜索首页可见。

---

> 记录，是唯一的收容。让更多人记起这帷幕。署名：玄编
