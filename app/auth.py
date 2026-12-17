# -*- coding: utf-8 -*-
"""玄帷 · 会话认证（HMAC 签名 Cookie，无第三方依赖）"""
import os
import hmac
import hashlib
import json
import base64
from urllib.parse import quote, unquote

SECRET = os.environ.get("XUANVEIL_SECRET", "xuanveil-veil-of-secrets-2026-keep-it-safe")
COOKIE = "xv_session"


def _b64e(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode().rstrip("=")


def _b64d(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def make_token(uid: int, handle: str) -> str:
    payload = json.dumps({"uid": uid, "h": handle}, separators=(",", ":")).encode()
    body = _b64e(payload)
    sig = _b64e(hmac.new(SECRET.encode(), body.encode(), hashlib.sha256).digest())
    return body + "." + sig


def parse_token(token: str):
    try:
        body, sig = token.split(".", 1)
        expect = _b64e(hmac.new(SECRET.encode(), body.encode(), hashlib.sha256).digest())
        if not hmac.compare_digest(sig, expect):
            return None
        data = json.loads(_b64d(body))
        return {"uid": data["uid"], "handle": data["h"]}
    except Exception:
        return None


def current_user(request):
    token = request.cookies.get(COOKIE)
    if not token:
        return None
    return parse_token(token)


def set_cookie(response, uid, handle):
    response.set_cookie(COOKIE, make_token(uid, handle), httponly=True, samesite="lax", max_age=60 * 60 * 24 * 30, path="/")
    return response


def clear_cookie(response):
    response.delete_cookie(COOKIE, path="/")
    return response
