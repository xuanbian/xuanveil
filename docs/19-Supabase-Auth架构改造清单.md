# 玄帷 · Supabase Auth 架构改造清单

> 目标：把当前「静态站 + anon key + localStorage 假身份」升级为「Supabase Auth 真身份 + JWT + RLS 按用户隔离」。
> 这是一次**架构级迁移**，不是补丁。下面逐层列出**具体要改哪些文件、哪些表、哪些函数**，以及数据迁移与回退方案。
> 署名：玄编 · 版本 v1.9 规划稿

---

## 0. 现状与目标对比

| 维度 | 现状（伪身份） | 目标（真身份） |
|---|---|---|
| 身份载体 | localStorage 里的 `handle` + 混淆密码 `seal()/unseal()` | Supabase Auth `auth.users` 签发的 **JWT**（access_token + refresh_token） |
| 注册/登录 | RPC `xv_register` / `xv_login` 自写 bcrypt | `supabase.auth.signUp()` / `signInWithPassword()` |
| 会话 | 无服务端会话，每次操作靠前端报 handle | `auth.session()` + 自动刷新 + 登出 |
| 授权 | anon key + 全放行策略 → 只能靠「撤销越权写」堵漏 | RLS `auth.uid() = user_id`，数据库层**真正按用户隔离** |
| 数据归属 | 社区表用 `handle`/`author` 字符串标记，可伪造 | 每行带 `user_id uuid references auth.users`，不可伪造 |
| 私密数据 | favorites/notifications/game_saves 靠 handle 查，别人可冒名读 | RLS 限制只有 `auth.uid()` 本人可读写 |

**核心结论**：只有引入 `auth.uid()`，上一轮无法解决的「按用户隔离」才真正成立。这是本改造的唯一根本价值。

---

## 1. 数据库层（SQL 迁移）

### 1.1 新增 `user_id` 列（所有需要身份的表）
涉及表：`favorites`、`notifications`、`game_saves`、`read_history`、`user_badges`、`follows`、`story_votes`、`duel_votes`、`comments`、`submissions`、`game_scores`、`story_branches`。

```sql
ALTER TABLE public.favorites ADD COLUMN user_id uuid REFERENCES auth.users(id) ON DELETE CASCADE;
-- 其余表同理；已有 handle/author/voter 列保留做展示，但授权以 user_id 为准
CREATE INDEX ON public.favorites(user_id);
```

### 1.2 重写 RLS 策略：从「全放行」改为 `auth.uid()`
```sql
-- 私密表：本人可读写
CREATE POLICY "own rows" ON public.favorites
  FOR ALL USING (auth.uid() = user_id) WITH CHECK (auth.uid() = user_id);

-- 公开内容表：所有人可读，仅本人可写自己的
CREATE POLICY "public read" ON public.submissions FOR SELECT USING (true);
CREATE POLICY "own insert"  ON public.submissions FOR INSERT WITH CHECK (auth.uid() = user_id);
CREATE POLICY "own delete"  ON public.submissions FOR DELETE USING (auth.uid() = user_id);
-- UPDATE 不给 anon，投票等走 SECURITY DEFINER RPC（见 1.4）
```

### 1.3 用户资料表与 `auth.users` 打通
`public.users` 增加 `auth_id uuid REFERENCES auth.users(id)`。注册触发器：`auth.users` 插入后自动在 `public.users` 建档案（handle/display/xp 默认值）。

```sql
CREATE FUNCTION public.handle_new_user() RETURNS trigger SECURITY DEFINER AS $$
BEGIN
  INSERT INTO public.users(auth_id, handle, display_name, pw_hash, role, xp, title)
  VALUES (new.id, split_part(new.email,'@',1), coalesce(new.raw_user_meta_data->>'display', split_part(new.email,'@',1)),
          'AUTH', 'observer', 0, '观测员');
  RETURN new; END $$;
CREATE TRIGGER on_auth_user_created AFTER INSERT ON auth.users
  FOR EACH ROW EXECUTE FUNCTION public.handle_new_user();
```
> 注：`pw_hash` 改为非空占位 `'AUTH'`——真密码由 Auth 管理，public 表不再存哈希。

### 1.4 重写 RPC 的鉴权前提
- `xv_add_score(p_player,...)`：签名增加 `p_uid uuid`，内部校验 `p_uid = auth.uid()`，防刷榜。
- `increment_upvote` / `increment_comment_upvote`：改为校验登录 + 每人每目标只能投一次（新建 `votes` 表带唯一约束 `(user_id,target)`）。
- `xv_login` / `xv_register`：**废弃**，由 Supabase Auth 取代（可保留兼容层 1 个版本后删除）。
- `xv_gate_ok`：仍保留供后台观测台使用，但它管的是「观测台口令」，与用户 Auth 无关，两者独立。

### 1.5 撤销 anon 对私密表的全部直连权限
```
REVOKE ALL ON public.favorites, public.notifications, public.game_saves,
  public.read_history, public.user_badges FROM anon;
```
> 此后这些表只能带 JWT 经 RLS 访问，`handle` 字符串彻底失效。

---

## 2. 前端层（JS / 模板）

| 文件 | 具体改动 |
|---|---|
| `static/js/xv_cloud.js` | 引入 `@supabase/supabase-js`；`headers()` 动态注入 `Authorization: Bearer <access_token>`；`register/login` 改为调 `supabase.auth.*`；增加 `onAuthStateChange` 会话监听与 token 刷新 |
| `static/js/xv_social.js` | 删除 `seal()/unseal()` 混淆密码逻辑；`saveUser/load` 不再存密码，改存 Auth session；登录/注册表单提交改调新 API；投票/收藏/关注写入补 `user_id` |
| `templates/login.html` / `register.html` | 字段基本不变（handle→可保留显示名），注册流程接 `signUp`；增加邮箱验证提示、忘记密码入口 |
| `templates/base.html` | 引入 supabase-js（或保持现有同源代理，把 JWT 透传给 Worker）；顶栏用户 chip 读 Auth user；增加「退出登录」 |
| `templates/profile.html` | 资料读写改为按 `auth.uid()`；头像/简介更新走带 JWT 的请求 |
| `templates/install.html` | 无需改动（安装与 Auth 无关） |

**关键取舍**：
- 方案 A（推荐）：前端 `supabase-js` 直连 Auth + PostgREST，JWT 自带，RLS 生效；Worker 只代理后台敏感端点。
- 方案 B：继续走同源 `/api/sb/*`，Worker 透传 `Authorization: Bearer <jwt>` 到 Supabase——好处是域名统一，坏处是 Worker 要正确转发 JWT 且不缓存。

---

## 3. Worker / 部署层

| 文件 | 改动 |
|---|---|
| `scripts/export_static.py`（Worker 模板） | 敏感端点判断增加：带合法 JWT 的请求用 user 自己的 token 透传（RLS 生效），而非一律 service_role；后台观测台仍用 `SB_SERVICE_KEY` |
| Cloudflare Secrets | 新增 `SUPABASE_URL` / `SUPABASE_ANON_KEY`（当前已内置 worker）；JWT 由前端提供，不入 Secret |
| `.github/workflows/deploy-cloudflare.yml` | 无需新增 secret（Auth 在前端）；确认 supabase-js 打包进静态资源 |

---

## 4. 数据迁移（存量用户）

存量用户无 email（可选填）、无 Auth 账号，迁移策略三选一：

1. **强制重置**（最干净）：发公告，所有用户用原 handle 重新注册（占号保护：迁移脚本先把旧 handle 锁 7 天）。
2. **邮箱认领**：有 email 的用户发「认领邮件」，点链接创建 Auth 账号并关联旧档案；无 email 的走策略 1。
3. **服务端代建**：用 service_role 按旧 `users` 批量 `admin.createUser({email: handle+'+migrate@xuanveil.local'})`，密码设为随机并强制首次登录修改——体验差，不推荐。

**推荐组合**：策略 2 为主 + 策略 1 兜底。

---

## 5. 分阶段实施顺序（每阶段可独立上线/回退）

| 阶段 | 内容 | 风险 | 回退 |
|---|---|---|---|
| P1 | 加 `user_id` 列 + 触发器 + 双写兼容（旧 handle 仍可用） | 低 | 删列/触发器 |
| P2 | 引入 supabase-js，登录注册切 Auth，旧 RPC 保留兼容 | 中 | 前端切回旧 RPC |
| P3 | RLS 策略切换为 `auth.uid()`，撤销 anon 私密表权限 | 中高 | 恢复旧策略 |
| P4 | RPC 鉴权改造（防刷榜/防重复投票） | 中 | 回退函数定义 |
| P5 | 存量用户迁移 + 公告 | 高 | 保留旧 users 表快照 |
| P6 | 删除兼容层（xv_register/xv_login、seal/unseal） | 低 | 从 git 恢复 |

**总工作量估算**：SQL 迁移 1 套 + 前端改动 6 文件 + Worker 1 处 + 数据迁移脚本 1 个；约 1~2 个完整迭代周期。核心难点不在代码量，而在**存量用户迁移的体验**与 **RLS 切换期不能中断社区写入**。

---

## 6. 改造后的安全收益

- ✅ 私密数据（收藏/通知/存档/阅读历史）**数据库层**按用户隔离，anon 和伪造 handle 全部失效。
- ✅ 刷榜/刷票需真实 Auth 账号，可加唯一约束彻底防重。
- ✅ 密码由 Supabase Auth 托管（Argon2/bcrypt + 邮箱验证 + 重置流程），不再自存哈希。
- ✅ 合规基础：可接 MFA、邮箱验证、审计日志。
- ⚠️ 仍需保留：观测台口令门禁（`X-AV-Code` + service_role）——那是运维后台，与用户 Auth 是两套独立体系。

---

> 这份清单是**规划**，尚未执行。因为它会改变登录体系与存量数据，属于需要你拍板的架构决策。确认后我按 P1→P6 逐阶段落地，每阶段都做线上回归。
