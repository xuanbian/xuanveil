-- ============================================================
-- 玄帷 · 通知中心完整读写（署名：玄编）
-- 依赖 docs/27 的 notifications 表与 xv_my_notifications
-- 所有写操作：service_role 执行 + 函数内 bcrypt 校验密码，杜绝越权
-- ============================================================

-- 1) 发送通知（用户自助/系统事件；校验本人密码）
CREATE OR REPLACE FUNCTION public.xv_push_notification(
  p_handle text, p_password text, p_kind text, p_text text, p_link text DEFAULT ''
) RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, extensions AS $$
DECLARE u users%ROWTYPE; newid bigint;
BEGIN
  SELECT * INTO u FROM users WHERE LOWER(handle)=LOWER(p_handle);
  IF NOT FOUND OR u.pw_hash <> crypt(p_password, u.pw_hash) THEN
    RETURN jsonb_build_object('ok',false,'error','鉴权失败');
  END IF;
  IF p_text IS NULL OR length(p_text) < 1 OR length(p_text) > 500 THEN
    RETURN jsonb_build_object('ok',false,'error','内容长度不合法');
  END IF;
  INSERT INTO notifications(uid,kind,text,link,read,created_at)
  VALUES (u.handle, COALESCE(NULLIF(p_kind,''),'system'), left(p_text,500), COALESCE(p_link,''), 0, now())
  RETURNING id INTO newid;
  RETURN jsonb_build_object('ok',true,'id',newid);
END; $$;
REVOKE ALL ON FUNCTION public.xv_push_notification(text,text,text,text,text) FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.xv_push_notification(text,text,text,text,text) TO service_role;

-- 2) 标记单条已读（仅本人）
CREATE OR REPLACE FUNCTION public.xv_mark_notif_read(
  p_handle text, p_password text, p_id bigint
) RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, extensions AS $$
DECLARE u users%ROWTYPE; n int;
BEGIN
  SELECT * INTO u FROM users WHERE LOWER(handle)=LOWER(p_handle);
  IF NOT FOUND OR u.pw_hash <> crypt(p_password, u.pw_hash) THEN
    RETURN jsonb_build_object('ok',false,'error','鉴权失败');
  END IF;
  UPDATE notifications SET read=1 WHERE id=p_id AND (LOWER(uid)=LOWER(u.handle));
  GET DIAGNOSTICS n = ROW_COUNT;
  RETURN jsonb_build_object('ok',true,'changed',n);
END; $$;
REVOKE ALL ON FUNCTION public.xv_mark_notif_read(text,text,bigint) FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.xv_mark_notif_read(text,text,bigint) TO service_role;

-- 3) 全部已读
CREATE OR REPLACE FUNCTION public.xv_mark_all_notif_read(
  p_handle text, p_password text
) RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, extensions AS $$
DECLARE u users%ROWTYPE; n int;
BEGIN
  SELECT * INTO u FROM users WHERE LOWER(handle)=LOWER(p_handle);
  IF NOT FOUND OR u.pw_hash <> crypt(p_password, u.pw_hash) THEN
    RETURN jsonb_build_object('ok',false,'error','鉴权失败');
  END IF;
  UPDATE notifications SET read=1 WHERE LOWER(uid)=LOWER(u.handle) AND read=0;
  GET DIAGNOSTICS n = ROW_COUNT;
  RETURN jsonb_build_object('ok',true,'changed',n);
END; $$;
REVOKE ALL ON FUNCTION public.xv_mark_all_notif_read(text,text) FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.xv_mark_all_notif_read(text,text) TO service_role;

-- 4) 删除通知（仅本人）
CREATE OR REPLACE FUNCTION public.xv_delete_notif(
  p_handle text, p_password text, p_id bigint
) RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, extensions AS $$
DECLARE u users%ROWTYPE; n int;
BEGIN
  SELECT * INTO u FROM users WHERE LOWER(handle)=LOWER(p_handle);
  IF NOT FOUND OR u.pw_hash <> crypt(p_password, u.pw_hash) THEN
    RETURN jsonb_build_object('ok',false,'error','鉴权失败');
  END IF;
  DELETE FROM notifications WHERE id=p_id AND LOWER(uid)=LOWER(u.handle);
  GET DIAGNOSTICS n = ROW_COUNT;
  RETURN jsonb_build_object('ok',true,'changed',n);
END; $$;
REVOKE ALL ON FUNCTION public.xv_delete_notif(text,text,bigint) FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.xv_delete_notif(text,text,bigint) TO service_role;

-- 5) 未读计数（公开只读，供导航角标；不含敏感内容）
CREATE OR REPLACE FUNCTION public.xv_unread_count(p_handle text)
RETURNS integer LANGUAGE sql SECURITY DEFINER SET search_path = public AS $$
  SELECT count(*)::int FROM notifications WHERE LOWER(uid)=LOWER(p_handle) AND read=0;
$$;
REVOKE ALL ON FUNCTION public.xv_unread_count(text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION public.xv_unread_count(text) TO anon, authenticated, service_role;

-- 6) 注册欢迎通知（供 xv_register 之后由前端或触发器调用；这里提供幂等入口）
CREATE OR REPLACE FUNCTION public.xv_welcome_notif(p_handle text)
RETURNS void LANGUAGE plpgsql SECURITY DEFINER SET search_path = public AS $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM notifications WHERE LOWER(uid)=LOWER(p_handle) AND kind='welcome') THEN
    INSERT INTO notifications(uid,kind,text,link,read,created_at)
    VALUES (p_handle,'welcome','欢迎来到玄帷。你的档案已建立，去「编辑档案」补全身份吧。','/profile/edit',0,now());
  END IF;
END; $$;
REVOKE ALL ON FUNCTION public.xv_welcome_notif(text) FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.xv_welcome_notif(text) TO service_role;

SELECT 'NOTIF_RW_MIGRATION_OK' AS status;
