# 如何获取 Supabase 凭据（PAT / 连接串 / API Key）

> 面向：玄帷升级 Supabase Auth、执行数据库迁移、接支付时需要提供的凭据。
> 依据 Supabase 官方文档（2026-12 核校）。**所有凭据只在会话内临时使用，不写入仓库、不落盘。**

先讲清楚"有哪几种、各自干嘛、你要给我哪个"：

| 凭据 | 长啥样 | 干嘛用 | 本项目用途 | 要给我吗 |
|---|---|---|---|---|
| **PAT（个人访问令牌）** | `sbp_...` | 调 Supabase 管理 API（执行 SQL、管项目） | **一键执行迁移 SQL**（Auth/订单表/投票去重） | ⭐ 首选 |
| **数据库连接串（DSN）** | `postgresql://...@...:5432/...` | 用 psycopg2 直连 Postgres 执行 SQL | 同上（PAT 的替代方案） | ⭐ 二选一 |
| **Publishable Key（原 anon）** | `sb_publishable_...` 或旧 `eyJ...` | 前端公开 key，受 RLS 限制 | 已在用（前端读公开数据） | 不用（已有） |
| **Secret Key（原 service_role）** | `sb_secret_...` 或旧 `eyJ...` | 后端 key，绕过 RLS | 已在用（CF Secret） | 不用（已有） |

> **结论：你只需给我 PAT 或 DSN 二者之一**（推荐 PAT），我就能执行所有数据库改造。

---

## 方案 A：获取 PAT（推荐，最简单）⭐

PAT = Personal Access Token，个人访问令牌。

1. 打开 <https://supabase.com/dashboard/account/tokens>（或 Dashboard 右上角头像 → **Account preferences** → **Access Tokens**）。
2. 点 **Create new token / Generate new token**。
3. 填写：
   - **Name**：随意，如 `xuanveil-migration`
   - **Expiry**：建议设 1 个月够用
   - **Scope**：现在默认创建"范围令牌"。选你的项目（玄帷所在 project），权限勾选：
     - **Database** → Read + Write（执行迁移 SQL 必需）
     - 若提示，可给 **API Keys → Read**
4. 点 **Create / Generate**，**立刻复制**令牌（形如 `sbp_...`）——它只显示一次，关闭就看不到。
5. 把令牌发给我即可。

> 如果你看到的是旧版"Classic/Legacy PAT"（`sbp_` 开头、全账户权限），也能用，直接复制发我。

---

## 方案 B：获取数据库连接串 DSN（PAT 的替代）

1. Dashboard 进入玄帷项目 → 左侧 **Project Settings**（齿轮）→ **Database**。
2. 找到 **Connection strings** 区，有两种：
   - **Direct connection**：端口 `5432`，主机 `db.<project-ref>.supabase.co`
   - **Connection pooling / Transaction pooler**：端口 `6543`，主机 `<region>.pooler.supabase.com`（**推荐，我之前就是用这个连的**）
3. 点开对应连接串，里面的 `[YOUR-PASSWORD]` 替换为你的数据库密码（建项目时设的，忘了可在 Database settings 里 Reset）。
4. 完整格式示例：
   ```
   postgresql://postgres.<project-ref>:<密码>@aws-1-xxxx.pooler.supabase.com:6543/postgres
   ```
5. 把完整连接串发给我。

> ⚠️ DSN 含数据库密码，等价于项目最高数据库权限，请确保通过可信渠道发给我，用完建议轮换密码。

---

## 方案 C：新旧 API Key（仅供了解，不用给我）

- Dashboard 项目 → **Connect** 按钮 / **Settings → API Keys** 可看 publishable / secret key。
- 2027 年初 Supabase 弃用旧 `anon`/`service_role`（`eyJ` 开头 JWT），改用 `sb_publishable_` / `sb_secret_`。
- 本项目当前用旧 key 仍可用；迁移到新 key 是后续可选项，不影响本次 Auth/付费升级。

---

## 安全承诺

- 你发来的 PAT / DSN **只在当前会话内存中**用于执行迁移与验证，**不写入任何文件、不进 git、不出现在日志**。
- 迁移执行完，建议你立即在 Dashboard 删除该 PAT 或轮换数据库密码。
- 涉及真钱的支付密钥（微信/支付宝商户密钥）同理，只存 Cloudflare Secret，绝不落代码。

---

## 发我之后我会做什么

1. 用 PAT/DSN 一次性执行：`docs/24-Auth升级与付费体系迁移.sql`（我即将生成）。
2. 内容包括：启用 Auth、新建 profiles/orders/entitlements/payments 表、投票服务端去重、清理测试数据。
3. 执行后逐项验证，给我 PASS 报告。

*文档版本 v1.0 ｜ 依据 Supabase 官方文档 2026-12*
