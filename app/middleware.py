# -*- coding: utf-8 -*-
"""
玄帷 · 企业级 HTTP 中间件：安全头 / GZip / 限流 / 请求追踪 / 缓存
作者署名：玄编
"""
import time
import gzip
import uuid
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """注入企业级安全响应头"""
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault("X-XSS-Protection", "1; mode=block")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Permissions-Policy", "geolocation=(), microphone=(), camera=()")
        # CSP：宽松到允许本站字体/内联样式/图片，但阻断外部注入
        csp = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline'; "
            "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
            "font-src 'self' https://fonts.gstatic.com data:; "
            "img-src 'self' data: blob: https:; "
            "connect-src 'self' https://open.bigmodel.cn https://*.bigmodel.cn; "
            "object-src 'none'; "
            "frame-src 'self'; "
            "frame-ancestors 'self'; "
            "base-uri 'self'; "
            "form-action 'self'"
        )
        response.headers.setdefault("Content-Security-Policy", csp)
        response.headers.setdefault("X-Request-ID", uuid.uuid4().hex[:16])
        response.headers.setdefault("Server", "XuanVeil/3.2")
        response.headers.setdefault("Cross-Origin-Opener-Policy", "same-origin")
        response.headers.setdefault("Cross-Origin-Resource-Policy", "same-origin")
        response.headers.setdefault("X-Permitted-Cross-Domain-Policies", "none")
        response.headers.setdefault("X-Accel-Buffering", "no")
        return response


class GZipMiddleware(BaseHTTPMiddleware):
    """压缩响应体，节省带宽"""
    def __init__(self, app, minimum_size=500):
        super().__init__(app)
        self.minimum_size = minimum_size

    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        accept = request.headers.get("accept-encoding", "")
        if "gzip" not in accept:
            return response
        content_type = response.headers.get("content-type", "")
        # SSE 流式响应绝不能被压缩缓冲，否则前端收不到实时增量
        if "text/event-stream" in content_type or response.headers.get("x-no-compress"):
            return response
        if not any(t in content_type for t in ("text/", "application/json", "application/javascript", "image/svg")):
            return response
        # 读取 body
        body = b""
        async for chunk in response.body_iterator:
            body += chunk
        from starlette.responses import Response
        headers = dict(response.headers)
        # 必须移除 Content-Length，否则与实际 body 长度不符导致客户端 IncompleteRead
        headers.pop("content-length", None)
        headers.pop("Content-Length", None)
        if len(body) < self.minimum_size:
            return Response(content=body, status_code=response.status_code, headers=headers, media_type=response.media_type)
        compressed = gzip.compress(body, compresslevel=6)
        headers["Content-Encoding"] = "gzip"
        headers["Vary"] = "Accept-Encoding"
        return Response(content=compressed, status_code=response.status_code, headers=headers, media_type=response.media_type)


class RateLimitMiddleware(BaseHTTPMiddleware):
    """对写操作与API做IP级限流"""
    def __init__(self, app, limiter=None):
        super().__init__(app)
        self.limiter = limiter
        # AI 独立限流器
        from collections import defaultdict
        import threading
        self._lock = threading.Lock()
        self._hits = defaultdict(list)

        class _AI:
            def check(_self, key):
                import time as _t
                now = _t.time()
                with self._lock:
                    q = self._hits[key]
                    while q and q[0] < now - 60:
                        q.pop(0)
                    if len(q) >= 24:
                        return False
                    q.append(now)
                    return True
        self.ai_limiter = _AI()

    async def dispatch(self, request: Request, call_next):
        # 请求体大小防护（2MB 上限，防止超大 POST 拖垮服务）
        try:
            cl = int(request.headers.get("content-length", "0") or 0)
        except Exception:
            cl = 0
        if cl > 2 * 1024 * 1024:
            from fastapi.responses import JSONResponse
            return JSONResponse({"ok": False, "error": "PAYLOAD TOO LARGE"}, status_code=413)
        if self.limiter and (request.method in ("POST", "PUT", "DELETE") or request.url.path.startswith("/api/")):
            ip = request.client.host if request.client else "unknown"
            # AI 接口单独更严格的配额（每人每分钟 24 次），防止刷爆免费额度
            if request.url.path.startswith("/api/ai/"):
                if not self.ai_limiter.check(ip):
                    from fastapi.responses import JSONResponse
                    return JSONResponse({"ok": False, "error": "AI 请求过于频繁，请稍后再试 / AI RATE LIMITED"}, status_code=429)
            if not self.limiter.check(ip):
                from fastapi.responses import JSONResponse
                return JSONResponse({"ok": False, "error": "请求过于频繁，请稍后再试 / RATE LIMITED"}, status_code=429)
        return await call_next(request)


class TimingMiddleware(BaseHTTPMiddleware):
    """响应时间追踪"""
    async def dispatch(self, request: Request, call_next):
        start = time.time()
        response = await call_next(request)
        elapsed = (time.time() - start) * 1000
        response.headers.setdefault("X-Response-Time", f"{elapsed:.1f}ms")
        return response
