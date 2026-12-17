# -*- coding: utf-8 -*-
"""
玄帷 · 版本演进日志
作者署名：玄编
"""

RELEASES = [
    {
        "version": "1.4.1", "codename": "天枢卷·终 / AXIS FINAL", "date": "2026", "current": True,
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
