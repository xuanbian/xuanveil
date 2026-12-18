# 通知中心与设计 Token 说明

署名：玄编

## 一、通知中心 `/notifications`

T0 级前端全栈收件箱，登录后可用（未登录显示门禁引导）。

### 功能
- **读取**：调 `xv_my_notifications` 从云端拉取本人通知（最多 100 条）
- **标记已读**：单条「已读」按钮 / 「全部已读」
- **删除**：单条删除（带确认，越权返回 `changed=0` 不误删）
- **写测试传讯**：选类型（系统/留言/关注/嘉奖）+ 文本 + 跳转链接，自助投递给自己，用于验证链路
- **未读角标**：实时显示未读数，全部已读后自动隐藏
- **欢迎通知**：首次进入幂等写入一条 welcome 通知（仅一次）

### 数据层（`docs/29-通知中心完整读写.sql`，已执行）
| RPC | 用途 | 权限 |
|---|---|---|
| `xv_push_notification` | 发送通知 | service_role + bcrypt 校验 |
| `xv_mark_notif_read` | 单条已读 | service_role + bcrypt 校验 |
| `xv_mark_all_notif_read` | 全部已读 | service_role + bcrypt 校验 |
| `xv_delete_notif` | 删除通知 | service_role + bcrypt 校验 |
| `xv_unread_count` | 未读计数 | anon 可读（公开只读） |
| `xv_welcome_notif` | 幂等欢迎通知 | service_role |

写操作全部经 Worker 的 USER_SVC 代理（函数内校验 handle+密码，免站长口令；anon 直调被 REVOKE）。

### 导出旁路（重要）
静态站无服务端会话，原本 `/notifications`、`/favorites` 等"登录后页面"在导出时被 303 跟随重定向**导出成了登录页**（真实 BUG）。

修复：`app/auth.py` 的 `current_user` 检测 `X-XV-Export: 1` header 返回 mock 登录态；`social.py` 的 `ctx`/`need_user` 配套返回 mock 用户；导出脚本 `fetch()` 统一带该 header。仅本地/CI 导出使用，生产静态站无服务端路由，不构成鉴权绕过。前端 JS 用 localStorage 真实用户覆盖渲染。

## 二、全站设计 Token `xv_tokens.css`

借鉴 shadcn/ui 的语义化 token 体系，融入玄帷暗黑金红主题。

- **语义变量**：`--xv-surface/fg/primary/accent/border/ring`，成功/危险/警告/信息色
- **间距刻度**：`--xv-s1..s12`（4pt 基准）
- **圆角**：`--xv-radius-sm..full`
- **阴影/光晕/动效**：`--xv-shadow*`、`--xv-ease`、`--xv-t*`、`--xv-glow`
- **组件类**：`.xv-card`、`.xv-btn`、`.xv-input`、`.xv-badge`、`.xv-tabs`、`.xv-skeleton`
- **全站增强**：二次覆盖现有 `.card-panel`、`.btn`、表单控件，统一圆角/阴影/间距/焦点环/键盘可访问
- `base.html` 全局引入一次，覆盖全站所有页面；保留明暗主题切换与 `prefers-reduced-motion`
