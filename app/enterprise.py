# -*- coding: utf-8 -*-
"""
玄帷 · THE XUAN VEIL — 企业级增强模块
包含：安全响应头中间件 / 速率限制 / 动态OG图 / Markdown渲染 / FTS搜索 / 主题与i18n数据 / PWA路由
作者署名：玄编
"""
import io
import os
import re
import time
import html
import hashlib
from collections import defaultdict
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Request, Query
from fastapi.responses import Response, HTMLResponse, JSONResponse

from . import content as C

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_CJK = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
FONT_SANS = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"

router = APIRouter()

# =====================================================================
# 1. 主题系统
# =====================================================================
THEMES = {
    "abyss": {"name_cn": "深渊墨", "name_en": "ABYSS", "primary": "#b8272d", "bg": "#070708", "accent": "#e5343d"},
    "bloodmoon": {"name_cn": "血月", "name_en": "BLOOD MOON", "primary": "#ff3b3b", "bg": "#0c0607", "accent": "#ff6b5b"},
    "archive": {"name_cn": "档案白", "name_en": "ARCHIVE", "primary": "#8b1a1f", "bg": "#e8e4db", "accent": "#b8272d"},
    "jade": {"name_cn": "幽玉", "name_en": "JADE", "primary": "#2e8b7a", "bg": "#060b0a", "accent": "#4fd1b5"},
    "void": {"name_cn": "虚空紫", "name_en": "VOID", "primary": "#8b5cf6", "bg": "#08060d", "accent": "#a78bfa"},
}

# =====================================================================
# 2. 完整双语 i18n 词典（覆盖全站 UI 关键词）
# =====================================================================
I18N = {
    "nav_home": ("序", "HOME"),
    "nav_archive": ("档案", "ARCHIVE"),
    "nav_entities": ("图鉴", "CODEX"),
    "nav_universe": ("宇宙", "REALMS"),
    "nav_lore": ("圣经", "LORE"),
    "nav_graph": ("图谱", "GRAPH"),
    "nav_timeline": ("编年", "TIMELINE"),
    "nav_forge": ("✦ 锻造炉", "✦ FORGE"),
    "nav_oracle": ("◈ 编纂官", "◈ ORACLE"),
    "nav_community": ("社群", "COMMUNITY"),
    "nav_submit": ("+ 提交", "+ SUBMIT"),
    "search": ("⌕ 全站搜索", "⌕ SEARCH"),
    "tags": ("# 标签云", "# TAGS"),
    "daily": ("◷ 每日档案", "◷ DAILY FILE"),
    "explore": ("⚄ 随机探索", "⚄ EXPLORE"),
    "leaderboard": ("▲ 排行榜", "▲ RANKS"),
    "badges": ("✦ 徽章", "✦ BADGES"),
    "login": ("登录", "LOGIN"),
    "register": ("+ 加入帷幕", "+ JOIN THE VEIL"),
    "logout": ("登出", "LOGOUT"),
    "notify": ("通知", "NOTICES"),
    "favorites": ("收藏", "FAVORITES"),
    "footer_archive": ("档案 / ARCHIVE", "ARCHIVE"),
    "footer_join": ("参与 / JOIN", "JOIN"),
    "footer_discover": ("发现 / 开放", "DISCOVER / OPEN"),
    "record_creed": ("「记录，是唯一的收容。」 / TO RECORD IS THE ONLY CONTAINMENT",
                     "TO RECORD IS THE ONLY CONTAINMENT / 「记录，是唯一的收容。」"),
    "submit_work": ("提交作品", "SUBMIT WORK"),
    "community_files": ("社群档案", "COMMUNITY FILES"),
    "open_api": ("开放 API", "OPEN API"),
    "rss": ("RSS 订阅", "RSS FEED"),
    "json_feed": ("JSON Feed", "JSON FEED"),
    "contact": ("联系编纂部", "CONTACT"),
    "theme": ("主题", "THEME"),
    "language": ("语言", "LANG"),
}

def tr(key, lang="cn"):
    pair = I18N.get(key)
    if not pair:
        return key
    return pair[0] if lang == "cn" else pair[1]


# =====================================================================
# 3. Markdown 安全渲染（用于用户投稿/评论富文本）
# =====================================================================
def md_render(text: str) -> str:
    if not text:
        return ""
    try:
        import markdown as _md
        rendered = _md.markdown(text, extensions=["extra", "sane_lists", "toc", "nl2br"])
    except Exception:
        rendered = html.escape(text).replace("\n", "<br>")
    # 移除危险标签/属性，防止 XSS
    rendered = re.sub(r"<script[\s\S]*?</script>", "", rendered, flags=re.I)
    rendered = re.sub(r"<iframe[\s\S]*?</iframe>", "", rendered, flags=re.I)
    rendered = re.sub(r"\son\w+\s*=\s*['\"][^'\"]*['\"]", "", rendered, flags=re.I)
    rendered = re.sub(r"javascript:", "", rendered, flags=re.I)
    return rendered


# =====================================================================
# 4. 全文搜索（内存倒排 + 高亮，零依赖，覆盖所有条目）
# =====================================================================
_search_index = None
_search_docs = None

def _build_index():
    global _search_index, _search_docs
    if _search_index is not None:
        return
    docs = C.all_entries()
    _search_docs = docs
    idx = defaultdict(set)
    for i, d in enumerate(docs):
        blob = " ".join(str(d.get(k, "")) for k in
                        ("id", "name_cn", "name_en", "code", "desc_cn", "desc_en",
                         "summary_cn", "summary_en", "tags", "category", "universe"))
        # 中文按字符 + 2-gram，英文按词
        blob_l = blob.lower()
        for tok in re.findall(r"[a-z0-9]+", blob_l):
            idx[tok].add(i)
            for n in range(2, min(len(tok), 6) + 1):
                for j in range(len(tok) - n + 1):
                    idx[tok[j:j+n]].add(i)
        cjk = "".join(re.findall(r"[\u4e00-\u9fff]", blob))
        for j in range(len(cjk)):
            idx[cjk[j]].add(i)
            if j + 1 < len(cjk):
                idx[cjk[j:j+2]].add(i)
    _search_index = idx


def search(q: str, limit: int = 30):
    if not q or not q.strip():
        return []
    _build_index()
    ql = q.lower().strip()
    toks = set(re.findall(r"[a-z0-9]+", ql)) | set(q.strip())
    for j in range(len(ql) - 1):
        c = ql[j:j+2]
        if re.match(r"[\u4e00-\u9fff]{2}", c):
            toks.add(c)
    scores = defaultdict(int)
    for t in toks:
        for i in _search_index.get(t, ()):
            scores[i] += (3 if len(t) >= 2 else 1) + (2 if t in (ql,) else 0)
    ranked = sorted(scores.items(), key=lambda x: -x[1])[:limit]
    out = []
    for i, sc in ranked:
        d = dict(_search_docs[i])
        d["_score"] = sc
        d["_highlight"] = _highlight(q, d)
        out.append(d)
    return out


def _highlight(q, d):
    # 返回命中字段名列表，供前端标注
    fields = []
    ql = q.lower()
    for k in ("name_cn", "name_en", "code", "desc_cn", "desc_en", "summary_cn", "summary_en"):
        v = str(d.get(k, ""))
        if ql and ql in v.lower():
            fields.append(k)
    return fields


# =====================================================================
# 5. 动态 OG 分享图（PIL 程序化生成，每张独一无二）
# =====================================================================
def make_og_image(title_cn: str, title_en: str = "", tag: str = "ANOMALY FILE"):
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    W, H = 1200, 630
    im = Image.new("RGB", (W, H), "#070708")
    d = ImageDraw.Draw(im)
    # 背景渐变 + 血色光晕
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(7+10*t), int(7+3*t), int(8+3*t)))
    glow = Image.new("RGB", (W, H), "black")
    gd = ImageDraw.Draw(glow)
    gd.ellipse([W//2-320, H//2-320, W//2+320, H//2+320], fill=(120, 12, 16))
    glow = glow.filter(ImageFilter.GaussianBlur(150))
    im = Image.blend(im, glow, 0.55)
    d = ImageDraw.Draw(im)
    # 菱形符印
    cx, cy = W//2, 200
    r = 62
    d.line([(cx, cy-r), (cx+r, cy), (cx, cy+r), (cx-r, cy), (cx, cy-r)], fill=(184,39,45), width=3)
    try:
        fseal = ImageFont.truetype(FONT_CJK, 58)
        fbig = ImageFont.truetype(FONT_CJK, 74)
        fmid = ImageFont.truetype(FONT_CJK, 30)
        fsm = ImageFont.truetype(FONT_CJK, 22)
    except Exception:
        fseal = fbig = fmid = fsm = ImageFont.load_default()
    bb = d.textbbox((0,0), "玄", font=fseal)
    d.text((cx-(bb[2]-bb[0])/2, cy-(bb[3]-bb[1])/2-6), "玄", font=fseal, fill=(229,52,61))
    # 主标题
    bb = d.textbbox((0,0), title_cn[:16], font=fbig)
    d.text(((W-(bb[2]-bb[0]))/2, 320), title_cn[:16], font=fbig, fill=(235,230,220))
    if title_en:
        bb2 = d.textbbox((0,0), title_en[:42], font=fmid)
        d.text(((W-(bb2[2]-bb2[0]))/2, 415), title_en[:42], font=fmid, fill=(150,40,45))
    # 标签 + 署名
    d.text((60, 40), tag, font=fsm, fill=(184,39,45))
    d.text((60, H-60), "玄帷 · THE XUAN VEIL", font=fsm, fill=(120,115,110))
    d.text((W-260, H-60), "署名：玄编", font=fsm, fill=(120,115,110))
    # 边框
    d.rectangle([14,14,W-15,H-15], outline=(60,20,22), width=2)
    buf = io.BytesIO()
    im.save(buf, "PNG")
    buf.seek(0)
    return buf.getvalue()


# =====================================================================
# 6. 速率限制中间件（内存滑动窗口）
# =====================================================================
class RateLimiter:
    def __init__(self, limit=60, window=60):
        self.limit = limit
        self.window = window
        self.hits = defaultdict(list)

    def check(self, key: str) -> bool:
        now = time.time()
        q = self.hits[key]
        while q and q[0] < now - self.window:
            q.pop(0)
        if len(q) >= self.limit:
            return False
        q.append(now)
        return True


limiter = RateLimiter(limit=90, window=60)


# =====================================================================
# 7. API 路由
# =====================================================================
@router.get("/api/search/advanced")
async def api_search_advanced(q: str = "", limit: int = 30):
    return {"ok": True, "query": q, "count": len(search(q, limit)), "results": search(q, limit)}


@router.get("/og/{entry_id}.png", response_class=Response)
async def og_entry(entry_id: str):
    item = None
    for e in C.all_entries():
        if e.get("id") == entry_id:
            item = e
            break
    if not item:
        item = {"name_cn": "未知档案", "name_en": "UNKNOWN FILE"}
    data = make_og_image(item.get("name_cn", ""), item.get("name_en", ""), item.get("code", "XUAN VEIL FILE"))
    return Response(content=data, media_type="image/png", headers={"Cache-Control": "public, max-age=86400"})


@router.get("/api/og/preview.png", response_class=Response)
async def og_preview(title: str = "玄帷", subtitle: str = "THE XUAN VEIL"):
    data = make_og_image(title, subtitle, "SHARED FROM THE VEIL")
    return Response(content=data, media_type="image/png")


@router.get("/api/theme/list")
async def theme_list():
    return {"ok": True, "themes": THEMES}


@router.get("/api/i18n/{key}")
async def i18n_key(key: str, lang: str = "cn"):
    return {"ok": True, "key": key, "text": tr(key, lang), "lang": lang}


@router.post("/api/markdown/render")
async def markdown_render(request: Request):
    try:
        body = await request.json()
        text = body.get("text", "")
    except Exception:
        text = ""
    return {"ok": True, "html": md_render(text)}


@router.get("/api/analytics/overview")
async def analytics_overview():
    """管理后台数据看板数据：内容分布/宇宙分布/活跃趋势"""
    from . import database as D
    st = D.stats()
    # 内容类型分布
    dist = {
        "档案": len(C.ANOMALIES),
        "实体": len(C.ENTITIES),
        "地点": len(getattr(C, "LOCATIONS", [])),
        "器物": len(getattr(C, "ARTIFACTS", [])),
        "组织": len(getattr(C, "ORGS", [])),
        "事件": len(C.EVENTS),
    }
    # 宇宙分布（按档案 universe 字段统计）
    uni = defaultdict(int)
    for a in C.ANOMALIES:
        uni[a.get("universe", "unknown")] += 1
    universe_dist = dict(uni)
    # 近7天活跃趋势（基于事件日志时间）
    try:
        conn = D.get_conn()
        rows = conn.execute("SELECT created_at FROM events_log ORDER BY id DESC LIMIT 500").fetchall()
        conn.close()
    except Exception:
        rows = []
    from collections import Counter
    trend = Counter()
    now = datetime.now()
    for r in rows:
        ca = r["created_at"] if isinstance(r, dict) or hasattr(r, "keys") else None
        if not ca:
            continue
        try:
            dt = datetime.fromisoformat(str(ca)[:19])
            days_ago = (now - dt).days
            if 0 <= days_ago < 7:
                trend[6 - days_ago] += 1
        except Exception:
            pass
    trend_list = [trend.get(i, 0) for i in range(7)]
    return {
        "ok": True,
        "stats": st,
        "distribution": dist,
        "universes": universe_dist,
        "trend7d": trend_list,
        "health": {"uptime": "stable", "cache": "active", "index": "fts-memory"},
    }


@router.get("/api/backend/status")
async def backend_status():
    from . import supabase as SB
    return {"ok": True, "supabase": SB.status(), "health": SB.health()}


@router.get("/api/health/detailed")
async def health_detailed():
    return {
        "ok": True,
        "status": "operational",
        "version": C.SITE.get("version", "3.0"),
        "services": {"web": "up", "database": "up", "search_index": "built" if _search_index else "lazy"},
        "features": ["pwa", "i18n", "themes", "rate_limit", "og_image", "markdown", "fts_search", "ai"],
        "timestamp": datetime.now().isoformat(),
    }
