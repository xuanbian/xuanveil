# -*- coding: utf-8 -*-
"""
玄帷 · Cloudflare Pages 静态导出脚本
用法：
  python3.11 scripts/export_static.py --api https://your-api.onrender.com
  python3.11 scripts/export_static.py --static-only   # 纯静态（无后端）
导出到 cloudflare/ 目录，含 Pages Functions 代理模板。
作者署名：玄编
"""
import os, sys, argparse, shutil, urllib.request, re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "cloudflare")
SRC_STATIC = os.path.join(BASE, "static")

PAGES = ["/", "/archive", "/entities", "/universe", "/lore", "/graph", "/timeline",
         "/forge", "/oracle", "/community", "/api", "/search", "/tags", "/daily",
         "/explore", "/leaderboard", "/badges", "/login", "/register", "/about", "/credits", "/game",
         "/classification", "/lexicon", "/facilities", "/compare", "/changelog",
         "/duel", "/saga", "/story", "/arena", "/lab", "/game2",
         "/submit", "/favorites", "/notifications", "/offline", "/ai-settings"]

INDEX_PAGES = ["/archive/" + x for x in []]  # 档案详情按需从 API 生成


def fetch(url):
    try:
        with urllib.request.urlopen(url, timeout=20) as r:
            return r.read()
    except Exception as e:
        print(f"  [skip] {url}: {e}")
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--api", default="", help="后端 API origin，如 https://xuanveil-api.onrender.com")
    ap.add_argument("--local", default="http://127.0.0.1:8043", help="本地抓取地址（默认 8043）")
    ap.add_argument("--static-only", action="store_true", help="纯静态，不含后端代理")
    args = ap.parse_args()

    # 抓取源：优先本地（拿最新代码）；本地不可达则回退到 --api 远端（GitHub Actions 场景）。
    # --api 同时作为 Pages Function 代理的 upstream。
    import urllib.error as _ue
    origin = args.local
    try:
        urllib.request.urlopen(origin.rstrip("/") + "/", timeout=4).read(64)
    except Exception:
        if args.api:
            origin = args.api
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, "functions", "api"), exist_ok=True)

    # 抓取页面
    print("导出页面...")
    done = 0
    for p in PAGES + INDEX_PAGES:
        data = fetch(origin.rstrip("/") + p)
        if data is None:
            continue
        if p == "/":
            with open(os.path.join(OUT, "index.html"), "wb") as f:
                f.write(data)
        else:
            # 目录结构：/archive -> archive/index.html，避免 Cloudflare .html 漂亮URL重定向循环
            slug = p.strip("/").replace("/", "_")
            d = os.path.join(OUT, slug)
            os.makedirs(d, exist_ok=True)
            with open(os.path.join(d, "index.html"), "wb") as f:
                f.write(data)
        done += 1
    print(f"  页面: {done}")

    # 复制静态资源
    print("复制静态资源...")
    if os.path.isdir(SRC_STATIC):
        shutil.copytree(SRC_STATIC, os.path.join(OUT, "static"),
                        ignore=shutil.ignore_patterns("*.pyc"))
    # PWA 根路径文件：sw.js 与 manifest.webmanifest 必须位于站点根，
    # 否则线上被 404 兜底成 HTML，导致 Service Worker 注册报 MIME 错误。
    for pwa_file in ("sw.js", "manifest.webmanifest"):
        src = os.path.join(SRC_STATIC, pwa_file)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(OUT, pwa_file))
    print("  PWA: sw.js + manifest.webmanifest (根目录)")
    # 生成数据 JSON（供纯静态搜索用）
    data = fetch(origin.rstrip("/") + "/api/export?kind=entries")
    if data:
        with open(os.path.join(OUT, "data.json"), "wb") as f:
            f.write(data)
        print("  数据: data.json")

    # Cloudflare Pages Worker 代理（可靠方案：根目录 _worker.js + _routes.json）
    # 说明：wrangler 自动编译 functions/*.ts 在本环境会产生损坏的 multipart 文件，
    # 故改为手写纯 JS Worker，随静态站一起部署。署名玄编。
    if not args.static_only and args.api:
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
const CORS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'GET,POST,OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type,Authorization'
};
export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    // 预检
    if (request.method === 'OPTIONS') {
      return new Response(null, {status: 204, headers: CORS});
    }
    // AI 直连智谱：前端把 key 放在 body 透传，服务端转发
    if (url.pathname === '/api/zhipu' && request.method === 'POST') {
      try {
        const body = await request.json();
        const key = (body.key || '').slice(0, 300);
        const endpoint = (body.endpoint || 'zhipu');
        const payload = (body.payload && typeof body.payload === 'object') ? body.payload : body;
        delete payload.key;
        if (!key) return new Response(JSON.stringify({error: '缺少 key'}), {status: 400, headers: {...CORS, 'Content-Type': 'application/json'}});
        const url = ENDPOINTS[endpoint] || ENDPOINTS.zhipu;
        const r = await fetch(url, {
          method: 'POST',
          headers: {'Content-Type': 'application/json', 'Authorization': 'Bearer ' + key},
          body: JSON.stringify(payload)
        });
        return new Response(r.body, {status: r.status, headers: {...CORS, 'Content-Type': r.headers.get('content-type') || 'application/json'}});
      } catch (e) {
        return new Response(JSON.stringify({error: String(e)}), {status: 502, headers: {...CORS, 'Content-Type': 'application/json'}});
      }
    }
    // 其余 API 回源动态后端（不可用时返回明确错误）
    if (url.pathname.startsWith('/api/')) {
      const upstream = ORIGIN + url.pathname + url.search;
      try {
        return await fetch(new Request(upstream, request));
      } catch (e) {
        return new Response(JSON.stringify({error: '后端暂不可用', detail: String(e)}), {status: 502, headers: {...CORS, 'Content-Type': 'application/json'}});
      }
    }
    return fetch(request);
  }
};
""".replace('__ORIGIN__', args.api.rstrip('/'))
        with open(os.path.join(OUT, "_worker.js"), "w") as f:
            f.write(worker_js)
        with open(os.path.join(OUT, "_routes.json"), "w") as f:
            # 只把 /api/zhipu 交给 Worker；其余 /api/* 保留静态页（如 /api 展示页），
            # 避免 /api 被代理到已下线后端而返回 503。
            f.write('{"version":1,"include":["/api/zhipu"],"exclude":[]}\n')
        # 清理旧的 functions 目录（避免 wrangler 混淆）
        old_fn = os.path.join(OUT, "functions")
        if os.path.isdir(old_fn):
            shutil.rmtree(old_fn)
        print("  代理: _worker.js + _routes.json (含 /api/zhipu 直连智谱)")

    # 目录结构已让 /slug 直接命中 slug/index.html，无需逐页重定向（避免 .html 漂亮URL循环）。
    # 仅保留一个 404 兜底：未匹配路径显示首页。
    with open(os.path.join(OUT, "_redirects"), "w") as f:
        f.write("404  /index.html  404\n")
    print("  路由: _redirects(404兜底)")

    # 生成部署说明
    with open(os.path.join(OUT, "README.txt"), "w") as f:
        f.write("玄帷 THE XUAN VEIL — Cloudflare Pages 导出目录\n")
        f.write("署名：玄编\n\n")
        f.write("部署命令: npx wrangler pages deploy . --project-name=xuanveil\n")
        f.write("详见 docs/05-Cloudflare-Pages-部署.md\n")

    print(f"完成: {OUT}")


if __name__ == "__main__":
    main()
