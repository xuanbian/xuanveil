#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
玄帷 · 搜索引擎实时收录投送（署名：玄编）
功能：
  1) 读取 cloudflare/sitemap.xml 的全部 URL
  2) 通过 IndexNow 协议推送到 Bing / Yandex / Seznam / NAVER（实时，分钟级抓取）
  3) ping Google 通知 sitemap 更新
用法：
  python3.11 scripts/submit_search.py
  （key 文件需在部署的站点根目录，文件名即 key 内容；首次见 docs/19）
"""
import json, urllib.request, urllib.error, re, os, sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITEMAP = os.path.join(BASE_DIR, "cloudflare", "sitemap.xml")
KEY_FILE = os.path.join(BASE_DIR, "cloudflare", "indexnow_key.txt")
SITE = "xuanveil.pages.dev"
SITEMAP_URL = f"https://{SITE}/sitemap.xml"

# IndexNow key（公开，无安全风险）：与 export_static.py 中的常量保持一致。
DEFAULT_KEY = "a19c8aa303ee4e63b779628d69aaf7d6"

def load_key():
    if os.path.exists(KEY_FILE):
        k = open(KEY_FILE, encoding="utf-8").read().strip()
        if k:
            return k
    return DEFAULT_KEY

def main():
    xml = open(SITEMAP, encoding="utf-8").read()
    urls = [u for u in re.findall(r"<loc>([^<]+)</loc>", xml) if u.startswith(f"https://{SITE}")]
    key = load_key()
    print(f"站点: {SITE} | URL 数: {len(urls)} | IndexNow key: {(key[:8]+'…') if key else '缺失'}")
    if not key:
        print("❌ 缺少 IndexNow key 文件，无法推送"); sys.exit(1)

    payload = json.dumps({"host": SITE, "key": key, "urlList": urls}).encode()
    ok = False
    for ep in ["https://api.indexnow.org/indexnow", "https://www.bing.com/indexnow"]:
        try:
            r = urllib.request.Request(ep, data=payload, method="POST",
                headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(r, timeout=90) as x:
                print(f"  ✅ {ep}: HTTP {x.status} — 推送 {len(urls)} URL"); ok = True
        except urllib.error.HTTPError as e:
            print(f"  ⚠ {ep}: HTTP {e.code}")
        except Exception as e:
            print(f"  ⚠ {ep}: {str(e)[:80]}")

    try:
        r = urllib.request.Request(f"https://www.google.com/ping?sitemap={SITEMAP_URL}",
            headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(r, timeout=25) as x:
            print(f"  ✅ Google ping sitemap: HTTP {x.status}")
    except Exception as e:
        print(f"  ⚠ Google ping: {str(e)[:60]}（可用 Search Console 手动提交）")

    print("\n结论：" + ("✅ 已推送至 IndexNow 网络" if ok else "❌ 推送失败，检查网络/key"))

if __name__ == "__main__":
    main()
