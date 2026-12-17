# 玄帷 · Cloudflare Pages 部署指南

> 作者署名：**玄编** · 全球边缘网络 / 免费额度 / 自动 HTTPS

---

## 重要前提（先读）

Cloudflare Pages 原生运行**静态网站**与 **Pages Functions（Workers，JS/TS 运行时）**，
**不直接运行 Python/FastAPI 常驻进程**，也不提供持久化本地磁盘（SQLite 文件无法持久写）。
因此"用 Cloudflare Pages 部署玄帷"有三种经过验证的架构，按推荐度排序：

| 方案 | 前端 | 后端/API | 数据库 | 适合 |
|---|---|---|---|---|
| **A. 混合（推荐）** | Cloudflare Pages 静态托管 | Pages Functions 代理 → Render/Fly.io 上的 FastAPI | Supabase | 完整功能、可投稿、可扩展 |
| **B. 全静态只读** | Cloudflare Pages 全静态 | 仅 Pages Functions 调 Supabase REST | Supabase | 档案展示为主，投稿走服务端小函数 |
| **C. Pages Functions 全栈** | Pages 静态 | 用 TS 重写核心 API（Workers） | Supabase/KV | 纯 CF 生态、无外部后端 |

**本平台已内置方案 A 所需的全部配置与适配层**：Supabase 双写 + Pages 静态导出脚本 + Pages Function 代理模板。

---

## 方案 A：混合部署（完整功能，推荐）

### 架构图
```
访客 ──HTTPS──> Cloudflare Pages (静态 HTML/CSS/JS/图片)
                    │
                    │ /api/*  → Pages Functions 反向代理
                    ▼
              Render/Fly.io (FastAPI, 0.0.0.0:$PORT)
                    │ 双写
                    ▼
              Supabase PostgreSQL (大规模投稿)
```

### 步骤

**1. 后端部署到 Render/Fly.io（见 `docs/04`）**，得到 API 地址如 `https://xuanveil-api.onrender.com`。

**2. 配置 Supabase**（见 `docs/06-Supabase-大规模投稿.md`），让后端双写投稿到云端。

**3. 导出静态前端到 `cloudflare/` 目录**：
```bash
python3.11 scripts/export_static.py --api https://xuanveil-api.onrender.com
# 生成 cloudflare/ 目录：静态页面 + functions/api/[[path]].ts 代理
```

**4. Pages Functions 代理**（已生成，核心逻辑）：
```ts
// functions/api/[[path]].ts
export const onRequest: PagesFunction = async (context) => {
  const url = new URL(context.request.url);
  const upstream = 'https://xuanveil-api.onrender.com' + url.pathname + url.search;
  return fetch(upstream, context.request);
};
```

**5. 部署**：
```bash
npx wrangler pages deploy cloudflare --project-name=xuanveil
```
或在 Cloudflare 控制台：Pages → 新建项目 → 连接 Git 仓库 → 构建命令 `python3 scripts/export_static.py` → 输出目录 `cloudflare`。

**6. 环境变量**：在 Pages 项目设置中添加 `API_ORIGIN`（后端地址）。

---

## 方案 B：全静态只读（最省事）

直接用 `scripts/export_static.py --static-only` 导出纯静态页面：
- 档案、图鉴、宇宙、圣经、图谱、时间线、API 文档页全部预渲染为 HTML
- 图片/字体/CSS/JS 全部本地化
- 搜索、图谱等交互在浏览器端用预生成的 JSON 数据运行（无后端依赖）
- 投稿/AI 等需要后端的按钮自动隐藏或跳转到独立 API 域名

部署：`npx wrangler pages deploy cloudflare --project-name=xuanveil`

---

## 方案 C：Pages Functions 全栈（纯 CF 生态）

适合完全不想用外部后端的场景。核心 API 用 TypeScript 在 Workers 里重写，
数据存 Supabase（通过 REST）。平台已提供 Supabase schema，可直接复用。
此方案需额外重写后端逻辑，工作量较大，按需采用。

---

## 自定义域名与 HTTPS
Cloudflare Pages 自动提供 `*.pages.dev` 域名和免费通配证书。
绑定自有域名：Pages → 项目 → Custom domains → 添加域名 → 按提示配置 DNS CNAME。

## 缓存与性能
- `static/` 资源设置 `Cache-Control: public, max-age=31536000, immutable`（文件名带哈希）
- 页面 HTML 用 `Cache-Control: public, max-age=0, must-revalidate`
- Cloudflare 全球 CDN 自动加速，配合已启用的 GZip/Brotli

## 注意事项
1. **Service Worker**（PWA 离线）在 Pages 的 HTTPS 域名下自动生效。
2. **sharecode 分享凭证**：当前沙箱预览链接依赖 sharecode；正式部署到你自己的域名后无需 sharecode，直接对外公开。
3. **AI 密钥**：永远不要放进 Pages 前端或 Workers 客户端代码；保持在后端服务端（Render/Fly.io）环境变量。
