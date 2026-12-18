-- ============================================================
-- 玄帷 THE XUAN VEIL — 权限体系迁移 v1.0（署名：玄编）
-- 日期：2026-12-18
-- 目的：为「管理入口 → 权限设置」提供真实全栈能力
--   · 角色定义 + 权限矩阵（RBAC）
--   · 列出全部用户及角色 / 修改用户角色 / 读取权限矩阵
-- 安全：所有管理 RPC 均为 SECURITY DEFINER，仅 service_role 可执行；
--       前端必须经同源 Worker 的 X-AV-Code 口令门禁代理调用。
-- 幂等：可重复执行。
-- ============================================================

-- ---------- 1. 角色定义表 ----------
CREATE TABLE IF NOT EXISTS public.roles (
  name        text PRIMARY KEY,
  label_cn    text NOT NULL,
  label_en    text NOT NULL,
  level       int  NOT NULL DEFAULT 0,
  color       text NOT NULL DEFAULT '#b8272d',
  description text NOT NULL DEFAULT '',
  sort_order  int  NOT NULL DEFAULT 0
);
ALTER TABLE public.roles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.roles FORCE ROW LEVEL SECURITY;
REVOKE ALL ON public.roles FROM anon, authenticated;
GRANT SELECT ON public.roles TO service_role;
GRANT ALL ON public.roles TO service_role;

-- 预置四级角色（与 users.role 现有取值兼容：observer / member / admin / owner）
INSERT INTO public.roles(name,label_cn,label_en,level,color,description,sort_order) VALUES
  ('observer','观测员','OBSERVER',1,'#8c8780','浏览档案、参与公开互动，尚未认证',1),
  ('member','编纂者','MEMBER',2,'#4fd1a1','可投稿、收藏、关注，建立档案',2),
  ('admin','仲裁者','ADMIN',3,'#e5b567','可审核投稿、管理广告、查看观测台',3),
  ('owner','帷幕之主','OWNER',9,'#e5343d','最高权限，可任免角色、配置全站',9)
ON CONFLICT (name) DO UPDATE SET
  label_cn=EXCLUDED.label_cn, label_en=EXCLUDED.label_en, level=EXCLUDED.level,
  color=EXCLUDED.color, description=EXCLUDED.description, sort_order=EXCLUDED.sort_order;

-- ---------- 2. 权限矩阵表 ----------
CREATE TABLE IF NOT EXISTS public.role_permissions (
  role_name   text NOT NULL REFERENCES public.roles(name) ON DELETE CASCADE,
  perm_key    text NOT NULL,
  perm_label  text NOT NULL DEFAULT '',
  allowed     boolean NOT NULL DEFAULT false,
  PRIMARY KEY (role_name, perm_key)
);
ALTER TABLE public.role_permissions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.role_permissions FORCE ROW LEVEL SECURITY;
REVOKE ALL ON public.role_permissions FROM anon, authenticated;
GRANT ALL ON public.role_permissions TO service_role;

-- 权限项：读档案 / 投稿 / 评论 / 收藏关注 / 审核投稿 / 观测台 / 管理广告 / 充值加币 / 任免角色
INSERT INTO public.role_permissions(role_name,perm_key,perm_label,allowed) VALUES
  ('observer','read','浏览档案',true),   ('observer','comment','评论互动',true),   ('observer','submit','提交档案',false),  ('observer','favorite','收藏关注',true),   ('observer','moderate','审核投稿',false), ('observer','observatory','观测台',false), ('observer','ads','管理广告',false), ('observer','recharge','充值加币',false), ('observer','roles','任免角色',false),
  ('member',  'read','浏览档案',true),   ('member',  'comment','评论互动',true),   ('member',  'submit','提交档案',true),   ('member',  'favorite','收藏关注',true),   ('member',  'moderate','审核投稿',false), ('member',  'observatory','观测台',false), ('member',  'ads','管理广告',false), ('member',  'recharge','充值加币',false), ('member',  'roles','任免角色',false),
  ('admin',   'read','浏览档案',true),   ('admin',   'comment','评论互动',true),   ('admin',   'submit','提交档案',true),   ('admin',   'favorite','收藏关注',true),   ('admin',   'moderate','审核投稿',true),  ('admin',   'observatory','观测台',true),  ('admin',   'ads','管理广告',true),  ('admin',   'recharge','充值加币',true),  ('admin',   'roles','任免角色',false),
  ('owner',   'read','浏览档案',true),   ('owner',   'comment','评论互动',true),   ('owner',   'submit','提交档案',true),   ('owner',   'favorite','收藏关注',true),   ('owner',   'moderate','审核投稿',true),  ('owner',   'observatory','观测台',true),  ('owner',   'ads','管理广告',true),  ('owner',   'recharge','充值加币',true),  ('owner',   'roles','任免角色',true)
ON CONFLICT (role_name,perm_key) DO UPDATE SET allowed=EXCLUDED.allowed, perm_label=EXCLUDED.perm_label;

-- ---------- 3. 列出全部用户及角色（仅 service_role） ----------
CREATE OR REPLACE FUNCTION public.xv_list_users_admin()
RETURNS TABLE(handle text, display_name text, role text, xp int, title text, created_at timestamptz)
LANGUAGE sql SECURITY DEFINER SET search_path = public AS $$
  SELECT u.handle, u.display_name, u.role, u.xp, u.title, u.created_at
  FROM public.users u ORDER BY u.created_at DESC NULLS LAST;
$$;
REVOKE ALL ON FUNCTION public.xv_list_users_admin() FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.xv_list_users_admin() TO service_role;

-- ---------- 4. 读取权限矩阵（仅 service_role） ----------
CREATE OR REPLACE FUNCTION public.xv_permission_matrix()
RETURNS TABLE(role_name text, perm_key text, perm_label text, allowed boolean)
LANGUAGE sql SECURITY DEFINER SET search_path = public AS $$
  SELECT rp.role_name, rp.perm_key, rp.perm_label, rp.allowed
  FROM public.role_permissions rp
  JOIN public.roles r ON r.name = rp.role_name
  ORDER BY r.sort_order, rp.perm_key;
$$;
REVOKE ALL ON FUNCTION public.xv_permission_matrix() FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.xv_permission_matrix() TO service_role;

-- ---------- 5. 修改用户角色（仅 service_role，含防越权保护） ----------
CREATE OR REPLACE FUNCTION public.xv_set_user_role(p_handle text, p_role text)
RETURNS jsonb
LANGUAGE plpgsql SECURITY DEFINER SET search_path = public AS $$
DECLARE
  v_count int;
  v_role  text;
  v_owner_count int;
BEGIN
  -- 角色必须在定义表内
  IF NOT EXISTS (SELECT 1 FROM public.roles WHERE name = p_role) THEN
    RETURN jsonb_build_object('ok', false, 'error', '无效角色');
  END IF;
  -- 用户必须存在
  SELECT count(*) INTO v_count FROM public.users WHERE lower(handle) = lower(p_handle);
  IF v_count = 0 THEN
    RETURN jsonb_build_object('ok', false, 'error', '用户不存在');
  END IF;
  SELECT role INTO v_role FROM public.users WHERE lower(handle) = lower(p_handle) LIMIT 1;
  IF v_role = p_role THEN
    RETURN jsonb_build_object('ok', true, 'unchanged', true, 'handle', p_handle, 'role', p_role);
  END IF;
  -- 保护：不能把最后一个 owner 降级（避免全站失去最高权限）
  IF v_role = 'owner' AND p_role <> 'owner' THEN
    SELECT count(*) INTO v_owner_count FROM public.users WHERE role = 'owner';
    IF v_owner_count <= 1 THEN
      RETURN jsonb_build_object('ok', false, 'error', '不能降级唯一的最高权限者');
    END IF;
  END IF;
  UPDATE public.users SET role = p_role WHERE lower(handle) = lower(p_handle);
  RETURN jsonb_build_object('ok', true, 'handle', p_handle, 'from', v_role, 'role', p_role);
END; $$;
REVOKE ALL ON FUNCTION public.xv_set_user_role(text,text) FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.xv_set_user_role(text,text) TO service_role;

-- ---------- 6. 读取角色定义（仅 service_role） ----------
CREATE OR REPLACE FUNCTION public.xv_roles()
RETURNS TABLE(name text, label_cn text, label_en text, level int, color text, description text, sort_order int)
LANGUAGE sql SECURITY DEFINER SET search_path = public AS $$
  SELECT r.name, r.label_cn, r.label_en, r.level, r.color, r.description, r.sort_order
  FROM public.roles r ORDER BY r.sort_order;
$$;
REVOKE ALL ON FUNCTION public.xv_roles() FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.xv_roles() TO service_role;

-- 完成
SELECT 'PERMISSION_MIGRATION_OK' AS status;
