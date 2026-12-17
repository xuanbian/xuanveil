# -*- coding: utf-8 -*-
"""
玄帷 · 世界观系统数据 (SYSTEMS DATA)
作者署名：玄编
收容分级体系 / 术语辞典 / 收容设施 / 观测守则
为新增板块「分级体系」「术语辞典」「收容设施」提供双语数据。
"""

# ---------------------------------------------------------------------
# 收容分级体系
# ---------------------------------------------------------------------
CLASSES = [
    {
        "code": "Safe", "cn": "安全级", "en": "SAFE", "color": "#4caf7d",
        "sum_cn": "已被充分理解、可稳定收容的低危异常。",
        "sum_en": "Well-understood, stably contained low-risk anomalies.",
        "body_cn": "Safe 级对象已被充分研究，其行为模式稳定、可预测，收容程序成熟。这并不意味着「无害」——只意味着只要按规程操作，风险可控。历史上多起重大事故，恰恰源于对 Safe 级对象的轻慢。",
        "body_en": "Safe-class objects are thoroughly studied, with stable, predictable behavior and mature procedures. 'Safe' does not mean harmless — it means risk is manageable if protocol is followed. Several major breaches stemmed precisely from complacency toward Safe objects.",
        "criteria": ["行为可预测 / Predictable", "收容程序成熟 / Mature protocols", "低/可控风险 / Low risk"],
    },
    {
        "code": "Euclid", "cn": "欧几里得级", "en": "EUCLID", "color": "#d9a441",
        "sum_cn": "尚未充分理解、行为存在不确定性的异常。",
        "sum_en": "Insufficiently understood anomalies with uncertain behavior.",
        "body_cn": "Euclid 级对象无法被完全预测。它们可能在某些条件下改变行为，或表现出尚未解释的规律。收容程序允许一定的应变空间，并配套持续观测。这是档案库中最常见、也最危险的「常识陷阱」级。",
        "body_en": "Euclid-class objects cannot be fully predicted. They may change behavior under certain conditions or display unexplained patterns. Containment allows contingency room and continuous observation. This is the archive's most common and most treacherous 'common-sense trap' tier.",
        "criteria": ["行为存在变量 / Variable behavior", "需持续观测 / Continuous observation", "中等风险 / Moderate risk"],
    },
    {
        "code": "Keter", "cn": "凯特级", "en": "KETER", "color": "#b8272d",
        "sum_cn": "高风险、难以收容、一旦失效后果严重的异常。",
        "sum_en": "High-risk, hard-to-contain anomalies with severe breach consequences.",
        "body_cn": "Keter 级对象具有强烈的收容失效倾向，或其失效后果足以波及大规模区域甚至现实结构本身。收容需多重冗余、独立备份与最高级别授权。任何 Keter 级条目都必须假设「它正在试图离开」。",
        "body_en": "Keter-class objects strongly tend toward breach, or their failure would affect large regions or the fabric of reality itself. Containment requires multiple redundancies, independent backups and top-level authorization. Every Keter entry must assume 'it is trying to leave.'",
        "criteria": ["高失效倾向 / Breach-prone", "多重冗余收容 / Redundant containment", "严重后果 / Severe consequences"],
    },
    {
        "code": "Apollyon", "cn": "亚玻伦级", "en": "APOLLYON", "color": "#7a1f1f",
        "sum_cn": "收容不可行、终将引发不可逆灾难的极端异常。",
        "sum_en": "Extreme anomalies for which containment is infeasible and catastrophe inevitable.",
        "body_cn": "Apollyon 级意味着「收容只是延缓」。此类对象无法被真正收容，所有措施仅为争取时间、减轻影响或推迟必然的结局。玄帷档案库中仅有极少数条目被临时提升至该级，且每一份都附有最高保密等级。",
        "body_en": "Apollyon means 'containment is only delay.' Such objects cannot truly be contained; all measures merely buy time, reduce impact, or postpone an inevitable end. Only a handful of files are provisionally elevated to this class, each under maximum secrecy.",
        "criteria": ["收容不可行 / Infeasible", "延缓策略 / Delay strategy", "最高保密 / Maximum secrecy"],
    },
    {
        "code": "Neutralized", "cn": "已失效级", "en": "NEUTRALIZED", "color": "#8a8f98",
        "sum_cn": " anomalous 特性已被消除、不再构成威胁的对象。",
        "sum_en": "Objects whose anomalous properties have been nullified.",
        "body_cn": "Neutralized 级对象已失去异常特性。但玄编批注提醒：「失效」不等于「消失」。许多被判定为已失效的对象，会在数年后以另一种形式重新出现。归档时应保留完整的历史记录以供比对。",
        "body_en": "Neutralized objects have lost their anomalous properties. But Xuanbian's annotation warns: 'neutralized' does not mean 'gone.' Many deemed neutralized reappear years later in another form. Full historical records must be retained for comparison.",
        "criteria": ["异常特性消除 / Nullified", "保留历史 / History retained", "警惕复现 / Watch for recurrence"],
    },
]

# ---------------------------------------------------------------------
# 术语辞典
# ---------------------------------------------------------------------
LEXICON = [
    ("帷幕 / THE VEIL", "分隔异常世界与常人认知的隐喻性边界。维持帷幕即阻止公众知晓异常存在。", "The metaphorical boundary separating the anomalous world from ordinary perception. Maintaining it prevents public awareness."),
    ("收容 / CONTAINMENT", "对异常对象实施隔离、监控与限制的一系列标准化措施。", "A set of standardized measures to isolate, monitor and restrict anomalous objects."),
    ("编纂部 / COMPILATION DEPT.", "玄帷负责记录、分级与归档异常的核心机构。署名「玄编」即出于此。", "Xuan Veil's core body for recording, classifying and archiving anomalies. The byline 'Xuanbian' originates here."),
    ("异常 / ANOMALY", "违背已知自然规律、且无法通过常规科学解释的人、物、地点或现象。", "A person, object, place or phenomenon that defies known natural law and resists conventional explanation."),
    ("事故 / INCIDENT", "收容程序失效或对象造成非预期影响的事件。每起事故均须归档复盘。", "An event where containment failed or an object caused unintended impact. Every incident is archived and reviewed."),
    ("Keter 逃逸 / KETER BREACH", "Keter 级对象突破收容的严重事件，通常触发二级以上封锁。", "A breach by a Keter-class object, typically triggering Level-2 or higher lockdown."),
    ("认知危害 / COGNITOHAZARD", "通过信息、图像或概念接触即可对心智造成损害的异常。", "An anomaly that harms the mind through mere exposure to information, images or concepts."),
    ("身份完整性 / IDENTITY INTEGRITY", "灰塔设立的标准，用于检测个体姓名、记忆与自我认同是否被异常篡改。", "An Ash Tower standard for detecting anomalous tampering with names, memories and self-identity."),
    ("观测者效应 / OBSERVER EFFECT", "在玄帷语境中，指被观测行为本身会改变对象状态的异常现象。", "In Xuan Veil context, anomalies where the act of observation itself alters the object's state."),
    ("深潜层 / DEEP ARCHIVE", "档案库中经程序化编纂的海量条目分区，编号自 1000 起，需分级检索。", "The procedurally compiled mass-entry division of the archive, numbered from 1000, requiring tiered search."),
    ("祂们 / THEY", "编纂者之间对某些高位实体的讳称，从不写出全名。", "A cautious reference among archivists to certain high entities, whose full names are never written."),
    ("收容失效 / CONTAINMENT BREACH", "对象脱离收容状态的统称，按严重度分为一级至五级。", "The general term for an object escaping containment, graded Level-1 through Level-5 by severity."),
    ("玄枢 / XUANSHU", "东方志怪与道术的原生层，千年香火与因果在此凝成异常。", "The native stratum of Eastern weird tales and Taoic arts, where incense and karma congeal into anomalies."),
    ("厄瑞波斯 / EREBUS", "无光深海与不可名状之物的居所，遵守凝视而非逻辑。", "The abode of the lightless deep and the unnameable, governed by gaze rather than logic."),
    ("灰塔 / ASHTOWER", "以理性与实验收容异常的机构分区，崇尚流程与观测。", "An institutional stratum containing anomalies through reason and experiment, valuing protocol and observation."),
    ("镜渊 / MIRROR ABYSS", "一切反射面皆可能成为入口的镜像维度。", "A mirror dimension wherein every reflective surface may serve as an entrance."),
    ("基建局 / THE BUREAU", "以官僚与文书维持异常的诡异分区，表格本身即是收容。", "A bureaucratic division where paperwork maintains anomalies and forms themselves are containment."),
]

# ---------------------------------------------------------------------
# 收容设施
# ---------------------------------------------------------------------
FACILITIES = [
    {"code": "XV-01", "cn": "玄枢·地脉库", "en": "XUANSHU LEY-VAULT", "universe": "xuanshu", "level": "四级", "desc_cn": "建于古地脉交汇处的地下库房，专门收容东方志怪类器物。内部以阵法与物理隔离双重密封。", "desc_en": "An underground vault at a convergence of ancient ley-lines, housing Eastern folk-tale artifacts with dual array-and-physical seals.", "status": "运作中 / OPERATIONAL"},
    {"code": "XV-02", "cn": "厄深·无光站", "en": "EREBUS LIGHTLESS STATION", "universe": "erebus", "level": "五级", "desc_cn": "位于海沟底部的抗压收容站，所有观测均通过骨导与声呐远程完成，禁止直接目视。", "desc_en": "A pressure-resistant station at the trench floor; all observation is remote via bone-conduction and sonar; no direct sight allowed.", "status": "运作中 / OPERATIONAL"},
    {"code": "XV-03", "cn": "灰塔·主研究区", "en": "ASHTOWER MAIN RESEARCH", "universe": "ashtower", "level": "四级", "desc_cn": "灰塔的核心实验收容区，配备低温冷柜、隔离舱与独立冗余电力系统。", "desc_en": "The Ash Tower's core experimental containment zone, with cryo units, isolation pods and independent redundant power.", "status": "运作中 / OPERATIONAL"},
    {"code": "XV-04", "cn": "镜渊·反光隔离所", "en": "MIRROR ABYSS REFLECTION WARD", "universe": "mirrorabyss", "level": "五级", "desc_cn": "无任何反光面的隔离设施，照明为漫射冷光，工作人员入内须经反射面检测。", "desc_en": "A ward with no reflective surfaces, lit by diffuse cold light; staff undergo reflection screening before entry.", "status": "限制访问 / RESTRICTED"},
    {"code": "XV-05", "cn": "基建局·文书档案库", "en": "BUREAU DOCUMENT VAULT", "universe": "bureau", "level": "三级", "desc_cn": "以文书流程本身收容异常的巨型档案库，所有调阅均需三级以上审批。", "desc_en": "A vast archive that contains anomalies through paperwork itself; all access requires Level-3+ approval.", "status": "运作中 / OPERATIONAL"},
    {"code": "XV-06", "cn": "深潜·冗余陈列库", "en": "DEEP ARCHIVE REDUNDANT STACK", "universe": "bureau", "level": "二级", "desc_cn": "存放自 1000 号起的海量程序化档案的物理备份，采用离线冷存储与三重校验。", "desc_en": "Physical backup of the mass procedurally compiled files from #1000, using offline cold storage and triple checksums.", "status": "运作中 / OPERATIONAL"},
]

# ---------------------------------------------------------------------
# 观测守则
# ---------------------------------------------------------------------
PROTOCOLS = [
    "记录，是唯一的收容。凡未见诸文字者，皆为失守。",
    "Recording is the only containment. What is not written down is already lost.",
    "禁止在任何收容区直视对象超过三秒，除非佩戴认证滤光设备。",
    "Never look directly at an object for more than three seconds without certified filtration.",
    "不得以完整姓名称呼任何异常，索引一律使用编号。",
    "Never address an anomaly by its full name; always use its number.",
    "观测记录须以陈述句书写，不得使用疑问句或假设句。",
    "Write observation logs in declarative sentences only — no questions, no conditionals.",
    "任何事故，无论多轻微，均须在二十四小时内归档。",
    "Every incident, however minor, must be archived within twenty-four hours.",
    "当你怀疑帷幕正在变薄，请停止观测，并立即上报。",
    "If you suspect the veil is thinning, stop observing and report immediately.",
]
