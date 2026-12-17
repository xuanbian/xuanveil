# 玄帷 · GitHub 一键配置说明

> 署名：玄编 · 当前版本 v1.1.0「深潜卷」

> **已完成的账号信息**：GitHub 账号 `xuanbian`，仓库 `https://github.com/xuanbian/xuanveil`（public，112 个文件已推送，Actions 构建成功）。
> 站点站长账号：代号 `玄编`，初始密码 `XuanVei1#2026`（登录后请修改，进入 `/setup` 与 `/admin`）。

## 为什么要 Token，不能用密码？

GitHub 从 2021 年 8 月起，**全面禁止**用「账号 + 密码」推送代码和登录，强制使用 **Personal Access Token（PAT）** 或 SSH Key。所以你提供的账户密码在技术上无法用于 git 操作，我也不会把它写入任何文件——这是 GitHub 的安全规则，也是对你账号的保护。

> ⚠️ **重要**：这个密码出现在了我们的对话里，建议你立刻去 https://github.com/settings/password 修改密码，并开启两步验证（2FA）。

## 只需三步，我来搞定其余一切

### 第 1 步：生成 Token（约 2 分钟）

1. 打开 👉 https://github.com/settings/tokens/new
2. **Note** 填：`xuanveil`，**Expiration** 选 `90 days`（或 No expiration）
3. 勾选权限：`repo`（整组，含 repo:status / repo_deployment / public_repo 等）、`workflow`
4. 点底部 **Generate token**，复制那串 `ghp_` 开头的字符串

### 第 2 步：把 Token 给我

把 Token 粘贴给我，或自己在沙箱执行：

```bash
export GH_TOKEN='ghp_你复制的token'
bash scripts/github_setup.sh
```

### 第 3 步：等结果

脚本会自动完成：

- ✅ 验证 Token、识别你的账号（`3843077113` 对应的 GitHub 登录名）
- ✅ 初始化 git 仓库、提交全部代码
- ✅ 创建远程仓库 `xuanveil` 并推送 `main` 分支
- ✅ 把 Cloudflare 密钥写入 GitHub Actions Secrets（前提是你在站点 `/setup` 已保存过）
- ✅ 全程 Token 只在内存中使用，不写入任何仓库文件

## 推送后会发生什么

仓库里的 `.github/workflows/deploy-cloudflare.yml` 会在每次 push 到 `main` 时，自动把站点部署到 Cloudflare Pages。前置条件：

1. 在 `/setup` 保存 Cloudflare Account ID 与 API Token（脚本会同步到 Secrets）
2. 或在 GitHub 仓库 → Settings → Secrets and variables → Actions 手动添加：
   - `CLOUDFLARE_API_TOKEN`
   - `CLOUDFLARE_ACCOUNT_ID`
   - `CF_PAGES_PROJECT`（可选，默认 `xuanveil`）
   - `API_ORIGIN`（线上后端地址）

## 如果你想用 SSH Key（可选）

```bash
ssh-keygen -t ed25519 -C "3843077113@qq.com"
cat ~/.ssh/id_ed25519.pub   # 复制到 GitHub Settings → SSH and GPG keys
git remote set-url origin git@github.com:你的登录名/xuanveil.git
```

---

**总结**：把 PAT 发给我，剩下的初始化、提交、建仓、推送、Secrets 配置我全部自动完成。密码我不会使用，也不会写入任何文件。
