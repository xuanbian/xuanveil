# 玄帷 · Supabase 大规模投稿配置

> 作者署名：**玄编** · 从 SQLite 平滑升级到云端 PostgreSQL，支持海量投稿与全球访问

---

## 为什么需要 Supabase

本地 SQLite 适合零预算起步，但在"大规模投稿"场景有局限：单机磁盘、并发写入、跨区域延迟。
Supabase（基于 PostgreSQL）提供免费额度的托管数据库 + 自动 REST API，是零预算升级的最佳选择。

## 已内置的适配（零代码改动）

平台已内置 `app/supabase.py` 适配层，采用**双写策略**：
- 所有投稿（网页表单 / 开放 API / AI 锻造炉）先写入本地 SQLite（保证即时可用）
- 若检测到 Supabase 环境变量，则**同步镜像写入** Supabase
- Supabase 写入失败**不影响**本地提交，应用永远可用
- 未配置环境变量时，自动降级为纯 SQLite，行为与之前完全一致

## 配置步骤

### 1. 创建 Supabase 项目
访问 https://supabase.com → 免费注册 → New project → 记下 Project URL。

### 2. 执行数据库 Schema
Supabase 控制台 → 左侧 SQL Editor → 粘贴 `docs/supabase-schema.sql` 全文 → Run。
这会创建 `submissions` 表、索引、全文搜索索引、投票 RPC 函数与 RLS 策略。

### 3. 获取密钥
Supabase 控制台 → Settings → API：
- `Project URL`：如 `https://abcdefgh.supabase.co`
- `service_role` key（**仅服务端使用，绝不放前端**）

### 4. 配置环境变量
在部署平台（Render/Fly.io/Cloudflare Workers 服务端）设置：
```
SUPABASE_URL=https://abcdefgh.supabase.co
SUPABASE_KEY=<你的 service_role key>
```
本地开发可在启动前 export：
```bash
export SUPABASE_URL=https://abcdefgh.supabase.co
export SUPABASE_KEY=<your service_role key>
python3.11 -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 5. 验证
访问 `/api/backend/status`，应返回：
```json
{"ok":true,"supabase":{"enabled":true,"backend":"supabase/postgrest"},"health":{"ok":true,"mode":"supabase"}}
```
提交一份投稿后，在 Supabase Table Editor 的 `submissions` 表应能看到记录。

## 数据字段对照

| 字段 | 说明 |
|---|---|
| `source` | `web` / `api` / `ai_forge`，标记投稿来源 |
| `status` | `pending` / `approved` / `rejected` |
| `official` | 是否为官方认证档案 |
| `tags` | 逗号分隔标签（含 AI 锻造标记） |
| `created_at` | ISO 时间戳 |

## 从 Supabase 读取（可选增强）

如需让全站从 Supabase 读取投稿（而非仅本地），可用 `/api/backend/status` 确认连通后，
在 `social.py` 的 `list_submissions` 调用处增加 `SB.list_submissions()` 合并逻辑。
本版本默认保持本地读取以保证稳定性，双写已确保数据不丢失。

## 安全提示
1. **service_role key 绝不能出现在前端、Jinja 模板、静态 JS 或公开仓库**。
2. 已启用 RLS：公开仅可读 `approved` 或 `official` 投稿；写入统一走服务端。
3. 定期轮换密钥；PR 中不要提交含真实密钥的 `.env`。

## 性能与成本
- Supabase 免费层：500MB 数据库 + 2GB 带宽/月，对个人/社区规模绰绰有余
- PostgREST 自动提供 REST API，无需自建后端
- 已建 trigram GIN 索引，标题/正文模糊搜索高效
- 配合 Cloudflare CDN 静态前端，全球访问低延迟
