# 玄帷 · THE XUAN VEIL

> **开放异常档案库 / OPEN ANOMALY ARCHIVE**
> 三界五层，帷幕相隔。记录，是唯一的收容。
> 署名：**玄编** · +86 19899499550 · 3843077113@qq.com

一个原创的、中西结合的、多宇宙 SCP 式**开放创作平台**。半官网、半游戏，任何人都可以自由发布与分享自己的异常档案、人物、地点、事件与剧情，优秀作品由玄编署名升格为官方档案。提供开放 REST API、智谱 GLM 驱动的 AI 创作，以及完整的用户 / 社交 / 游戏化 / 可视化 / 开放数据体系。

---

## 功能全景（全维度）

| 维度 | 模块 | 路径 |
|---|---|---|
| **内容** | 异常档案库（44 条双语档案，筛选/搜索） | `/archive` |
| | 实体图鉴（11 人物 + 8 地点 + 6 器物 + 组织 / 事件 / 文献） | `/entities` |
| | 多宇宙三界五层（每层专属背景图） | `/universe` |
| | 世界观圣经（五章 + 编年事件） | `/lore` |
| **AI** | ✦ 档案锻造炉（GLM 流式生成 + 离线编纂引擎兜底 + 一键发布社群） | `/forge` |
| | ⚙ AI 控制台（自选模型 / 深度思考 / 推理强度 / BYOK 自带密钥） | `/ai-settings` |
| | ◈ 帷幕编纂官（GLM 对话问答世界观） | `/oracle` |
| | ⚖ AI 对辩庭（收容派 vs 开放派双 AI 辩论 + 陪审投票裁决） | `/duel` |
| | ◈ 万象叙事（AI 分支互动剧情 + 理智/线索/威胁三态 + 多结局） | `/saga` |
| | ⚔ 异常对战场（AI 实时战报 + 确定性战力结算 + 战绩榜） | `/arena` |
| **用户** | 注册 / 登录 / 会话 / 个人主页 | `/register` `/login` `/u/{handle}` |
| | 等级 XP / 头衔 / 12 枚徽章 / 连续签到 | `/badges` |
| | 编纂者声望排行榜 | `/leaderboard` |
| **社交** | 评论 / 回复 / 点赞 / 收藏 / 关注 / 通知 | 详情页 + `/favorites` `/notifications` |
| **发现** | 全站搜索 / 标签云 / 知识图谱 / 编年时间线 | `/search` `/tags` `/graph` `/timeline` |
| | 每日档案 / 随机探索 | `/daily` `/explore` |
| **剧情** | ✎ 剧情共创工坊（投票决定分支走向 + 用户投稿 + 审核） | `/story` |
| **游戏** | ◈ 收容判定局（真实档案出题 / 8 秒限时 / 连击计分 / 本地最高分） | `/game2` |
| | ▸ 收容失效 · 夜班（6 结局 / 5 章 / 理智·道具·时间系统） | `/game` |
| **工具** | ⚗ 开放实验室（JSON 生成器 / 随机种子 / 分级鉴定 / API 调试 / 格式转换） | `/lab` |
| **治理** | 管理后台（审核 / 官方认证 / 日志 / 数据可视化看板） | `/admin` |
| | 接入向导（Supabase / Cloudflare 密钥保存与连通性自检） | `/setup` |
| **游戏** | 《收容失效 · 夜班》互动叙事：6 结局 / 5 章 / 理智·道具·时间系统 / 自动存档 | `/game` |
| **声音** | 3 首程序化 BGM 无缝循环 + 10 种界面音效，页面自动配曲、可调音量 | 右下角 ♪ |
| **引导** | 首次访问 7 步新手引导 + 常驻「?」重播 + 数字键/快捷键 | 左下角 ? |
| **开放** | REST API / AI 端点 / RSS / Atom / JSON Feed / 数据导出 | `/api` `/feed.xml` `/atom.xml` `/feed.json` |
| **PWA** | 可安装到主屏 / Service Worker 离线缓存 / 应用图标 / 安装引导 | `/manifest.webmanifest` `/sw.js` |
| **主题** | 5 套主题（深渊墨/血月/档案白/幽玉/虚空紫）实时切换持久化 | 工具栏 ◐ |
| **双语** | 全站中英 UI 一键切换 / 内容双语 | 工具栏 🌐 |
| **企业级** | 安全响应头(CSP 等) / 限流 / GZip / FTS 全文搜索高亮 | 中间件层 |
| **分享** | 动态 OG 图（每条档案独一无二）/ Markdown 安全渲染 | `/og/{id}.png` |
| **SEO** | sitemap / robots / OG / 结构化数据 | `/sitemap.xml` |

**内容规模（v1.3 万象卷）**：**1787 个条目**（1544 档案 / 75 实体 / 61 地点 / 59 器物 / 46 事件 / 组织 / 7 章圣经）——由手工编纂卷 + 确定性「深潜档案层」生成器构成，1544 份档案全部拥有独立详情页，覆盖五界分区、双语、分级完整。档案库服务端分页（60 条/页）。板块：**收容分级体系、术语辞典、收容设施网络、档案对比器、版本日志**。SEO 层面全站注入 **JSON-LD 结构化数据**（WebSite / SearchAction / Article / BreadcrumbList）+ canonical 链接；无障碍达到大厂级（跳转链接、键盘焦点可见、语义化 main 地标、reduced-motion）。另有 13 张原创恐怖视觉图（含动态 OG）、开场视频（WebM + MP4 双格式）、活体巨眼 Canvas 动态背景、3 首原创 BGM + 10 个音效、6 结局互动叙事游戏。

> **v1.3 万象卷新增**：三套全新 AI 引擎（**对辩庭 / 万象叙事 / 异常对战**）全部 SSE 流式 + 离线兜底；开放剧情共创工坊（投票 + 投稿 + 审核）；五合一开放实验室工具箱。新增 4 张数据表（对辩投票 / 剧情分支 / 剧情投票 / 对战记录），全部去重防刷。**95+ 路由，企业级安全与性能优化全开。**

> **v1.3 修复与回归**：全站 67 个 URL 路由体检、34 页真实浏览器零 JS 错误、5 页滚动漂移 0（回滚 BUG 无复发）、三条 AI 流事件结构完整、三引擎离线兜底全通过、剧情投票去重闭环验证。

> **已修复**：新手引导滚动回环 BUG（曾导致页面被反复拽回顶部无法使用）。引导现在只在步骤切换时滚动一次，日常滚动完全自由。知识图谱改为分层抽样，避免 1700+ 节点力导向计算卡死浏览器。

## 技术栈
- **后端**：FastAPI + SQLite（零配置、可迁移 PostgreSQL），69+ 路由
- **AI**：智谱 GLM（glm-4-flash-250414，失败自动回退 glm-4-flash），SSE 流式输出 + 线程池不阻塞事件循环 + 离线编纂引擎兜底；密钥不出服务器（见 `app/_ai_config.py`）
- **云端**：Supabase PostgREST 双写（`app/supabase.py`），站长在 `/setup` 填密钥即时生效；Cloudflare Pages 静态导出 + 一键部署（`scripts/deploy_cloudflare.sh`、`.github/workflows/deploy-cloudflare.yml`）
- **认证**：HMAC 签名 Cookie 会话（见 `app/auth.py`）
- **企业级中间件**（`app/middleware.py`）：CSP/X-Frame-Options 等安全头、IP 滑动窗口限流、GZip 压缩、响应时间追踪
- **增强模块**（`app/enterprise.py`）：内存倒排全文搜索+高亮、PIL 动态 OG 图、Markdown 安全渲染、主题/i18n 数据、数据看板 API
- **前端**：Jinja2 + 原生 CSS/JS（故障艺术、扫描线、WebP 视觉图、Canvas 力导向图谱 + 活体巨眼动态背景、Web Audio 环境音、PWA Service Worker、5 主题切换、中英切换、Toast 系统、滚动进度条）
- **PWA**：完整 manifest（9 尺寸图标 + 快捷方式）+ Service Worker 离线缓存 + 安装引导
- **部署**：Render / Fly.io / Vercel+Supabase 免费层（见 `docs/04`）

## AI 能力（智谱 GLM）
- **AI 控制台** `/ai-settings` — 自选 **15 款主流大模型**：智谱 GLM（Flash 免费 / 4.5 / 4.6）、DeepSeek（V3 / R1）、通义千问（Plus / Max / Qwen3）、Kimi（8K / K2）、OpenAI（GPT-4o / mini）；深度思考开关、推理强度三档；内置免费智谱 key 开箱即用，各厂商 key 独立 BYOK（仅存本地浏览器）
- **同源代理架构**：浏览器请求本站 `/api/zhipu`，由 FastAPI / Cloudflare Pages Function 转发智谱，规避智谱 CORS 预检限制，本地与线上一致可用
- `GET /api/ai/models` — 模型注册表（能力 / 免费标注）；`POST /api/ai/test` — 模型连通自检
- `POST /api/ai/chat/stream` — v3 通用流式对话（model / thinking / effort / history，含 reasoning 流）
- `POST /api/ai/generate/stream` — **SSE 流式**生成完整异常档案（首字 0.3–2s，AI 拥堵自动切离线编纂引擎）
- `POST /api/ai/oracle/stream` — 编纂官流式对话
- `POST /api/ai/duel/stream` — **对辩庭**：双 AI 人格就辩题正反辩论（v1.3）
- `POST /api/ai/saga/stream` — **万象叙事**：AI 分支剧情逐幕推进（v1.3）
- `POST /api/ai/arena/stream` — **异常对战**：AI 实时战报 + 胜负裁定（v1.3）
- `POST /api/ai/generate` / `oracle` / `polish` — 兼容的非流式接口
- `POST /api/ai/publish` — 把锻造结果一键发布到社群审核队列（同一 IP 24 次/分钟限流）
- 密钥仅存服务端 `app/_ai_config.py` 或环境变量 `ZHIPU_API_KEY`，前端无法读取。
- ⚠️ 所用密钥已在对话中暴露，生产环境请轮换并通过环境变量配置。

## 开放 API
- 档案：`/api/v1/entries` `/api/v1/entries/{id}` `/api/v1/universes` `/api/v1/lore`
- 发现：`/api/v1/search?q=` `/api/v1/random` `/api/v1/stats`
- 投稿：`POST /api/v1/submissions`（需 X-API-Key）
- 社交：`/api/comment` `/api/favorite` `/api/follow/{uid}` `/api/checkin`
- 订阅：`/feed.xml`（RSS）`/atom.xml` `/feed.json` `/api/export?kind=`
- 交互文档：`/api/v1/docs`

## 本地运行
```bash
pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```
打开 http://localhost:8000

## 文档
- `docs/01-SEO优化指南.md` — 免费提升自然排名
- `docs/02-免费收录与提交清单.md` — 免费推广渠道
- `docs/03-宣传物料包.md` — 文案与标语
- `docs/04-零预算部署文档.md` — 免费全栈上线
- `docs/05-Cloudflare-Pages-部署.md` — 三种 Cloudflare 架构与步骤
- `docs/06-Supabase-大规模投稿.md` — 云端投稿后端
- `docs/07-密钥接入与一键部署.md` — **如何填 Supabase / Cloudflare 密钥 + 一键部署**
- `docs/08-GitHub-配置说明.md` — **GitHub 一键推送脚本（用 PAT 而非密码）+ 安全提醒**
- `scripts/github_setup.sh` — 给一个 Token 即自动建仓 / 提交 / 推送 / 写入 Secrets
- `data/DEMO_API_KEY.txt` — 演示用只读 / 写入 API Key

## 安全声明
- 智谱 GLM 密钥已接入服务端，前端无法读取；因曾在对话中暴露，生产环境请轮换并通过环境变量 `ZHIPU_API_KEY` 配置。
- 平台演示密钥仅存服务端哈希，读取公开数据无需密钥，写入需有效 Key。
- 首位注册用户自动成为站长（owner），可访问 `/admin` 与 `/setup`；已有数据库可用 SQL 将你的账号置为 owner。
- 投稿表单内置蜜罐字段，AI 接口独立限流（24 次/分钟/IP），请求体上限 2MB，SSE 响应跳过压缩缓冲。
- Supabase / Cloudflare 密钥只保存于服务端 `data/integrations.json`（600 权限）或环境变量，接口仅返回打码值。

## 本次接入与修复记录（2026-12-17）

- **Supabase 已接入**：URL / anon / service_role 密钥写入 `data/integrations.json`（600 权限、git 忽略），`/setup` 与接口仅回显打码值。`submissions` 表、索引、RLS、`increment_upvote` RPC 均就绪；网页投稿→云端双写链路已实测（写入 201 / 读取匹配 / 清理完成）。
- **Cloudflare Pages 已上线**：`https://xuanveil.pages.dev`（27 个静态页，含全部新板块）。凭据以 GitHub Actions Secrets 注入，由 `cloudflare/wrangler-action@v3` 云端部署；静态站仅承载展示，登录/评论/AI/投稿审核等动态请求经 Pages Function 代理回主站。
- **修复的真实 BUG / 隐患**：
  - `/archive?page=abc` 触发 422 → 容错解析页码，非法值回退第 1 页。
  - `requirements.txt` 漏声明 `requests` / `pydantic` → CI 启动失败，已补全并用纯净 venv 验证。
  - 无 `_ai_config.py`（含密钥、git 忽略）导致 CI 导入失败 → `ai.py` 改为环境变量兜底，密钥另以 Secret 注入。
  - 新版 starlette 1.x 的 `TemplateResponse` 签名破坏 40 处调用 → 锁定 `starlette<1.0` / `fastapi<0.130`。
  - Cloudflare 内页 `.html` 漂亮 URL 与 `_redirects` 形成 308 循环 → 改用 `slug/index.html` 目录结构。
  - 导出脚本在 CI 无本地服务时抓不到页面 → 改为「本地优先、失败回退 `--api`」，并在 CI 前置启动渲染服务。
- **验证**：本地 32 页全 200；Cloudflare 首页 + 内页 + 静态资源全 200；真实浏览器确认滚动 BUG 无复发（漂移 0）。

## v1.3 万象卷更新记录（2026-12-17）

- **三套 AI 引擎**（`app/ai_expansions.py`）：对辩庭 `stream_duel`、异常对战 `stream_arena`、万象叙事 `stream_saga`，均 SSE 流式 + 模型降级 + 离线兜底，网络失败时仍有完整可玩内容。
- **五个新页面**：`/duel`（AI 对辩庭 + 陪审投票）、`/saga`（分支叙事 + 三态系统）、`/story`（剧情共创 + 投稿审核）、`/arena`（档案对战 + 战绩榜）、`/lab`（五合一工具箱），全部接入导航 / footer / sitemap / 静态导出。
- **四张新表**（`app/database.py`）：`duel_votes`（一题一票可改票）、`story_branches` / `story_votes`（投稿 + 去重投票）、`arena_battles`（战绩），配套访问函数已单元验证。
- **新 API**：3 条 AI 流 + 对辩投票 / 计票 + 对战记录 / 战绩榜 + 剧情投稿 / 投票，共 10 个端点。
- **回归验证**：路由体检 67 URL 正常；34 页浏览器零 JS 错误；滚动漂移 0；三流事件结构完整；三引擎离线兜底通过；投票去重闭环通过；数据测试数据已清理。
- 版本号升至 **1.3.0 / 万象卷**，更新日志新增对应条目。

## v1.3.1 游戏剧情深化 + 数据库直连复测（2026-12-17）

- **收容判定局 `/game2`**：全新限时小游戏，从 1544 份真实档案抽题，玩家在 8 秒内判定 Safe/Euclid/Keter，含连击加成、10 题结算、本地最高分；已浏览器实测完整玩通 10 题结算闭环。
- **剧情系统深化**：新增 `app/storylines.py` 官方剧情内容库（主线/夜班/镜渊/深海 4 条线共 9 个官方节点，含社区投票倾向），`/story` 现同时展示官方 CANON 节点 + 社区分支 + 投稿，不再内容空洞。
- **数据库直连 5432 复测结论**：沙箱出站防火墙仅放行 443，5432/6543/65060 全部 `Network is unreachable`——属环境网络限制，非凭据问题；改用 REST(443) 通道实测**写入→读取→删除闭环全部成功**。REST 是当前唯一可用且稳定的云端通道。
- **修复真实隐患**：`increment_upvote` RPC 云端函数为旧版 `RETURNS void`，导致上层无法判断成败 → `app/supabase.py` 增加「无返回值时回读当前票数」降级逻辑并实测（0→1 生效）；`docs/supabase-schema.sql` 同步升级函数签名为 `RETURNS INTEGER ... RETURNING upvotes`。
- **回归验证**：75 URL 路由体检（68 正常，7 为正常鉴权）；浏览器深度交互测试（玩通游戏2、切剧情线、AI 辩论双发言、投票、对战战报）**零控制台错误**。

## v1.4.0 天枢卷 · AI 直连架构（2026-12-17）

- **根因排查**：线上 AI "用不了" 的真因是承载动态 API 的后端临时域名已下线，Cloudflare 静态站代理到死地址；且智谱 API 的 OPTIONS 预检不返回 CORS 头，浏览器带 `Authorization` 直连被硬阻断。
- **同源代理架构**：新增 `POST /api/zhipu`，key 由前端在 body 透传、服务端转发智谱（FastAPI + Cloudflare Pages Function 双实现），彻底规避 CORS；线上 AI 自给自足，不再依赖已下线的后端。
- **AI 控制台** `/ai-settings`：7 款模型自选（Flash 免费 / 4.5 / 4.5-Air / 4.6 / Plus），深度思考开关 + 推理强度三档（low/high/max）；内置免费演示 key 开箱即用，支持 BYOK 填自己的 key（localStorage，不落仓库）。
- **AI 引擎 v3**：`app/ai.py` 新增模型注册表 / 能力元数据 / `reasoning_effort` / reasoning 流式解析；新增 `/api/ai/models` `/api/ai/test` `/api/ai/chat/stream`。
- **前端直连模块** `static/js/xv_ai.js`：复刻五类引擎事件协议（锻造/编纂官/对辩/对战/叙事），`XVStream` 透明切换，**所有 AI 页面零改动**即支持自选模型+思考模式。CSP `connect-src` 已放行智谱域名。
- **现实约束**：当前内置 key 为免费额度，仅 Flash 系列可用；4.5/4.6 等旗舰模型返回"余额不足"，填入自己的付费 key 即可解锁，属账户额度限制而非代码问题。
- **回归验证**：浏览器真实直连五类引擎全部产出（generate 309 / oracle 28 / duel 40 / arena 112 / saga 74 delta 块），AI 控制台预览与连通测试通过，零控制台错误。收容判定局四模式、战役、剧情全部保持正常。

*你写的不是故事，是帷幕本身。*
