# -*- coding: utf-8 -*-
"""
玄帷 · 数据持久层（SQLite，零依赖，适合免费托管）
负责：用户 / 作品 / 评论 / 收藏 / 关注 / 通知 / 等级XP / 徽章 / 签到 / API Key / 统计
"""
import sqlite3
import os
import secrets
import hashlib
from datetime import datetime, date

DB_PATH = os.environ.get("XUANVEIL_DB", os.path.join(os.path.dirname(__file__), "..", "data", "xuanveil.db"))
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


SCHEMA = [
    """CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        handle TEXT UNIQUE NOT NULL,
        display_name TEXT NOT NULL,
        email TEXT,
        pw_hash TEXT NOT NULL,
        created_at TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'observer',
        xp INTEGER NOT NULL DEFAULT 0,
        bio TEXT DEFAULT '',
        avatar TEXT DEFAULT '',
        title TEXT DEFAULT '观测员',
        last_active TEXT,
        streak INTEGER NOT NULL DEFAULT 0,
        last_checkin TEXT
    )""",
    """CREATE TABLE IF NOT EXISTS submissions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        uid INTEGER,
        author TEXT NOT NULL,
        title_cn TEXT NOT NULL,
        title_en TEXT,
        category TEXT NOT NULL,
        universe TEXT NOT NULL,
        body_cn TEXT NOT NULL,
        body_en TEXT,
        tags TEXT,
        status TEXT NOT NULL DEFAULT 'pending',
        upvotes INTEGER NOT NULL DEFAULT 0,
        views INTEGER NOT NULL DEFAULT 0,
        created_at TEXT NOT NULL,
        official INTEGER NOT NULL DEFAULT 0
    )""",
    """CREATE TABLE IF NOT EXISTS comments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        uid INTEGER,
        author TEXT NOT NULL,
        target_type TEXT NOT NULL,
        target_id TEXT NOT NULL,
        parent_id INTEGER DEFAULT 0,
        body TEXT NOT NULL,
        upvotes INTEGER NOT NULL DEFAULT 0,
        created_at TEXT NOT NULL
    )""",
    """CREATE TABLE IF NOT EXISTS favorites (
        uid INTEGER NOT NULL,
        target_type TEXT NOT NULL,
        target_id TEXT NOT NULL,
        created_at TEXT NOT NULL,
        PRIMARY KEY(uid, target_type, target_id)
    )""",
    """CREATE TABLE IF NOT EXISTS follows (
        follower INTEGER NOT NULL,
        followee INTEGER NOT NULL,
        created_at TEXT NOT NULL,
        PRIMARY KEY(follower, followee)
    )""",
    """CREATE TABLE IF NOT EXISTS notifications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        uid INTEGER NOT NULL,
        kind TEXT NOT NULL,
        text TEXT NOT NULL,
        link TEXT DEFAULT '',
        read INTEGER NOT NULL DEFAULT 0,
        created_at TEXT NOT NULL
    )""",
    """CREATE TABLE IF NOT EXISTS badges (
        code TEXT PRIMARY KEY,
        name_cn TEXT NOT NULL,
        name_en TEXT NOT NULL,
        icon TEXT NOT NULL,
        desc TEXT NOT NULL,
        xp INTEGER NOT NULL DEFAULT 0
    )""",
    """CREATE TABLE IF NOT EXISTS user_badges (
        uid INTEGER NOT NULL,
        code TEXT NOT NULL,
        earned_at TEXT NOT NULL,
        PRIMARY KEY(uid, code)
    )""",
    """CREATE TABLE IF NOT EXISTS api_keys (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        label TEXT NOT NULL,
        key_hash TEXT NOT NULL,
        prefix TEXT NOT NULL,
        scope TEXT NOT NULL DEFAULT 'read',
        created_at TEXT NOT NULL,
        active INTEGER NOT NULL DEFAULT 1
    )""",
    """CREATE TABLE IF NOT EXISTS events_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        kind TEXT NOT NULL,
        detail TEXT NOT NULL,
        created_at TEXT NOT NULL
    )""",
    """CREATE TABLE IF NOT EXISTS votes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        voter TEXT NOT NULL,          -- uid:数字 或 ip:xxx
        target_type TEXT NOT NULL,    -- submission / comment
        target_id INTEGER NOT NULL,
        created_at TEXT NOT NULL,
        UNIQUE(voter, target_type, target_id)
    )""",
    """CREATE TABLE IF NOT EXISTS duel_votes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        voter TEXT NOT NULL,
        topic TEXT NOT NULL,
        stance TEXT NOT NULL,          -- contain / open
        created_at TEXT NOT NULL,
        UNIQUE(voter, topic)
    )""",
    """CREATE TABLE IF NOT EXISTS story_branches (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        uid INTEGER,
        author TEXT NOT NULL,
        line_id TEXT NOT NULL,         -- 剧情线 id
        parent_id INTEGER DEFAULT 0,   -- 父节点分支 id
        title TEXT NOT NULL,
        body TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'pending',  -- pending / approved
        upvotes INTEGER NOT NULL DEFAULT 0,
        created_at TEXT NOT NULL
    )""",
    """CREATE TABLE IF NOT EXISTS story_votes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        voter TEXT NOT NULL,
        branch_id INTEGER NOT NULL,
        created_at TEXT NOT NULL,
        UNIQUE(voter, branch_id)
    )""",
    """CREATE TABLE IF NOT EXISTS arena_battles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        uid INTEGER,
        a_id TEXT NOT NULL,
        b_id TEXT NOT NULL,
        winner TEXT NOT NULL,
        a_name TEXT NOT NULL,
        b_name TEXT NOT NULL,
        created_at TEXT NOT NULL
    )""",
]


BADGES = [
    ("first_veil", "初窥帷幕", "FIRST GLIMPSE", "◈", "首次翻阅一份档案", 5),
    ("reader_10", "博览者", "THE READER", "▤", "阅读十份档案", 15),
    ("reader_50", "百阅成瘾", "INSATIABLE", "▦", "阅读五十份档案", 50),
    ("first_word", "执笔者", "FIRST PEN", "✎", "提交第一份作品", 20),
    ("archivist", "编纂者", "ARCHIVIST", "✒", "提交五份作品", 60),
    ("voice", "发声者", "THE VOICE", "✦", "发表第一条评论", 10),
    ("collector", "收藏家", "COLLECTOR", "❖", "收藏五份档案", 20),
    ("night_owl", "守夜人", "NIGHT WARDEN", "◐", "连续签到七天", 40),
    ("deep_diver", "深潜者", "DEEP DIVER", "⬇", "探索厄瑞波斯层", 15),
    ("mirror_gazer", "凝视者", "THE GAZER", "◎", "探索镜渊", 15),
    ("official", "官方认证", "OFFICIAL", "★", "作品被选为官方档案", 100),
    ("founder", "元老", "FOUNDER", "❖", "平台早期注册者", 30),
]


def init_db():
    conn = get_conn()
    c = conn.cursor()
    for stmt in SCHEMA:
        c.execute(stmt)
    # 迁移：为旧 users 表补充新列
    existing_cols = {r["name"] for r in c.execute("PRAGMA table_info(users)").fetchall()}
    for col, decl in [("xp", "INTEGER NOT NULL DEFAULT 0"), ("bio", "TEXT DEFAULT ''"),
                      ("avatar", "TEXT DEFAULT ''"), ("title", "TEXT DEFAULT '观测员'"),
                      ("last_active", "TEXT"), ("streak", "INTEGER NOT NULL DEFAULT 0"),
                      ("last_checkin", "TEXT")]:
        if col not in existing_cols:
            c.execute(f"ALTER TABLE users ADD COLUMN {col} {decl}")
    # 种子徽章
    for code, cn, en, icon, desc, xp in BADGES:
        c.execute("INSERT OR IGNORE INTO badges(code,name_cn,name_en,icon,desc,xp) VALUES(?,?,?,?,?,?)",
                  (code, cn, en, icon, desc, xp))
    # 演示 API Key
    row = c.execute("SELECT COUNT(*) AS n FROM api_keys").fetchone()
    if row["n"] == 0:
        demo_key = "XV-demo-" + secrets.token_urlsafe(24)
        c.execute("INSERT INTO api_keys(label,key_hash,prefix,scope,created_at,active) VALUES(?,?,?,?,?,1)",
                  ("公开演示只读密钥", hashlib.sha256(demo_key.encode()).hexdigest(), demo_key[:12], "read", datetime.now().isoformat()))
        with open(os.path.join(os.path.dirname(__file__), "..", "data", "DEMO_API_KEY.txt"), "w") as f:
            f.write("玄帷开放 API · 公开演示只读密钥\n" + "=" * 40 + "\n" + demo_key + "\n\n该密钥仅可读取公开档案，不具备写入权限。\n")
    conn.commit()
    conn.close()


def pw_hash(pw): return hashlib.sha256(("xuanveil::" + pw).encode()).hexdigest()


# ---------- 用户 ----------
def create_user(handle, display_name, email, password):
    conn = get_conn(); c = conn.cursor()
    try:
        total = c.execute("SELECT COUNT(*) AS n FROM users").fetchone()["n"]
        title = "元老" if total < 50 else "观测员"
        # 首位注册者自动成为站长(owner)，拥有审核后台与接入向导权限
        role = "owner" if total == 0 else "observer"
        c.execute("INSERT INTO users(handle,display_name,email,pw_hash,created_at,role,title) VALUES(?,?,?,?,?,?,?)",
                  (handle, display_name, email, pw_hash(password), datetime.now().isoformat(), role, title))
        conn.commit(); uid = c.lastrowid
        if total < 50:
            award_badge(uid, "founder")
        conn.close(); return uid, None
    except sqlite3.IntegrityError:
        conn.close(); return None, "该代号已被占用 / handle taken"


def verify_user(handle, password):
    conn = get_conn()
    row = conn.execute("SELECT * FROM users WHERE handle=? OR email=?", (handle, handle)).fetchone()
    conn.close()
    if row and row["pw_hash"] == pw_hash(password):
        return dict(row)
    return None


def get_user(uid):
    conn = get_conn()
    row = conn.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_user_by_handle(handle):
    conn = get_conn()
    row = conn.execute("SELECT * FROM users WHERE handle=?", (handle,)).fetchone()
    conn.close()
    return dict(row) if row else None


def update_user(uid, **fields):
    allowed = {"display_name", "email", "bio", "avatar"}
    sets, params = [], []
    for k, v in fields.items():
        if k in allowed:
            sets.append(f"{k}=?"); params.append(v)
    if not sets: return
    params.append(uid)
    conn = get_conn()
    conn.execute("UPDATE users SET " + ",".join(sets) + " WHERE id=?", params)
    conn.commit(); conn.close()


# ---------- XP / 等级 / 徽章 ----------
LEVELS = [(0, "观测员", "OBSERVER"), (50, "见习编纂", "JUNIOR SCRIBE"), (150, "编纂者", "ARCHIVIST"),
          (350, "高级编纂", "SENIOR ARCHIVIST"), (700, "守帷人", "VEIL WARDEN"),
          (1200, "玄枢使", "XUANSHU ENVOY"), (2000, "帷幕之眼", "EYE OF THE VEIL")]


def level_of(xp):
    lvl, cn, en = 1, "观测员", "OBSERVER"
    for i, (need, c, e) in enumerate(LEVELS, 1):
        if xp >= need: lvl, cn, en = i, c, e
    return lvl, cn, en


def add_xp(uid, amount):
    conn = get_conn()
    conn.execute("UPDATE users SET xp=xp+? WHERE id=?", (amount, uid))
    row = conn.execute("SELECT xp FROM users WHERE id=?", (uid,)).fetchone()
    xp = row["xp"]
    _, cn, _ = level_of(xp)
    conn.execute("UPDATE users SET title=? WHERE id=?", (cn, uid))
    conn.commit(); conn.close()
    return xp


def award_badge(uid, code):
    conn = get_conn(); c = conn.cursor(); ok = False
    try:
        c.execute("INSERT INTO user_badges(uid,code,earned_at) VALUES(?,?,?)", (uid, code, datetime.now().isoformat()))
        b = c.execute("SELECT xp,name_cn FROM badges WHERE code=?", (code,)).fetchone()
        if b:
            c.execute("UPDATE users SET xp=xp+? WHERE id=?", (b["xp"], uid))
            name = b["name_cn"]
        else:
            name = code
        conn.commit(); ok = True
    except sqlite3.IntegrityError:
        conn.commit()
    finally:
        conn.close()
    if ok:
        notify(uid, "badge", f"你获得了徽章：{name}", "/badges")
    return ok


def user_badges(uid):
    conn = get_conn()
    rows = conn.execute("SELECT b.*, ub.earned_at FROM user_badges ub JOIN badges b ON b.code=ub.code WHERE ub.uid=? ORDER BY ub.earned_at DESC", (uid,)).fetchall()
    conn.close(); return [dict(r) for r in rows]


def all_badges():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM badges").fetchall(); conn.close()
    return [dict(r) for r in rows]


def checkin(uid):
    conn = get_conn(); c = conn.cursor()
    today = date.today().isoformat()
    u = c.execute("SELECT last_checkin, streak FROM users WHERE id=?", (uid,)).fetchone()
    if u["last_checkin"] == today:
        conn.close(); return None
    from datetime import timedelta
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    streak = u["streak"] + 1 if u["last_checkin"] == yesterday else 1
    c.execute("UPDATE users SET last_checkin=?, streak=? WHERE id=?", (today, streak, uid))
    c.execute("UPDATE users SET xp=xp+10 WHERE id=?", (uid,))
    conn.commit(); conn.close()
    if streak >= 7: award_badge(uid, "night_owl")
    return streak


# ---------- 作品 ----------
def create_submission(data):
    conn = get_conn(); c = conn.cursor()
    c.execute("""INSERT INTO submissions(uid,author,title_cn,title_en,category,universe,body_cn,body_en,tags,created_at)
                 VALUES(?,?,?,?,?,?,?,?,?,?)""",
              (data.get("uid"), data["author"], data["title_cn"], data.get("title_en", ""),
               data["category"], data["universe"], data["body_cn"], data.get("body_en", ""),
               data.get("tags", ""), datetime.now().isoformat()))
    conn.commit(); sid = c.lastrowid
    uid = data.get("uid")
    conn.close()
    if uid:
        add_xp(uid, 20)
        conn2 = get_conn()
        n = conn2.execute("SELECT COUNT(*) AS n FROM submissions WHERE uid=?", (uid,)).fetchone()["n"]
        conn2.close()
        if n >= 1: award_badge(uid, "first_word")
        if n >= 5: award_badge(uid, "archivist")
    return sid


def list_submissions(status=None, limit=100, only_official=False, uid=None, order="hot"):
    conn = get_conn(); q = "SELECT * FROM submissions"; clauses, params = [], []
    if status: clauses.append("status=?"); params.append(status)
    if only_official: clauses.append("official=1")
    if uid: clauses.append("uid=?"); params.append(uid)
    if clauses: q += " WHERE " + " AND ".join(clauses)
    if order == "new": q += " ORDER BY id DESC"
    elif order == "top": q += " ORDER BY upvotes DESC"
    else: q += " ORDER BY official DESC, upvotes DESC, id DESC"
    q += " LIMIT ?"; params.append(limit)
    rows = conn.execute(q, params).fetchall(); conn.close()
    return [dict(r) for r in rows]


def get_submission(sid):
    conn = get_conn(); c = conn.cursor()
    row = c.execute("SELECT * FROM submissions WHERE id=?", (sid,)).fetchone()
    if row: c.execute("UPDATE submissions SET views=views+1 WHERE id=?", (sid,)); conn.commit()
    conn.close(); return dict(row) if row else None


def toggle_vote(voter, target_type, target_id):
    """去重投票：同一 voter 对同一目标只能投一次，再次调用则撤销。返回 (是否已投, 当前票数)。"""
    conn = get_conn(); c = conn.cursor()
    tid = int(target_id)
    row = c.execute("SELECT 1 FROM votes WHERE voter=? AND target_type=? AND target_id=?",
                    (voter, target_type, tid)).fetchone()
    table = "submissions" if target_type == "submission" else "comments"
    if row:
        c.execute("DELETE FROM votes WHERE voter=? AND target_type=? AND target_id=?", (voter, target_type, tid))
        c.execute(f"UPDATE {table} SET upvotes=MAX(0,upvotes-1) WHERE id=?", (tid,))
        voted = False
    else:
        c.execute("INSERT INTO votes(voter,target_type,target_id,created_at) VALUES(?,?,?,?)",
                  (voter, target_type, tid, datetime.now().isoformat()))
        c.execute(f"UPDATE {table} SET upvotes=upvotes+1 WHERE id=?", (tid,))
        voted = True
    n = c.execute(f"SELECT upvotes FROM {table} WHERE id=?", (tid,)).fetchone()
    count = n["upvotes"] if n else 0
    conn.commit(); conn.close()
    return voted, count


def has_voted(voter, target_type, target_id):
    conn = get_conn()
    row = conn.execute("SELECT 1 FROM votes WHERE voter=? AND target_type=? AND target_id=?",
                       (voter, target_type, int(target_id))).fetchone()
    conn.close()
    return bool(row)


def upvote_submission(sid):
    """保留旧签名兼容调用（不推荐，无去重）。"""
    conn = get_conn(); conn.execute("UPDATE submissions SET upvotes=upvotes+1 WHERE id=?", (sid,)); conn.commit(); conn.close()


def moderate_submission(sid, action):
    conn = get_conn(); c = conn.cursor()
    if action == "approve": c.execute("UPDATE submissions SET status='approved' WHERE id=?", (sid,))
    elif action == "official": c.execute("UPDATE submissions SET status='approved', official=1 WHERE id=?", (sid,))
    elif action == "reject": c.execute("UPDATE submissions SET status='rejected' WHERE id=?", (sid,))
    conn.commit(); conn.close()
    if action == "official":
        row = get_submission(sid)
        if row and row.get("uid"): award_badge(row["uid"], "official"); notify(row["uid"], "official", "你的作品被选为官方档案！", "/community")


def count_comments(uid=None):
    conn = get_conn()
    q = "SELECT COUNT(*) AS n FROM comments" + (" WHERE uid=?" if uid else "")
    n = conn.execute(q, (uid,) if uid else ()).fetchone()["n"]; conn.close(); return n


def upvote_comment(cid):
    conn = get_conn(); conn.execute("UPDATE comments SET upvotes=upvotes+1 WHERE id=?", (cid,)); conn.commit(); conn.close()


# ---------- 收藏 / 关注 ----------
def toggle_favorite(uid, ttype, tid):
    conn = get_conn(); c = conn.cursor()
    row = c.execute("SELECT 1 FROM favorites WHERE uid=? AND target_type=? AND target_id=?", (uid, ttype, str(tid))).fetchone()
    if row:
        c.execute("DELETE FROM favorites WHERE uid=? AND target_type=? AND target_id=?", (uid, ttype, str(tid))); res = False
    else:
        c.execute("INSERT INTO favorites VALUES(?,?,?,?)", (uid, ttype, str(tid), datetime.now().isoformat())); res = True
        n = c.execute("SELECT COUNT(*) AS n FROM favorites WHERE uid=?", (uid,)).fetchone()["n"]
        conn.commit()
        if n >= 5: award_badge(uid, "collector")
    conn.commit(); conn.close(); return res


def is_favorite(uid, ttype, tid):
    if not uid: return False
    conn = get_conn(); row = conn.execute("SELECT 1 FROM favorites WHERE uid=? AND target_type=? AND target_id=?", (uid, ttype, str(tid))).fetchone(); conn.close()
    return bool(row)


def user_favorites(uid):
    conn = get_conn(); rows = conn.execute("SELECT * FROM favorites WHERE uid=? ORDER BY created_at DESC", (uid,)).fetchall(); conn.close()
    return [dict(r) for r in rows]


def toggle_follow(follower, followee):
    if follower == followee: return False
    conn = get_conn(); c = conn.cursor()
    row = c.execute("SELECT 1 FROM follows WHERE follower=? AND followee=?", (follower, followee)).fetchone()
    if row:
        c.execute("DELETE FROM follows WHERE follower=? AND followee=?", (follower, followee)); conn.commit(); conn.close(); return False
    c.execute("INSERT INTO follows VALUES(?,?,?)", (follower, followee, datetime.now().isoformat()))
    notify(followee, "follow", "有一位编纂者开始关注你", f"/u/{get_user(follower)['handle']}")
    conn.commit(); conn.close(); return True


def is_following(follower, followee):
    conn = get_conn(); r = conn.execute("SELECT 1 FROM follows WHERE follower=? AND followee=?", (follower, followee)).fetchone(); conn.close()
    return bool(r)


def following_count(uid):
    conn = get_conn(); n = conn.execute("SELECT COUNT(*) AS n FROM follows WHERE follower=?", (uid,)).fetchone()["n"]
    f = conn.execute("SELECT COUNT(*) AS n FROM follows WHERE followee=?", (uid,)).fetchone()["n"]; conn.close()
    return {"following": n, "followers": f}


# ---------- 评论 ----------
def add_comment(uid, author, target_type, target_id, body, parent_id=0):
    conn = get_conn(); c = conn.cursor()
    c.execute("INSERT INTO comments(uid,author,target_type,target_id,parent_id,body,created_at) VALUES(?,?,?,?,?,?,?)",
              (uid, author, target_type, target_id, parent_id, body, datetime.now().isoformat()))
    conn.commit(); cid = c.lastrowid; conn.close()
    if uid:
        add_xp(uid, 5)
        award_badge(uid, "voice")
    return cid


def list_comments(target_type, target_id, limit=200):
    conn = get_conn()
    rows = conn.execute("SELECT * FROM comments WHERE target_type=? AND target_id=? ORDER BY id DESC LIMIT ?",
                        (target_type, target_id, limit)).fetchall()
    conn.close(); return [dict(r) for r in rows]


def delete_comment(cid, uid, is_admin=False):
    """作者本人或管理员/站长可删除评论。返回是否实际删除。"""
    conn = get_conn(); c = conn.cursor()
    if is_admin:
        cur = c.execute("DELETE FROM comments WHERE id=?", (cid,))
    else:
        cur = c.execute("DELETE FROM comments WHERE id=? AND uid=?", (cid, uid))
    deleted = cur.rowcount > 0
    if deleted:
        c.execute("DELETE FROM votes WHERE target_type='comment' AND target_id=?", (cid,))
    conn.commit(); conn.close()
    return deleted


# ---------- 通知 ----------
def notify(uid, kind, text, link=""):
    conn = get_conn()
    conn.execute("INSERT INTO notifications(uid,kind,text,link,created_at) VALUES(?,?,?,?,?)",
                 (uid, kind, text, link, datetime.now().isoformat()))
    conn.commit(); conn.close()


def list_notifications(uid, limit=50):
    conn = get_conn()
    rows = conn.execute("SELECT * FROM notifications WHERE uid=? ORDER BY id DESC LIMIT ?", (uid, limit)).fetchall()
    conn.close(); return [dict(r) for r in rows]


def mark_notifications_read(uid):
    conn = get_conn(); conn.execute("UPDATE notifications SET read=1 WHERE uid=?", (uid,)); conn.commit(); conn.close()


def unread_count(uid):
    conn = get_conn(); n = conn.execute("SELECT COUNT(*) AS n FROM notifications WHERE uid=? AND read=0", (uid,)).fetchone()["n"]; conn.close()
    return n


# ---------- 通用 ----------
def log_event(kind, detail):
    conn = get_conn()
    conn.execute("INSERT INTO events_log(kind,detail,created_at) VALUES(?,?,?)", (kind, detail, datetime.now().isoformat()))
    conn.commit(); conn.close()


def check_api_key(raw_key):
    if not raw_key: return None
    conn = get_conn(); kh = hashlib.sha256(raw_key.encode()).hexdigest()
    row = conn.execute("SELECT * FROM api_keys WHERE key_hash=? AND active=1", (kh,)).fetchone(); conn.close()
    return dict(row) if row else None


def stats():
    conn = get_conn()
    def n(q): return conn.execute(q).fetchone()[0]
    out = {"submissions": n("SELECT COUNT(*) FROM submissions"), "users": n("SELECT COUNT(*) FROM users"),
           "official": n("SELECT COUNT(*) FROM submissions WHERE official=1"), "comments": n("SELECT COUNT(*) FROM comments"),
           "notifications": n("SELECT COUNT(*) FROM notifications")}
    conn.close(); return out


def leaderboard(limit=20):
    conn = get_conn()
    rows = conn.execute("SELECT id,handle,display_name,title,xp,avatar FROM users ORDER BY xp DESC LIMIT ?", (limit,)).fetchall()
    conn.close()
    out = []
    for i, r in enumerate(rows, 1):
        d = dict(r); d["rank"] = i; d["level"] = level_of(d["xp"])[0]; out.append(d)
    return out


# ---------- 对辩庭投票 ----------
def cast_duel_vote(voter, topic, stance):
    """一题一票，可改票。返回 (是否成功, 当前计票 dict)。"""
    if stance not in ("contain", "open"):
        return False, duel_tally(topic)
    conn = get_conn(); c = conn.cursor()
    c.execute("DELETE FROM duel_votes WHERE voter=? AND topic=?", (voter, topic))
    c.execute("INSERT INTO duel_votes(voter,topic,stance,created_at) VALUES(?,?,?,?)",
              (voter, topic, stance, datetime.now().isoformat()))
    conn.commit(); conn.close()
    return True, duel_tally(topic)


def duel_tally(topic):
    conn = get_conn()
    rows = conn.execute("SELECT stance,COUNT(*) n FROM duel_votes WHERE topic=? GROUP BY stance", (topic,)).fetchall()
    conn.close()
    t = {"contain": 0, "open": 0}
    for r in rows:
        t[r["stance"]] = r["n"]
    return t


def my_duel_vote(voter, topic):
    conn = get_conn()
    r = conn.execute("SELECT stance FROM duel_votes WHERE voter=? AND topic=?", (voter, topic)).fetchone()
    conn.close()
    return r["stance"] if r else None


# ---------- 剧情共创 ----------
def add_story_branch(uid, author, line_id, parent_id, title, body):
    conn = get_conn()
    conn.execute("INSERT INTO story_branches(uid,author,line_id,parent_id,title,body,status,created_at) VALUES(?,?,?,?,?,?,?,?)",
                 (uid, author, line_id, parent_id, title, body, "pending", datetime.now().isoformat()))
    conn.commit(); bid = conn.execute("SELECT last_insert_rowid()").fetchone()[0]; conn.close()
    return bid


def list_story_branches(line_id=None, status="approved", limit=100):
    conn = get_conn()
    sql = "SELECT * FROM story_branches WHERE 1=1"
    args = []
    if status:
        sql += " AND status=?"; args.append(status)
    if line_id:
        sql += " AND line_id=?"; args.append(line_id)
    sql += " ORDER BY upvotes DESC,id DESC LIMIT ?"; args.append(limit)
    rows = conn.execute(sql, args).fetchall(); conn.close()
    return [dict(r) for r in rows]


def toggle_story_vote(voter, branch_id):
    conn = get_conn(); c = conn.cursor()
    exists = c.execute("SELECT 1 FROM story_votes WHERE voter=? AND branch_id=?", (voter, branch_id)).fetchone()
    if exists:
        c.execute("DELETE FROM story_votes WHERE voter=? AND branch_id=?", (voter, branch_id))
        c.execute("UPDATE story_branches SET upvotes=MAX(0,upvotes-1) WHERE id=?", (branch_id,))
        res = False
    else:
        c.execute("INSERT INTO story_votes(voter,branch_id,created_at) VALUES(?,?,?)",
                  (voter, branch_id, datetime.now().isoformat()))
        c.execute("UPDATE story_branches SET upvotes=upvotes+1 WHERE id=?", (branch_id,))
        res = True
    n = c.execute("SELECT upvotes FROM story_branches WHERE id=?", (branch_id,)).fetchone()
    conn.commit(); conn.close()
    return res, (n["upvotes"] if n else 0)


# ---------- 对战记录 ----------
def record_battle(uid, a, b, winner):
    conn = get_conn()
    conn.execute("INSERT INTO arena_battles(uid,a_id,b_id,winner,a_name,b_name,created_at) VALUES(?,?,?,?,?,?,?)",
                 (uid, a.get("id", ""), b.get("id", ""), winner,
                  a.get("name", ""), b.get("name", ""), datetime.now().isoformat()))
    conn.commit(); conn.close()


def battle_leaderboard(limit=20):
    conn = get_conn()
    rows = conn.execute("""SELECT winner AS name,COUNT(*) wins FROM arena_battles
                           GROUP BY winner ORDER BY wins DESC LIMIT ?""", (limit,)).fetchall()
    conn.close(); return [dict(r) for r in rows]


if __name__ == "__main__":
    init_db(); print("DB initialized at", DB_PATH)
