-- ============================================================
-- 玄帷 THE XUAN VEIL — 用户中心与公开档案迁移 v1.0（署名：玄编）
-- 日期：2026-12-18
-- 目的：支撑「全量公开档案编辑页 + 全套用户中心」全栈能力
--   · users 表扩展：全量档案字段
--   · 头像三模式：程序化(generated) / 外链(url) / 上传(upload→Storage)
--   · 公开档案读取 / 密码校验 / 档案写入 / 头像上传校验
--   · 关注/粉丝/通知读取（供用户中心增强）
--   · Supabase Auth 迁移预留接口（两者并行）
-- 安全：写入类 RPC 均 SECURITY DEFINER，校验 handle+密码；
--       前端经同源 Worker 的 service_role 代理调用，anon 无法绕过。
-- 幂等：可重复执行。
-- ============================================================

-- ---------- 1. users 表扩展（全量档案字段） ----------
ALTER TABLE public.users ADD COLUMN IF NOT EXISTS location text NOT NULL DEFAULT '';
ALTER TABLE public.users ADD COLUMN IF NOT EXISTS website text NOT NULL DEFAULT '';
ALTER TABLE public.users ADD COLUMN IF NOT EXISTS socials jsonb NOT NULL DEFAULT '{}'::jsonb;
ALTER TABLE public.users ADD COLUMN IF NOT EXISTS expertise text[] NOT NULL DEFAULT '{}';
ALTER TABLE public.users ADD COLUMN IF NOT EXISTS theme_color text NOT NULL DEFAULT '#b8272d';
ALTER TABLE public.users ADD COLUMN IF NOT EXISTS banner text NOT NULL DEFAULT '';
ALTER TABLE public.users ADD COLUMN IF NOT EXISTS avatar_mode text NOT NULL DEFAULT 'generated';
ALTER TABLE public.users ADD COLUMN IF NOT EXISTS avatar_url text NOT NULL DEFAULT '';
ALTER TABLE public.users ADD COLUMN IF NOT EXISTS featured_badges text[] NOT NULL DEFAULT '{}';

-- ---------- 2. 头像存储桶（public 读取，写入经 service_role 代理） ----------
INSERT INTO storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
VALUES ('avatars', 'avatars', true, 5242880, ARRAY['image/jpeg','image/png','image/webp','image/gif'])
ON CONFLICT (id) DO UPDATE SET public=true, file_size_limit=5242880,
  allowed_mime_types=ARRAY['image/jpeg','image/png','image/webp','image/gif'];
-- 公开读取策略
DROP POLICY IF EXISTS "avatars_public_read" ON storage.objects;
CREATE POLICY "avatars_public_read" ON storage.objects FOR SELECT USING (bucket_id = 'avatars');
-- 写入仅 service_role（RLS FORCE 下 service_role 仍可写；anon/authenticated 无策略即拒绝）
DROP POLICY IF EXISTS "avatars_service_write" ON storage.objects;
CREATE POLICY "avatars_service_write" ON storage.objects FOR ALL TO service_role USING (bucket_id='avatars') WITH CHECK (bucket_id='avatars');

-- ---------- 3. 密码校验 RPC（供 Worker 上传代理前置校验） ----------
CREATE OR REPLACE FUNCTION public.xv_verify_password(p_handle text, p_password text)
RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, extensions AS $$
DECLARE u users%ROWTYPE;
BEGIN
  SELECT * INTO u FROM users WHERE LOWER(handle)=LOWER(p_handle);
  IF NOT FOUND THEN RETURN jsonb_build_object('ok',false,'error','用户不存在'); END IF;
  IF u.pw_hash <> crypt(p_password, u.pw_hash) THEN RETURN jsonb_build_object('ok',false,'error','密码错误'); END IF;
  RETURN jsonb_build_object('ok',true,'handle',u.handle);
END; $$;
REVOKE ALL ON FUNCTION public.xv_verify_password(text,text) FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.xv_verify_password(text,text) TO service_role;

-- ---------- 4. 公开档案读取（anon 可调，仅返回公开字段） ----------
CREATE OR REPLACE FUNCTION public.xv_public_profile(p_handle text)
RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path = public AS $$
DECLARE u users%ROWTYPE; v_followers int; v_following int; v_subs int;
BEGIN
  SELECT * INTO u FROM users WHERE LOWER(handle)=LOWER(p_handle);
  IF NOT FOUND THEN RETURN jsonb_build_object('ok',false,'error','用户不存在'); END IF;
  SELECT count(*) INTO v_followers FROM follows WHERE followee=u.handle;
  SELECT count(*) INTO v_following FROM follows WHERE follower=u.handle;
  SELECT count(*) INTO v_subs FROM submissions WHERE uid=u.id;
  RETURN jsonb_build_object(
    'ok',true,'handle',u.handle,'display_name',u.display_name,'title',u.title,
    'bio',u.bio,'location',u.location,'website',u.website,'socials',u.socials,
    'expertise',u.expertise,'theme_color',u.theme_color,'banner',u.banner,
    'avatar_mode',u.avatar_mode,'avatar_url',u.avatar_url,'featured_badges',u.featured_badges,
    'xp',u.xp,'role',u.role,'streak',u.streak,'created_at',u.created_at,
    'followers',v_followers,'following',v_following,'submissions',v_subs);
END; $$;
REVOKE ALL ON FUNCTION public.xv_public_profile(text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION public.xv_public_profile(text) TO anon, authenticated, service_role;

-- ---------- 5. 档案写入（校验 handle+密码，白名单字段） ----------
CREATE OR REPLACE FUNCTION public.xv_update_profile(p_handle text, p_password text, p_patch jsonb)
RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, extensions AS $$
DECLARE u users%ROWTYPE;
BEGIN
  SELECT * INTO u FROM users WHERE LOWER(handle)=LOWER(p_handle);
  IF NOT FOUND THEN RETURN jsonb_build_object('ok',false,'error','用户不存在'); END IF;
  IF u.pw_hash <> crypt(p_password, u.pw_hash) THEN RETURN jsonb_build_object('ok',false,'error','密码错误'); END IF;
  UPDATE users SET
    display_name = COALESCE(NULLIF(p_patch->>'display_name',''), u.display_name),
    title        = COALESCE(p_patch->>'title', u.title),
    bio          = COALESCE(p_patch->>'bio', u.bio),
    location     = COALESCE(p_patch->>'location', u.location),
    website      = COALESCE(p_patch->>'website', u.website),
    socials      = COALESCE(p_patch->'socials', u.socials),
    expertise    = CASE WHEN p_patch ? 'expertise' THEN ARRAY(SELECT jsonb_array_elements_text(p_patch->'expertise')) ELSE u.expertise END,
    theme_color  = COALESCE(NULLIF(p_patch->>'theme_color',''), u.theme_color),
    banner       = COALESCE(p_patch->>'banner', u.banner),
    avatar_mode  = COALESCE(p_patch->>'avatar_mode', u.avatar_mode),
    avatar_url   = COALESCE(p_patch->>'avatar_url', u.avatar_url),
    featured_badges = CASE WHEN p_patch ? 'featured_badges' THEN ARRAY(SELECT jsonb_array_elements_text(p_patch->'featured_badges')) ELSE u.featured_badges END,
    last_active  = NOW()
  WHERE id = u.id;
  RETURN jsonb_build_object('ok',true,'handle',u.handle);
END; $$;
REVOKE ALL ON FUNCTION public.xv_update_profile(text,text,jsonb) FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.xv_update_profile(text,text,jsonb) TO service_role;

-- ---------- 6. 关注/粉丝列表（anon 可读） ----------
CREATE OR REPLACE FUNCTION public.xv_follow_list(p_handle text, p_dir text)
RETURNS TABLE(handle text, display_name text, title text) LANGUAGE plpgsql SECURITY DEFINER SET search_path = public AS $$
BEGIN
  IF p_dir = 'followers' THEN
    RETURN QUERY SELECT u.handle, u.display_name, u.title FROM follows f JOIN users u ON LOWER(u.handle)=LOWER(f.follower) WHERE LOWER(f.followee)=LOWER(p_handle) ORDER BY f.created_at DESC;
  ELSE
    RETURN QUERY SELECT u.handle, u.display_name, u.title FROM follows f JOIN users u ON LOWER(u.handle)=LOWER(f.followee) WHERE LOWER(f.follower)=LOWER(p_handle) ORDER BY f.created_at DESC;
  END IF;
END; $$;
REVOKE ALL ON FUNCTION public.xv_follow_list(text,text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION public.xv_follow_list(text,text) TO anon, authenticated, service_role;

-- ---------- 7. 通知读取（校验密码，供用户中心增强） ----------
CREATE OR REPLACE FUNCTION public.xv_my_notifications(p_handle text, p_password text, p_limit int DEFAULT 50)
RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, extensions AS $$
DECLARE u users%ROWTYPE; v jsonb;
BEGIN
  SELECT * INTO u FROM users WHERE LOWER(handle)=LOWER(p_handle);
  IF NOT FOUND OR u.pw_hash <> crypt(p_password, u.pw_hash) THEN RETURN jsonb_build_object('ok',false,'error','鉴权失败'); END IF;
  SELECT COALESCE(jsonb_agg(jsonb_build_object('id',n.id,'kind',n.kind,'text',n.text,'link',n.link,'read',n.read,'created_at',n.created_at) ORDER BY n.created_at DESC),'[]'::jsonb)
  INTO v FROM (SELECT * FROM notifications WHERE uid=u.handle OR uid=u.handle::text ORDER BY created_at DESC LIMIT LEAST(p_limit,100)) n;
  RETURN jsonb_build_object('ok',true,'items',v);
END; $$;
REVOKE ALL ON FUNCTION public.xv_my_notifications(text,text,int) FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.xv_my_notifications(text,text,int) TO service_role;

-- ---------- 8. Supabase Auth 迁移预留（两者并行，架构就位） ----------
-- 把已有 users 行绑定到 auth.users：仅 service_role 调用，供后续切换 JWT+RLS 使用。
CREATE OR REPLACE FUNCTION public.xv_link_auth(p_handle text, p_auth_id uuid)
RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path = public AS $$
BEGIN
  UPDATE users SET auth_id=p_auth_id WHERE LOWER(handle)=LOWER(p_handle);
  IF FOUND THEN RETURN jsonb_build_object('ok',true,'handle',p_handle); END IF;
  RETURN jsonb_build_object('ok',false,'error','用户不存在');
END; $$;
REVOKE ALL ON FUNCTION public.xv_link_auth(text,uuid) FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.xv_link_auth(text,uuid) TO service_role;

-- ---------- 9. 我的徽章列表（校验密码，供编辑页选择展示） ----------
CREATE OR REPLACE FUNCTION public.xv_my_badges(p_handle text, p_password text)
RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, extensions AS $$
DECLARE u users%ROWTYPE; v jsonb;
BEGIN
  SELECT * INTO u FROM users WHERE LOWER(handle)=LOWER(p_handle);
  IF NOT FOUND OR u.pw_hash <> crypt(p_password, u.pw_hash) THEN RETURN jsonb_build_object('ok',false,'error','鉴权失败'); END IF;
  SELECT COALESCE(jsonb_agg(jsonb_build_object('code',b.code,'name_cn',b.name_cn,'icon',b.icon) ORDER BY ub.earned_at DESC),'[]'::jsonb)
  INTO v FROM user_badges ub JOIN badges b ON b.code=ub.code
  WHERE LOWER(ub.uid)=LOWER(p_handle);
  RETURN jsonb_build_object('ok',true,'items',v);
END; $$;
REVOKE ALL ON FUNCTION public.xv_my_badges(text,text) FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.xv_my_badges(text,text) TO service_role;

-- 完成
SELECT 'USER_CENTER_MIGRATION_OK' AS status;
