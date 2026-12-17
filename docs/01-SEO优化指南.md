# 玄帷 · SEO 优化指南（免费 · 提升自然排名）

> 这是"搜索引擎广告不花钱"里**真正免费且有效**的部分：让搜索引擎更容易找到并收录你的网站。
> 无需任何付费广告账户。作者署名：玄编。

---

## 一、已经内置的技术 SEO（代码层面已完成）

| 项目 | 状态 | 位置 |
|---|---|---|
| 每个页面的独立 `<title>` | ✅ 已完成 | 各模板 `{% block title %}` |
| `<meta description>` 描述 | ✅ 已完成 | `templates/base.html` |
| `<meta keywords>` 关键词 | ✅ 已完成 | `templates/base.html` |
| `<meta author>` 署名玄编 | ✅ 已完成 | `templates/base.html` |
| Open Graph（社交分享卡片） | ✅ 已完成 | `templates/base.html` |
| 语义化 URL（`/archive/X-001`） | ✅ 已完成 | `app/main.py` |
| `sitemap.xml` 站点地图 | ✅ 已完成 | `/sitemap.xml` |
| `robots.txt` 爬虫规则 | ✅ 已完成 | `/robots.txt` |
| 响应式（移动端友好，排名加权） | ✅ 已完成 | `main.css` |
| 结构化数据 JSON-LD | ⬜ 需部署后填入域名 | 见下方第二节 |

---

## 二、部署后必做（30 分钟，免费）

### 1. 替换域名
部署后，把环境变量 `SITE_BASE_URL` 设为你的真实域名，例如：
```
SITE_BASE_URL=https://xuanveil.vercel.app
```
这样 `sitemap.xml` 和 `robots.txt` 里的链接才会指向正确地址。

### 2. 添加结构化数据（可选，增强搜索展示）
在 `templates/base.html` 的 `<head>` 里加入（把域名换成你的）：

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "WebSite",
  "name": "玄帷 THE XUAN VEIL",
  "alternateName": "开放异常档案库",
  "url": "https://你的域名/",
  "author": { "@type": "Person", "name": "玄编" },
  "description": "原创多宇宙异常档案开放平台。记录，是唯一的收容。",
  "inLanguage": ["zh-CN", "en"]
}
</script>
```

### 3. 提交站点地图给搜索引擎（免费，最重要）
- **Google**：访问 [Google Search Console](https://search.google.com/search-console) → 添加资源 → 验证所有权 → 提交 `sitemap.xml`
- **百度**：访问 [百度搜索资源平台](https://ziyuan.baidu.com/) → 添加网站 → 提交 `sitemap`
- **必应**：访问 [Bing Webmaster Tools](https://www.bing.com/webmasters) → 添加站点 → 提交 sitemap

> 这一步是"让搜索引擎知道你存在"的关键，全部免费。

### 4. 关键词策略（内容层面）
本站已围绕以下关键词布局，持续发布相关内容会强化排名：
`玄帷`、`异常档案`、`SCP`、`怪谈`、`恐怖`、`都市传说`、`克苏鲁`、`志怪`、`开放平台`、`玄编`、`多宇宙`、`开放API`

---

## 三、持续运营建议（免费）
1. **定期更新**：每周通过 `/submit` 发布 1-2 篇新档案，搜索引擎偏爱活跃站点。
2. **社群投稿**：引导用户提交作品，产生 UGC 内容，天然利于 SEO。
3. **外链建设**：在社交平台、论坛分享时带上官网链接（见 `03-宣传物料包.md`）。
4. **收录检查**：搜索 `site:你的域名` 查看已被收录的页面数量。

---

*记录，是唯一的收容。让搜索引擎也记录下玄帷。*
