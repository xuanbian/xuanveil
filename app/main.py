# -*- coding: utf-8 -*-
"""
玄帷 · THE XUAN VEIL — 开放异常档案平台
FastAPI 单端口全栈应用：页面渲染 + REST API + SEO 端点
作者署名：玄编
"""
import os
import html
import json
import asyncio
from datetime import datetime
from typing import Optional

from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, Response, RedirectResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from . import content as C
from . import database as D
from . import ai as AI
from . import ai_expansions as AIX
from . import auth as AUTH
from . import enterprise as E
from . import supabase as SB
from . import integrations as INTG
from .middleware import (
    SecurityHeadersMiddleware, GZipMiddleware,
    RateLimitMiddleware, TimingMiddleware,
)

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATES = os.path.join(BASE, "templates")
STATIC = os.path.join(BASE, "static")

app = FastAPI(
    title="玄帷 THE XUAN VEIL — 开放异常档案库",
    description="原创多宇宙异常档案开放平台。记录，是唯一的收容。",
    version=C.SITE["version"],
)
app.mount("/static", StaticFiles(directory=STATIC), name="static")
templates = Jinja2Templates(directory=TEMPLATES)

# --- 兼容性垫片：同时支持旧版 Starlette(name, context) 与新版 Starlette(request, name, context) ---
# 新版 Starlette 1.x 将 TemplateResponse 首个位置参数改为 request；全站既有调用为旧式。
# 这里包装实例方法，检测首个参数是否为模板名字符串，自动转换，避免改动 50+ 处调用。
_orig_template_response = templates.TemplateResponse

def _compat_template_response(*args, **kwargs):
    # 旧式：TemplateResponse("index.html", context_dict, status_code=...)
    if args and isinstance(args[0], str):
        name = args[0]
        context = args[1] if len(args) > 1 else (kwargs.pop("context", {}) or {})
        request = context.get("request") if isinstance(context, dict) else None
        if request is not None:
            return _orig_template_response(request, name, context, **kwargs)
    # 新式：原样透传
    return _orig_template_response(*args, **kwargs)

templates.TemplateResponse = _compat_template_response

# ---------------------------------------------------------------------
# 企业级中间件（Timing 最外层 → GZip 最内层）
# ---------------------------------------------------------------------
app.add_middleware(TimingMiddleware)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(RateLimitMiddleware, limiter=E.limiter)
app.add_middleware(GZipMiddleware, minimum_size=600)

D.init_db()

# ---------------------------------------------------------------------
# 通用模板上下文
# ---------------------------------------------------------------------
def ctx(request, **kw):
    cu = AUTH.current_user(request)
    user = D.get_user(cu["uid"]) if cu else None
    if user:
        user["level"] = D.level_of(user["xp"])[0]
        user["unread"] = D.unread_count(user["id"])
    base = dict(
        request=request,
        site=C.SITE,
        site_base_url=os.environ.get("SITE_BASE_URL", "").rstrip("/"),
        universes=C.UNIVERSES,
        bulletins=C.BULLETINS,
        stats=D.stats(),
        year=datetime.now().year,
        current_user=user,
    )
    base.update(kw)
    return base


@app.exception_handler(404)
async def not_found(request: Request, exc):
    return templates.TemplateResponse("404.html", ctx(request), status_code=404)


# ---------------------------------------------------------------------
# 页面路由
# ---------------------------------------------------------------------
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", ctx(
        request, anomalies=C.ANOMALIES[:4], events=C.EVENTS,
        total_archives=len(C.ANOMALIES), total_entries=len(C.all_entries()),
    ))


@app.get("/archive", response_class=HTMLResponse)
async def archive(request: Request, universe: Optional[str] = None, cls: Optional[str] = None, q: Optional[str] = None, page: str = "1"):
    # 容错解析页码：非法/缺失值一律回退第 1 页，避免 422 错误页
    try:
        page_i = int(page)
    except (ValueError, TypeError):
        page_i = 1
    items = C.ANOMALIES
    if universe:
        items = [a for a in items if a["universe"] == universe]
    if cls:
        items = [a for a in items if a.get("class") == cls]
    if q:
        ql = q.lower()
        items = [a for a in items if ql in (a["name_cn"] + a["name_en"] + a["summary_cn"]).lower()]
    total = len(items)
    per = 60
    pages = max(1, (total + per - 1) // per)
    page_i = max(1, min(page_i, pages))
    start = (page_i - 1) * per
    paged = items[start:start + per]

    def _url(p):
        parts = [f"page={p}"]
        if universe: parts.append(f"universe={universe}")
        if cls: parts.append(f"cls={cls}")
        if q: parts.append(f"q={q}")
        return "/archive?" + "&".join(parts)

    return templates.TemplateResponse("archive.html", ctx(
        request, items=paged, all_items=C.ANOMALIES, universe=universe, cls=cls, q=q,
        total_matched=total, page=page_i, pages=pages,
        page_url=_url, has_prev=page_i > 1, has_next=page_i < pages,
        title_cn="异常档案库", title_en="ANOMALY ARCHIVE",
    ))


@app.get("/archive/{aid}", response_class=HTMLResponse)
async def archive_detail(request: Request, aid: str):
    item = next((a for a in C.ANOMALIES if a["id"].lower() == aid.lower()), None)
    if not item:
        return templates.TemplateResponse("404.html", ctx(request), status_code=404)
    cu = AUTH.current_user(request)
    is_fav = D.is_favorite(cu["uid"], "anomaly", item["id"]) if cu else False
    comments = D.list_comments("anomaly", item["id"])
    return templates.TemplateResponse("detail.html", ctx(
        request, entry=item, title_cn=item["name_cn"], title_en=item["name_en"],
        is_fav=is_fav, comments=comments,
    ))


@app.get("/entities", response_class=HTMLResponse)
async def entities(request: Request):
    all_e = C.ENTITIES + C.LOCATIONS + C.ARTIFACTS + C.ORGS
    return templates.TemplateResponse("entities.html", ctx(
        request, entities=C.ENTITIES, locations=C.LOCATIONS, artifacts=C.ARTIFACTS,
        orgs=C.ORGS, all_e=all_e, title_cn="实体图鉴", title_en="ENTITY CODEX",
    ))


@app.get("/atlas", response_class=HTMLResponse)
async def atlas_page(request: Request):
    return templates.TemplateResponse("atlas.html", ctx(
        request, title_cn="站点星图", title_en="ATLAS",
    ))


@app.get("/universe", response_class=HTMLResponse)
async def universe_page(request: Request):
    return templates.TemplateResponse("universe.html", ctx(
        request, title_cn="多宇宙", title_en="THE MULTIVERSE",
    ))


@app.get("/lore", response_class=HTMLResponse)
async def lore(request: Request):
    return templates.TemplateResponse("lore.html", ctx(
        request, chapters=C.LORE_CHAPTERS, events=C.EVENTS,
        title_cn="世界观圣经", title_en="WORLD BIBLE",
    ))


@app.get("/compare", response_class=HTMLResponse)
async def compare_page(request: Request, a: Optional[str] = None, b: Optional[str] = None):
    # 为选择器提供紧凑索引（编号 + 名称），不渲染全部正文，避免首屏过重
    index = [{"id": x["id"], "name": x["name_cn"], "class": x.get("class", "")}
             for x in C.ANOMALIES]
    by_id = {x["id"].lower(): x for x in C.ANOMALIES}
    left = by_id.get((a or "").lower())
    right = by_id.get((b or "").lower())
    # 内嵌完整档案数据（全部字段），注入后静态导出站也能按 URL 参数即时渲染，
    # 不再依赖服务端 L/R（静态 HTML 无法处理 query）。本地动态站同样受益。
    # 完整数据让对比器可逐字段对比正文、处置、事故、附注等，而不仅是元数据。
    cmp_data = {x["id"]: x for x in C.ANOMALIES}
    return templates.TemplateResponse("compare.html", ctx(
        request, index=index, left=left, right=right, a=a, b=b, cmp_data=cmp_data,
        title_cn="档案对比器", title_en="FILE COMPARATOR",
    ))


@app.get("/changelog", response_class=HTMLResponse)
async def changelog_page(request: Request):
    from . import changelog as LOG
    return templates.TemplateResponse("changelog.html", ctx(
        request, releases=LOG.RELEASES, title_cn="版本日志", title_en="CHANGELOG",
    ))


@app.get("/classification", response_class=HTMLResponse)
async def classification_page(request: Request):
    from . import content_systems as SYS
    return templates.TemplateResponse("classification.html", ctx(
        request, classes=SYS.CLASSES, title_cn="收容分级体系", title_en="CONTAINMENT CLASSES",
    ))


@app.get("/lexicon", response_class=HTMLResponse)
async def lexicon_page(request: Request):
    from . import content_systems as SYS
    return templates.TemplateResponse("lexicon.html", ctx(
        request, lexicon=SYS.LEXICON, protocols=SYS.PROTOCOLS,
        title_cn="术语辞典", title_en="THE LEXICON",
    ))


@app.get("/facilities", response_class=HTMLResponse)
async def facilities_page(request: Request):
    from . import content_systems as SYS
    return templates.TemplateResponse("facilities.html", ctx(
        request, facilities=SYS.FACILITIES, universes=C.UNIVERSES,
        title_cn="收容设施", title_en="CONTAINMENT FACILITIES",
    ))


@app.get("/about", response_class=HTMLResponse)
async def about_page(request: Request):
    return templates.TemplateResponse("about.html", ctx(
        request, total_archives=len(C.ANOMALIES),
        title_cn="关于玄帷", title_en="ABOUT",
    ))


@app.get("/credits", response_class=HTMLResponse)
async def credits_page(request: Request):
    return templates.TemplateResponse("credits.html", ctx(
        request, title_cn="致谢名单", title_en="CREDITS",
    ))


@app.get("/submit", response_class=HTMLResponse)
async def submit_page(request: Request, ok: Optional[str] = None):
    return templates.TemplateResponse("submit.html", ctx(
        request, ok=ok, title_cn="提交档案", title_en="SUBMIT A FILE",
    ))


def _mirror_submission(payload, source="web"):
    """双写到 Supabase（若已配置），失败不影响本地提交。"""
    if SB.ENABLED:
        p = dict(payload)
        p["source"] = source
        SB.insert_submission(p)


@app.post("/submit", response_class=HTMLResponse)
async def submit_post(
    request: Request,
    author: str = Form(...),
    title_cn: str = Form(...),
    title_en: str = Form(""),
    category: str = Form("anomaly"),
    universe: str = Form("xuanshu"),
    body_cn: str = Form(...),
    body_en: str = Form(""),
    tags: str = Form(""),
    website: str = Form(""),
):
    # 蜜罐防垃圾投稿：机器人会填隐藏字段
    if website.strip():
        return JSONResponse({"ok": False, "error": "spam detected"}, status_code=400)
    if len(title_cn.strip()) < 2 or len(body_cn.strip()) < 20:
        return templates.TemplateResponse("submit.html", ctx(
            request, ok=None, error="标题过短或正文不足 20 字 / too short",
            form={"author": author, "title_cn": title_cn, "body_cn": body_cn},
            title_cn="提交档案", title_en="SUBMIT A FILE",
        ))
    sid = D.create_submission({
        "author": html.escape(author.strip()),
        "title_cn": html.escape(title_cn.strip()),
        "title_en": html.escape(title_en.strip()),
        "category": category, "universe": universe,
        "body_cn": html.escape(body_cn.strip()),
        "body_en": html.escape(body_en.strip()),
        "tags": html.escape(tags.strip()),
    })
    _mirror_submission({
        "author": html.escape(author.strip()), "title_cn": html.escape(title_cn.strip()),
        "title_en": html.escape(title_en.strip()), "category": category, "universe": universe,
        "body_cn": html.escape(body_cn.strip()), "body_en": html.escape(body_en.strip()),
        "tags": html.escape(tags.strip()),
    }, source="web")
    D.log_event("submission", f"#{sid} {title_cn} by {author}")
    return RedirectResponse(url=f"/submit?ok={sid}", status_code=303)


@app.get("/forge", response_class=HTMLResponse)
async def forge_page(request: Request):
    """AI 档案锻造炉页面"""
    return templates.TemplateResponse("forge.html", ctx(
        request, title_cn="AI 档案锻造炉", title_en="AI FILE FORGE",
    ))


@app.get("/oracle", response_class=HTMLResponse)
async def oracle_page(request: Request):
    """帷幕编纂官 AI 对话页面"""
    return templates.TemplateResponse("oracle.html", ctx(
        request, title_cn="帷幕编纂官", title_en="THE ORACLE",
    ))


@app.get("/ai-settings", response_class=HTMLResponse)
async def ai_settings_page(request: Request):
    """AI 控制台：自选模型 / 思考模式 / 推理强度 / 自定义密钥（BYOK）。"""
    return templates.TemplateResponse("ai_settings.html", ctx(
        request, title_cn="AI 控制台", title_en="AI CONTROL DECK",
        models=AI.available_models(),
    ))


# --- AI 服务端代理端点（密钥不出服务端） ---
def _sse_response(events):
    """把事件字典流封装为 SSE；同步生成器由 Starlette 放入线程池，不阻塞事件循环。"""
    def gen():
        for ev in events:
            yield "data: " + json.dumps(ev, ensure_ascii=False) + "\n\n"
    return StreamingResponse(gen(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no",
                                      "X-No-Compress": "1"})


@app.post("/api/zhipu")
async def api_zhipu_proxy(request: Request):
    """同源透明代理：把前端请求转发到智谱 API，规避浏览器 CORS 预检限制。
    key 由前端传来自用，服务端仅透传、不存储。支持流式与非流式。"""
    import requests as _rq
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"ok": False, "error": "invalid json"}, status_code=400)
    key = str(body.get("key", ""))[:300]
    if not key:
        return JSONResponse({"ok": False, "error": "缺少 key"}, status_code=400)
    # 支持 {key, payload:{...}, endpoint?} 包装；endpoint 为可选自定义 OpenAI 兼容端点
    wrapped = body.get("payload")
    payload = dict(wrapped) if isinstance(wrapped, dict) else {k: v for k, v in body.items() if k not in ("key", "endpoint")}
    is_stream = bool(payload.get("stream"))
    # 主流厂商 OpenAI 兼容端点白名单（防止被用作任意 SSRF 跳板）
    ENDPOINTS = {
        "zhipu": "https://open.bigmodel.cn/api/paas/v4/chat/completions",
        "zhipu-coding": "https://open.bigmodel.cn/api/coding/paas/v4/chat/completions",
        "deepseek": "https://api.deepseek.com/v1/chat/completions",
        "qwen": "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions",
        "moonshot": "https://api.moonshot.cn/v1/chat/completions",
        "openai": "https://api.openai.com/v1/chat/completions",
        "glm-code-plan": "https://open.bigmodel.cn/api/coding/paas/v4/chat/completions",
    }
    ep_key = str(body.get("endpoint", "zhipu"))[:40] or "zhipu"
    url = ENDPOINTS.get(ep_key, AI.cfg.ZHIPU_API_URL)
    hdrs = {"Authorization": "Bearer " + key, "Content-Type": "application/json"}

    if is_stream:
        def stream_gen():
            try:
                with _rq.post(url, headers=hdrs, json=payload, stream=True,
                              timeout=(6, 60)) as resp:
                    if resp.status_code != 200:
                        yield "data: " + json.dumps({"t": "error", "error": f"HTTP {resp.status_code}",
                                                      "detail": resp.text[:200]}) + "\n\n"
                        return
                    for raw in resp.iter_lines(decode_unicode=True):
                        if raw is None:
                            continue
                        yield raw + "\n\n"
            except Exception as e:
                yield "data: " + json.dumps({"t": "error", "error": str(e)[:200]}) + "\n\n"
        return StreamingResponse(stream_gen(), media_type="text/event-stream",
                                 headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no",
                                          "X-No-Compress": "1"})
    try:
        resp = _rq.post(url, headers=hdrs, json=payload, timeout=(6, 60))
        return Response(content=resp.content, status_code=resp.status_code,
                        media_type="application/json")
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)[:200]}, status_code=502)


@app.post("/api/ai/generate/stream")
async def api_ai_generate_stream(request: Request):
    """流式生成（SSE）：首字 1-3 秒到达；AI 拥堵时无缝切换离线编纂引擎。"""
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"ok": False, "error": "invalid json"}, status_code=400)
    topic = str(body.get("topic", ""))[:120].strip()
    universe = str(body.get("universe", "xuanshu"))[:40]
    language = str(body.get("language", "cn"))
    if len(topic) < 1:
        return JSONResponse({"ok": False, "error": "缺少主题 / topic required"}, status_code=400)
    D.log_event("ai_generate_stream", f"{universe}:{topic[:30]}")
    return _sse_response(AI.stream_generate(topic, universe, language))


@app.post("/api/ai/oracle/stream")
async def api_ai_oracle_stream(request: Request):
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"ok": False, "error": "invalid json"}, status_code=400)
    question = str(body.get("question", ""))[:800]
    history = body.get("history", [])
    if len(question.strip()) < 1:
        return JSONResponse({"ok": False, "error": "缺少问题 / question required"}, status_code=400)
    return _sse_response(AI.stream_oracle(question, history if isinstance(history, list) else []))


@app.get("/api/ai/models")
async def api_ai_models():
    """模型注册表：供前端渲染模型选择器（含能力/免费标注）。"""
    return JSONResponse(AI.available_models())


@app.post("/api/ai/test")
async def api_ai_test(request: Request):
    """模型连通性自检。"""
    try:
        body = await request.json()
    except Exception:
        body = {}
    model = str(body.get("model", ""))[:60] or None
    thinking = bool(body.get("thinking", False))
    effort = str(body.get("effort", ""))[:20] or None
    return JSONResponse(AI.test_model(model, thinking, effort))


@app.post("/api/ai/chat/stream")
async def api_ai_chat_stream(request: Request):
    """v3 通用流式对话：支持 model / thinking / effort / history，含 reasoning 与离线兜底。"""
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"ok": False, "error": "invalid json"}, status_code=400)
    question = str(body.get("question", ""))[:2000]
    if len(question.strip()) < 1:
        return JSONResponse({"ok": False, "error": "缺少问题"}, status_code=400)
    model = str(body.get("model", ""))[:60] or None
    thinking = bool(body.get("thinking", False))
    effort = str(body.get("effort", ""))[:20] or None
    system = str(body.get("system", AI.SYSTEM))[:1200]
    history = body.get("history", [])
    if not isinstance(history, list):
        history = []
    D.log_event("ai_chat_v3", f"{(model or 'default')}:{question[:24]}")
    return _sse_response(AI.stream_chat_v3(question, system=system, model=model,
                                           thinking=thinking, effort=effort, history=history))


@app.post("/api/ai/generate")
async def api_ai_generate(request: Request):
    try:
        body = await request.json()
        topic = str(body.get("topic", ""))[:120]
        universe = str(body.get("universe", "xuanshu"))[:40]
        language = str(body.get("language", "cn"))
        if len(topic.strip()) < 1:
            return JSONResponse({"ok": False, "error": "缺少主题 / topic required"}, status_code=400)
        result, meta = await asyncio.to_thread(AI.generate_file, topic, universe, language)
        D.log_event("ai_generate", f"{universe}:{topic[:30]}")
        return JSONResponse({"ok": True, "data": result, "usage": meta.get("usage", {}),
                             "meta": meta, "powered_by": meta.get("engine", "智谱 GLM (服务端)")})
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)[:300]}, status_code=500)


@app.post("/api/ai/publish")
async def api_ai_publish(request: Request):
    """AI 一键发布：将锻造炉生成的档案直接提交到社群审核队列。"""
    try:
        body = await request.json()
        title = str(body.get("name_cn") or body.get("name", "")).split(" / ")[0].strip()[:120]
        summary = str(body.get("summary", ""))[:4000]
        desc = str(body.get("desc", ""))[:12000]
        procedure = str(body.get("procedure", ""))[:6000]
        incident = str(body.get("incident", ""))[:6000]
        raw = str(body.get("raw", ""))[:20000]
        universe = str(body.get("universe", "xuanshu"))[:40]
        if universe not in {u["id"] for u in C.UNIVERSES}:
            universe = "xuanshu"
        cls = str(body.get("class", ""))[:20]
        src_id = str(body.get("id", ""))[:30]
        if len(title.strip()) < 2:
            return JSONResponse({"ok": False, "error": "缺少档案名称"}, status_code=400)
        parts = []
        if summary: parts.append("【摘要】" + summary)
        if desc: parts.append("【描述】" + desc)
        if procedure: parts.append("【收容程序】" + procedure)
        if incident: parts.append("【事故记录】" + incident)
        body_cn = "\n\n".join(parts) if parts else (raw or "（由 AI 锻造炉生成）")
        if len(body_cn) < 10:
            return JSONResponse({"ok": False, "error": "档案内容过短"}, status_code=400)
        cu = AUTH.current_user(request)
        uid = cu["uid"] if cu else None
        # 登录用户一键发布时，作者显示其真实昵称；未登录才用"AI 锻造炉"
        author = str(body.get("author", "")).strip()[:40]
        if not author and uid:
            try:
                _u = D.get_user(uid)
                author = (_u["display_name"] if _u else "") or "AI 锻造炉"
            except Exception:
                author = "AI 锻造炉"
        author = author or "AI 锻造炉"
        payload = {
            "uid": uid, "author": author, "title_cn": title,
            "title_en": f"{src_id} · AI FORGED" if src_id else "AI FORGED",
            "category": "anomaly", "universe": universe,
            "body_cn": body_cn, "body_en": "",
            "tags": f"AI锻造,{cls},{universe}",
        }
        sid = D.create_submission(payload)
        payload["source"] = "ai_forge" if body.get("source") != "local" else "ai_local"
        await asyncio.to_thread(_mirror_submission, payload, payload["source"])
        D.log_event("ai_publish", f"#{sid} {title[:30]} (uid={uid})")
        if uid:
            try:
                D.add_xp(uid, 15)
            except Exception:
                pass
        return JSONResponse({"ok": True, "data": {"id": sid, "status": "pending"},
                             "message": "已提交到社群审核队列 / Submitted for review"})
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)[:300]}, status_code=500)


@app.post("/api/ai/oracle")
async def api_ai_oracle(request: Request):
    try:
        body = await request.json()
        question = str(body.get("question", ""))[:800]
        history = body.get("history", [])
        if len(question.strip()) < 1:
            return JSONResponse({"ok": False, "error": "缺少问题 / question required"}, status_code=400)
        answer, usage = await asyncio.to_thread(AI.oracle_ask, question, history if isinstance(history, list) else [])
        return JSONResponse({"ok": True, "data": {"answer": answer}, "usage": usage, "powered_by": "智谱 GLM (服务端)"})
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)[:300]}, status_code=500)


@app.post("/api/ai/polish")
async def api_ai_polish(request: Request):
    try:
        body = await request.json()
        text = str(body.get("text", ""))[:1500]
        mode = str(body.get("mode", "continue"))
        if len(text.strip()) < 5:
            return JSONResponse({"ok": False, "error": "文本过短"}, status_code=400)
        out, usage = await asyncio.to_thread(AI.polish, text, mode)
        return JSONResponse({"ok": True, "data": {"text": out}, "usage": usage, "powered_by": "智谱 GLM (服务端)"})
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)[:300]}, status_code=500)


# --- 外部服务接入向导（Supabase / Cloudflare） ---
def _is_admin(request):
    cu = AUTH.current_user(request)
    if not cu:
        return False
    u = D.get_user(cu["uid"])
    return bool(u and u["role"] in ("admin", "owner"))


@app.get("/setup", response_class=HTMLResponse)
async def setup_page(request: Request):
    if not _is_admin(request):
        return templates.TemplateResponse("403.html", ctx(request, hint="接入向导仅对站长 / 管理员开放。本站首位注册用户会自动成为站长。"), status_code=403)
    return templates.TemplateResponse("setup.html", ctx(
        request, title_cn="接入向导", title_en="INTEGRATIONS", cfg=INTG.public_view(), sb_status=SB.status(),
    ))


@app.get("/api/setup/status")
async def api_setup_status(request: Request):
    if not _is_admin(request):
        return JSONResponse({"ok": False, "error": "forbidden"}, status_code=403)
    return JSONResponse({"ok": True, "data": {"config": INTG.public_view(), "supabase": SB.status(),
                                              "sb_health": SB.health()}})


@app.post("/api/setup/save")
async def api_setup_save(request: Request):
    if not _is_admin(request):
        return JSONResponse({"ok": False, "error": "forbidden"}, status_code=403)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"ok": False, "error": "invalid json"}, status_code=400)
    cfg = INTG.load()
    sb_in = body.get("supabase") or {}
    cf_in = body.get("cloudflare") or {}
    for k in ("url", "anon_key", "service_key"):
        v = str(sb_in.get(k, "") or "").strip()
        if v and not v.startswith("••"):
            cfg["supabase"][k] = v
    if sb_in.get("clear_service"):
        cfg["supabase"]["service_key"] = ""
    if sb_in.get("clear_anon"):
        cfg["supabase"]["anon_key"] = ""
    for k in ("account_id", "api_token", "project_name", "custom_domain"):
        v = str(cf_in.get(k, "") or "").strip()
        if v and not v.startswith("••"):
            cfg["cloudflare"][k] = v
    if cf_in.get("clear_token"):
        cfg["cloudflare"]["api_token"] = ""
    if cfg["supabase"]["url"] and not cfg["supabase"]["url"].startswith("https://"):
        return JSONResponse({"ok": False, "error": "Supabase URL 必须以 https:// 开头"}, status_code=400)
    if cfg["supabase"]["url"]:
        cfg["supabase"]["url"] = cfg["supabase"]["url"].rstrip("/")
    INTG.save(cfg)
    SB.reload()
    enabled = SB.ENABLED
    D.log_event("setup_save", f"supabase={'on' if enabled else 'off'} cloudflare={'on' if cfg['cloudflare']['api_token'] else 'off'}")
    return JSONResponse({"ok": True, "data": INTG.public_view(), "supabase_enabled": enabled,
                         "message": "已保存并即时生效"})


@app.post("/api/setup/test")
async def api_setup_test(request: Request):
    if not _is_admin(request):
        return JSONResponse({"ok": False, "error": "forbidden"}, status_code=403)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"ok": False, "error": "invalid json"}, status_code=400)
    target = body.get("target")
    if target == "supabase":
        res = await asyncio.to_thread(INTG.test_supabase, body.get("url"), body.get("key"))
    elif target == "cloudflare":
        res = await asyncio.to_thread(INTG.test_cloudflare, body.get("account_id"), body.get("token"))
    else:
        return JSONResponse({"ok": False, "error": "unknown target"}, status_code=400)
    return JSONResponse({"ok": True, "data": res})


# --- 互动游戏 ---
@app.get("/game", response_class=HTMLResponse)
async def game_page(request: Request):
    return templates.TemplateResponse("game.html", ctx(
        request, title_cn="收容失效 · 夜班", title_en="CONTAINMENT BREACH: NIGHT SHIFT",
    ))


# =====================================================================
# v1.3 万象卷：AI 对辩庭 / 互动叙事 / 剧情共创 / 档案对战 / 开放实验室
# =====================================================================
@app.get("/duel", response_class=HTMLResponse)
async def duel_page(request: Request, topic: Optional[str] = None):
    topics = AIX.DUEL_TOPICS
    cur = topic if topic in topics else topics[0]
    tally = D.duel_tally(cur)
    cu = AUTH.current_user(request)
    voter = f"uid:{cu['uid']}" if cu else f"ip:{request.client.host if request.client else 'unknown'}"
    return templates.TemplateResponse("duel.html", ctx(
        request, topics=topics, topic=cur, tally=tally, my_vote=D.my_duel_vote(voter, cur),
        title_cn="AI 对辩庭", title_en="THE AI DUEL COURT",
    ))


@app.get("/saga", response_class=HTMLResponse)
async def saga_page(request: Request):
    return templates.TemplateResponse("saga.html", ctx(
        request, worlds=AIX.SAGA_WORLDS, openings=AIX.SAGA_OPEN,
        title_cn="万象叙事", title_en="THE LIVING SAGA",
    ))


@app.get("/story", response_class=HTMLResponse)
async def story_page(request: Request, line: Optional[str] = None):
    from . import storylines as SL
    line = line or "main"
    line = line if line in SL.LINES else "main"
    branches = D.list_story_branches(line, status="approved", limit=100)
    official = SL.get_line(line)
    return templates.TemplateResponse("story.html", ctx(
        request, line=line, branches=branches, official=official, all_lines=SL.all_lines(),
        title_cn="剧情共创工坊", title_en="STORY CO-OP WORKSHOP",
    ))


@app.get("/arena", response_class=HTMLResponse)
async def arena_page(request: Request):
    board = D.battle_leaderboard(20)
    # 精简档案索引：供浏览器直连时前端计算战力（无需后端）
    arena_index = {a.get("id", ""): {"name": a.get("name_cn") or a.get("name", ""),
                                     "class": a.get("class", "Euclid")} for a in C.all_entries()}
    return templates.TemplateResponse("arena.html", ctx(
        request, board=board, arena_index=arena_index,
        title_cn="异常对战场", title_en="ANOMALY ARENA",
    ))


@app.get("/lab", response_class=HTMLResponse)
async def lab_page(request: Request):
    return templates.TemplateResponse("lab.html", ctx(
        request, title_cn="开放实验室", title_en="OPEN LAB",
    ))


# ---- v1.3 API ----
@app.post("/api/ai/duel/stream")
async def api_ai_duel_stream(request: Request):
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"ok": False, "error": "invalid json"}, status_code=400)
    topic = str(body.get("topic", ""))[:120]
    stance = str(body.get("stance", "contain"))
    if not topic:
        return JSONResponse({"ok": False, "error": "缺少辩题"}, status_code=400)
    D.log_event("ai_duel", f"{stance}:{topic[:30]}")
    return _sse_response(AIX.stream_duel(topic, stance))


@app.post("/api/ai/saga/stream")
async def api_ai_saga_stream(request: Request):
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"ok": False, "error": "invalid json"}, status_code=400)
    return _sse_response(AIX.stream_saga(
        str(body.get("world", "ashtower"))[:40],
        str(body.get("hero", ""))[:40],
        body.get("step", 0),
        str(body.get("choice", ""))[:120],
    ))


@app.post("/api/ai/arena/stream")
async def api_ai_arena_stream(request: Request):
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"ok": False, "error": "invalid json"}, status_code=400)
    a_id, b_id = str(body.get("a", "")), str(body.get("b", ""))
    a, b = C.find_entry(a_id), C.find_entry(b_id)
    if not a or not b:
        return JSONResponse({"ok": False, "error": "未找到指定的两个档案"}, status_code=400)
    cu = AUTH.current_user(request)
    D.log_event("ai_arena", f"{a_id} vs {b_id}")
    return _sse_response(AIX.stream_arena(a, b))


@app.post("/api/duel/vote")
async def api_duel_vote(request: Request):
    cu = AUTH.current_user(request)
    voter = f"uid:{cu['uid']}" if cu else f"ip:{request.client.host if request.client else 'unknown'}"
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"ok": False, "error": "invalid json"}, status_code=400)
    topic, stance = str(body.get("topic", ""))[:120], str(body.get("stance", ""))
    ok_v, tally = D.cast_duel_vote(voter, topic, stance)
    return JSONResponse({"ok": ok_v, "tally": tally})


@app.get("/api/duel/tally")
async def api_duel_tally(request: Request, topic: str = ""):
    return JSONResponse({"ok": True, "tally": D.duel_tally(topic[:120])})


@app.post("/api/arena/record")
async def api_arena_record(request: Request):
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"ok": False, "error": "invalid json"}, status_code=400)
    a, b, winner = body.get("a", {}), body.get("b", {}), str(body.get("winner", "a"))
    cu = AUTH.current_user(request)
    D.record_battle(cu["uid"] if cu else None, a, b, winner)
    return JSONResponse({"ok": True, "board": D.battle_leaderboard(20)})


@app.post("/api/story/submit")
async def api_story_submit(request: Request):
    cu = AUTH.current_user(request)
    if not cu:
        return JSONResponse({"ok": False, "error": "请先登录"}, status_code=401)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"ok": False, "error": "invalid json"}, status_code=400)
    title = str(body.get("title", "")).strip()[:120]
    content = str(body.get("content", "")).strip()[:4000]
    if len(title) < 2 or len(content) < 10:
        return JSONResponse({"ok": False, "error": "标题或正文过短"}, status_code=400)
    # 蜜罐：机器人填了隐藏字段则静默拒绝
    if body.get("website"):
        return JSONResponse({"ok": True})
    bid = D.add_story_branch(cu["uid"], cu["display_name"], str(body.get("line", "main"))[:40],
                             int(body.get("parent", 0) or 0), title, content)
    D.log_event("story_branch", f"{cu['handle']}:{title[:30]}")
    return JSONResponse({"ok": True, "id": bid})


@app.post("/api/story/upvote/{bid}")
async def api_story_upvote(bid: int, request: Request):
    cu = AUTH.current_user(request)
    voter = f"uid:{cu['uid']}" if cu else f"ip:{request.client.host if request.client else 'unknown'}"
    _, n = D.toggle_story_vote(voter, bid)
    return JSONResponse({"ok": True, "upvotes": n})


@app.get("/api/arena/board")
async def api_arena_board():
    return JSONResponse({"ok": True, "board": D.battle_leaderboard(20)})


@app.get("/game2", response_class=HTMLResponse)
async def game2_page(request: Request):
    """收容判定局（四模式）：分级判定 / 界域辨识 / 记忆闪卡 / 极限速判，题库取自真实档案。"""
    pool = []
    for a in C.ANOMALIES:
        cls = a.get("class", "")
        if cls in ("Safe", "Euclid", "Keter"):
            pool.append({
                "id": a.get("id", ""),
                "name": a.get("name_cn") or a.get("name", ""),
                "summary": (a.get("summary_cn") or a.get("summary") or "")[:64],
                "class": cls,
                "universe": a.get("universe", ""),
            })
    import random as _rnd
    # 按界域均衡抽样，保证「界域辨识」模式覆盖全部 5 界
    by_u = {}
    for item in pool:
        by_u.setdefault(item["universe"], []).append(item)
    balanced = []
    for _u, items in by_u.items():
        _rnd.shuffle(items)
        balanced.extend(items[:150])  # 每界最多150，保证题库充足、反复游玩不重复
    _rnd.shuffle(balanced)
    universes = [{"id": u["id"], "cn": u["name_cn"], "sigil": u.get("sigil", "")} for u in C.UNIVERSES]
    return templates.TemplateResponse("game2.html", ctx(
        request, quiz=balanced[:600], universes=universes,  # 全量级题库，杜绝"来来回回那几个"
        title_cn="收容判定局", title_en="CONTAINMENT TRIBUNAL",
    ))


@app.get("/arcade", response_class=HTMLResponse)
async def arcade_page(request: Request):
    """玄帷游戏厅：5 款原创小游戏，题库取自全量档案，成绩走云端排行榜。"""
    import random as _rnd
    pool = []
    for a in C.ANOMALIES:
        pool.append({
            "id": a.get("id", ""),
            "name": a.get("name_cn") or a.get("name", ""),
            "summary": (a.get("summary_cn") or a.get("summary") or "")[:48],
            "code": (a.get("code") or a.get("id") or "")[:8],
            "class": a.get("class", "Euclid"),
            "universe": a.get("universe", "xuanshu"),
        })
    _rnd.shuffle(pool)
    universes = [{"id": u["id"], "cn": u["name_cn"], "sigil": u.get("sigil", "")} for u in C.UNIVERSES]
    return templates.TemplateResponse("arcade.html", ctx(
        request, pool=pool[:400], universes=universes,
        title_cn="玄帷游戏厅", title_en="THE ARCADE",
    ))


@app.get("/square", response_class=HTMLResponse)
async def square_page(request: Request):
    """开放广场：类社交网络的 UGC 动态流，云端跨设备同步，无需代码即可参与。"""
    return templates.TemplateResponse("square.html", ctx(
        request, title_cn="开放广场", title_en="THE OPEN SQUARE",
    ))


@app.get("/nights", response_class=HTMLResponse)
async def nights_page(request: Request):
    """夜班宇宙：12 个原创守夜互动叙事剧本，分支剧情、理智系统、多结局。"""
    return templates.TemplateResponse("nights.html", ctx(
        request, title_cn="夜班宇宙", title_en="NIGHT SHIFT UNIVERSE",
    ))


@app.get("/identify", response_class=HTMLResponse)
async def identify_page(request: Request):
    """AI 鉴定台：内置 AI 识别分级 + 自定义等级体系 + 多维评估。"""
    from . import content_systems as SYS
    return templates.TemplateResponse("identify.html", ctx(
        request, classes=SYS.CLASSES, title_cn="AI 鉴定台", title_en="AI IDENTIFIER",
    ))


@app.get("/install", response_class=HTMLResponse)
async def install_page(request: Request):
    """安装中心：PWA 一键安装 + 分平台图文引导 + 扫码 + 复制链接。"""
    return templates.TemplateResponse("install.html", ctx(
        request, title_cn="安装玄帷 APP", title_en="INSTALL",
    ))


@app.get("/support", response_class=HTMLResponse)
async def support_page(request: Request):
    """支持中心：赞助打赏 / 会员计划 / 虚拟币充值（合规支付入口）。"""
    return templates.TemplateResponse("support.html", ctx(
        request, title_cn="支持玄帷 · 会员与赞助", title_en="SUPPORT",
    ))


@app.get("/promote", response_class=HTMLResponse)
async def promote_page(request: Request):
    """推广中心：面向搜索引擎与社媒的落地页 + 可复制的广告文案/关键词包。"""
    return templates.TemplateResponse("promote.html", ctx(
        request, title_cn="推广玄帷 · 让更多人看见", title_en="PROMOTE",
    ))


@app.get("/gallery", response_class=HTMLResponse)
async def gallery_page(request: Request):
    """影像长廊：真实摄影与动态影像素材的沉浸式展示。"""
    photos = [
        {"file": "photo_eye.jpg", "cn": "凝视之眼", "en": "THE GAZER", "note": "它记住了每一个凝视它的人。"},
        {"file": "photo_corridor.jpg", "cn": "无尽回廊", "en": "ENDLESS CORRIDOR", "note": "第 13 层不存在，但这条走廊通向那里。"},
        {"file": "photo_dark_forest.jpg", "cn": "幽暗之森", "en": "DARK WOOD", "note": "进入者众，返回者寡。"},
        {"file": "photo_fog.jpg", "cn": "帷幕之雾", "en": "THE VEIL", "note": "雾起时，现实开始渗漏。"},
        {"file": "photo_door.jpg", "cn": "第十三扇门", "en": "DOOR THIRTEEN", "note": "千万不要敲第三下。"},
        {"file": "photo_archive.jpg", "cn": "封存档案", "en": "SEALED ARCHIVE", "note": "每一份文件都是一道封印。"},
        {"file": "photo_night_city.jpg", "cn": "不眠之城", "en": "SLEEPLESS CITY", "note": "灯亮着，不代表有人。"},
        {"file": "photo_eyes2.jpg", "cn": "它们", "en": "THEY", "note": "你数到第九十九只时，它们开始回望。"},
        {"file": "photo_hand.jpg", "cn": "深海之手", "en": "THE HAND", "note": "它在水面之下，静静等待。"},
        {"file": "photo_mirror.jpg", "cn": "雾中镜像", "en": "MIRROR IN MIST", "note": "镜里的你，慢了半拍。"},
        {"file": "art_eye.webp", "dir": "images", "cn": "帷幕之眼", "en": "THE VEIL EYE", "note": "它不眨，却看见了一切。"},
        {"file": "art_rings.webp", "dir": "images", "cn": "收容涟漪", "en": "CONTAINMENT RIPPLE", "note": "每一次突破，都在帷幕上荡开一圈。"},
        {"file": "art_grid.webp", "dir": "images", "cn": "编号迷宫", "en": "NUMBER LABYRINTH", "note": "所有档案终将归于这张网格。"},
        {"file": "art_sigil.webp", "dir": "images", "cn": "七芒封印", "en": "SEPTIC SEAL", "note": "七个坐标，锁住无法命名之物。"},
        {"file": "art_waves.webp", "dir": "images", "cn": "渗漏频率", "en": "LEAK FREQUENCY", "note": "现实以波的形态，从另一侧渗出。"},
        {"file": "art_barcode.webp", "dir": "images", "cn": "馆藏编码", "en": "ARCHIVE BARCODE", "note": "每个编号背后，都是一段被抹去的历史。"},
    ]
    return templates.TemplateResponse("gallery.html", ctx(
        request, photos=photos, title_cn="影像长廊", title_en="THE GALLERY",
    ))


@app.get("/admin", response_class=HTMLResponse)
async def admin_page(request: Request):
    """实时观测中心：看见一切访客/用户操作（前端直读 Supabase 云端）。"""
    return templates.TemplateResponse("admin.html", ctx(
        request, title_cn="观测中心", title_en="CONTROL ROOM",
        pending=[],
    ))


@app.get("/control", response_class=HTMLResponse)
async def control_page(request: Request):
    """观测中心别名。"""
    return templates.TemplateResponse("admin.html", ctx(
        request, title_cn="观测中心", title_en="CONTROL ROOM", pending=[],
    ))


@app.get("/permissions", response_class=HTMLResponse)
async def permissions_page(request: Request):
    """权限控制台：RBAC 角色矩阵与用户任免（口令门禁 + service_role 代理）。"""
    return templates.TemplateResponse("permissions.html", ctx(
        request, title_cn="权限设置", title_en="ACCESS CONTROL",
    ))


@app.get("/settings", response_class=HTMLResponse)
async def settings_page(request: Request):
    """账户设置：资料 / 安全 / 外观 / 隐私。"""
    return templates.TemplateResponse("settings.html", ctx(
        request, title_cn="账户设置", title_en="ACCOUNT SETTINGS",
    ))


@app.get("/profile/edit", response_class=HTMLResponse)
async def profile_edit_page(request: Request):
    """全量公开档案编辑器（前端读取本机登录态 + 云端 RPC 保存）。"""
    return templates.TemplateResponse("profile_edit.html", ctx(
        request, title_cn="编辑档案", title_en="PROFILE EDITOR",
    ))


@app.get("/community", response_class=HTMLResponse)
async def community(request: Request):
    subs = D.list_submissions(limit=100)
    return templates.TemplateResponse("community.html", ctx(
        request, submissions=subs, title_cn="社群档案", title_en="COMMUNITY FILES",
    ))


@app.post("/community/upvote/{sid}")
async def upvote(sid: int, request: Request):
    # 去重投票：登录用户按 uid、游客按 IP，同一主体对同一投稿只能投一次（再次点击撤销）
    cu = AUTH.current_user(request)
    voter = f"uid:{cu['uid']}" if cu else f"ip:{request.client.host if request.client else 'unknown'}"
    D.toggle_vote(voter, "submission", sid)
    return RedirectResponse(url="/community", status_code=303)


@app.get("/api", response_class=HTMLResponse)
async def api_docs_page(request: Request):
    return templates.TemplateResponse("api.html", ctx(
        request, title_cn="开放 API", title_en="OPEN API",
    ))


# ---------------------------------------------------------------------
# 开放 REST API（v1）
# ---------------------------------------------------------------------
api_v1 = FastAPI()


def ok(data, **kw):
    return JSONResponse({"ok": True, "data": data, "ts": datetime.now().isoformat(), **kw})


@api_v1.get("/")
async def api_root():
    return ok({
        "name": "XUAN VEIL OPEN API", "version": C.SITE["version"],
        "endpoints": [
            "GET /api/v1/entries", "GET /api/v1/entries/{id}",
            "GET /api/v1/universes", "GET /api/v1/submissions",
            "POST /api/v1/submissions", "GET /api/v1/lore", "GET /api/v1/stats",
            "GET /api/v1/search", "GET /api/v1/random",
            "POST /api/ai/generate", "POST /api/ai/oracle", "POST /api/ai/polish",
        ],
        "auth": "Header X-API-Key (读取公开数据无需密钥；写入需密钥)。AI 端点无需密钥，由服务端代理 GLM。",
    })


@api_v1.get("/entries")
async def api_entries(universe: Optional[str] = None, category: Optional[str] = None, limit: int = 50):
    items = C.all_entries()
    if universe:
        items = [x for x in items if x.get("universe") == universe]
    if category:
        items = [x for x in items if x.get("category") == category]
    return ok({"total": len(items), "results": items[:limit]})


@api_v1.get("/entries/{entry_id}")
async def api_entry(entry_id: str):
    item = next((x for x in C.all_entries() if x["id"].lower() == entry_id.lower()), None)
    if not item:
        raise HTTPException(status_code=404, detail="entry not found")
    return ok(item)


@api_v1.get("/universes")
async def api_universes():
    return ok(C.UNIVERSES)


@api_v1.get("/lore")
async def api_lore():
    return ok(C.LORE_CHAPTERS)


@api_v1.get("/stats")
async def api_stats():
    all_e = C.all_entries()
    return ok({
        **D.stats(),
        "archives": len(C.ANOMALIES), "entities": len(C.ENTITIES),
        "locations": len(C.LOCATIONS), "artifacts": len(C.ARTIFACTS),
        "organizations": len(C.ORGS), "events": len(C.EVENTS),
        "total_entries": len(all_e), "universes": len(C.UNIVERSES),
    })


@api_v1.get("/search")
async def api_search(q: str = "", limit: int = 30):
    ql = q.lower()
    if not ql:
        return ok({"total": 0, "results": []})
    hits = []
    for x in C.all_entries():
        blob = " ".join(str(v) for v in x.values() if isinstance(v, (str, int))).lower()
        if ql in blob:
            hits.append(x)
    return ok({"query": q, "total": len(hits), "results": hits[:limit]})


import random as _random
@api_v1.get("/random")
async def api_random(category: Optional[str] = None):
    pool = C.all_entries()
    if category:
        pool = [x for x in pool if x.get("category") == category]
    if not pool:
        return ok(None)
    return ok(_random.choice(pool))


@api_v1.get("/submissions")
async def api_submissions(limit: int = 50, official: int = 0):
    return ok(D.list_submissions(status="approved", limit=limit, only_official=bool(official)))


class SubmissionIn(BaseModel):
    author: str
    title_cn: str
    title_en: str = ""
    category: str = "anomaly"
    universe: str = "xuanshu"
    body_cn: str
    body_en: str = ""
    tags: str = ""


@api_v1.post("/submissions")
async def api_submit(payload: SubmissionIn, request: Request):
    key = request.headers.get("X-API-Key")
    auth = D.check_api_key(key)
    if not auth:
        raise HTTPException(status_code=401, detail="valid X-API-Key required")
    if auth["scope"] != "write" and "write" not in auth["scope"]:
        raise HTTPException(status_code=403, detail="key scope 'read' cannot write")
    if len(payload.title_cn.strip()) < 2 or len(payload.body_cn.strip()) < 20:
        raise HTTPException(status_code=400, detail="title or body too short")
    p = payload.model_dump()
    sid = D.create_submission(p)
    p["source"] = "api"
    _mirror_submission(p, source="api")
    D.log_event("api_submission", f"#{sid} via API key {auth['prefix']}")
    return ok({"id": sid, "status": "pending"}, message="提交成功，等待编纂部审核")


app.mount("/api/v1", api_v1)

# ---------------------------------------------------------------------
# 社交 / 游戏化 / 发现 / 管理 / 开放数据 路由集
# ---------------------------------------------------------------------
from . import social as S
S.bind_templates(templates)
app.include_router(S.router)

# 企业级增强路由（搜索/OG/Markdown/主题/i18n/健康检查）
app.include_router(E.router)


# ---------------------------------------------------------------------
# PWA / 离线支持
# ---------------------------------------------------------------------
@app.get("/manifest.webmanifest", response_class=Response)
async def manifest():
    p = os.path.join(STATIC, "manifest.webmanifest")
    with open(p, "rb") as f:
        data = f.read()
    return Response(data, media_type="application/manifest+json",
                    headers={"Cache-Control": "public, max-age=604800"})


@app.get("/sw.js", response_class=Response)
async def service_worker():
    p = os.path.join(STATIC, "sw.js")
    with open(p, "rb") as f:
        data = f.read()
    return Response(data, media_type="application/javascript",
                    headers={"Cache-Control": "no-cache", "Service-Worker-Allowed": "/"})


@app.get("/offline", response_class=HTMLResponse)
async def offline_page(request: Request):
    return """<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>离线 · 玄帷</title><style>
body{background:#070708;color:#e8e4db;font-family:serif;display:grid;place-items:center;
height:100vh;margin:0;text-align:center}.s{font-size:80px;color:#b8272d}
p{color:#888;font-family:monospace;letter-spacing:2px}a{color:#e5343d;text-decoration:none;
border:1px solid #b8272d;padding:10px 20px;display:inline-block;margin-top:20px}
</style></head><body><div><div class="s">玄</div><h1>帷幕之外 · OFFLINE</h1>
<p>你暂时与帷幕失去了连接。<br>已缓存的档案仍可查阅。</p>
<a href="/" onclick="location.reload()">重新连接 / RECONNECT</a></div></body></html>"""


# ---------------------------------------------------------------------
# SEO 端点
# ---------------------------------------------------------------------
@app.get("/robots.txt", response_class=Response)
async def robots():
    base = os.environ.get("SITE_BASE_URL", "https://xuanveil.example.com")
    txt = f"""User-agent: *
Allow: /
Disallow: /submit
Disallow: /community/upvote

Sitemap: {base}/sitemap.xml
"""
    return Response(txt, media_type="text/plain")


@app.get("/sitemap.xml", response_class=Response)
async def sitemap(request: Request):
    base = os.environ.get("SITE_BASE_URL", str(request.base_url).rstrip("/"))
    today = __import__("datetime").date.today().isoformat()
    # (路径, 优先级) —— 搜索引擎据此分配抓取权重
    weighted = [
        ("/", "1.0"), ("/archive", "0.9"), ("/entities", "0.9"), ("/universe", "0.8"),
        ("/community", "0.9"), ("/arcade", "0.8"), ("/nights", "0.8"), ("/gallery", "0.8"),
        ("/square", "0.8"), ("/forge", "0.7"), ("/identify", "0.7"), ("/oracle", "0.7"),
        ("/arena", "0.7"), ("/saga", "0.7"), ("/duel", "0.7"), ("/game", "0.7"),
        ("/game2", "0.7"), ("/lab", "0.6"), ("/story", "0.6"), ("/lore", "0.6"),
        ("/graph", "0.6"), ("/timeline", "0.6"), ("/tags", "0.6"), ("/daily", "0.6"),
        ("/explore", "0.6"), ("/atlas", "0.8"), ("/leaderboard", "0.6"), ("/badges", "0.5"),
        ("/classification", "0.5"), ("/lexicon", "0.5"), ("/facilities", "0.5"),
        ("/compare", "0.5"), ("/api", "0.5"), ("/install", "0.5"), ("/about", "0.4"),
        ("/credits", "0.3"), ("/changelog", "0.3"), ("/search", "0.3"),
        ("/submit", "0.5"), ("/login", "0.2"), ("/register", "0.2"),
        ("/control", "0.2"), ("/favorites", "0.2"), ("/notifications", "0.2"),
        ("/offline", "0.2"), ("/ai-settings", "0.3"), ("/promote", "0.6"),
        ("/support", "0.5"), ("/profile/edit", "0.3"), ("/settings", "0.2"),
        ("/permissions", "0.1"),
    ]
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
             'xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for u, pri in weighted:
        lines.append(f"  <url><loc>{html.escape(base + u)}</loc>"
                     f"<lastmod>{today}</lastmod><changefreq>weekly</changefreq>"
                     f"<priority>{pri}</priority></url>")
    for a in C.ANOMALIES:
        lines.append(f"  <url><loc>{html.escape(base + '/archive/' + a['id'].lower())}</loc>"
                     f"<lastmod>{today}</lastmod><changefreq>monthly</changefreq>"
                     f"<priority>0.6</priority></url>")
    lines.append("</urlset>")
    return Response("\n".join(lines), media_type="application/xml")


@app.get("/health")
async def health():
    return ok({"status": "alive", "db": D.stats()})
