-- ============================================================
-- 玄帷 THE XUAN VEIL — 社区表越权隔离迁移 v1.0（署名：玄编）
-- 目标：消除「anon 可 UPDATE/DELETE 任意社区行」的越权面（审计 P0-2 / P1-1）。
-- 约束：本站为静态站 + anon key + localStorage handle，无服务端可信身份，
--       故无法在 RLS 层做「按登录用户」的绝对隔离（需 Supabase Auth 架构改造）。
--       本迁移做到当前架构下的最大加固：撤销全部越权写，保留公开读与匿名 INSERT。
-- 幂等，可重复执行。
-- ============================================================

-- ---------- 1. 列出并清空所有社区表的策略 ----------
DO $$
DECLARE r record;
BEGIN
  FOR r IN
    SELECT polname, polrelid::regclass::text AS tbl
    FROM pg_policy
    WHERE polrelid IN (
      'public.submissions'::regclass, 'public.comments'::regclass,
      'public.favorites'::regclass, 'public.follows'::regclass,
      'public.notifications'::regclass, 'public.badges'::regclass,
      'public.user_badges'::regclass, 'public.votes'::regclass,
      'public.duel_votes'::regclass, 'public.story_branches'::regclass,
      'public.story_votes'::regclass, 'public.arena_battles'::regclass,
      'public.game_scores'::regclass, 'public.game_saves'::regclass,
      'public.read_history'::regclass
    )
  LOOP
    EXECUTE format('DROP POLICY %I ON %s', r.polname, r.tbl);
  END LOOP;
END $$;

-- ---------- 2. 重建策略：公开读 + 匿名 INSERT，禁止匿名 UPDATE/DELETE ----------
DO $$
DECLARE t TEXT;
BEGIN
  FOREACH t IN ARRAY ARRAY[
    'submissions','comments','favorites','follows','notifications',
    'badges','user_badges','votes','duel_votes','story_branches',
    'story_votes','arena_battles','game_scores','game_saves','read_history'
  ] LOOP
    EXECUTE format('ALTER TABLE %I ENABLE ROW LEVEL SECURITY', t);
    -- 公开读（解决 P0-2 拖库面中的「读」：保留但仅限 SELECT，且表级授权同步收紧）
    EXECUTE format('CREATE POLICY xv_%1$I_public_read ON %1$I FOR SELECT TO anon, authenticated USING (true)', t);
    -- 匿名写入：仅 INSERT（社区投稿/点赞/收藏/埋点等均为插入，前端无 UPDATE/DELETE 需求）
    EXECUTE format('CREATE POLICY xv_%1$I_anon_insert ON %1$I FOR INSERT TO anon, authenticated WITH CHECK (true)', t);
  END LOOP;
END $$;

-- ---------- 3. 表级授权：撤销 anon/authenticated 的 UPDATE/DELETE ----------
-- 只保留 SELECT + INSERT（PostgREST 需表级 GRANT 与 RLS 策略双通过）
DO $$
DECLARE t TEXT;
BEGIN
  FOREACH t IN ARRAY ARRAY[
    'submissions','comments','favorites','follows','notifications',
    'badges','user_badges','votes','duel_votes','story_branches',
    'story_votes','arena_battles','game_scores','game_saves','read_history'
  ] LOOP
    EXECUTE format('REVOKE UPDATE, DELETE, TRUNCATE ON %I FROM anon, authenticated', t);
    EXECUTE format('GRANT SELECT, INSERT ON %I TO anon, authenticated', t);
    -- 序列仍需 USAGE 供 BIGSERIAL 自增
  END LOOP;
END $$;
GRANT USAGE ON ALL SEQUENCES IN SCHEMA public TO anon, authenticated;

-- ---------- 4. visitors：删除 USING true 的 UPDATE 策略（审计 P1-1） ----------
-- 埋点写入走 xv_track（SECURITY DEFINER），无需 anon 直接 UPDATE visitors。
DROP POLICY IF EXISTS xv_visitors_write2 ON public.visitors;
REVOKE UPDATE, DELETE ON public.visitors FROM anon, authenticated;
GRANT INSERT ON public.visitors TO anon, authenticated;

-- ---------- 5. ads：写入仅 service_role（后台管理经 Worker 口令门禁 + service_role 代理） ----------
-- 前台只读保持 anon SELECT；后台改广告位需口令，经 Worker 用 service_role 写入。
REVOKE UPDATE, DELETE, INSERT ON public.ads FROM anon, authenticated;
GRANT SELECT ON public.ads TO anon, authenticated;
GRANT SELECT, INSERT, UPDATE, DELETE ON public.ads TO service_role;

-- ---------- 6. 原子 RPC 改为 SECURITY DEFINER（撤销表级 UPDATE 后仍可原子投票/加分） ----------
CREATE OR REPLACE FUNCTION public.increment_upvote(row_id BIGINT)
RETURNS INTEGER LANGUAGE sql SECURITY DEFINER AS $$
  UPDATE submissions SET upvotes = upvotes + 1 WHERE id = row_id RETURNING upvotes;
$$;
CREATE OR REPLACE FUNCTION public.increment_comment_upvote(row_id BIGINT)
RETURNS INTEGER LANGUAGE sql SECURITY DEFINER AS $$
  UPDATE comments SET upvotes = upvotes + 1 WHERE id = row_id RETURNING upvotes;
$$;
REVOKE ALL ON FUNCTION public.increment_upvote(bigint), public.increment_comment_upvote(bigint) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION public.increment_upvote(bigint),
  public.increment_comment_upvote(bigint), public.xv_add_score(text,text,integer,text)
  TO anon, authenticated, service_role;

-- ============================================================
-- 验证（期望）：
--   anon PATCH/DELETE 任意社区表 → 401/403（越权写被封死）
--   anon INSERT 社区表 → 200（投稿/点赞/收藏正常）
--   anon SELECT 社区表 → 200（公开内容可读）
--   后台改 ads → 需经 Worker 口令 + service_role
-- 完成。署名：玄编
-- ============================================================
