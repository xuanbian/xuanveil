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
         "/submit", "/favorites", "/notifications", "/offline"]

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
    # 生成数据 JSON（供纯静态搜索用）
    data = fetch(origin.rstrip("/") + "/api/export?kind=entries")
    if data:
        with open(os.path.join(OUT, "data.json"), "wb") as f:
            f.write(data)
        print("  数据: data.json")

    # Pages Function 代理
    if not args.static_only and args.api:
        proxy = f"""// 玄帷 · Pages Function 反向代理（自动生成，署名玄编）
export const onRequest: PagesFunction = async (context) => {{
  const url = new URL(context.request.url);
  const upstream = '{args.api.rstrip('/')}' + url.pathname + url.search;
  const req = new Request(upstream, context.request);
  return fetch(req);
}};
"""
        with open(os.path.join(OUT, "functions", "api", "[[path]].ts"), "w") as f:
            f.write(proxy)
        print("  代理: functions/api/[[path]].ts")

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
