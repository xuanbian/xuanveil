# -*- coding: utf-8 -*-
"""
玄帷 · 外部服务接入配置（Supabase / Cloudflare）
- 配置保存在 data/integrations.json（权限 600），不随代码提交、不暴露给前端。
- 支持两种来源：环境变量优先，其次本地配置文件 /setup 向导写入。
- 提供连通性自检：test_supabase / test_cloudflare。
作者署名：玄编
"""
import os
import json
import time
import urllib.request
import urllib.error
from datetime import datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_PATH = os.path.join(BASE, "data", "integrations.json")

DEFAULTS = {
    "supabase": {"url": "", "anon_key": "", "service_key": ""},
    "cloudflare": {"account_id": "", "api_token": "", "project_name": "xuanveil", "custom_domain": ""},
}


def load():
    cfg = json.loads(json.dumps(DEFAULTS))
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            for sec in cfg:
                if isinstance(data.get(sec), dict):
                    cfg[sec].update({k: v for k, v in data[sec].items() if isinstance(v, str)})
        except Exception as e:  # noqa
            print(f"[integrations] load failed: {e}")
    return cfg


def save(cfg):
    os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
    tmp = CONFIG_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)
    os.chmod(tmp, 0o600)
    os.replace(tmp, CONFIG_PATH)
    try:
        os.chmod(CONFIG_PATH, 0o600)
    except Exception:
        pass


def effective():
    """环境变量优先级高于本地配置。"""
    cfg = load()
    sb, cf = cfg["supabase"], cfg["cloudflare"]
    sb["url"] = os.environ.get("SUPABASE_URL", sb.get("url", "")).strip()
    sb["anon_key"] = os.environ.get("SUPABASE_ANON_KEY", sb.get("anon_key", "")).strip()
    sb["service_key"] = os.environ.get("SUPABASE_SERVICE_KEY", os.environ.get("SUPABASE_KEY", sb.get("service_key", ""))).strip()
    cf["account_id"] = os.environ.get("CLOUDFLARE_ACCOUNT_ID", cf.get("account_id", "")).strip()
    cf["api_token"] = os.environ.get("CLOUDFLARE_API_TOKEN", cf.get("api_token", "")).strip()
    cf["project_name"] = os.environ.get("CF_PAGES_PROJECT", cf.get("project_name", "xuanveil")).strip() or "xuanveil"
    return cfg


def mask(s):
    if not s:
        return ""
    return "••••••••" + s[-4:] if len(s) > 8 else "••••••••"


def public_view():
    """脱敏后的配置视图，可安全返回给管理员前端。"""
    c = effective()
    return {
        "supabase": {
            "url": c["supabase"]["url"],
            "anon_key": mask(c["supabase"]["anon_key"]),
            "service_key": mask(c["supabase"]["service_key"]),
            "has_anon": bool(c["supabase"]["anon_key"]),
            "has_service": bool(c["supabase"]["service_key"]),
            "enabled": bool(c["supabase"]["url"] and (c["supabase"]["service_key"] or c["supabase"]["anon_key"])),
            "source_env": bool(os.environ.get("SUPABASE_URL")),
        },
        "cloudflare": {
            "account_id": c["cloudflare"]["account_id"],
            "api_token": mask(c["cloudflare"]["api_token"]),
            "project_name": c["cloudflare"]["project_name"],
            "custom_domain": c["cloudflare"]["custom_domain"],
            "has_token": bool(c["cloudflare"]["api_token"]),
            "source_env": bool(os.environ.get("CLOUDFLARE_API_TOKEN")),
        },
        "config_path": "data/integrations.json",
        "updated_at": _updated_at(),
    }


def _updated_at():
    try:
        return datetime.fromtimestamp(os.path.getmtime(CONFIG_PATH)).isoformat(timespec="seconds")
    except Exception:
        return None


def _http(url, headers=None, method="GET", timeout=10):
    req = urllib.request.Request(url, headers=headers or {}, method=method)
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return {"ok": True, "status": r.status, "ms": int((time.time() - t0) * 1000),
                    "body": r.read(400).decode("utf-8", "ignore")}
    except urllib.error.HTTPError as e:
        return {"ok": False, "status": e.code, "ms": int((time.time() - t0) * 1000),
                "error": e.read(300).decode("utf-8", "ignore")}
    except Exception as e:  # noqa
        return {"ok": False, "status": 0, "ms": int((time.time() - t0) * 1000), "error": str(e)[:200]}


def test_supabase(url=None, key=None):
    cfg = effective()["supabase"]
    url = (url or cfg["url"]).rstrip("/")
    key = key or cfg["service_key"] or cfg["anon_key"]
    if not url or not key:
        return {"ok": False, "error": "缺少 Supabase URL 或 Key"}
    if not url.startswith("https://"):
        return {"ok": False, "error": "URL 必须以 https:// 开头"}
    res = _http(url + "/rest/v1/submissions?select=id&limit=1", headers={"apikey": key, "Authorization": "Bearer " + key})
    if res.get("status") == 404:
        res2 = _http(url + "/auth/v1/health", headers={"apikey": key})
        res["hint"] = "已连通 Supabase，但未找到 submissions 表，请先执行 docs/supabase-schema.sql"
        res["ok"] = bool(res2.get("ok"))
    elif res.get("status") == 401:
        res["hint"] = "Key 无效或已过期"
    return res


def test_cloudflare(account_id=None, token=None):
    cfg = effective()["cloudflare"]
    account_id = account_id or cfg["account_id"]
    token = token or cfg["api_token"]
    if not account_id or not token:
        return {"ok": False, "error": "缺少 Cloudflare Account ID 或 API Token"}
    res = _http(f"https://api.cloudflare.com/client/v4/accounts/{account_id}/pages/projects",
                headers={"Authorization": "Bearer " + token})
    if res.get("ok"):
        try:
            data = json.loads(res.get("body", "{}"))
            items = data.get("result") or []
            res["projects"] = [p.get("name") for p in items][:20]
        except Exception:
            pass
    elif res.get("status") == 403:
        res["hint"] = "Token 权限不足：需 Pages:Edit 与 Account:Read"
    return res
