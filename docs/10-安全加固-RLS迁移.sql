-- ============================================================
-- 玄帷 THE XUAN VEIL — 安全加固迁移 v1.0（署名：玄编）
-- 用途：修复「公开 anon key 可直连 Supabase 绕过站点口令读取敏感数据」漏洞
-- 运行方式：Supabase 控制台 → SQL Editor → 新建查询 → 粘贴 → Run
-- 执行一次即可，可重复执行（幂等）。
-- 影响：公开社区（投稿/评论/排行榜/点赞/广场）保持开放；仅收紧敏感表。
-- ============================================================

-- 说明：站点口令门禁（Worker X-AV-Code）只保护同源 /api/sb/* 代理，
-- 但 anon key 是公开的，任何人可直连 <project>.supabase.co/rest/v1 绕过。
-- 真正的防线必须是数据库 RLS。本迁移把敏感表改为「默认拒绝 anon 读取」。

-- ---------- 1. 辅助函数：判断当前请求是否带正确访问口令 ----------
-- PostgREST 会把自定义请求头放进 current_setting('request.headers')::json。
-- 前端 xv_gate.js / Worker 代理在敏感请求上带 X-AV-Code。
CREATE OR REPLACE FUNCTION public.xv_gate_ok() RETURNS boolean
LANGUAGE plpgsql STABLE AS $$
DECLARE
  hdrs json;
  supplied text;
  expected text := 'Li110105';  -- 当前口令（2026-12-18 更新，旧 xuanveil2026 已作废）。
  -- 注：现网门禁以 Cloudflare Worker 的 ACCESS_CODE Secret 为准，口令不再透传给 Supabase；
  -- 此函数仅作历史兼容（service_role 直通），无需因换口令重跑本迁移。
BEGIN
  BEGIN hdrs := current_setting('request.headers', true)::json; EXCEPTION WHEN OTHERS THEN hdrs := '{}'::json; END;
  supplied := NULLIF(lower(hdrs->>'x-av-code'), '');
  -- 同时兼容 service_role（后台运维直连不受影响）
  IF current_setting('request.jwt.claim.role', true) = 'service_role' THEN RETURN true; END IF;
  RETURN supplied IS NOT NULL AND supplied = lower(expected);
END; $$;
REVOKE ALL ON FUNCTION public.xv_gate_ok() FROM PUBLIC;
GRANT EXECUTE ON FUNCTION public.xv_gate_ok() TO anon, authenticated, service_role;

-- ---------- 1b. 清空敏感表上的全部历史策略（关键！） ----------
-- RLS 多策略是 OR 关系：历史遗留的 xv_obs_* (USING true, ALL) 全放行策略
-- 会让门禁策略 xv_*_select_gated 形同虚设。必须先删光，再按下文重建。
DO $$
DECLARE r record;
BEGIN
  FOR r IN
    SELECT polname, polrelid::regclass::text AS tbl
    FROM pg_policy
    WHERE polrelid IN (
      'public.users'::regclass, 'public.events'::regclass,
      'public.visitors'::regclass, 'public.ads'::regclass
    )
  LOOP
    EXECUTE format('DROP POLICY %I ON %s', r.polname, r.tbl);
  END LOOP;
END $$;

-- ---------- 2. users：禁止 anon 读取密码哈希/邮箱 ----------
ALTER TABLE public.users ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS xv_all_users ON public.users;
DROP POLICY IF EXISTS xv_users_select_gated ON public.users;
DROP POLICY IF EXISTS xv_users_insert_public ON public.users;
-- 读取：仅持口令
CREATE POLICY xv_users_select_gated ON public.users FOR SELECT TO anon, authenticated
  USING (public.xv_gate_ok());
-- 注册写入：允许 anon 插入（注册 RPC 是 SECURITY DEFINER，实际走函数）
CREATE POLICY xv_users_insert_public ON public.users FOR INSERT TO anon, authenticated
  WITH CHECK (true);
-- 更新/删除：默认无策略 = 拒绝 anon（XP 由 SECURITY DEFINER 的 xv_add_score 更新）

-- ---------- 3. events / visitors：观测数据，禁止 anon 直连读取 ----------
DO $$
BEGIN
  IF to_regclass('public.events') IS NOT NULL THEN
    EXECUTE 'ALTER TABLE public.events ENABLE ROW LEVEL SECURITY';
    EXECUTE 'DROP POLICY IF EXISTS xv_all_events ON public.events';
    EXECUTE 'DROP POLICY IF EXISTS xv_events_insert ON public.events';
    EXECUTE 'DROP POLICY IF EXISTS xv_events_select_gated ON public.events';
    EXECUTE 'CREATE POLICY xv_events_insert ON public.events FOR INSERT TO anon, authenticated WITH CHECK (true)';
    EXECUTE 'CREATE POLICY xv_events_select_gated ON public.events FOR SELECT TO anon, authenticated USING (public.xv_gate_ok())';
  END IF;
  IF to_regclass('public.visitors') IS NOT NULL THEN
    EXECUTE 'ALTER TABLE public.visitors ENABLE ROW LEVEL SECURITY';
    EXECUTE 'DROP POLICY IF EXISTS xv_all_visitors ON public.visitors';
    EXECUTE 'DROP POLICY IF EXISTS xv_visitors_write ON public.visitors';
    EXECUTE 'DROP POLICY IF EXISTS xv_visitors_select_gated ON public.visitors';
    EXECUTE 'CREATE POLICY xv_visitors_write ON public.visitors FOR INSERT TO anon, authenticated WITH CHECK (true)';
    EXECUTE 'CREATE POLICY xv_visitors_write2 ON public.visitors FOR UPDATE TO anon, authenticated USING (true) WITH CHECK (true)';
    EXECUTE 'CREATE POLICY xv_visitors_select_gated ON public.visitors FOR SELECT TO anon, authenticated USING (public.xv_gate_ok())';
  END IF;
END $$;

-- ---------- 4. xv_admin_overview：函数内二次校验口令 ----------
-- 原函数可被 anon 直连调用拿到全站统计；重建为要求 X-AV-Code。
CREATE OR REPLACE FUNCTION public.xv_admin_overview()
RETURNS JSONB LANGUAGE plpgsql SECURITY DEFINER AS $$
BEGIN
  IF NOT public.xv_gate_ok() THEN
    RETURN jsonb_build_object('error', '需要访问口令', 'code', 'GATE_REQUIRED');
  END IF;
  RETURN jsonb_build_object(
    'kinds',       COALESCE((SELECT jsonb_object_agg(kind, c) FROM (SELECT kind, count(*)::int c FROM public.events GROUP BY kind) x), '{}'::jsonb),
    'trend',       COALESCE((SELECT array_agg(c ORDER BY d) FROM (SELECT date_trunc('day', created_at) d, count(*)::int c FROM public.events WHERE created_at > now() - interval '14 days' GROUP BY 1) x), ARRAY[]::int[]),
    'users',       (SELECT count(*)::int FROM public.users),
    'total_visitors', (SELECT count(*)::int FROM public.visitors),
    'online_now',  (SELECT count(*)::int FROM public.visitors WHERE last_seen > now() - interval '5 minutes'),
    'submissions', (SELECT count(*)::int FROM public.submissions),
    'events_today',(SELECT count(*)::int FROM public.events WHERE created_at > current_date),
    'recent_users',COALESCE((SELECT jsonb_agg(jsonb_build_object('handle',handle,'display',display_name,'created',created_at) ORDER BY created_at DESC) FROM (SELECT handle,display_name,created_at FROM public.users ORDER BY created_at DESC LIMIT 10) u), '[]'::jsonb)
  );
END; $$;
REVOKE ALL ON FUNCTION public.xv_admin_overview() FROM PUBLIC;
GRANT EXECUTE ON FUNCTION public.xv_admin_overview() TO anon, authenticated, service_role;

-- ---------- 5. 撤销危险的默认授权：未来新表不再自动 ALL 给 anon ----------
ALTER DEFAULT PRIVILEGES IN SCHEMA public REVOKE ALL ON TABLES FROM anon, authenticated;
-- 恢复当前公开社区表的必要权限（POSTgREST 需表级 GRANT + RLS 双通过）
GRANT SELECT, INSERT ON public.submissions, public.comments, public.favorites,
  public.follows, public.notifications, public.votes, public.duel_votes,
  public.story_branches, public.story_votes, public.arena_battles,
  public.game_scores, public.game_saves, public.read_history,
  public.user_badges, public.badges, public.ads TO anon, authenticated;
GRANT UPDATE ON public.submissions, public.comments, public.game_scores,
  public.game_saves, public.notifications TO anon, authenticated;
GRANT SELECT ON public.users TO anon, authenticated;  -- 行由 RLS 门禁过滤
GRANT SELECT ON public.ads TO anon, authenticated;    -- 广告位公开可读（active 过滤由 RLS/查询条件控制）

-- ---------- 6. ads：广告位公开可读（清空历史策略后重建，仅 SELECT） ----------
DO $$
BEGIN
  IF to_regclass('public.ads') IS NOT NULL THEN
    EXECUTE 'ALTER TABLE public.ads ENABLE ROW LEVEL SECURITY';
    EXECUTE 'DROP POLICY IF EXISTS xv_ads_public_read ON public.ads';
    EXECUTE 'CREATE POLICY xv_ads_public_read ON public.ads FOR SELECT TO anon, authenticated USING (true)';
  END IF;
END $$;

-- ============================================================
-- 验证（运行后应看到：anon 无口令读 users 返回 0 行、overview 返回 GATE_REQUIRED）
-- ============================================================
-- SELECT public.xv_admin_overview();  -- 无 X-AV-Code → 应返回 GATE_REQUIRED
-- 站点观测台已在请求头带 X-AV-Code，功能不受影响。
-- 完成。署名：玄编
