-- ============================================================
-- 玄帷 THE XUAN VEIL — RLS 根治迁移 v1.1（署名：玄编）
-- 目标：彻底消除「公开 anon key + 泄露口令 → 直连 Supabase 拖库」的绕过面。
-- 原理：敏感表不再信任任何请求头口令；anon/authenticated 一律无权读取。
--       后台读取改由 Cloudflare Worker 持有 service_role 密钥代理（口令门禁在 Worker 层）。
-- 可执行多次（幂等）。执行后前端观测台经 Worker 正常工作，anon 直连返回 0 行。
-- ============================================================

-- ---------- 1. 敏感表：清空所有策略 + 撤销表级授权 ----------
-- 写入全部走 SECURITY DEFINER 函数（xv_track / xv_register / xv_add_score），
-- 因此 anon 无需对这几张表有任何直接表级权限。
DO $$
DECLARE r record;
BEGIN
  FOR r IN
    SELECT polname, polrelid::regclass::text AS tbl
    FROM pg_policy
    WHERE polrelid IN (
      'public.users'::regclass, 'public.events'::regclass,
      'public.visitors'::regclass
    )
  LOOP
    EXECUTE format('DROP POLICY %I ON %s', r.polname, r.tbl);
  END LOOP;
END $$;

ALTER TABLE public.users ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.events ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.visitors ENABLE ROW LEVEL SECURITY;
-- 强制 RLS：表 owner 也受限，杜绝以表 owner 身份的意外全放行（service_role 仍可 BYPASS）
ALTER TABLE public.users FORCE ROW LEVEL SECURITY;
ALTER TABLE public.events FORCE ROW LEVEL SECURITY;
ALTER TABLE public.visitors FORCE ROW LEVEL SECURITY;

-- 撤销 anon/authenticated 对敏感表的全部表级权限（无策略 + 无授权 = 彻底读不到）
REVOKE ALL ON public.users FROM anon, authenticated;
REVOKE ALL ON public.events FROM anon, authenticated;
REVOKE ALL ON public.visitors FROM anon, authenticated;
-- service_role 保留（Supabase 默认 BYPASSRLS，用于 Worker 后台代理）
GRANT SELECT, INSERT, UPDATE, DELETE ON public.users, public.events, public.visitors TO service_role;

-- ---------- 2. 保留 SECURITY DEFINER 函数权限（写入链路不受影响） ----------
GRANT EXECUTE ON FUNCTION public.xv_track(text,text,text,text,text,text,text,text,text,text) TO anon, authenticated, service_role;
GRANT EXECUTE ON FUNCTION public.xv_register(text,text,text,text) TO anon, authenticated, service_role;
GRANT EXECUTE ON FUNCTION public.xv_add_score(text,text,integer,text) TO anon, authenticated, service_role;

-- ---------- 3. xv_gate_ok 不再被任何策略引用，保留但收回 anon（纵深） ----------
-- 若未来误加 gated 策略也不会因公开口令放行：anon 无 EXECUTE 则策略求值为 false。
REVOKE EXECUTE ON FUNCTION public.xv_gate_ok() FROM anon, authenticated;
GRANT EXECUTE ON FUNCTION public.xv_gate_ok() TO service_role;

-- ---------- 4. xv_admin_overview：改为仅 service_role 可调用 ----------
-- 口令校验下沉到 Worker；函数内二次校验对 service_role 天然放行，anon 直接无权调用。
REVOKE ALL ON FUNCTION public.xv_admin_overview() FROM anon, authenticated;
GRANT EXECUTE ON FUNCTION public.xv_admin_overview() TO service_role;

-- ---------- 5. ads：保持公开只读（广告位需要前台可见） ----------
ALTER TABLE public.ads ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS xv_ads_public_read ON public.ads;
CREATE POLICY xv_ads_public_read ON public.ads FOR SELECT TO anon, authenticated USING (true);
GRANT SELECT ON public.ads TO anon, authenticated;
REVOKE UPDATE, DELETE, INSERT ON public.ads FROM anon, authenticated;

-- ---------- 6. 收紧默认授权：未来新表不再自动 ALL 给 anon ----------
ALTER DEFAULT PRIVILEGES IN SCHEMA public REVOKE ALL ON TABLES FROM anon, authenticated;
ALTER DEFAULT PRIVILEGES IN SCHEMA public REVOKE ALL ON SEQUENCES FROM anon, authenticated;
ALTER DEFAULT PRIVILEGES IN SCHEMA public REVOKE EXECUTE ON FUNCTIONS FROM anon, authenticated;
-- 公开社区表所需最小权限（PostgREST 需表级 GRANT + RLS 双通过）
GRANT SELECT, INSERT ON public.submissions, public.comments, public.favorites,
  public.follows, public.notifications, public.votes, public.duel_votes,
  public.story_branches, public.story_votes, public.arena_battles,
  public.game_scores, public.game_saves, public.read_history,
  public.user_badges, public.badges TO anon, authenticated;
GRANT UPDATE ON public.submissions, public.comments, public.game_scores,
  public.game_saves, public.notifications TO anon, authenticated;
GRANT EXECUTE ON FUNCTION public.increment_upvote(bigint), public.increment_comment_upvote(bigint) TO anon, authenticated;

-- ============================================================
-- 验证（期望）：
--   anon 直连 /rest/v1/users /events /visitors → 0 行 / 权限错误
--   anon 直连 rpc/xv_admin_overview → 权限错误（不再是 GATE_REQUIRED 文案）
--   经 Worker 带 X-AV-Code 访问同源 /api/sb/* → 正常返回（service_role 代理）
-- 完成。署名：玄编
-- ============================================================
