-- ============================================================
-- 玄帷 THE XUAN VEIL — Supabase PostgreSQL Schema
-- 用途：大规模投稿后端。在 Supabase 控制台 SQL Editor 一键执行。
-- 作者署名：玄编
-- ============================================================

-- 投稿表
CREATE TABLE IF NOT EXISTS submissions (
  id BIGSERIAL PRIMARY KEY,
  uid BIGINT,
  author TEXT NOT NULL,
  title_cn TEXT NOT NULL,
  title_en TEXT DEFAULT '',
  category TEXT NOT NULL DEFAULT 'anomaly',
  universe TEXT NOT NULL DEFAULT 'xuanshu',
  body_cn TEXT NOT NULL,
  body_en TEXT DEFAULT '',
  tags TEXT DEFAULT '',
  status TEXT NOT NULL DEFAULT 'pending',
  source TEXT NOT NULL DEFAULT 'web',       -- web / api / ai_forge
  upvotes INTEGER NOT NULL DEFAULT 0,
  views INTEGER NOT NULL DEFAULT 0,
  official BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_submissions_created ON submissions(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_submissions_status ON submissions(status);
CREATE INDEX IF NOT EXISTS idx_submissions_universe ON submissions(universe);
CREATE INDEX IF NOT EXISTS idx_submissions_official ON submissions(official);

-- 全文搜索索引（中文需搭配 pg_jieba，此处用 GIN + trigram 兜底）
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE INDEX IF NOT EXISTS idx_submissions_title_trgm ON submissions USING GIN (title_cn gin_trgm_ops);
CREATE INDEX IF NOT EXISTS idx_submissions_body_trgm ON submissions USING GIN (body_cn gin_trgm_ops);

-- 原子投票函数（供 RPC 调用，避免竞态）
CREATE OR REPLACE FUNCTION increment_upvote(row_id BIGINT)
RETURNS INTEGER LANGUAGE sql AS $$
  UPDATE submissions SET upvotes = upvotes + 1 WHERE id = row_id
  RETURNING upvotes;
$$;

-- ============================================================
-- Row Level Security（RLS）
-- 公开读取已通过档案；写入需 service_role key（服务端）
-- ============================================================
ALTER TABLE submissions ENABLE ROW LEVEL SECURITY;

CREATE POLICY "public read approved" ON submissions
  FOR SELECT USING (status = 'approved' OR official = TRUE);

-- service_role 会绕过 RLS；anon 不允许直接写（写入统一走服务端）
-- 如需允许匿名投稿，可按需放开下方策略（谨慎）：
-- CREATE POLICY "anon insert" ON submissions FOR INSERT WITH CHECK (TRUE);

-- ============================================================
-- 完成。随后在应用环境变量配置：
--   SUPABASE_URL=https://xxxx.supabase.co
--   SUPABASE_KEY=<service_role key>
-- 重启应用后，所有投稿自动双写至此表。
-- ============================================================
