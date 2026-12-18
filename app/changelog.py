# -*- coding: utf-8 -*-
"""
玄帷 · 版本演进日志
作者署名：玄编
"""

RELEASES = [
    {
        "version": "1.9.1", "codename": "明辨卷 / CLARITY", "date": "2026", "current": True,
        "title_cn": "消除 SEO 误判 · 交互页 noscript 兜底 · 全维度终极介绍",
        "highlights": [
            "【SEO 误判修复】针对抓取工具把静态多页站误判为 SPA、把 /register 与 /identify 报为「错误/未开放」的问题：为两个交互页补充 noscript 纯 HTML 功能说明，不执行 JS 的爬虫也能读到完整内容；实测两页 noscript 兜底 298/329 字，Googlebot/Baiduspider/ScreamingFrog UA 全部 HTTP 200",
            "【事实澄清】实测证明站点为 3197 个独立 HTML 的多页站（47 顶层入口 + 3089 档案子页），非 SPA；注册/鉴定/搜索核心交互浏览器实测零 JS 错误",
            "【开放与收录】线上复验开放 API（entries 1787 条 / random / stats / OpenAPI 规范 / RSS / JSONFeed 全部正确返回），IndexNow 1590 URL 全量重推 HTTP 200",
            "【文档】新增 docs/20 全维度终极介绍（推广/技术/社交/开放/账号/移动/质量七维拉满版）",
        ],
        "detail": "本轮针对抓取工具对交互页的误判做定点修复，用 noscript 兜底让静态内容对爬虫可见；同步完成开放能力复验、收录重推与全维度终版介绍。",
    },
    {
        "version": "1.9.0", "codename": "原生卷 / NATIVE", "date": "2026", "current": False,
        "title_cn": "安卓原生 APK · Auth 迁移蓝图 · 收录实时投送",
        "highlights": [
            "【原生安装包】新增真正的 Android APK（v1.9.0，已签名），安装页提供一键下载——不再是“添加到主屏幕”，而是可安装的原生 App；WebView 全屏承载站点，返回键/进度条/离线缓存齐备",
            "【账号蓝图】产出 docs/19 Supabase Auth 架构改造清单：逐表/逐函数/逐文件列出从伪身份(localStorage handle)迁移到真身份(auth.uid()+JWT+RLS按用户隔离)的 6 阶段方案与存量迁移策略",
            "【收录投送】IndexNow 全站 1590 URL 实时推送 Bing/Yandex/Seznam/NAVER（HTTP 200），修复 sitemap/robots 域名占位 BUG，提供一键复投脚本与投送效果报告截图",
            "【安全延续】P0-2 社区表越权写隔离、visitors UPDATE 封锁持续生效；后台广告写走口令门禁 + service_role 代理",
        ],
        "detail": "本轮把“移动版”从 PWA 提升到真正的原生 APK，给出账号体系向 Supabase Auth 演进的完整工程蓝图，并完成搜索引擎实时收录投送与可视化留档。",
    },
    {
        "version": "1.8.1", "codename": "铁壁卷 / BULWARK", "date": "2026", "current": False,
        "title_cn": "RLS 根治 · 密钥入密 · 主题面板全适配",
        "highlights": [
            "【绕过根治】执行 RLS v1.1：撤销 anon 对 users/events/visitors 的全部表级权限与策略（含 FORCE RLS），即使口令泄露也无法直连拖库；anon 直连全部 401，公开社区/埋点/排行榜不受影响",
            "【密钥加固】service_role 密钥改存 Cloudflare Secret（env.SB_SERVICE_KEY），不再落代码与 git；口令 ACCESS_CODE 入 Secret 并 fail-closed；Worker 敏感端点仅口令通过后以 service_role 代理，不再向 Supabase 透传口令",
            "【体验修复】修复左上角主题面板被 body overflow-x:hidden 裁切只显示一半的 BUG，改为视口自适应 fixed 定位 + 边缘钳制，280px~4K 全设备完整可见；点击外部/滚动自动关闭",
            "【审计留档】新增 docs/15 绕过审计、docs/16 根治迁移、docs/17 全维度介绍，广告方案数据同步至 30 游戏 / 20 广告位",
        ],
        "detail": "本轮针对部署后绕过审计发现的口令公开可绕数据库问题做根治，并修复移动端主题面板裁切，全维度体验与推广材料同步更新。",
    },
    {
        "version": "1.8.0", "codename": "封锁卷 / QUARANTINE", "date": "2026", "current": False,
        "title_cn": "RLS 封锁 · 零漏洞依赖 · 三十游戏 · 十八夜班",
        "highlights": [
            "【严重漏洞修复】执行 Supabase RLS 迁移：清除历史 xv_obs_* 全放行策略，anon 无法再直读 events/visitors/users，xv_admin_overview 无口令返回 GATE_REQUIRED；4 项验证全 PASS，公开社区与埋点写入不受影响",
            "依赖漏洞清零：升级 FastAPI 0.128→0.168、Starlette 0.52→1.10、python-multipart 0.0.21→0.0.36（修复 24 个已知 CVE），新增 TemplateResponse 兼容垫片确保全站 200",
            "游戏厅 24→30 款：新增数字闪记、猜拳之王、公牛母牛、极速点击、猜高低、异类词判定，全部可交互并接入排行榜",
            "夜班宇宙 14→18 剧本：新增《午夜渡轮》《停摆钟楼》《封存档案室》《后山古井》（共224节点142结局），全剧本零坏分支",
            "广告位 12→20 条，全部指向真实站内页面；计数文案全站同步",
            "14 项安全复审：XSS/SQL注入/CSRF/开放重定向/路径遍历/敏感文件/AI代理滥用全部通过，线上零 JS 错误",
        ],
        "detail": "本轮完成部署前最终安全封锁（数据库 RLS + 依赖零 CVE）与全维度内容扩容，并重新部署 Cloudflare Pages。",
    },
    {
        "version": "1.7.0", "codename": "深渊卷 / ABYSS CODEX", "date": "2026", "current": False,
        "title_cn": "CSRF 纵深 · 二十四游戏 · 十四夜班 · 真上线",
        "highlights": [
            "CSRF 纵深防御：Cloudflare Worker 对写请求校验 Origin 白名单，跨站表单/脚本构造的写入直接 403",
            "安全响应头升级：新增 HSTS（max-age 一年）、X-XSS-Protection、宽松内容安全策略 CSP（封死 object/base/form-action/frame 注入面，保留站内脚本与 AI 直连）",
            "游戏厅 18→24 款：新增西蒙记忆灯、数字大小、残像记忆、凑数法则、命运骰子、精准秒表，均接入本地最佳分与云端排行榜",
            "夜班宇宙 12→14 剧本：新增《午夜图书馆》《深渊观测站》（共189节点119结局），全剧本分支静态校验零坏链",
            "广告位扩展至 12 条并全部指向真实站内页面，所有标题/链接/颜色经安全白名单处理",
            "修复精准秒表计分：由每轮覆盖改为累计积分，最终分数正确写入排行榜",
        ],
        "detail": "本轮聚焦部署前最后一道安全加固与内容扩容，并完成 Cloudflare Pages 真实上线与线上回归验证。",
    },
    {
        "version": "1.6.0", "codename": "铁幕卷 / IRON VEIL", "date": "2026", "current": False,
        "title_cn": "安全铁幕 · 十八游戏 · 十二夜班 · 搜索推广",
        "highlights": [
            "安全加固：修复管理员观测台存储型 XSS（事件 kind 未转义）、广告位 javascript: 链接与 CSS 注入（新增 XVSafeHref / XVSafeColor 白名单）",
            "凭据保护：localStorage 不再存明文密码，改为混淆令牌；X-AV-Code 口令透传至 Supabase RLS，附可执行 RLS 加固迁移（docs/10）",
            "Cloudflare Worker 安全响应头：同源 CORS 白名单（替代 *）、nosniff / SAMEORIGIN / Referrer-Policy / Permissions-Policy",
            "游戏厅 12→18 款：新增色字干扰、心算冲刺、收容反应、档案猜名、奇偶判定、符号速配，全部接入云端排行榜",
            "夜班宇宙 8→12 剧本：新增停尸房夜班、午夜电台、监控室夜班、深夜便利店；修复既有「镜面宿舍」坏分支（共167节点105结局）",
            "广告位扩展至12条+离线兜底+轮播；新增 /promote 推广中心（收录提交/广告文案/关键词包）+ 组织结构化数据 + 权重化 sitemap",
        ],
        "detail": "本轮为部署前全站安全审计与全维度扩展：修复CSRF/XSS/注入/信息泄露面，扩充游戏/剧情/广告与搜索引擎推广基建。",
    },
    {
        "version": "1.5.0", "codename": "万象镜卷 / MIRROR AXIS", "date": "2026", "current": False,
        "title_cn": "访问口令保护 · 真实影像 · 安装修复",
        "highlights": [
            "新增访问口令门禁：观测台 /admin、/control 的事件流、访客名录、注册用户、广告位需口令解锁才可见",
            "双层防护：前端锁屏 + Cloudflare Worker 服务端校验 X-AV-Code，直接构造请求也无法绕过；公开社区功能不受影响",
            "口令可用 Cloudflare 环境变量 ACCESS_CODE 随时修改，默认 xuanveil2026，前端提供锁定按钮",
            "根治 APP 安装失效：安装按钮此前默认 display:none（仅当 beforeinstallprompt 触发才显示，iOS 永不触发），改为常显并统一三处冲突的监听器为单一事实来源",
            "无原生安装事件时弹出分平台指引（iOS Safari / 安卓 Chrome / 桌面 / 微信内打开），安装中心一键逻辑同步修复",
            "新增 10 张真实摄影素材 + Pexels 真实雾幕视频（压缩为 Web 友好体积，本地托管离线可读）",
            "首页 HERO 与「帷幕幻象」图集改用真实影像，新增沉浸式 /gallery 影像长廊（灯箱、键盘翻页、动态视频）",
            "全站代码/API/页面全面审计：42 页零 JS 错误、零 4xx/5xx（静态资源），注册登录投稿跨设备链路复测通过",
        ],
    },
    {
        "version": "1.4.1", "codename": "天枢卷·终 / AXIS FINAL", "date": "2026", "current": False,
        "title_cn": "405 彻底根治 · 开放全模型",
        "highlights": [
            "根治线上 HTTP 405：改用 Cloudflare Pages _worker.js + _routes.json 部署 AI 代理，绕开 wrangler 自动编译 functions 的损坏文件问题",
            "线上 /api/zhipu 直连智谱实测 200 真实回复，所有 AI 页面线上恢复可用",
            "开放 15 款主流大模型：智谱 GLM / DeepSeek / 通义千问 / Kimi / OpenAI，填入对应厂商 key 即可调用",
            "每个厂商密钥独立存本地浏览器（localStorage），内置免费智谱 key 开箱即用",
            "同源代理支持 endpoint 白名单路由，服务端不存储任何密钥",
            "CI 部署改用固定 wrangler@4.30.0 官方源，确保 _worker.js 稳定上传",
        ],
    },
    {
        "version": "1.4.0", "codename": "天枢卷 / AXIS", "date": "2026", "current": False,
        "title_cn": "AI 直连架构 · 自选模型与深度思考",
        "highlights": [
            "新增 AI 控制台 /ai-settings：自选 7 款智谱 GLM 模型、深度思考开关、推理强度三档",
            "支持 BYOK 自带密钥：内置免费演示 key 开箱即用，也可填入自己的 key 解锁旗舰模型（存本地浏览器）",
            "新增同源 AI 代理 /api/zhipu：规避智谱 CORS 预检限制，本地与 Cloudflare 线上均可直连",
            "Pages Function 智能路由：/api/zhipu 直连智谱自给自足，其余 API 回源，线上 AI 彻底恢复",
            "五类 AI 引擎（锻造/编纂官/对辩/对战/叙事）全部支持自选模型与思考模式，页面零改动",
            "AI 核心引擎 v3：模型注册表 + 能力元数据 + reasoning 流式 + 按模型构造 thinking 参数",
            "新增 /api/ai/models、/api/ai/test、/api/ai/chat/stream 三个后端端点",
        ],
    },
    {
        "version": "1.3.2", "codename": "四相卷 / TETRAD", "date": "2026", "current": False,
        "title_cn": "收容判定局四模式 · 剧情内容库 · 线上部署修复",
        "highlights": [
            "《收容判定局》由单一玩法升级为四模式平台：分级判定 / 界域辨识 / 记忆闪卡 / 极限速判",
            "界域辨识：读档案判断其来自玄枢/厄瑞波斯/灰塔/镜渊/基建局五界之一，题库按界均衡抽样",
            "记忆闪卡：5 秒记忆窗口记住编号↔名称，随后 5 道检索题检验短时记忆",
            "极限速判：生存模式，答题间隔从 8 秒递减至 1.5 秒，答错即止，比拼最高连击",
            "四模式各有独立计分、连击加成与本地最佳成绩，题库统一取自 1544 份真实档案",
            "修复线上 Cloudflare 部署落后问题：v1.3/v1.3.1 提交此前未推送，新页面线上命中兜底返回首页",
            "新增 docs/游戏剧情更新说明-v1.3.2.md 汇总判定局与剧情系统本阶段全部新增内容",
        ],
    },
    {
        "version": "1.3.1", "codename": "判定局卷 / TRIBUNAL", "date": "2026", "current": False,
        "title_cn": "游戏剧情深化 · 数据库通道加固",
        "highlights": [
            "新增《收容判定局》限时小游戏：真实档案出题，8 秒判定分级，连击计分 + 本地最高分",
            "剧情共创工坊加入官方剧情内容库（4 条线 9 个 CANON 节点 + 社区投票倾向）",
            "5432 直连复测：沙箱仅放行 443，判定为环境网络限制；REST 通道读写闭环实测通过",
            "修复 increment_upvote RPC 旧版 void 返回导致上层无法判断的隐患",
            "浏览器深度交互回归：玩通游戏、切剧情、AI 辩论、投票、对战全流程零错误",
        ],
    },
    {
        "version": "1.3.0", "codename": "万象卷 / MULTIVERSE", "date": "2026", "current": False,
        "title_cn": "AI 万象引擎 · 游戏剧情全面进化",
        "highlights": [
            "新增 AI 对辩庭：收容派 vs 开放派就异常伦理辩论，陪审投票裁决",
            "新增万象叙事：AI 驱动的分支互动剧情，理智/线索/威胁三态系统",
            "新增剧情共创工坊：投票决定分支走向，用户投稿剧情线",
            "新增异常对战场：任选两名档案对垒，AI 流式战报 + 战力结算 + 战绩榜",
            "新增开放实验室：JSON 生成器 / 批量锻造 / 随机种子 / API 调试多功能工具箱",
            "三套 AI 引擎均支持 SSE 流式与离线兜底，永不失败",
            "新增对辩投票 / 剧情分支 / 对战记录数据表，去重防刷",
        ],
    },
    {
        "version": "1.2.0", "codename": "深渊卷 / ABYSS", "date": "2025", "current": False,
        "title_cn": "深潜档案层 · 海量扩容",
        "highlights": [
            "修复新手引导滚动回环 BUG（页面被反复拽回顶部无法使用）",
            "新增确定性「深潜档案层」生成器，档案从 44 增至 1544 份，均含独立详情页",
            "全站条目从 87 增至 1787，覆盖五界分区、双语、分级完整",
            "档案库服务端分页（60 条/页），渲染从卡顿降至 0.038 秒",
            "新增收容分级体系、术语辞典、收容设施网络三大板块",
            "知识图谱分层抽样，体积从 537KB 降至 91KB",
            "SEO 结构化数据（JSON-LD）：WebSite / SearchAction / Article / BreadcrumbList",
            "无障碍升级：跳转链接、键盘焦点可见、语义化 main 地标",
        ],
    },
    {
        "version": "1.1.0", "codename": "深潜卷 / DEEP DIVE", "date": "2025", "current": False,
        "title_cn": "安全加固与内容深耕",
        "highlights": [
            "投稿去重投票（votes 表），修复无限刷票漏洞",
            "统一评论删除权限逻辑，站长与作者均可删除",
            "评论渲染改用 DOM textContent + XVEscape，纵深防御 XSS",
            "第五编纂卷：借寿灯、纸人替身、倒着走的影子等 12 份新档案",
            "AI 编号统一 AV- 命名空间，避免与官方 X- 编号冲突",
        ],
    },
    {
        "version": "1.0.0", "codename": "夜班卷 / NIGHT SHIFT", "date": "2025", "current": False,
        "title_cn": "全栈平台首发",
        "highlights": [
            "FastAPI 单端口全栈：页面 + REST API + SEO 端点",
            "智谱 GLM 驱动的 AI 档案锻造炉与帷幕编纂官，SSE 流式 1 秒出字",
            "AI 拥堵时自动切换离线编纂引擎，永不失败",
            "《收容失效 · 夜班》六结局互动叙事游戏",
            "活体巨眼 Canvas 动态背景、程序化开场视频、3 首 BGM + 10 音效",
            "用户 / 社交 / 游戏化 / 知识图谱 / 开放数据体系",
            "HMAC 会话认证、角色权限、企业级安全响应头",
        ],
    },
]
