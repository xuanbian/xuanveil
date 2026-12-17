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
         "/identify", "/square",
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
    args = ap.parse_args()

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
const CORS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'GET,POST,PATCH,DELETE,OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type,Authorization,apikey,Prefer'
};
export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (request.method === 'OPTIONS') return new Response(null, {status: 204, headers: CORS});
    if (url.pathname === '/api/zhipu' && request.method === 'POST') {
      try {
        const body = await request.json();
        const key = (body.key || '').slice(0, 300);
        const endpoint = (body.endpoint || 'zhipu');
        const payload = (body.payload && typeof body.payload === 'object') ? body.payload : body;
        delete payload.key;
        if (!key) return new Response(JSON.stringify({error: '缺少 key'}), {status: 400, headers: {...CORS, 'Content-Type': 'application/json'}});
        const target = ENDPOINTS[endpoint] || ENDPOINTS.zhipu;
        const r = await fetch(target, {
          method: 'POST',
          headers: {'Content-Type': 'application/json', 'Authorization': 'Bearer ' + key},
          body: JSON.stringify(payload)
        });
        return new Response(r.body, {status: r.status, headers: {...CORS, 'Content-Type': r.headers.get('content-type') || 'application/json'}});
      } catch (e) {
        return new Response(JSON.stringify({error: String(e)}), {status: 502, headers: {...CORS, 'Content-Type': 'application/json'}});
      }
    }
    const p = url.pathname;
    // 常驻后端代理：/api/sb/<path> → Supabase REST（同源，避免 CORS，anon key 由服务端注入）
    if (p.startsWith('/api/sb/') && SB_URL && SB_ANON) {
      const sub = p.slice('/api/sb/'.length);
      const target = SB_URL + '/rest/v1/' + sub + url.search;
      try {
        const h = {'Content-Type':'application/json','apikey':SB_ANON,'Authorization':'Bearer ' + SB_ANON};
        const prefer = request.headers.get('Prefer'); if (prefer) h['Prefer'] = prefer;
        const init = {method: request.method, headers: h, redirect:'follow'};
        if (request.method !== 'GET' && request.method !== 'HEAD') init.body = request.body;
        const r = await fetch(target, init);
        const ct = r.headers.get('content-type') || 'application/json';
        return new Response(r.body, {status: r.status, headers: {...CORS, 'Content-Type': ct}});
      } catch (e) {
        return new Response(JSON.stringify({error:'后端代理异常', detail:String(e)}), {status:502, headers:{...CORS,'Content-Type':'application/json'}});
      }
    }
    // 开放 API v1：返回静态导出的 JSON 数据（强制 JSON content-type）
    if (p.startsWith('/api/v1/') || p === '/api/v1') {
      try {
        const asset = await env.ASSETS.fetch(request);
        const txt = await asset.text();
        return new Response(txt, {status: 200, headers: {...CORS, 'Content-Type': 'application/json; charset=utf-8'}});
      } catch (e) {
        return new Response(JSON.stringify({ok:true,data:{}}), {status:200, headers:{...CORS,'Content-Type':'application/json'}});
      }
    }
    // 其余动态交互 API：静态只读站无后端，返回合法 JSON 让前端优雅降级（不崩溃、无404/405）
    if (p.startsWith('/api/')) {
      return new Response(JSON.stringify({ok:false, error:'只读演示站：该交互暂不可用', demo:true}), {status:200, headers:{...CORS,'Content-Type':'application/json'}});
    }
    // 原生表单 POST（登录/注册/投稿/投票）：正常情况下被前端 JS 拦截；此处兜底避免静态站 405
    if (request.method === 'POST' && (p === '/login' || p === '/register' || p === '/submit' || p.startsWith('/community/upvote/'))) {
      return new Response('<!doctype html><meta charset=utf-8><title>提示</title><body style="font-family:system-ui;padding:40px;text-align:center"><h2>请使用页面上的交互入口</h2><p>本站为静态演示站，请返回对应页面填写表单，交互会保存在本机浏览器。</p><p><a href="/">返回首页</a></p></body>', {status:200, headers:{...CORS, 'Content-Type':'text/html; charset=utf-8'}});
    }
    return env.ASSETS.fetch(request);
  }
};
""".replace("__ORIGIN__", worker_origin).replace("__SB_URL__", args.sb_url.rstrip("/")).replace("__SB_ANON__", args.sb_anon)
        with open(os.path.join(OUT, "_worker.js"), "w") as f:
            f.write(worker_js)
        with open(os.path.join(OUT, "_routes.json"), "w") as f:
            f.write('{"version":1,"include":["/api/*","/login","/register","/submit","/community/upvote/*"],"exclude":[]}\n')
        old_fn = os.path.join(OUT, "functions")
        if os.path.isdir(old_fn):
            shutil.rmtree(old_fn)
        print("  代理: _worker.js + _routes.json")

    # 8) 路由兜底：动态死链跳转到可用页面，未知路径一律 200 回首页（绝对无 404）。
    #    注意：Cloudflare Pages _redirects 的状态码仅支持 200/301/302/303/307/308，
    #    "404 → index.html" 是无效规则会被忽略，故必须用 "/* → index.html 200"。
    #    通配规则必须放最后，具体规则放最前（否则被 splat 抢先匹配）。
    with open(os.path.join(OUT, "_redirects"), "w") as f:
        f.write("/admin  /login/  302\n")        # 管理后台 → 登录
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
