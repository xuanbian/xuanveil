-- ============================================================
-- 玄帷 THE XUAN VEIL — Auth 升级 + 付费体系 + 投票去重 合并迁移
-- 版本 v1.0  ｜  署名：玄编
-- 执行方式：
--   PAT:   python3.11 scripts/run_rls_migration.py --pat 'sbp_xxx'  (需把默认SQL文件指向本文件)
--   DSN:   python3.11 scripts/run_rls_migration.py --dsn 'postgresql://...'
--   或直接在 Supabase Dashboard > SQL Editor 粘贴执行
-- 特性：全部幂等，可重复执行；不破坏现有数据；失败会回滚。
-- ============================================================

BEGIN;

-- ------------------------------------------------------------
-- 0. 前置：确保扩展与基础权限
-- ------------------------------------------------------------
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- ============================================================
-- 第一部分：Auth 真身份升级（渐进式，兼容现有 Handle 体系）
-- 策略：不删除现有 xv_register/xv_login，而是增加 auth_id 关联，
--       让新注册走 Supabase Auth，老用户继续可用，平滑过渡。
-- ============================================================

-- 1.1 users 表增加 auth_id（关联 Supabase Auth）
ALTER TABLE public.users ADD COLUMN IF NOT EXISTS auth_id uuid REFERENCES auth.users(id) ON DELETE SET NULL;
CREATE UNIQUE INDEX IF NOT EXISTS idx_users_auth_id ON public.users(auth_id) WHERE auth_id IS NOT NULL;

-- 1.2 profile 自动创建触发器：auth.users 注册后自动建 public.users 档案
CREATE OR REPLACE FUNCTION public.handle_new_user() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path = public AS $$
BEGIN
  INSERT INTO public.users(auth_id, handle, display_name, pw_hash, role, xp, title, created_at)
  VALUES (
    new.id,
    coalesce(new.raw_user_meta_data->>'handle', split_part(new.email,'@',1)),
    coalesce(new.raw_user_meta_data->>'display', split_part(new.email,'@',1)),
    'AUTH',
    'observer', 0, '观测员', NOW()
  )
  ON CONFLICT (lower(handle)) DO NOTHING;
  RETURN new;
END $$;
DROP TRIGGER IF EXISTS on_auth_user_created ON auth.users;
CREATE TRIGGER on_auth_user_created AFTER INSERT ON auth.users
  FOR EACH ROW EXECUTE FUNCTION public.handle_new_user();

-- 1.3 Auth 辅助 RPC：根据 auth.uid() 取当前用户档案（前端用 supabase.auth.getUser 后调用）
CREATE OR REPLACE FUNCTION public.xv_me()
RETURNS JSONB LANGUAGE plpgsql SECURITY DEFINER SET search_path = public AS $$
DECLARE u public.users%ROWTYPE;
BEGIN
  IF auth.uid() IS NULL THEN RETURN jsonb_build_object('ok', false, 'error', 'not authenticated'); END IF;
  SELECT * INTO u FROM public.users WHERE auth_id = auth.uid();
  IF NOT FOUND THEN RETURN jsonb_build_object('ok', false, 'error', 'profile missing'); END IF;
  RETURN jsonb_build_object('ok', true, 'id', u.id, 'handle', u.handle, 'display_name', u.display_name,
    'role', u.role, 'xp', u.xp, 'title', u.title, 'auth_id', u.auth_id);
END $$;
GRANT EXECUTE ON FUNCTION public.xv_me() TO authenticated;

-- ============================================================
-- 第二部分：付费/会员/虚拟币体系
-- 所有订单与权益表：仅 service_role 可写（RLS + REVOKE 双保险）
-- ============================================================

-- 2.1 用户权益档案：会员等级 + 虚拟币余额
CREATE TABLE IF NOT EXISTS public.profiles (
  user_id uuid PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
  handle text,
  membership text NOT NULL DEFAULT 'free',        -- free / sponsor / member / vip
  membership_until timestamptz,                    -- 会员到期时间
  coins integer NOT NULL DEFAULT 0,                -- 虚拟币余额（氪金点券）
  total_paid integer NOT NULL DEFAULT 0,           -- 累计付费（分）
  created_at timestamptz NOT NULL DEFAULT NOW(),
  updated_at timestamptz NOT NULL DEFAULT NOW()
);
ALTER TABLE public.profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.profiles FORCE ROW LEVEL SECURITY;
-- 本人可读自己的权益，写入全由后端 service_role
DROP POLICY IF EXISTS profiles_own_read ON public.profiles;
CREATE POLICY profiles_own_read ON public.profiles FOR SELECT TO authenticated USING (auth.uid() = user_id);
REVOKE ALL ON public.profiles FROM anon, authenticated;
GRANT SELECT ON public.profiles TO authenticated;
GRANT ALL ON public.profiles TO service_role;

-- 2.2 订单表：支付流水
CREATE TABLE IF NOT EXISTS public.orders (
  id bigserial PRIMARY KEY,
  order_no text NOT NULL UNIQUE,                   -- 业务订单号
  user_id uuid REFERENCES auth.users(id) ON DELETE SET NULL,
  handle text,
  product text NOT NULL,                           -- 商品/套餐标识
  amount integer NOT NULL,                         -- 金额（分）
  currency text NOT NULL DEFAULT 'CNY',
  status text NOT NULL DEFAULT 'pending',          -- pending/paid/refunded/closed
  channel text,                                    -- wechat/alipay/afdian/kofi
  paid_at timestamptz,
  created_at timestamptz NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_orders_user ON public.orders(user_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_orders_no ON public.orders(order_no);
ALTER TABLE public.orders ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.orders FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS orders_own_read ON public.orders;
CREATE POLICY orders_own_read ON public.orders FOR SELECT TO authenticated USING (auth.uid() = user_id);
REVOKE ALL ON public.orders FROM anon, authenticated;
GRANT SELECT ON public.orders TO authenticated;
GRANT ALL ON public.orders TO service_role;
GRANT USAGE, SELECT ON SEQUENCE public.orders_id_seq TO service_role;

-- 2.3 权益发放记录：支付回调幂等去重的关键表
CREATE TABLE IF NOT EXISTS public.entitlements (
  id bigserial PRIMARY KEY,
  order_no text NOT NULL UNIQUE,                   -- 一单只发一次权益（幂等）
  user_id uuid REFERENCES auth.users(id) ON DELETE SET NULL,
  kind text NOT NULL,                              -- coins/membership/badge
  payload jsonb NOT NULL DEFAULT '{}'::jsonb,
  created_at timestamptz NOT NULL DEFAULT NOW()
);
ALTER TABLE public.entitlements ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.entitlements FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS entitlements_own_read ON public.entitlements;
CREATE POLICY entitlements_own_read ON public.entitlements FOR SELECT TO authenticated USING (auth.uid() = user_id);
REVOKE ALL ON public.entitlements FROM anon, authenticated;
GRANT SELECT ON public.entitlements TO authenticated;
GRANT ALL ON public.entitlements TO service_role;
GRANT USAGE, SELECT ON SEQUENCE public.entitlements_id_seq TO service_role;

-- 2.4 支付回调：验签后由 service_role 调用，幂等发货
CREATE OR REPLACE FUNCTION public.xv_fulfill_order(
  p_order_no text, p_kind text, p_payload jsonb DEFAULT '{}'::jsonb
) RETURNS JSONB LANGUAGE plpgsql SECURITY DEFINER SET search_path = public AS $$
DECLARE v_user uuid; v_coins int; v_days int; v_membership text;
BEGIN
  SELECT user_id INTO v_user FROM public.orders WHERE order_no = p_order_no AND status = 'paid';
  IF v_user IS NULL THEN RETURN jsonb_build_object('ok', false, 'error', 'order not paid'); END IF;
  -- 幂等：已发过直接返回成功
  IF EXISTS (SELECT 1 FROM public.entitlements WHERE order_no = p_order_no) THEN
    RETURN jsonb_build_object('ok', true, 'duplicate', true);
  END IF;
  INSERT INTO public.entitlements(order_no, user_id, kind, payload)
    VALUES (p_order_no, v_user, p_kind, p_payload);
  -- 按权益类型发放
  v_coins := coalesce((p_payload->>'coins')::int, 0);
  v_days := coalesce((p_payload->>'days')::int, 0);
  v_membership := p_payload->>'membership';
  IF v_coins > 0 THEN
    INSERT INTO public.profiles(user_id, coins) VALUES (v_user, v_coins)
      ON CONFLICT (user_id) DO UPDATE SET coins = public.profiles.coins + v_coins, updated_at = NOW();
  END IF;
  IF v_membership IS NOT NULL AND v_days > 0 THEN
    INSERT INTO public.profiles(user_id, membership, membership_until)
      VALUES (v_user, v_membership, NOW() + (v_days || ' days')::interval)
      ON CONFLICT (user_id) DO UPDATE SET
        membership = v_membership,
        membership_until = GREATEST(coalesce(public.profiles.membership_until, NOW()), NOW()) + (v_days || ' days')::interval,
        updated_at = NOW();
  END IF;
  RETURN jsonb_build_object('ok', true, 'user_id', v_user, 'kind', p_kind);
END $$;
REVOKE ALL ON FUNCTION public.xv_fulfill_order(text, text, jsonb) FROM anon, authenticated;
GRANT EXECUTE ON FUNCTION public.xv_fulfill_order(text, text, jsonb) TO service_role;

-- ============================================================
-- 第三部分：投票服务端去重（修复刷票 BUG）
-- 思路：increment_upvote 接受可选 voter 令牌，先查 votes 表去重
-- ============================================================

CREATE TABLE IF NOT EXISTS public.votes (
  voter text NOT NULL,
  target_type text NOT NULL DEFAULT 'submission',
  target_id text NOT NULL,
  created_at timestamptz NOT NULL DEFAULT NOW(),
  PRIMARY KEY (voter, target_type, target_id)
);

CREATE OR REPLACE FUNCTION public.increment_upvote_dedup(row_id BIGINT, voter_token TEXT)
RETURNS INTEGER LANGUAGE plpgsql SECURITY DEFINER SET search_path = public AS $$
DECLARE v_count int;
BEGIN
  -- 去重：同一 voter 对同一 submission 只允许一次
  INSERT INTO public.votes(voter, target_type, target_id)
    VALUES (voter_token, 'submission', row_id::text)
  ON CONFLICT DO NOTHING;
  IF NOT FOUND THEN
    SELECT upvotes INTO v_count FROM public.submissions WHERE id = row_id;
    RETURN coalesce(v_count, 0);
  END IF;
  UPDATE public.submissions SET upvotes = upvotes + 1 WHERE id = row_id RETURNING upvotes INTO v_count;
  RETURN coalesce(v_count, 0);
END $$;
GRANT EXECUTE ON FUNCTION public.increment_upvote_dedup(bigint, text) TO anon, authenticated, service_role;

-- ============================================================
-- 第三·五部分：个人收款码充值登记（方案A：无需商户号即可收真钱）
-- 流程：用户扫码付款后登记订单（anon INSERT）→ 站长在微信核对到账 →
--       站长用 service_role 把订单标记 paid 并给 recharge_coins 加币 →
--       用户下次打开充值页读到自己的余额。
-- ============================================================

CREATE TABLE IF NOT EXISTS public.recharge_orders (
  id bigserial PRIMARY KEY,
  order_no text NOT NULL UNIQUE,
  handle text NOT NULL,
  coins integer NOT NULL,
  amount integer NOT NULL,                -- 实付金额（分）
  txid text,                              -- 交易单号后几位
  status text NOT NULL DEFAULT 'pending', -- pending/paid/rejected
  channel text NOT NULL DEFAULT 'wechat_personal',
  created_at timestamptz NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_recharge_handle ON public.recharge_orders(handle, created_at DESC);
ALTER TABLE public.recharge_orders ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.recharge_orders FORCE ROW LEVEL SECURITY;
-- 任何人可登记订单（INSERT）；本人可按 handle 查自己的订单
DROP POLICY IF EXISTS recharge_insert ON public.recharge_orders;
CREATE POLICY recharge_insert ON public.recharge_orders FOR INSERT TO anon, authenticated WITH CHECK (status = 'pending');
DROP POLICY IF EXISTS recharge_own_read ON public.recharge_orders;
CREATE POLICY recharge_own_read ON public.recharge_orders FOR SELECT TO anon, authenticated USING (true);
REVOKE ALL ON public.recharge_orders FROM anon, authenticated;
GRANT INSERT, SELECT ON public.recharge_orders TO anon, authenticated;
GRANT ALL ON public.recharge_orders TO service_role;
-- bigserial 自增主键依赖 sequence，必须单独授予 USAGE，否则 anon INSERT 报 permission denied
GRANT USAGE, SELECT ON SEQUENCE public.recharge_orders_id_seq TO anon, authenticated;
-- 站长确认到账：仅 service_role 可更新状态（后台经 Worker service_role 代理调用）
GRANT UPDATE(status) ON public.recharge_orders TO service_role;

-- 虚拟币余额（handle 维度，兼容现有 localStorage 登录体系，无需 Auth 即可用）
CREATE TABLE IF NOT EXISTS public.recharge_coins (
  handle text PRIMARY KEY,
  coins integer NOT NULL DEFAULT 0,
  updated_at timestamptz NOT NULL DEFAULT NOW()
);
ALTER TABLE public.recharge_coins ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.recharge_coins FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS coins_own_read ON public.recharge_coins;
CREATE POLICY coins_own_read ON public.recharge_coins FOR SELECT TO anon, authenticated USING (true);
REVOKE ALL ON public.recharge_coins FROM anon, authenticated;
GRANT SELECT ON public.recharge_coins TO anon, authenticated;
GRANT ALL ON public.recharge_coins TO service_role;

-- 站长一键确认到账并加币（SECURITY DEFINER，仅 service_role 可调用）
CREATE OR REPLACE FUNCTION public.xv_confirm_recharge(p_order_no text)
RETURNS JSONB LANGUAGE plpgsql SECURITY DEFINER SET search_path = public AS $$
DECLARE v_handle text; v_coins int; v_status text;
BEGIN
  SELECT handle, coins, status INTO v_handle, v_coins, v_status FROM public.recharge_orders WHERE order_no = p_order_no;
  IF v_handle IS NULL THEN RETURN jsonb_build_object('ok', false, 'error', 'order not found'); END IF;
  IF v_status = 'paid' THEN RETURN jsonb_build_object('ok', true, 'duplicate', true); END IF;
  UPDATE public.recharge_orders SET status = 'paid' WHERE order_no = p_order_no;
  INSERT INTO public.recharge_coins(handle, coins, updated_at) VALUES (v_handle, v_coins, NOW())
    ON CONFLICT (handle) DO UPDATE SET coins = public.recharge_coins.coins + v_coins, updated_at = NOW();
  RETURN jsonb_build_object('ok', true, 'handle', v_handle, 'coins_added', v_coins);
END $$;
REVOKE ALL ON FUNCTION public.xv_confirm_recharge(text) FROM anon, authenticated;
GRANT EXECUTE ON FUNCTION public.xv_confirm_recharge(text) TO service_role;

-- ============================================================
-- 第四部分：清理本次体检产生的测试数据
-- ============================================================
DELETE FROM public.submissions WHERE author = '测试甲' AND title_cn = '隔离测试投稿';
DELETE FROM public.users WHERE handle IN ('xvtest_alpha', 'xvtest_beta');
DELETE FROM public.comments WHERE author = 'probe' AND body = '隔离验证';

COMMIT;

-- ============================================================
-- 执行后验证（应全部 PASS）
--   SELECT count(*) FROM public.profiles;              -- 0+
--   SELECT count(*) FROM public.orders;                -- 0
--   SELECT count(*) FROM public.submissions WHERE handle IN ('xvtest_alpha','xvtest_beta'); -- 0
--   SELECT column_name FROM information_schema.columns WHERE table_name='users' AND column_name='auth_id'; -- auth_id
-- 完成。署名：玄编
-- ============================================================
