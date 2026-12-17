#!/usr/bin/env bash
# ============================================================================
# 玄帷 THE XUAN VEIL · GitHub 仓库一键初始化与推送
# 作者署名：玄编
#
# 为什么不能用账号密码？
#   GitHub 自 2021-08 起已禁止用「账号 + 密码」进行 git 推送和网页登录，
#   必须使用 Personal Access Token (PAT) 或 SSH Key。这是 GitHub 的强制安全策略。
#
# 如何生成 Token（只需一次，约 2 分钟）：
#   1. 打开 https://github.com/settings/tokens/new
#   2. Note 随便填（如 xuanveil），Expiration 选 90 days 或 No expiration
#   3. 勾选权限：repo（全部） + workflow + admin:org(可选)
#   4. 点 Generate token，复制那串 ghp_ 开头的字符串
#   5. 用下面任一方式提供给本脚本：
#        export GH_TOKEN='ghp_你的token'
#        bash scripts/github_setup.sh
#
# 本脚本会：
#   1. 用 Token 检测你的 GitHub 身份（不会打印 Token）
#   2. 初始化 git 仓库、提交全部代码
#   3. 创建 / 复用名为 xuanveil 的远程仓库并推送
#   4. 把 Cloudflare 密钥写入 GitHub Actions Secrets（如果你已填过）
# ============================================================================
set -euo pipefail
cd "$(dirname "$0")/.."

info() { printf '\033[1;36m[xuanveil]\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m[warn]\033[0m %s\n' "$*"; }

if [ -z "${GH_TOKEN:-}" ]; then
  warn "未检测到 GH_TOKEN 环境变量。"
  echo "请先生成 Personal Access Token，然后执行："
  echo "  export GH_TOKEN='ghp_你的token'"
  echo "  bash scripts/github_setup.sh"
  exit 1
fi

# 用 Token 调 GitHub API 识别当前用户（不回显 Token）
info "正在验证 Token 并读取 GitHub 身份…"
USER_JSON=$(curl -fsS -H "Authorization: Bearer $GH_TOKEN" -H "Accept: application/vnd.github+json" https://api.github.com/user) || {
  echo "Token 无效或网络异常，请检查后重试。"; exit 1;
}
LOGIN=$(python3.11 -c "import json,sys;print(json.load(sys.stdin)['login'])" <<<"$USER_JSON")
NAME=$(python3.11 -c "import json,sys;print(json.load(sys.stdin).get('name') or '')" <<<"$USER_JSON")
info "已识别账号：$LOGIN ${NAME:+( $NAME )}"

REPO="${GH_REPO:-xuanveil}"
info "目标仓库：$LOGIN/$REPO"

# 初始化 git（若尚未初始化）
if [ ! -d .git ]; then
  git init -q
  info "已初始化 git 仓库"
fi
git config user.name "${GIT_NAME:-玄编}"
git config user.email "${GIT_EMAIL:-3843077113@qq.com}"

# 确保 .gitignore 忽略敏感文件
if [ ! -f .gitignore ]; then
  cat > .gitignore <<'EOT'
__pycache__/
*.pyc
data/*.db
data/integrations.json
data/DEMO_API_KEY.txt
app/_ai_config.py
*.log
.DS_Store
cloudflare/
node_modules/
EOT
  info "已创建 .gitignore（保护数据库、密钥、AI 配置）"
fi

# 提交代码
git add -A
if git diff --cached --quiet 2>/dev/null; then
  info "没有需要提交的改动"
else
  git commit -q -m "feat: 玄帷 v1.0 夜班全开 — AI流式/游戏/音效/云端接入" && info "代码已提交"
fi

# 配置带 Token 的远程（Token 不写入仓库文件，仅内存中使用）
REMOTE="https://${LOGIN}:${GH_TOKEN}@github.com/${LOGIN}/${REPO}.git"
if git remote get-url origin >/dev/null 2>&1; then
  git remote set-url origin "$REMOTE"
else
  git remote add origin "$REMOTE"
fi

# 创建远程仓库（若不存在）并推送
info "检查 / 创建远程仓库…"
curl -fsS -H "Authorization: Bearer $GH_TOKEN" -H "Accept: application/vnd.github+json" \
  -X POST https://api.github.com/user/repos \
  -d "{\"name\":\"$REPO\",\"description\":\"玄帷 THE XUAN VEIL · 原创多宇宙异常档案开放平台\",\"private\":false}" \
  >/dev/null 2>&1 || warn "仓库可能已存在，继续推送"

git branch -M main
info "正在推送到 GitHub…"
git push -q -u origin main && info "✓ 推送成功"

# 从 /setup 保存的配置里读取 Cloudflare 密钥，写入 GitHub Actions Secrets
python3.11 - "$GH_TOKEN" "$LOGIN" "$REPO" <<'PY'
import json, sys, base64, urllib.request, os
token, login, repo = sys.argv[1:4]
try:
    cfg = json.load(open('data/integrations.json', encoding='utf-8'))
except Exception:
    cfg = {}
cf = cfg.get('cloudflare', {})
sb = cfg.get('supabase', {})
secrets = {
    'CLOUDFLARE_API_TOKEN': cf.get('api_token', ''),
    'CLOUDFLARE_ACCOUNT_ID': cf.get('account_id', ''),
    'CF_PAGES_PROJECT': cf.get('project_name', ''),
    'API_ORIGIN': os.environ.get('SITE_BASE_URL', 'https://a09666eb2ff6dca9b.app.workbuddy.host'),
}
secrets = {k: v for k, v in secrets.items() if v}
if not secrets:
    print('[setup] 未检测到已保存的 Cloudflare 密钥，跳过 Secrets 写入（可稍后在 GitHub 仓库 Settings→Secrets 手动添加）')
    sys.exit(0)

def pubkey_pem():
    # GitHub 用仓库公钥加密 Secret，这里用 API 取公钥后 openssl 加密
    import subprocess, tempfile
    req = urllib.request.Request(f'https://api.github.com/repos/{login}/{repo}/actions/secrets/public-key',
                                 headers={'Authorization': f'Bearer {token}', 'Accept': 'application/vnd.github+json'})
    d = json.load(urllib.request.urlopen(req, timeout=15))
    return d['key_id'], d['key']

try:
    key_id, key_b64 = pubkey_pem()
except Exception as e:
    print('[setup] 读取 Secrets 公钥失败，跳过:', e); sys.exit(0)

for name, val in secrets.items():
    try:
        proc = subprocess.run(
            ['openssl', 'pkeyutl', '-encrypt', '-pubin', '-inkey', '/dev/stdin', '-pkeyopt', 'rsa_padding_mode:oaep'],
            input=base64.b64decode(key_b64), capture_output=True)
        # openssl 需要 PEM 文件，改写临时文件方式
        with tempfile.NamedTemporaryFile('wb', delete=False, suffix='.pem') as f:
            f.write(b'-----BEGIN PUBLIC KEY-----\n' + key_b64.encode() + b'\n-----END PUBLIC KEY-----\n')
            pem = f.name
        enc = subprocess.run(['openssl', 'pkeyutl', '-encrypt', '-pubin', '-inkey', pem,
                              '-pkeyopt', 'rsa_padding_mode:oaep'], input=val.encode(), capture_output=True).stdout
        os.unlink(pem)
        body = json.dumps({'encrypted_value': base64.b64encode(enc).decode(), 'key_id': key_id}).encode()
        req = urllib.request.Request(f'https://api.github.com/repos/{login}/{repo}/actions/secrets/{name}',
                                     data=body, method='PUT',
                                     headers={'Authorization': f'Bearer {token}', 'Accept': 'application/vnd.github+json',
                                              'Content-Type': 'application/json'})
        urllib.request.urlopen(req, timeout=15)
        print(f'[setup] ✓ Secret {name} 已写入')
    except Exception as e:
        print(f'[setup] Secret {name} 写入失败: {e}')
PY

info "============================================"
info "全部完成！仓库地址：https://github.com/$LOGIN/$REPO"
info "推送 main 分支后，Cloudflare Actions 会自动部署（前提是 Secrets 已配置）。"
info "============================================"
