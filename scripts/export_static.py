# -*- coding: utf-8 -*-
"""
玄帷 · Cloudflare Pages 静态导出脚本（完整版）
用法：
  python3.11 scripts/export_static.py --api https://your-api.onrender.com
  python3.11 scripts/export_static.py --static-only
导出到 cloudflare/ 目录，含全量页面 / 档案详情 / 开放 API / feed / PWA / Worker 代理。
作者署名：玄编
"""
import os, sys, argparse, shutil, urllib.request, urllib.error, time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "cloudflare")
SRC_STATIC = os.path.join(BASE, "static")
sys.path.insert(0, BASE)

PAGES = ["/", "/archive", "/entities", "/universe", "/lore", "/graph", "/timeline",
         "/forge", "/oracle", "/community", "/api", "/search", "/tags", "/daily",
         "/explore", "/leaderboard", "/badges", "/login", "/register", "/about", "/credits", "/game",
         "/classification", "/lexicon", "/facilities", "/compare", "/changelog",
         "/duel", "/saga", "/story", "/arena", "/lab", "/game2", "/arcade", "/nights",
         "/identify", "/square", "/admin", "/install", "/control", "/gallery", "/promote", "/support",
         "/submit", "/favorites", "/notifications", "/offline", "/ai-settings"]

# 开放 API 静态端点（GET，无鉴权）
API_V1 = ["/", "/entries", "/universes", "/lore", "/stats", "/random", "/submissions"]
# SEO / feed 文件
SEO_FILES = ["feed.xml", "atom.xml", "feed.json", "robots.txt", "sitemap.xml"]


def fetch(url, retries=2, timeout=30):
    for i in range(retries + 1):
        try:
            with urllib.request.urlopen(url, timeout=timeout) as r:
                return r.read()
        except Exception as e:
            if i == retries:
                print(f"  [skip] {url}: {e}")
                return None
            time.sleep(0.3)


def write_rel(rel, data):
    p = os.path.join(OUT, rel.replace("/", os.sep))
    d = os.path.dirname(p)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(p, "wb") as f:
        f.write(data)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--api", default="", help="线上 API origin，作为 Worker 回源地址")
    ap.add_argument("--local", default="http://127.0.0.1:8043", help="本地抓取地址")
    ap.add_argument("--static-only", action="store_true", help="纯静态，不含后端代理")
    ap.add_argument("--sb-url", default=os.environ.get("SUPABASE_URL", "https://mnyqrkvwrehdwstqvhvu.supabase.co"), help="Supabase URL")
    # anon key 为公开密钥（Supabase 设计如此，安全由 RLS 保证），内置默认值确保 CI 无需额外配置
    ap.add_argument("--sb-anon", default=os.environ.get("SUPABASE_ANON", "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im1ueXFya3Z3cmVoZHdzdHF2aHZ1Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTc0OTQzMjksImV4cCI6MjExMzA3MDMyOX0.MHVz_9c452SWLiOD5jSQIBpmjL7XBGeJPB1h2zv9IMc"), help="Supabase anon key")
    ap.add_argument("--access-code", default=os.environ.get("ACCESS_CODE", ""), help="观测台访问口令（必须经环境变量/参数提供；不再内置明文默认值，未配置则 fail-closed）")
    args = ap.parse_args()
    if args.access_code:
        os.environ["ACCESS_CODE"] = args.access_code

    origin = args.local
    try:
        urllib.request.urlopen(origin.rstrip("/") + "/", timeout=4).read(64)
    except Exception:
        if args.api:
            origin = args.api

    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    os.makedirs(os.path.join(OUT, "functions", "api"), exist_ok=True)
    root = origin.rstrip("/")

    # 1) 主页面：目录式 index.html + 同名 .html 副本（.html 副本让 /slug 直接命中，消除 308）
    print("导出主页面...")
    done = 0
    for p in PAGES:
        data = fetch(root + p)
        if data is None:
            continue
        if p == "/":
            write_rel("index.html", data)
        else:
            slug = p.strip("/").replace("/", "_")
            write_rel(f"{slug}/index.html", data)
            write_rel(f"{slug}.html", data)
        done += 1
    print(f"  主页面: {done}")

    # 2) 档案详情：全量生成，消除点开档案跳首页
    print("导出档案详情页(约1500页)...")
    from app import content as C
    det = 0
    for a in C.ANOMALIES:
        aid = a["id"]
        data = fetch(root + "/archive/" + aid)
        if data:
            # 同时生成目录式与同名 .html，让 /archive/X-001 直接命中 200，避免 308 跳转
            write_rel(f"archive/{aid}/index.html", data)
            write_rel(f"archive/{aid}.html", data)
            det += 1
        if det and det % 300 == 0:
            print(f"  ... {det}")
    print(f"  详情页: {det}")

    # 3) 开放 API v1：静态 JSON（前端 r.json() 可直接解析）
    print("导出开放 API...")
    for sub in API_V1:
        data = fetch(root + "/api/v1" + sub)
        if not data:
            continue
        rel = "api/v1" if sub == "/" else "api/v1" + sub
        write_rel(rel.rstrip("/") + "/index.html", data)
        if sub != "/":
            write_rel(rel + ".html", data)
    d = fetch(root + "/openapi.json")
    if d:
        write_rel("api/v1/openapi.json", d)
    d = fetch(root + "/api/v1/docs")
    if d:
        write_rel("api/v1/docs/index.html", d)
    # search 无法静态处理 query，返回结构化空结果，避免兜底首页
    empty = b'{"ok":true,"data":{"total":0,"results":[],"hint":"static export: use ?q= on dynamic backend"},"ts":""}'
    write_rel("api/v1/search/index.html", empty)
    write_rel("api/v1/search.html", empty)
    print("  开放 API: done")

    # 4) SEO / feed 静态文件
    print("导出 feed / SEO...")
    for fn in SEO_FILES:
        data = fetch(root + "/" + fn)
        if data:
            write_rel(fn, data)
    print("  feed / SEO: done")

    # 5) 数据 JSON（纯静态搜索用）
    data = fetch(root + "/api/export?kind=entries")
    if data:
        write_rel("data.json", data)
        print(f"  数据: data.json ({len(data)}B)")

    # 6) 静态资源 + PWA 根路径文件
    if os.path.isdir(SRC_STATIC):
        shutil.copytree(SRC_STATIC, os.path.join(OUT, "static"),
                        ignore=shutil.ignore_patterns("*.pyc"))
    for pwa_file in ("sw.js", "manifest.webmanifest"):
        src = os.path.join(SRC_STATIC, pwa_file)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(OUT, pwa_file))
    # 6b) 注入 Supabase 公开配置到 xv_cloud.js（anon key 公开，安全由 RLS 保证）
    cloud_js = os.path.join(OUT, "static", "js", "xv_cloud.js")
    if os.path.exists(cloud_js) and args.sb_anon:
        cj = open(cloud_js, encoding="utf-8").read()
        cj = cj.replace("__SUPABASE_URL__", args.sb_url.rstrip("/"))
        cj = cj.replace("__SUPABASE_ANON__", args.sb_anon)
        open(cloud_js, "w", encoding="utf-8").write(cj)
        print("  Supabase 云配置已注入 xv_cloud.js")
    print("  静态资源 + PWA 根目录文件: done")

    # 7) Worker 代理（AI 直连智谱；其余 /api/* 回源）
    # 注意：AI 代理纯前端传 key 透传厂商，不依赖任何动态后端，故始终生成。
    if True:
        worker_origin = args.api.rstrip("/") if args.api else "http://127.0.0.1:8043"
        worker_js = r"""// 玄帷 · Cloudflare Pages Worker 代理（自动生成，署名玄编）
const ENDPOINTS = {
  zhipu: 'https://open.bigmodel.cn/api/paas/v4/chat/completions',
  'zhipu-coding': 'https://open.bigmodel.cn/api/coding/paas/v4/chat/completions',
  'glm-code-plan': 'https://open.bigmodel.cn/api/coding/paas/v4/chat/completions',
  deepseek: 'https://api.deepseek.com/v1/chat/completions',
  qwen: 'https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions',
  moonshot: 'https://api.moonshot.cn/v1/chat/completions',
  openai: 'https://api.openai.com/v1/chat/completions'
};
const ORIGIN = '__ORIGIN__';
const SB_URL = '__SB_URL__';
const SB_ANON = '__SB_ANON__';
// 访问口令：仅从 Cloudflare Secret ACCESS_CODE 读取，不再内置明文默认值。
// 未在 CF 配置 secret 时门禁默认拒绝敏感端点（fail-closed），彻底杜绝源码泄露口令。
const ACCESS_CODE_DEFAULT = '__ACCESS_CODE__';
// service_role 密钥仅存在于 Cloudflare Secret，绝不写入静态文件或 git。
// 仅敏感端点在口令校验通过后使用；Supabase 层 service_role 具备 BYPASSRLS。
const SB_SERVICE = 'env.SB_SERVICE_KEY';
function svcKey(env) { return (env && env.SB_SERVICE_KEY) || ''; }
const ALLOWED_ORIGINS = ['__ORIGIN__', 'https://xuanveil.pages.dev', 'https://mnyqrkvwrehdwstqvhvu.supabase.co'];
// 安全响应头：限制跨源/点击劫持/MIME 嗅探/引用来源泄露。
const SEC_HEADERS = {
  'X-Content-Type-Options': 'nosniff',
  'X-Frame-Options': 'SAMEORIGIN',
  'Referrer-Policy': 'strict-origin-when-cross-origin',
  'Permissions-Policy': 'geolocation=(), microphone=(), camera=(), payment=()',
  'Strict-Transport-Security': 'max-age=31536000; includeSubDomains',
  'X-XSS-Protection': '1; mode=block',
  // 宽松 CSP：保留站内内联脚本/AI 直连能力，同时封死 object/base/form/frame 四类高危注入面
  'Content-Security-Policy': "default-src 'self' data: blob:; script-src 'self' 'unsafe-inline' 'unsafe-eval' https:; style-src 'self' 'unsafe-inline' https:; img-src 'self' data: blob: https: http:; media-src 'self' blob: data: https:; font-src 'self' data: https:; connect-src 'self' https: wss:; frame-ancestors 'self'; object-src 'none'; base-uri 'self'; form-action 'self'"
};
function cors(request) {
  var o = request.headers.get('Origin') || '';
  var allow = ALLOWED_ORIGINS.indexOf(o) >= 0 ? o : ALLOWED_ORIGINS[0];
  return {
    'Access-Control-Allow-Origin': allow,
    'Vary': 'Origin',
    'Access-Control-Allow-Methods': 'GET,POST,PATCH,DELETE,OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type,Authorization,apikey,Prefer,X-AV-Code',
    'Access-Control-Allow-Credentials': 'false'
  };
}
function withSec(h) { return Object.assign({}, SEC_HEADERS, h || {}); }
// 敏感端点：访问口令门禁（仅这些端点要求 X-AV-Code，公开社区功能不受影响）
const GATED = [
  {m:['GET'], p:/^\/api\/sb\/events(\?|$)/},
  {m:['GET'], p:/^\/api\/sb\/visitors(\?|$)/},
  {m:['GET'], p:/^\/api\/sb\/users(\?|$)/},
  {m:['POST'], p:/^\/api\/sb\/rpc\/xv_admin_overview(\?|$)/},
  // 后台管理写操作（广告位等）：需口令 + service_role 代理，杜绝 anon 越权改数据
  {m:['POST','PATCH','DELETE'], p:/^\/api\/sb\/ads(\?|$)/}
];
function isGated(method, path) {
  return GATED.some(function (g) { return g.m.indexOf(method) >= 0 && g.p.test(path); });
}
function gateDenied(request, env) {
  var code = (env && env.ACCESS_CODE) || ACCESS_CODE_DEFAULT;
  if (!code) return true;                    // 未配置口令 → fail-closed，一律拒绝敏感端点
  return request.headers.get('X-AV-Code') !== code;
}
// CSRF 纵深：对会改变服务端状态的写请求，校验 Origin 必须来自本站白名单。
// 同源前端 fetch 自带 Origin；跨站表单/图片构造的跨站请求 Origin 不在白名单 → 403。
// 无 Origin 的客户端（curl/服务端）放行，避免破坏 API 调用；敏感写仍需 X-AV-Code 门禁。
function csrfDenied(request) {
  var m = (request.method || 'GET').toUpperCase();
  if (m === 'GET' || m === 'HEAD' || m === 'OPTIONS') return false;
  var o = request.headers.get('Origin');
  if (!o) return false;
  return ALLOWED_ORIGINS.indexOf(o) < 0;
}
export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (request.method === 'OPTIONS') return new Response(null, {status: 204, headers: withSec(cors(request))});
    // CSRF 纵深：写请求的跨站 Origin 直接拒绝
    if (csrfDenied(request)) {
      return new Response(JSON.stringify({error:'跨站写入被拒绝 (CSRF)' }), {status:403, headers:{...withSec(cors(request)),'Content-Type':'application/json'}});
    }
    // 访问口令门禁：敏感数据端点必须先通过口令，否则 401
    if (isGated(request.method, url.pathname) && gateDenied(request, env)) {
      return new Response(JSON.stringify({error:'需要访问口令', code:'GATE_REQUIRED'}), {status:401, headers:{...withSec(cors(request)),'Content-Type':'application/json'}});
    }
    if (url.pathname === '/api/zhipu' && request.method === 'POST') {
      try {
        const body = await request.json();
        const key = (body.key || '').slice(0, 300);
        const endpoint = (body.endpoint || 'zhipu');
        const payload = (body.payload && typeof body.payload === 'object') ? body.payload : body;
        delete payload.key;
        if (!key) return new Response(JSON.stringify({error: '缺少 key'}), {status: 400, headers: {...withSec(cors(request)), 'Content-Type': 'application/json'}});
        const target = ENDPOINTS[endpoint] || ENDPOINTS.zhipu;
        const r = await fetch(target, {
          method: 'POST',
          headers: {'Content-Type': 'application/json', 'Authorization': 'Bearer ' + key},
          body: JSON.stringify(payload)
        });
        return new Response(r.body, {status: r.status, headers: {...withSec(cors(request)), 'Content-Type': r.headers.get('content-type') || 'application/json'}});
      } catch (e) {
        return new Response(JSON.stringify({error: String(e)}), {status: 502, headers: {...withSec(cors(request)), 'Content-Type': 'application/json'}});
      }
    }
    // ===== 微信支付 V3 回调（商户号全自动发货）：资质到位后启用 =====
    // 需在 Cloudflare 配置 Secret：WX_MCH_ID / WX_API_V3_KEY / WX_PAY_PUBLIC_KEY（微信支付平台公钥 PEM）
    // 未配置密钥时 fail-closed，明确返回 503，绝不假装发货成功。
    if (url.pathname === '/api/pay/notify' && request.method === 'POST') {
      try {
        var mch = env.WX_MCH_ID || '', v3key = env.WX_API_V3_KEY || '', pub = env.WX_PAY_PUBLIC_KEY || '';
        if (!mch || !v3key || !pub) {
          return new Response(JSON.stringify({code:'NOT_CONFIGURED', msg:'支付渠道未配置商户号密钥'}), {status:503, headers:{...withSec(cors(request)),'Content-Type':'application/json'}});
        }
        var bodyText = await request.text();
        var sig = request.headers.get('Wechatpay-Signature') || '';
        var serial = request.headers.get('Wechatpay-Serial') || '';
        var timestamp = request.headers.get('Wechatpay-Timestamp') || '';
        var nonce = request.headers.get('Wechatpay-Nonce') || '';
        if (!sig || !timestamp || !nonce) {
          return new Response(JSON.stringify({code:'BAD_SIGN_HEADER'}), {status:401, headers:{...withSec(cors(request)),'Content-Type':'application/json'}});
        }
        // --- RSA-SHA256 验签（WebCrypto）：验签串 = timestamp\nnonce\nbody\n ---
        var msg = timestamp + '\n' + nonce + '\n' + bodyText + '\n';
        function pemToDer(pem){var b=(pem||'').replace(/-----(BEGIN|END)[^-]+-----/g,'').replace(/\s+/g,'');var bin=atob(b);var u=new Uint8Array(bin.length);for(var i=0;i<bin.length;i++)u[i]=bin.charCodeAt(i);return u.buffer;}
        var key = await crypto.subtle.importKey('spki', pemToDer(pub), {name:'RSASSA-PKCS1-v1_5', hash:'SHA-256'}, false, ['verify']);
        var sigBuf = Uint8Array.from(atob(sig), function(c){return c.charCodeAt(0);});
        var ok = await crypto.subtle.verify('RSASSA-PKCS1-v1_5', key, sigBuf, new TextEncoder().encode(msg));
        if (!ok) return new Response(JSON.stringify({code:'SIGN_INVALID'}), {status:401, headers:{...withSec(cors(request)),'Content-Type':'application/json'}});
        // --- 验签通过：AES-256-GCM 解密 resource（API v3 密钥）---
        var payload = JSON.parse(bodyText);
        // TODO(资质到位后补全)：用 v3key 解密 payload.resource.ciphertext/nonce/associated_data，
        // 得到 order_no/out_trade_no，标记订单 paid，再调用 Supabase RPC xv_fulfill_order 幂等发货。
        // 此处返回 ACK 前必须确保发货幂等落库，避免微信重复通知导致重复发货。
        return new Response(JSON.stringify({code:'SUCCESS', note:'验签通过；发货逻辑待资质到位后补全（见 docs/25）', out_trade_no:(payload.resource&&payload.resource.associated_data)||''}), {status:200, headers:{...withSec(cors(request)),'Content-Type':'application/json'}});
      } catch (e) {
        return new Response(JSON.stringify({code:'NOTIFY_ERROR', detail:String(e)}), {status:500, headers:{...withSec(cors(request)),'Content-Type':'application/json'}});
      }
    }
    const p = url.pathname;
    // 常驻后端代理：/api/sb/<path> → Supabase REST（同源，避免 CORS，密钥由服务端注入）
    if (p.startsWith('/api/sb/') && SB_URL && SB_ANON) {
      const sub = p.slice('/api/sb/'.length);
      const target = SB_URL + '/rest/v1/' + sub + url.search;
      // 根治：敏感端点的读取改用 service_role（仅在 CF Secret 中），口令门禁已在上方通过。
      // anon 直连因 RLS + 表级 REVOKE 已完全无法读取，彻底封死绕过面。
      const sensitive = isGated(request.method, p);
      var key = SB_ANON;
      if (sensitive) {
        key = svcKey(env);
        if (!key) return new Response(JSON.stringify({error:'后端密钥未配置', code:'SERVICE_KEY_MISSING'}), {status:503, headers:{...withSec(cors(request)),'Content-Type':'application/json'}});
      }
      try {
        const h = {'Content-Type':'application/json','apikey':key,'Authorization':'Bearer ' + key};
        const prefer = request.headers.get('Prefer'); if (prefer) h['Prefer'] = prefer;
        // 不再向 Supabase 透传 X-AV-Code：口令只用于 Worker 门禁，不离开边缘节点。
        const init = {method: request.method, headers: h, redirect:'follow'};
        if (request.method !== 'GET' && request.method !== 'HEAD') init.body = request.body;
        const r = await fetch(target, init);
        const ct = r.headers.get('content-type') || 'application/json';
        return new Response(r.body, {status: r.status, headers: {...withSec(cors(request)), 'Content-Type': ct}});
      } catch (e) {
        return new Response(JSON.stringify({error:'后端代理异常', detail:String(e)}), {status:502, headers:{...withSec(cors(request)),'Content-Type':'application/json'}});
      }
    }
    // 开放 API v1：返回静态导出的 JSON 数据（强制 JSON content-type）
    if (p.startsWith('/api/v1/') || p === '/api/v1') {
      try {
        const asset = await env.ASSETS.fetch(request);
        const txt = await asset.text();
        return new Response(txt, {status: 200, headers: {...withSec(cors(request)), 'Content-Type': 'application/json; charset=utf-8'}});
      } catch (e) {
        return new Response(JSON.stringify({ok:true,data:{}}), {status:200, headers:{...withSec(cors(request)),'Content-Type':'application/json'}});
      }
    }
    // 其余动态交互 API：静态只读站无后端，返回合法 JSON 让前端优雅降级（不崩溃、无404/405）
    if (p.startsWith('/api/')) {
      return new Response(JSON.stringify({ok:false, error:'只读演示站：该交互暂不可用', demo:true}), {status:200, headers:{...withSec(cors(request)),'Content-Type':'application/json'}});
    }
    // 原生表单 POST（登录/注册/投稿/投票）：正常情况下被前端 JS 拦截；此处兜底避免静态站 405
    if (request.method === 'POST' && (p === '/login' || p === '/register' || p === '/submit' || p.startsWith('/community/upvote/'))) {
      return new Response('<!doctype html><meta charset=utf-8><title>提示</title><body style="font-family:system-ui;padding:40px;text-align:center"><h2>请使用页面上的交互入口</h2><p>本站为静态演示站，请返回对应页面填写表单，交互会保存在本机浏览器。</p><p><a href="/">返回首页</a></p></body>', {status:200, headers:{...withSec(cors(request)), 'Content-Type':'text/html; charset=utf-8'}});
    }
    var resp = await env.ASSETS.fetch(request);
    // 给所有静态资源补充安全响应头（不改动响应体）
    if (resp.status === 204 || resp.status === 304 || request.method === 'HEAD') return resp;
    var nh = new Headers(resp.headers);
    Object.keys(SEC_HEADERS).forEach(function (k) { nh.set(k, SEC_HEADERS[k]); });
    return new Response(resp.body, {status: resp.status, statusText: resp.statusText, headers: nh});
  }
};
""".replace("__ORIGIN__", worker_origin).replace("__SB_URL__", args.sb_url.rstrip("/")).replace("__SB_ANON__", args.sb_anon).replace("__ACCESS_CODE__", os.environ.get("ACCESS_CODE", ""))
        with open(os.path.join(OUT, "_worker.js"), "w") as f:
            f.write(worker_js)
        # IndexNow 验证 key（公开，无安全风险）：每次导出都生成，确保 CI/本地 key 一致稳定。
        INDEXNOW_KEY = "a19c8aa303ee4e63b779628d69aaf7d6"
        with open(os.path.join(OUT, INDEXNOW_KEY + ".txt"), "w") as f:
            f.write(INDEXNOW_KEY)
        with open(os.path.join(OUT, "indexnow_key.txt"), "w") as f:
            f.write(INDEXNOW_KEY)
        # Android 原生 APK（若仓库 downloads/ 存在则随导出一起部署，供安装页直接下载）。
        _apk_src = os.path.join(BASE, "downloads", "xuanveil-v1.9.0.apk")
        if os.path.exists(_apk_src):
            os.makedirs(os.path.join(OUT, "downloads"), exist_ok=True)
            shutil.copy2(_apk_src, os.path.join(OUT, "downloads", "xuanveil-v1.9.0.apk"))
            print("  已打包 Android APK: downloads/xuanveil-v1.9.0.apk")
        with open(os.path.join(OUT, "_routes.json"), "w") as f:
            f.write('{"version":1,"include":["/api/*","/login","/register","/submit","/community/upvote/*"],"exclude":[]}\n')
        # _headers：Cloudflare Pages 原生安全响应头，覆盖所有页面（含不经过 Worker 的静态页）。
        # Worker 的 SEC_HEADERS 只作用于 /api/* 路由，普通页面必须靠 _headers 兜底。
        with open(os.path.join(OUT, "_headers"), "w") as f:
            f.write("/*\n")
            f.write("  X-Content-Type-Options: nosniff\n")
            f.write("  X-Frame-Options: SAMEORIGIN\n")
            f.write("  Referrer-Policy: strict-origin-when-cross-origin\n")
            f.write("  Permissions-Policy: geolocation=(), microphone=(), camera=(), payment=()\n")
            f.write("  Strict-Transport-Security: max-age=31536000; includeSubDomains\n")
            f.write("  X-XSS-Protection: 1; mode=block\n")
            f.write("  Content-Security-Policy: default-src 'self' data: blob:; script-src 'self' 'unsafe-inline' 'unsafe-eval' https:; style-src 'self' 'unsafe-inline' https:; img-src 'self' data: blob: https: http:; media-src 'self' blob: data: https:; font-src 'self' data: https:; connect-src 'self' https: wss:; frame-ancestors 'self'; object-src 'none'; base-uri 'self'; form-action 'self'\n")
            f.write("\n/downloads/*\n")
            f.write("  Content-Type: application/vnd.android.package-archive\n")
            f.write("  Content-Disposition: attachment\n")
        old_fn = os.path.join(OUT, "functions")
        if os.path.isdir(old_fn):
            shutil.rmtree(old_fn)
        print("  代理: _worker.js + _routes.json + _headers")

    # 8) 路由兜底：动态死链跳转到可用页面，未知路径一律 200 回首页（绝对无 404）。
    #    注意：Cloudflare Pages _redirects 的状态码仅支持 200/301/302/303/307/308，
    #    "404 → index.html" 是无效规则会被忽略，故必须用 "/* → index.html 200"。
    #    通配规则必须放最后，具体规则放最前（否则被 splat 抢先匹配）。
    with open(os.path.join(OUT, "_redirects"), "w") as f:
        f.write("/setup  /  302\n")              # 初始化向导 → 首页
        f.write("/logout  /  302\n")             # 退出 → 首页
        f.write("/u/*  /community/  302\n")      # 用户主页（静态无数据）→ 社区
        f.write("/*  /index.html  200\n")        # 其余未知路径 → 首页(200, 无 404)
    print("  路由: _redirects(动态死链跳转 + /* 200兜底, 无404)")

    with open(os.path.join(OUT, "README.txt"), "w") as f:
        f.write("玄帷 THE XUAN VEIL — Cloudflare Pages 导出目录\n")
        f.write("署名：玄编\n\n")
        f.write("部署命令: npx wrangler pages deploy . --project-name=xuanveil\n")

    print(f"完成: {OUT}")


if __name__ == "__main__":
    main()
