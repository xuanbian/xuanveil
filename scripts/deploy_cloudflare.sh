#!/usr/bin/env bash
# 玄帷 · 一键部署到 Cloudflare Pages
# 读取环境变量（优先）或 data/integrations.json 中保存的 Cloudflare 凭据，导出静态站并 wrangler 上传。
# 作者署名：玄编
set -euo pipefail
cd "$(dirname "$0")/.."

read_cfg() {
  python3.11 - "$1" <<'PY'
import json, os, sys
key = sys.argv[1]
env_map = {"account_id": "CLOUDFLARE_ACCOUNT_ID", "api_token": "CLOUDFLARE_API_TOKEN",
           "project_name": "CF_PAGES_PROJECT"}
val = os.environ.get(env_map.get(key, ""), "")
if not val:
    try:
        val = json.load(open("data/integrations.json", encoding="utf-8"))["cloudflare"].get(key, "")
    except Exception:
        val = ""
print(val or "")
PY
}

export CLOUDFLARE_ACCOUNT_ID="${CLOUDFLARE_ACCOUNT_ID:-$(read_cfg account_id)}"
export CLOUDFLARE_API_TOKEN="${CLOUDFLARE_API_TOKEN:-$(read_cfg api_token)}"
PROJECT="${CF_PAGES_PROJECT:-$(read_cfg project_name)}"
PROJECT="${PROJECT:-xuanveil}"
API_ORIGIN="${API_ORIGIN:-https://a09666eb2ff6dca9b.app.workbuddy.host}"

if [ -z "$CLOUDFLARE_ACCOUNT_ID" ] || [ -z "$CLOUDFLARE_API_TOKEN" ]; then
  echo "✕ 缺少 Cloudflare 凭据。请先登录站长后台 /setup 填写 Account ID 与 API Token，或导出环境变量："
  echo "  export CLOUDFLARE_ACCOUNT_ID=xxx CLOUDFLARE_API_TOKEN=xxx"
  exit 1
fi

echo "① 导出静态站（后端代理 → $API_ORIGIN）…"
python3.11 scripts/export_static.py --api "$API_ORIGIN"

echo "② 通过 wrangler 直传 Cloudflare Pages 项目 [$PROJECT]…"
if ! command -v npx >/dev/null 2>&1; then
  echo "需要 Node.js / npx（本机已装）。"; exit 1
fi
npx --yes wrangler@3 pages deploy cloudflare --project-name "$PROJECT" --commit-dirty=true
echo "✓ 完成。可在 Cloudflare Dashboard → Workers & Pages → $PROJECT 查看域名。"
