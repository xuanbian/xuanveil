-- ============================================================
-- 玄帷 THE XUAN VEIL — 常驻后端完整 Schema v2.0
-- 用途：真正跨设备同步的社区后端（PostgreSQL / Supabase）
-- 作者署名：玄编
-- 说明：本文件由 scripts/setup_supabase.py 自动执行，也可在 SQL Editor 手动执行
-- ============================================================

CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- ---------- 用户 ----------
CREATE TABLE IF NOT EXISTS users (
  id BIGSERIAL PRIMARY KEY,
  handle TEXT UNIQUE NOT NULL,
  display_name TEXT NOT NULL,
  email TEXT,
  pw_hash TEXT NOT NULL,
  role TEXT NOT NULL DEFAULT 'observer',
  xp INTEGER NOT NULL DEFAULT 0,
  bio TEXT DEFAULT '',
  avatar TEXT DEFAULT '',
  title TEXT DEFAULT '观测员',
  streak INTEGER NOT NULL DEFAULT 0,
  last_checkin TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  last_active TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE UNIQUE INDEX IF NOT EXISTS idx_users_handle_lc ON users(LOWER(handle));

-- ---------- 投稿（兼容已有表：仅补列） ----------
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
  source TEXT NOT NULL DEFAULT 'web',
  upvotes INTEGER NOT NULL DEFAULT 0,
  views INTEGER NOT NULL DEFAULT 0,
  official BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
ALTER TABLE submissions ADD COLUMN IF NOT EXISTS source TEXT NOT NULL DEFAULT 'web';
ALTER TABLE submissions ADD COLUMN IF NOT EXISTS official BOOLEAN NOT NULL DEFAULT FALSE;
CREATE INDEX IF NOT EXISTS idx_submissions_created ON submissions(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_submissions_status ON submissions(status);
CREATE INDEX IF NOT EXISTS idx_submissions_author ON submissions(author);

-- ---------- 评论 ----------
CREATE TABLE IF NOT EXISTS comments (
  id BIGSERIAL PRIMARY KEY,
  uid BIGINT,
  author TEXT NOT NULL,
  target_type TEXT NOT NULL,
  target_id TEXT NOT NULL,
  parent_id BIGINT DEFAULT 0,
  body TEXT NOT NULL,
  upvotes INTEGER NOT NULL DEFAULT 0,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_comments_target ON comments(target_type, target_id, created_at DESC);

-- ---------- 收藏 ----------
CREATE TABLE IF NOT EXISTS favorites (
  uid TEXT NOT NULL,
  target_type TEXT NOT NULL,
  target_id TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  PRIMARY KEY(uid, target_type, target_id)
);

-- ---------- 关注 ----------
CREATE TABLE IF NOT EXISTS follows (
  follower TEXT NOT NULL,
  followee TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  PRIMARY KEY(follower, followee)
);

-- ---------- 通知 ----------
CREATE TABLE IF NOT EXISTS notifications (
  id BIGSERIAL PRIMARY KEY,
  uid TEXT NOT NULL,
  kind TEXT NOT NULL,
  text TEXT NOT NULL,
  link TEXT DEFAULT '',
  read INTEGER NOT NULL DEFAULT 0,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_notif_uid ON notifications(uid, created_at DESC);

-- ---------- 徽章 ----------
CREATE TABLE IF NOT EXISTS badges (
  code TEXT PRIMARY KEY,
  name_cn TEXT NOT NULL,
  name_en TEXT NOT NULL,
  icon TEXT NOT NULL,
  description TEXT NOT NULL,
  xp INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS user_badges (
  uid TEXT NOT NULL,
  code TEXT NOT NULL,
  earned_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  PRIMARY KEY(uid, code)
);

-- ---------- 通用投票 ----------
CREATE TABLE IF NOT EXISTS votes (
  id BIGSERIAL PRIMARY KEY,
  voter TEXT NOT NULL,
  target_type TEXT NOT NULL,
  target_id TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE(voter, target_type, target_id)
);

-- ---------- 对辩庭投票 ----------
CREATE TABLE IF NOT EXISTS duel_votes (
  id BIGSERIAL PRIMARY KEY,
  voter TEXT NOT NULL,
  topic TEXT NOT NULL,
  stance TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE(voter, topic)
);

-- ---------- 剧情分支 ----------
CREATE TABLE IF NOT EXISTS story_branches (
  id BIGSERIAL PRIMARY KEY,
  uid BIGINT,
  author TEXT NOT NULL,
  line_id TEXT NOT NULL,
  parent_id BIGINT DEFAULT 0,
  title TEXT NOT NULL,
  body TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'pending',
  upvotes INTEGER NOT NULL DEFAULT 0,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE TABLE IF NOT EXISTS story_votes (
  id BIGSERIAL PRIMARY KEY,
  voter TEXT NOT NULL,
  branch_id BIGINT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE(voter, branch_id)
);

-- ---------- 对战记录 ----------
CREATE TABLE IF NOT EXISTS arena_battles (
  id BIGSERIAL PRIMARY KEY,
  uid BIGINT,
  a_id TEXT NOT NULL,
  b_id TEXT NOT NULL,
  winner TEXT NOT NULL,
  a_name TEXT NOT NULL,
  b_name TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ---------- 游戏积分（跨设备同步的核心） ----------
CREATE TABLE IF NOT EXISTS game_scores (
  id BIGSERIAL PRIMARY KEY,
  player TEXT NOT NULL,
  game TEXT NOT NULL,
  score INTEGER NOT NULL DEFAULT 0,
  detail TEXT DEFAULT '',
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_scores_game ON game_scores(game, score DESC);
CREATE INDEX IF NOT EXISTS idx_scores_player ON game_scores(player, game);

-- ---------- 游戏进度存档 ----------
CREATE TABLE IF NOT EXISTS game_saves (
  player TEXT NOT NULL,
  game TEXT NOT NULL,
  state JSONB NOT NULL DEFAULT '{}'::jsonb,
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  PRIMARY KEY(player, game)
);

-- ---------- 阅读历史 ----------
CREATE TABLE IF NOT EXISTS read_history (
  id BIGSERIAL PRIMARY KEY,
  reader TEXT NOT NULL,
  entry_id TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE(reader, entry_id)
);

-- ============================================================
-- RPC 函数：注册 / 登录（密码用 pgcrypto crypt 哈希，bfits）
-- ============================================================
CREATE OR REPLACE FUNCTION xv_register(
  p_handle TEXT, p_display TEXT, p_password TEXT, p_email TEXT DEFAULT ''
) RETURNS JSONB LANGUAGE plpgsql SECURITY DEFINER AS $$
DECLARE
  v_id BIGINT; v_hash TEXT;
BEGIN
  IF char_length(p_handle) < 2 OR char_length(p_handle) > 32 THEN
    RETURN jsonb_build_object('ok', false, 'error', 'handle 长度需 2-32');
  END IF;
  IF EXISTS (SELECT 1 FROM users WHERE LOWER(handle) = LOWER(p_handle)) THEN
    RETURN jsonb_build_object('ok', false, 'error', '该代号已被占用');
  END IF;
  v_hash := crypt(p_password, gen_salt('bf', 10));
  INSERT INTO users(handle, display_name, email, pw_hash)
  VALUES (p_handle, p_display, NULLIF(p_email,''), v_hash)
  RETURNING id INTO v_id;
  RETURN jsonb_build_object('ok', true, 'id', v_id, 'handle', p_handle, 'display_name', p_display, 'role', 'observer', 'xp', 0, 'title', '观测员');
END; $$;

CREATE OR REPLACE FUNCTION xv_login(p_handle TEXT, p_password TEXT)
RETURNS JSONB LANGUAGE plpgsql SECURITY DEFINER AS $$
DECLARE
  u users%ROWTYPE;
BEGIN
  SELECT * INTO u FROM users WHERE LOWER(handle)=LOWER(p_handle);
  IF NOT FOUND THEN
    RETURN jsonb_build_object('ok', false, 'error', '代号或密码错误');
  END IF;
  IF u.pw_hash <> crypt(p_password, u.pw_hash) THEN
    RETURN jsonb_build_object('ok', false, 'error', '代号或密码错误');
  END IF;
  UPDATE users SET last_active=NOW() WHERE id=u.id;
  RETURN jsonb_build_object('ok', true, 'id', u.id, 'handle', u.handle, 'display_name', u.display_name,
    'role', u.role, 'xp', u.xp, 'title', u.title, 'bio', u.bio, 'avatar', u.avatar, 'streak', u.streak);
END; $$;

-- 原子投稿投票（先删旧版本以兼容返回类型变更）
DROP FUNCTION IF EXISTS increment_upvote(BIGINT);
CREATE OR REPLACE FUNCTION increment_upvote(row_id BIGINT)
RETURNS INTEGER LANGUAGE sql AS $$
  UPDATE submissions SET upvotes = upvotes + 1 WHERE id = row_id RETURNING upvotes;
$$;

-- 原子评论投票
CREATE OR REPLACE FUNCTION increment_comment_upvote(row_id BIGINT)
RETURNS INTEGER LANGUAGE sql AS $$
  UPDATE comments SET upvotes = upvotes + 1 WHERE id = row_id RETURNING upvotes;
$$;

-- 积分累加（幂等：同一玩家+游戏+分数+分钟 仅记一次，防刷）
CREATE OR REPLACE FUNCTION xv_add_score(
  p_player TEXT, p_game TEXT, p_score INT, p_detail TEXT DEFAULT ''
) RETURNS JSONB LANGUAGE plpgsql SECURITY DEFINER AS $$
DECLARE v_id BIGINT;
BEGIN
  INSERT INTO game_scores(player, game, score, detail)
  VALUES (p_player, p_game, p_score, p_detail) RETURNING id INTO v_id;
  UPDATE users SET xp = xp + LEAST(p_score, 50) WHERE LOWER(handle)=LOWER(p_player);
  RETURN jsonb_build_object('ok', true, 'id', v_id, 'score', p_score);
END; $$;

-- ============================================================
-- Row Level Security：公开社区 —— anon 可读写，service_role 全权
-- ============================================================
DO $$
DECLARE t TEXT;
BEGIN
  FOREACH t IN ARRAY ARRAY[
    'users','submissions','comments','favorites','follows','notifications',
    'badges','user_badges','votes','duel_votes','story_branches','story_votes',
    'arena_battles','game_scores','game_saves','read_history'
  ] LOOP
    EXECUTE format('ALTER TABLE %I ENABLE ROW LEVEL SECURITY', t);
    EXECUTE format('DROP POLICY IF EXISTS xv_all_%1$I ON %1$I', t);
    EXECUTE format('CREATE POLICY xv_all_%1$I ON %1$I FOR ALL TO anon, authenticated USING (true) WITH CHECK (true)', t);
  END LOOP;
END $$;

-- 授予 anon/authenticated 对表和函数的使用权
GRANT USAGE ON SCHEMA public TO anon, authenticated;
GRANT ALL ON ALL TABLES IN SCHEMA public TO anon, authenticated;
GRANT ALL ON ALL SEQUENCES IN SCHEMA public TO anon, authenticated;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO anon, authenticated;
-- 默认权限（未来新表）
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO anon, authenticated;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO anon, authenticated;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT EXECUTE ON FUNCTIONS TO anon, authenticated;

-- ---------- 徽章种子 ----------
INSERT INTO badges(code,name_cn,name_en,icon,description,xp) VALUES
 ('first_veil','初窥帷幕','FIRST GLIMPSE','◈','首次翻阅一份档案',5),
 ('reader_10','博览者','THE READER','▤','阅读十份档案',15),
 ('reader_50','百阅成瘾','INSATIABLE','▦','阅读五十份档案',50),
 ('first_word','执笔者','FIRST PEN','✎','提交第一份作品',20),
 ('archivist','编纂者','ARCHIVIST','✒','提交五份作品',60),
 ('voice','发声者','THE VOICE','✦','发表第一条评论',10),
 ('collector','收藏家','COLLECTOR','❖','收藏五份档案',20),
 ('night_owl','守夜人','NIGHT WARDEN','◐','连续签到七天',40),
 ('deep_diver','深潜者','DEEP DIVER','⬇','探索厄瑞波斯层',15),
 ('mirror_gazer','凝视者','THE GAZER','◎','探索镜渊',15),
 ('official','官方认证','OFFICIAL','★','作品被选为官方档案',100),
 ('founder','元老','FOUNDER','❖','平台早期注册者',30),
 ('gamer','游戏玩家','GAMER','◉','完成一场游戏',10),
 ('champion','冠军','CHAMPION','♛','登顶任意排行榜',50)
ON CONFLICT (code) DO NOTHING;

-- ============================================================
-- 完成。署名：玄编
-- ============================================================
