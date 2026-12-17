# -*- coding: utf-8 -*-
"""
玄帷 · Supabase 适配层（大规模投稿后端）
用 HTTP REST (PostgREST) 访问 Supabase PostgreSQL，零第三方 SDK 依赖。
通过环境变量启用：
  SUPABASE_URL   = https://xxxx.supabase.co
  SUPABASE_KEY   = service_role 或 anon key（视 RLS 策略）
未配置时所有函数安全降级为 None，应用继续用本地 SQLite。

作者署名：玄编
"""
import os
import json
import urllib.request
import urllib.error
from datetime import datetime

URL = ""
KEY = ""
ENABLED = False
TABLE = "submissions"
HEADERS = {}


def reload():
    """从环境变量 / data/integrations.json 重新加载配置（/setup 保存后即时生效）。"""
    global URL, KEY, ENABLED, HEADERS
    url = os.environ.get("SUPABASE_URL", "").strip()
    key = (os.environ.get("SUPABASE_SERVICE_KEY") or os.environ.get("SUPABASE_KEY") or "").strip()
    if not url or not key:
        try:
            from . import integrations as I
            sb = I.load().get("supabase", {})
            url = url or (sb.get("url") or "").strip()
            key = key or (sb.get("service_key") or sb.get("anon_key") or "").strip()
        except Exception:
            pass
    URL = url.rstrip("/")
    KEY = key
    ENABLED = bool(URL and KEY)
    HEADERS = {
        "apikey": KEY,
        "Authorization": f"Bearer {KEY}",
        "Content-Type": "application/json",
        "Prefer": "return=representation",
    }
    return ENABLED


reload()


def _req(method, path, data=None, params=None):
    if not ENABLED:
        return None
    url = f"{URL}/rest/v1/{path}"
    if params:
        from urllib.parse import urlencode
        url += "?" + urlencode(params)
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(url, data=body, headers=HEADERS, method=method)
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            raw = r.read().decode()
            return json.loads(raw) if raw else None
    except urllib.error.HTTPError as e:
        print(f"[supabase] HTTP {e.code}: {e.read().decode()[:200]}")
        return None
    except Exception as e:
        print(f"[supabase] error: {e}")
        return None


def status():
    return {"enabled": ENABLED, "url": (URL[:28] + "...") if ENABLED else None,
            "backend": "supabase/postgrest" if ENABLED else "sqlite/local"}


def insert_submission(payload):
    """写入一条投稿，成功返回记录 dict，失败/未启用返回 None。"""
    if not ENABLED:
        return None
    row = {
        "author": payload.get("author", ""),
        "title_cn": payload.get("title_cn", ""),
        "title_en": payload.get("title_en", ""),
        "category": payload.get("category", "anomaly"),
        "universe": payload.get("universe", "xuanshu"),
        "body_cn": payload.get("body_cn", ""),
        "body_en": payload.get("body_en", ""),
        "tags": payload.get("tags", ""),
        "status": payload.get("status", "pending"),
        "source": payload.get("source", "web"),
        "created_at": payload.get("created_at", datetime.now().isoformat()),
    }
    out = _req("POST", TABLE, data=[row])
    return out[0] if isinstance(out, list) and out else None


def list_submissions(limit=50, official=False, status_eq=None):
    if not ENABLED:
        return None
    params = {"select": "*", "limit": limit, "order": "created_at.desc"}
    if official:
        params["official"] = "eq.true"
    if status_eq:
        params["status"] = f"eq.{status_eq}"
    return _req("GET", TABLE, params=params) or []


def upvote(submission_id):
    if not ENABLED:
        return None
    # 用 RPC 原子自增。云端函数若仍是旧版 RETURNS void 会返回 None，
    # 此时降级为读取当前值，保证上层总能拿到可用的票数。
    out = _req("POST", "rpc/increment_upvote", data={"row_id": submission_id})
    if isinstance(out, list) and out and isinstance(out[0], dict):
        return out[0].get("upvotes", out[0])
    if isinstance(out, (int, str)):
        return out
    # 旧版 void 函数：回读当前票数（至少让调用方拿到非零、可判断的结果）
    try:
        rows = _req("GET", TABLE, params={"select": "upvotes", "id": f"eq.{submission_id}"})
        if rows:
            return rows[0].get("upvotes")
    except Exception:
        pass
    return None


def health():
    if not ENABLED:
        return {"ok": True, "mode": "local"}
    out = _req("GET", TABLE, params={"select": "id", "limit": 1})
    return {"ok": out is not None, "mode": "supabase", "reachable": out is not None,
            "url": URL, "table": TABLE}
