# -*- coding: utf-8 -*-
"""
玄帷 · 版本演进日志
作者署名：玄编
"""

RELEASES = [
    {
        "version": "1.2.0", "codename": "深渊卷 / ABYSS", "date": "2025", "current": True,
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
