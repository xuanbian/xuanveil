# -*- coding: utf-8 -*-
"""
玄帷 · 社交 / 游戏化 / 发现 / 管理 / 开放数据 路由集合
作为独立 APIRouter 挂到主 app，避免 main.py 过度膨胀。
"""
import html
import json
import random
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response

from . import content as C
from . import database as D
from . import auth as AUTH

router = APIRouter()

TEMPLATES = None  # 由 main 注入


def bind_templates(t):
    global TEMPLATES
    TEMPLATES = t


def _export_user():
    """静态导出用的 mock 用户（前端 JS 会用真实 localStorage 用户覆盖）。"""
    return {"id": -1, "handle": "玄编", "display_name": "玄编", "xp": 0,
            "role": "member", "level": 1, "unread": 0, "bio": ""}


def ctx(request, **kw):
    cu = AUTH.current_user(request)
    if cu and cu.get("uid") == -1:
        user = _export_user()
    else:
        user = D.get_user(cu["uid"]) if cu else None
    if user and user.get("id") != -1:
        user["level"] = D.level_of(user["xp"])[0]
        user["unread"] = D.unread_count(user["id"])
    base = dict(request=request, site=C.SITE, universes=C.UNIVERSES,
                bulletins=C.BULLETINS, stats=D.stats(), year=datetime.now().year,
                current_user=user)
    base.update(kw)
    return base


def need_user(request):
    cu = AUTH.current_user(request)
    if not cu:
        return None
    if cu.get("uid") == -1:
        return _export_user()
    return D.get_user(cu["uid"])


def jok(data, **kw):
    return JSONResponse({"ok": True, "data": data, "ts": datetime.now().isoformat(), **kw})


# =====================================================================
# 认证：注册 / 登录 / 登出
# =====================================================================
@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request, err: Optional[str] = None):
    return TEMPLATES.TemplateResponse("login.html", ctx(request, err=err, title_cn="登录", title_en="LOG IN"))


@router.post("/login")
async def login_post(request: Request, handle: str = Form(...), password: str = Form(...)):
    user = D.verify_user(handle, password)
    if not user:
        return RedirectResponse("/login?err=代号或密码错误", status_code=303)
    resp = RedirectResponse("/", status_code=303)
    AUTH.set_cookie(resp, user["id"], user["handle"])
    return resp


@router.get("/register", response_class=HTMLResponse)
async def register_page(request: Request, err: Optional[str] = None):
    return TEMPLATES.TemplateResponse("register.html", ctx(request, err=err, title_cn="注册", title_en="JOIN THE VEIL"))


@router.post("/register")
async def register_post(request: Request, handle: str = Form(...), display_name: str = Form(...),
                        email: str = Form(""), password: str = Form(...)):
    handle = "".join(ch for ch in handle.strip() if ch.isalnum() or ch in "_-").lower()
    if len(handle) < 2 or len(password) < 4:
        return RedirectResponse("/register?err=代号至少2字符，密码至少4位", status_code=303)
    uid, err = D.create_user(handle, html.escape(display_name.strip())[:40], html.escape(email.strip())[:80], password)
    if err:
        return RedirectResponse("/register?err=" + err, status_code=303)
    resp = RedirectResponse("/", status_code=303)
    AUTH.set_cookie(resp, uid, handle)
    return resp


@router.get("/logout")
async def logout():
    return AUTH.clear_cookie(RedirectResponse("/", status_code=303))


# =====================================================================
# 个人主页 / 用户
# =====================================================================
@router.get("/u", response_class=HTMLResponse)
async def profile_index(request: Request):
    """用户主页前端渲染壳（静态站由 _redirects 把 /u/* 重写到此）。"""
    return TEMPLATES.TemplateResponse("profile.html", ctx(request, title_cn="编纂者档案", title_en="PROFILE"))


@router.get("/u/{handle}", response_class=HTMLResponse)
async def profile(request: Request, handle: str):
    u = D.get_user_by_handle(handle)
    if not u:
        return TEMPLATES.TemplateResponse("404.html", ctx(request), status_code=404)
    lvl, cn, en = D.level_of(u["xp"])
    badges = D.user_badges(u["id"])
    subs = D.list_submissions(uid=u["id"], limit=30)
    follow = D.following_count(u["id"])
    viewer = need_user(request)
    is_following = D.is_following(viewer["id"], u["id"]) if viewer else False
    return TEMPLATES.TemplateResponse("profile.html", ctx(
        request, profile=u, level=lvl, level_cn=cn, level_en=en, badges=badges,
        submissions=subs, follow=follow, is_following=is_following,
        title_cn=u["display_name"], title_en="PROFILE"))


@router.post("/api/profile/update")
async def api_profile_update(request: Request):
    u = need_user(request)
    if not u: return JSONResponse({"ok": False, "error": "未登录"}, status_code=401)
    b = await request.json()
    D.update_user(u["id"], display_name=html.escape(str(b.get("display_name", "")))[:40],
                  bio=html.escape(str(b.get("bio", "")))[:300])
    return jok({"updated": True})


@router.get("/leaderboard", response_class=HTMLResponse)
async def leaderboard_page(request: Request):
    board = D.leaderboard(50)
    return TEMPLATES.TemplateResponse("leaderboard.html", ctx(request, board=board, title_cn="编纂者排行", title_en="LEADERBOARD"))


@router.get("/badges", response_class=HTMLResponse)
async def badges_page(request: Request):
    all_b = D.all_badges()
    mine = set()
    u = need_user(request)
    if u: mine = {b["code"] for b in D.user_badges(u["id"])}
    return TEMPLATES.TemplateResponse("badges.html", ctx(request, badges=all_b, mine=mine, title_cn="徽章", title_en="BADGES"))


@router.post("/api/checkin")
async def api_checkin(request: Request):
    u = need_user(request)
    if not u: return JSONResponse({"ok": False, "error": "未登录"}, status_code=401)
    streak = D.checkin(u["id"])
    if streak is None:
        return JSONResponse({"ok": False, "error": "今日已签到"}, status_code=400)
    return jok({"streak": streak, "xp": D.get_user(u["id"])["xp"]})


@router.post("/api/follow/{uid}")
async def api_follow(uid: int, request: Request):
    u = need_user(request)
    if not u: return JSONResponse({"ok": False, "error": "未登录"}, status_code=401)
    res = D.toggle_follow(u["id"], uid)
    return jok({"following": res})


# =====================================================================
# 评论系统
# =====================================================================
@router.post("/api/comment")
async def api_comment(request: Request):
    u = need_user(request)
    if not u: return JSONResponse({"ok": False, "error": "请先登录"}, status_code=401)
    b = await request.json()
    body = html.escape(str(b.get("body", ""))).strip()
    ttype = str(b.get("target_type", "anomaly"))[:20]
    tid = str(b.get("target_id", ""))[:40]
    parent = int(b.get("parent_id", 0) or 0)
    if len(body) < 2: return JSONResponse({"ok": False, "error": "评论过短"}, status_code=400)
    cid = D.add_comment(u["id"], u["display_name"], ttype, tid, body, parent)
    D.log_event("comment", f"by {u['handle']} on {ttype}:{tid}")
    return jok({"id": cid, "author": u["display_name"], "body": body, "created_at": datetime.now().isoformat()})


@router.get("/api/comments/{ttype}/{tid}")
async def api_comments(ttype: str, tid: str):
    return jok(D.list_comments(ttype, tid))


@router.post("/api/comment/upvote/{cid}")
async def api_comment_upvote(cid: int, request: Request):
    # 去重：登录按 uid、游客按 IP
    u = need_user(request)
    voter = f"uid:{u['id']}" if u else f"ip:{request.client.host if request.client else 'unknown'}"
    voted, count = D.toggle_vote(voter, "comment", cid)
    return jok({"voted": voted, "count": count})


@router.post("/api/comment/delete/{cid}")
async def api_comment_delete(cid: int, request: Request):
    u = need_user(request)
    if not u: return JSONResponse({"ok": False, "error": "未登录"}, status_code=401)
    is_admin = u.get("role") in ("admin", "owner")
    deleted = D.delete_comment(cid, u["id"], is_admin=is_admin)
    if not deleted: return JSONResponse({"ok": False, "error": "无权删除或评论不存在"}, status_code=403)
    return jok({"deleted": True})


# =====================================================================
# 收藏 / 通知
# =====================================================================
@router.post("/api/favorite")
async def api_favorite(request: Request):
    u = need_user(request)
    if not u: return JSONResponse({"ok": False, "error": "请先登录"}, status_code=401)
    b = await request.json()
    res = D.toggle_favorite(u["id"], str(b.get("target_type", "anomaly")), str(b.get("target_id", "")))
    return jok({"favorited": res})


@router.get("/favorites", response_class=HTMLResponse)
async def favorites_page(request: Request):
    u = need_user(request)
    if not u: return RedirectResponse("/login", status_code=303)
    favs = D.user_favorites(u["id"])
    entries = []
    for f in favs:
        item = next((x for x in C.all_entries() if x["id"] == f["target_id"]), None)
        if item: entries.append(item)
    return TEMPLATES.TemplateResponse("favorites.html", ctx(request, entries=entries, title_cn="我的收藏", title_en="FAVORITES"))


@router.get("/notifications", response_class=HTMLResponse)
async def notifications_page(request: Request):
    u = need_user(request)
    if not u: return RedirectResponse("/login", status_code=303)
    notes = D.list_notifications(u["id"])
    D.mark_notifications_read(u["id"])
    return TEMPLATES.TemplateResponse("notifications.html", ctx(request, notes=notes, title_cn="通知", title_en="NOTIFICATIONS"))


@router.get("/api/notifications")
async def api_notifications(request: Request):
    u = need_user(request)
    if not u: return JSONResponse({"ok": False, "error": "未登录"}, status_code=401)
    return jok(D.list_notifications(u["id"]))


# =====================================================================
# 发现：搜索 / 标签 / 图谱 / 时间线 / 每日 / 随机
# =====================================================================
@router.get("/search", response_class=HTMLResponse)
async def search_page(request: Request, q: str = ""):
    ql = q.lower(); results = []
    if ql:
        for x in C.all_entries():
            blob = " ".join(str(v) for v in x.values() if isinstance(v, (str, int, list))).lower()
            if ql in blob: results.append(x)
    return TEMPLATES.TemplateResponse("search.html", ctx(request, q=q, results=results, title_cn="搜索", title_en="SEARCH"))


@router.get("/tags", response_class=HTMLResponse)
async def tags_page(request: Request):
    from collections import Counter
    counter = Counter()
    for x in C.all_entries():
        for t in x.get("tags", []): counter[t] += 1
    return TEMPLATES.TemplateResponse("tags.html", ctx(request, tags=counter.most_common(), title_cn="标签云", title_en="TAGS"))


@router.get("/graph", response_class=HTMLResponse)
async def graph_page(request: Request):
    # 构建图谱数据：为保证力导向布局流畅，采用「手工条目全量 + 深潜条目分层抽样」，
    # 节点上限约 130，避免 O(N²) 斥力计算在 1700+ 节点时卡死浏览器。
    all_entries = C.all_entries()
    def _is_deep(e):
        i = str(e.get("id", ""))
        return len(i) >= 5 and i[0] in "XEAMB" and i[1] == "-" and i[2] == "1"
    hand = [e for e in all_entries if not _is_deep(e)]
    deep = [e for e in all_entries if _is_deep(e)]
    step = max(1, len(deep) // 90)
    entries = hand + deep[::step][:90]
    nodes = [{"id": e["id"], "name": e.get("name_cn", ""), "group": e.get("universe", "unknown"),
              "category": e.get("category", ""), "size": 8 + min(len(e.get("tags", [])), 6) * 2} for e in entries]
    links = []
    for e in entries:
        for t in e.get("tags", [])[:4]:
            tid = "tag:" + t
            if not any(n["id"] == tid for n in nodes):
                nodes.append({"id": tid, "name": t, "group": "tag", "category": "tag", "size": 6})
            links.append({"source": e["id"], "target": tid})
    return TEMPLATES.TemplateResponse("graph.html", ctx(request, nodes=nodes, links=links, title_cn="关系图谱", title_en="KNOWLEDGE GRAPH"))


@router.get("/timeline", response_class=HTMLResponse)
async def timeline_page(request: Request):
    items = []
    for e in C.EVENTS:
        items.append({"date": e.get("date", ""), "title": e.get("name_cn", ""), "en": e.get("name_en", ""),
                      "body": e.get("summary_cn", ""), "universe": e.get("universe", ""), "status": e.get("status", "")})
    items.sort(key=lambda x: x["date"])
    return TEMPLATES.TemplateResponse("timeline.html", ctx(request, items=items, title_cn="编年时间线", title_en="TIMELINE"))


@router.get("/daily", response_class=HTMLResponse)
async def daily_page(request: Request):
    entries = C.all_entries()
    idx = datetime.now().timetuple().tm_yday % len(entries)
    daily = entries[idx]
    return TEMPLATES.TemplateResponse("daily.html", ctx(request, daily=daily, idx=idx, title_cn="每日档案", title_en="DAILY FILE"))


@router.get("/explore", response_class=HTMLResponse)
async def explore_page(request: Request):
    return TEMPLATES.TemplateResponse("explore.html", ctx(request, title_cn="随机探索", title_en="EXPLORE"))


# =====================================================================
# 管理后台
# =====================================================================
@router.get("/admin", response_class=HTMLResponse)
async def admin_page(request: Request):
    u = need_user(request)
    if not u or u["role"] not in ("admin", "owner"):
        return TEMPLATES.TemplateResponse("403.html", ctx(request), status_code=403)
    pending = D.list_submissions(status="pending", limit=100)
    return TEMPLATES.TemplateResponse("admin.html", ctx(request, pending=pending, title_cn="管理后台", title_en="ADMIN"))


@router.post("/api/admin/moderate/{sid}/{action}")
async def api_moderate(sid: int, action: str, request: Request):
    u = need_user(request)
    if not u or u["role"] not in ("admin", "owner"):
        return JSONResponse({"ok": False, "error": "无权操作"}, status_code=403)
    if action not in ("approve", "reject", "official"):
        return JSONResponse({"ok": False, "error": "无效操作"}, status_code=400)
    if action == "official":
        conn = D.get_conn(); conn.execute("UPDATE submissions SET official=1, status='approved' WHERE id=?", (sid,)); conn.commit(); conn.close()
    else:
        D.moderate_submission(sid, "approve" if action == "approve" else "reject")
    return jok({"done": True, "action": action})


@router.get("/api/admin/logs")
async def api_logs(request: Request):
    u = need_user(request)
    if not u or u["role"] not in ("admin", "owner"):
        return JSONResponse({"ok": False, "error": "无权"}, status_code=403)
    conn = D.get_conn(); rows = conn.execute("SELECT * FROM events_log ORDER BY id DESC LIMIT 100").fetchall(); conn.close()
    return jok([dict(r) for r in rows])


# =====================================================================
# 开放数据：RSS / Atom / JSON Feed / 导出 / Webhook
# =====================================================================
@router.get("/feed.xml", response_class=Response)
async def rss_feed(request: Request):
    base = str(request.base_url).rstrip("/")
    entries = C.ANOMALIES[:20]
    items = "".join(
        f"<item><title>{html.escape(e['name_cn'])} / {html.escape(e['name_en'])}</title>"
        f"<link>{base}/archive/{e['id']}</link><guid>{base}/archive/{e['id']}</guid>"
        f"<description>{html.escape(e['summary_cn'])}</description></item>" for e in entries)
    xml = f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel>' \
          f'<title>玄帷 THE XUAN VEIL</title><link>{base}</link>' \
          f'<description>开放异常档案库 · 记录，是唯一的收容。</description>{items}</channel></rss>'
    return Response(xml, media_type="application/rss+xml")


@router.get("/atom.xml", response_class=Response)
async def atom_feed(request: Request):
    base = str(request.base_url).rstrip("/")
    entries = C.ANOMALIES[:20]
    now = datetime.now().isoformat()
    es = "".join(
        f'<entry><title>{html.escape(e["name_cn"])}</title><id>{base}/archive/{e["id"]}</id>'
        f'<link href="{base}/archive/{e["id"]}"/><updated>{now}</updated>'
        f'<summary>{html.escape(e["summary_cn"])}</summary></entry>' for e in entries)
    xml = f'<?xml version="1.0" encoding="UTF-8"?><feed xmlns="http://www.w3.org/2005/Atom">' \
          f'<title>玄帷 THE XUAN VEIL</title><id>{base}</id><updated>{now}</updated>{es}</feed>'
    return Response(xml, media_type="application/atom+xml")


@router.get("/feed.json", response_class=Response)
async def json_feed(request: Request):
    base = str(request.base_url).rstrip("/")
    items = [{"id": e["id"], "title": e["name_cn"], "url": f"{base}/archive/{e['id']}",
              "summary": e.get("summary_cn", ""), "tags": e.get("tags", [])} for e in C.ANOMALIES[:20]]
    return JSONResponse({"version": "https://jsonfeed.org/version/1.1", "title": "玄帷 THE XUAN VEIL",
                         "home_page_url": base, "items": items})


@router.get("/api/export")
async def api_export(kind: str = "entries"):
    if kind == "entries": return jok(C.all_entries())
    if kind == "universes": return jok(C.UNIVERSES)
    if kind == "lore": return jok(C.LORE_CHAPTERS)
    return JSONResponse({"ok": False, "error": "unknown kind"}, status_code=400)


@router.get("/api/webhooks")
async def api_webhooks_list(request: Request):
    u = need_user(request)
    if not u or u["role"] not in ("admin", "owner"):
        return JSONResponse({"ok": False, "error": "无权"}, status_code=403)
    return jok({"note": "Webhook 出站事件将在管理后台配置（企业微信/钉钉/自定义 URL）", "events": ["submission.new", "comment.new", "badge.earned", "submission.official"]})


# =====================================================================
# 首页动态：最新社群档案（供首页展示）
# =====================================================================
@router.get("/api/activity")
async def api_activity():
    return jok({"recent_submissions": D.list_submissions(status="approved", limit=5),
                "top_contributors": D.leaderboard(5),
                "stats": D.stats()})
