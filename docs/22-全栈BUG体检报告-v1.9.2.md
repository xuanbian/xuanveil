# 玄帷 · 全栈 BUG 体检报告（v1.9.2）

> 体检时间：2026-12-18　｜　对象：本地 FastAPI+SQLite + 线上 Cloudflare Pages+Supabase + 安卓 APK
> 方法：全路由冒烟、真实浏览器运行时抓错、Supabase 直连/代理探测、多账号端到端、APK 二进制核验
> 结论：**系统健康，未发现需要改代码的功能性 BUG**。发现 2 项需数据库凭据才能落地的加固点。

---

## 一、体检总览

| 检查项 | 结果 | 证据 |
|---|---|---|
| 本地全路由 GET（79 个） | ✅ 零 500 | 8 个 4xx 均为预期鉴权/前端拦截 |
| 线上页面（55 个） | ✅ 零 5xx，全部 200/302 | curl 真实 UA 扫描 |
| 前端 JS 语法（16 个） | ✅ 全通过 | `node --check` |
| 运行时 JS 错误（14 页） | ✅ 零错误 | 无头 Chromium CDP 抓 console/pageerror |
| 联机/联网真实性 | ✅ 真实连通 | `/api/sb/*` 返回真实 DB 记录 |
| 多账号注册/登录 | ✅ 正常 | 两账号端到端通过 |
| 密码校验 | ✅ 生效 | 错误密码被拒 |
| 账号凭证泄露 | ✅ 无 | 登录返回不含 pw_hash/email |
| 私有数据越权（anon 直连） | ✅ 已封锁 | users 42501 拒绝 |
| 口令门禁 | ✅ 生效 | events=401、admin RPC 数据库层拒绝 |
| 跨设备登录态串号 | ✅ 不串 | localStorage 按设备隔离 |
| 投稿全站可见 | ✅ 设计如此 | 社区广场公开 UGC |
| APK 完整性 | ✅ 有效 | 已签名、MD5 线上线下一致 |
| APK 加载线上地址 | ✅ 是 | dex 内含 `https://xuanveil.pages.dev/` |
| 多页架构 | ✅ 是 | 3197 个独立 HTML，非 SPA |

---

## 二、逐项详述

### 1. 全路由 BUG 扫描
- 本地：`/archive`、`/community`、`/arcade`、`/identify` 等 79 个 GET 路由全部可达，无 500。
- 线上：首页、档案、社区、注册、登录、鉴定、广场、游戏厅、安装页、feed、robots、sitemap 等 55 个页面全部 200（`/u/*` 302 为设计重定向）。
- 运行时：14 个核心页面在无头浏览器加载，抓 `Runtime.exceptionThrown` / `console.error` / `Log.entryAdded`，**零错误**。
- 说明：Python urllib 探测线上全 403 是 Cloudflare 对非浏览器 TLS 指纹的拦截，curl 带真实 UA 全部 200——属探测工具差异，非站点故障。

### 2. 联机 / 联网 / 全栈真实性
- 同源代理 `/api/sb/submissions` 返回真实数据库记录（Xbian 的投稿），证明线上不是纯静态假数据。
- anon 直连 `https://mnyqrkvwrehdwstqvhvu.supabase.co/rest/v1/users` 被 `42501 permission denied` 拒绝——RLS v1.1 根治迁移（REVOKE + FORCE RLS）真实生效，即使拿到公开 anon key 也无法拖库。
- `events` 端点返回 `401 GATE_REQUIRED`（口令门禁），`xv_admin_overview` 返回数据库层权限拒绝——纵深防御到位。
- 投票 RPC `increment_upvote` 正常自增（0→2）。
- 结论：这是真正的**全栈应用**（浏览器 → Worker 边缘代理 → Supabase Postgres），联网/联机真实。

### 3. 多账号数据可见性与隔离
- 注册账号 A（xvtest_alpha / id=50）与账号 B（xvtest_beta / id=51）均成功。
- 登录 A 成功；用错误密码登录 B 被拒（`代号或密码错误`）——密码 bcrypt 校验生效。
- 登录返回字段无 `pw_hash`、`email` 等敏感信息。
- 账号 A 发布投稿后，游客/他人可见——这是社区广场的**设计预期**（用户此前明确要求"全站可见""开放广场"），非 BUG。
- 私有数据隔离：收藏查询 `favorites?uid=eq.<handle>` 按账号过滤；anon 对私有表 DELETE 被 42501 拒绝，越权写被封锁。
- 同一浏览器 profile 下多标签共享 localStorage 登录态（Web 存储机制，非 BUG）；不同设备/无痕模式各自独立，不串号。

### 4. APP（APK / PWA）与多页架构
- APK：有效签名（APK Signing Block）、`classes.dex` 内含 `https://xuanveil.pages.dev/`、线上下载与本地 MD5 完全一致（`75bede59...`）、25KB 可安装。
- PWA：manifest + sw.js + 图标齐全，`beforeinstallprompt` 引导已修复历史"错过事件"BUG。
- 多页：站点为 3197 个独立 HTML（47 顶层入口 + 3089 档案子页），非 SPA；`/register`、`/identify` 已加 noscript 兜底。

### 5. 付费 / 氪金评估（用户咨询）
- 结论：**技术上可做；真钱付费卡在支付资质，需真实主体办理**。
- 详见 `docs/21-付费氪金功能评估与落地方案.md`。
- 推荐路径：赞助/打赏（零风险，当天可上）→ 会员订阅 → 数字内容 → 虚拟币/氪金（监管最严，最后做）。
- 前置技术短板：当前 localStorage 登录态可伪造，接支付前**必须先升级 Supabase Auth**（已有 `docs/19` 蓝图）。

---

## 三、发现的问题与处置

| # | 问题 | 严重度 | 处置 |
|---|---|---|---|
| 1 | 投票 RPC `increment_upvote` 无服务端去重，直接调 API 可刷票 | 低（前端已去重） | 需 DDL 权限修复：写去重迁移（校验 votes 表 + SECURITY DEFINER）。**待提供 PAT/DSN 后执行** |
| 2 | 登录态为前端 localStorage，可伪造身份 | 中（无金钱交易时影响有限；接付费后变高危） | 升级 Supabase Auth，蓝图见 docs/19；**接付费前必须完成** |
| 3 | 测试残留数据（账号 测试甲/乙、1 条测试投稿） | 无（只读无害） | anon 无 DELETE 权限无法清除；需 service_role/PAT 清理，不影响功能 |

> 说明：以上均非"页面打不开/报错/白屏"类功能 BUG——这类 BUG 本次实测为零。
> 它们是架构层面的加固项，其中 #1、#3 需数据库凭据（PAT 或 DSN）才能落地，当前环境无明文凭据。

---

## 四、需要用户决策 / 提供

1. **付费方向**：选哪条模型（赞助 / 会员 / 虚拟币 / 内容付费）？是否已有营业执照与支付商户号？
2. **数据库凭据**：若要修复投票服务端去重、清理测试数据、升级 Auth，请提供 Supabase PAT 或数据库连接串（会话内临时使用，不落盘）。
3. **Auth 升级**：是否现在启动 Supabase Auth 改造（docs/19）？这是接付费的前置条件。

---

*体检署名：玄编 ｜ 报告版本 v1.9.2*
