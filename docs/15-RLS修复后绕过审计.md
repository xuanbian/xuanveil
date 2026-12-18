# 玄帷 · RLS 修复后绕过审计（2026-12-18）

> 审计范围：RLS 迁移执行完毕后的实际数据库状态、anon 直连 Supabase、Cloudflare 线上门禁、PostgREST 函数与关系嵌入。
> 方法：黑盒 HTTP 探测（anon key）+ 数据库连接串元数据审计 + 事务内角色模拟（全部 ROLLBACK，无数据残留）。
> 结论：**迁移本身把敏感表的策略写对了，但"口令门禁"这道防线存在公开可绕过的根因，且 13 张社区表仍是全放行状态。**
>
> **【修复状态 · 2026-12-18】** P0-1 已按推荐方案根治：执行 `docs/16-RLS根治迁移-v1.1.sql`，敏感表撤销全部 anon 表级权限与策略；Worker 敏感端点改用 `env.SB_SERVICE_KEY`（Cloudflare Secret，不落代码/git）代理，`ACCESS_CODE` 改为 Secret 且 fail-closed；线上复验 anon 直连 401、Worker 带口令正常。P1-2 的 overview 二次口令校验已移除（门禁下沉 Worker）。主题面板裁切 BUG 同步修复。下文 P0-2（13 张社区表全放行）与 P1-1（visitors UPDATE 过宽）为公开社区/埋点的设计取舍，**未改动**，如需按用户身份隔离需引入 Supabase Auth。

---

## 一、确认的绕过漏洞

### P0-1　门禁口令明文写在公开仓库，RLS 敏感表可直接绕过（最严重）

**证据链**

| 环节 | 结果 |
|---|---|
| `docs/10-安全加固-RLS迁移.sql` | 口令 `xuanveil2026` 明文写在 `expected text := 'xuanveil2026'` |
| `docs/14-RLS迁移验证脚本.py` | 同样明文写 `CODE = "xuanveil2026"` |
| `cloudflare/_worker.js` | `ACCESS_CODE_DEFAULT = 'xuanveil2026'` |
| 事务内模拟 anon + 该口令读 `users` | **成功返回 `email` 与 `pw_hash`**（实测 `audit@x.local` / `HASH_SAMPLE`） |
| 线上 `/api/sb/events` 带该口令 | HTTP 200，返回真实行为数据 |
| 线上 `/api/sb/rpc/xv_admin_overview` 带该口令 | HTTP 200，返回全站统计 |

**影响**：任何互联网用户都能从公开仓库拿到口令，直连 `<project>.supabase.co/rest/v1`：
- 读取全部用户的**邮箱与密码哈希**（`users.email` / `users.pw_hash`）；
- 读取全部访客与行为数据（UA、屏幕、来源、地理、handle）；
- 读取全站运营统计（UV、事件、登录 publish 等）。
站点 Worker 的 `X-AV-Code` 门禁同样失效——因为口令就是公开的。

**根因**：把"一个静态字符串口令"当作数据库 RLS 的唯一防线。PostgREST 会把请求头透传给 `xv_gate_ok()`，而口令对所有仓库访客可见，等于没有防线。

**修复方向**（需你确认采用哪种）：
1. **推荐**：敏感表彻底取消 anon 读取，后台统计/用户管理改由服务端 `service_role`（仅 Cloudflare Worker 持有，不落前端）访问；前端只保留公开社区表的最小权限。这样口令泄露也不影响数据库。
2. 若必须保留访问口令：口令改为 Cloudflare 环境变量 + Supabase Vault 存储，仓库中不留明文；但 anon 直连仍可爆破，**只能提高门槛，不能根治**。
3. 长期：接入 Supabase Auth，用真实用户 JWT 做行级 owner 隔离。

---

### P0-2　13 张社区表仍是 `FOR ALL TO anon USING (true) WITH CHECK (true)`

元数据审计确认以下表的策略均为全放行（迁移只清理了 `users/events/visitors/ads`）：

```
submissions, comments, game_scores, game_saves, notifications,
user_badges, read_history, votes, duel_votes, story_branches,
story_votes, arena_battles, badges, favorites, follows
```

**实测**：anon 对 `game_scores?id=eq.11` 与 `submissions?id=eq.14` 的 no-op PATCH 均返回完整行，证明**任意 UPDATE 权限真实存在**（值设为原值，未改动数据）。

**影响**：
- `notifications`（uid/text/link）、`game_saves`（state JSONB）、`read_history`、`user_badges` 等**用户私有数据完全可读**；
- 排行榜（`game_scores`）可任意改分、刷分；投稿 `status`/`upvotes`/`official` 可任意篡改；
- 任意 DELETE 他人评论/投稿/记录。

**修复方向**：按业务最小权限拆分策略，例如：
- 公开只读：`badges`、`submissions`（仅 approved/official）、`game_scores`（排行榜）；
- 允许 anon 插入但不允许越权改：`comments`、`votes`、`game_scores`、`submissions`；
- 用户私有表：`notifications`、`game_saves`、`read_history`、`user_badges` 必须加 owner 条件（需引入用户身份，见 P0-1 方向 3）。

另外 `submissions` 上还残留一条历史策略 `public read approved (TO public)`，与全放行策略 OR 后当前无实际影响，但说明历史清理不彻底，建议一并删除。

---

### P1-1　`visitors` 的 UPDATE 策略过宽

```sql
CREATE POLICY xv_visitors_write2 ON public.visitors FOR UPDATE
  TO anon, authenticated USING (true) WITH CHECK (true);
```

anon 可修改**任意访客**的 `views`、`last_seen`、`handle`、`geo` 等字段。埋点场景本应只允许 INSERT。

**修复方向**：删除该策略；如需去重更新，改用带 `vid` 令牌校验的 SECURITY DEFINER RPC，限定只能更新本次会话自己的访客行。

---

### P1-2　`xv_add_score` 允许任意加分

该函数为 `SECURITY DEFINER` 且授权给 anon。事务内验证：以任意 handle 调用 `xv_add_score('任意用户','audit',999,...)` **成功插入 999 分记录**（事务已回滚）。可用于刷 XP 和排行榜。

**修复方向**：校验调用来源（服务端签名/口令），并对同一玩家+游戏+分数+时间窗做幂等去重（函数注释声称已做，实际 SQL 没有）。

---

## 二、确认**没有**问题的项（避免误判）

| 检查项 | 结果 |
|---|---|
| `service_key` 泄露 | 仅存于本地 `data/integrations.json`，未进 git 历史、未进静态导出目录 |
| 无口令读 `users` / `events` / `visitors` | RLS 生效，返回 0 行 |
| 错口令读敏感表 | 返回 0 行 |
| `xv_admin_overview` 无口令 | 返回 `GATE_REQUIRED` |
| PostgREST 关系嵌入攻击 | 因表间无外键，`game_scores/submissions → users` 嵌入均报 `PGRST200`，无法借此读敏感列 |
| 视图绕过 | public schema 无视图/物化视图 |
| Realtime 绕过 | `supabase_realtime` publication 为空 |
| Worker 门禁（无口令） | 线上返回 401 `GATE_REQUIRED`，路径变体 `events/`、`//events`、`EVENTS` 同样被拦 |
| `events` 的 UPDATE/DELETE | 无策略，anon 不可改（no-op PATCH 返回 0 行） |
| `ads` 的写操作 | 无策略，anon 不可改 |

> 说明：首轮线上探测被 Cloudflare `error 1010`（沙箱出口 IP 特征）拦截，补带浏览器 User-Agent 后恢复正常，门禁结论以上述重试为准。

---

## 三、优先级建议

| 优先级 | 事项 | 是否改动数据 |
|---|---|---|
| P0 | 取消敏感表 anon 读取，后台改走服务端 service_role；口令从仓库移除 | 策略变更，不删数据 |
| P0 | 拆分 13 张表的 ALL 策略为最小权限；清理残留策略 | 策略变更，不删数据 |
| P1 | 删除/收紧 `visitors` UPDATE 策略 | 策略变更 |
| P1 | `xv_add_score` 增加来源校验与幂等 | 函数变更 |
| P2 | 清理 `submissions` 的 `public read approved` 历史策略 | 策略变更 |

**本次审计未修改任何生产数据**：所有验证在事务内执行并已 ROLLBACK，no-op PATCH 的值均等于原值。

署名：玄编
