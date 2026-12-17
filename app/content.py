# -*- coding: utf-8 -*-
"""
玄帷 · THE XUAN VEIL
原创世界观圣经与初始档案内容库
作者署名：玄编
=====================================================================
本文件是整个平台的内容内核。所有条目均为原创，中西结合、双语呈现。
内容类型：anomaly(异常档案) / entity(实体) / location(地点)
          / event(事件剧情) / artifact(器物) / org(组织) / lore(文献)
"""

SITE = {
    "name_cn": "玄帷",
    "name_en": "THE XUAN VEIL",
    "tagline_cn": "异常开放档案库",
    "tagline_en": "OPEN ANOMALY ARCHIVE",
    "codename": "PROJECT XUANSHU / 玄枢计划",
    "author": "玄编",
    "developer": "玄编",
    "email": "3843077113@qq.com",
    "phone": "+86 19899499550",
    "version": "1.3.1 / 判定局卷",
}

# =====================================================================
# 多宇宙分区
# =====================================================================
UNIVERSES = [
    {
        "id": "xuanshu",
        "code": "X-SERIES",
        "name_cn": "玄枢界",
        "name_en": "XUANSHU REALM",
        "color": "#b8272d",
        "desc_cn": "东方志怪与道术的原生层。千年香火、地脉与因果在此凝成足以扭曲现实的异常。阴阳有序，却有东西溢出。",
        "desc_en": "The native stratum of Eastern weird tales and Taoic arts. Incense, ley-lines and karma congeal here into reality-bending anomalies.",
        "sigil": "玄",
    },
    {
        "id": "erebus",
        "code": "E-SERIES",
        "name_cn": "厄瑞波斯层",
        "name_en": "EREBUS STRATUM",
        "color": "#1f6f6b",
        "desc_cn": "无光深海与不可名状之物的居所。这里的异常不遵守逻辑，只遵守凝视——你看得越久，它就越完整。",
        "desc_en": "Home of the lightless deep and the unnameable. Anomalies here obey not logic but gaze: the longer you look, the more complete it becomes.",
        "sigil": "厄",
    },
    {
        "id": "ashtower",
        "code": "A-SERIES",
        "name_cn": "灰塔",
        "name_en": "THE ASH TOWER",
        "color": "#8a8f98",
        "desc_cn": "现代收容体系的中枢，编号档案的故乡。冷白灯光、统一制服与永远打不开的地下室，构成最理性的恐怖。",
        "desc_en": "The hub of the modern containment system, birthplace of numbered files. Cold light, uniforms, and a basement that never opens — terror of the rational kind.",
        "sigil": "灰",
    },
    {
        "id": "mirrorabyss",
        "code": "M-SERIES",
        "name_cn": "镜渊",
        "name_en": "MIRROR ABYSS",
        "color": "#6b4a8a",
        "desc_cn": "一切反射面的背后。这里的异常长得像你，说话像你，只是比你早到一步。身份是这里最危险的资产。",
        "desc_en": "Behind every reflective surface. Anomalies here look like you, speak like you — only they arrived first. Identity is the most dangerous currency here.",
        "sigil": "镜",
    },
    {
        "id": "bureau",
        "code": "B-SERIES",
        "name_cn": "基建局",
        "name_en": "THE BUREAU",
        "color": "#b08d3f",
        "desc_cn": "官僚主义本身孕育的异常。表格、印章、永不结束的审批——当程序成为仪式，最平凡的办公室也能吞噬灵魂。",
        "desc_en": "Anomalies born of bureaucracy itself. Forms, seals, endless approvals — when procedure becomes ritual, the most ordinary office can devour a soul.",
        "sigil": "局",
    },
]

# =====================================================================
# 异常档案
# =====================================================================
ANOMALIES = [
    {
        "id": "X-001", "universe": "xuanshu", "type": "anomaly",
        "name_cn": "噬影匣", "name_en": "THE SHADOW-EATING BOX",
        "class": "Euclid", "danger": "███░░", "status": "已收容 / CONTAINED",
        "tags": ["记忆", "影子", "器物", "因果"],
        "summary_cn": "一只黑漆描金小匣。凡在月光下打开它的人，其影子会自行离匣，逐一吞食此人的记忆，从最不重要的一天开始。",
        "summary_en": "A lacquered gold-trimmed box. Open it under moonlight and your shadow leaves the box, devouring your memories one by one — starting with the least important day.",
        "desc_cn": "X-001 为一件约二十厘米见方的黑漆木匣，表面以金线描绘《山海经》异兽纹样，工艺特征指向明代晚期。匣内无任何物理隔层，却表现出稳定的非欧几里得内部空间。\n\n当对象在自然月光（非人造光源）下开启匣盖，其投影将在 3 至 9 秒内与本体分离，并表现出独立行动能力。该影子会主动寻找并「吞食」对象的记忆：被吞食的记忆以不可逆方式从对象脑中消失，同时在匣内表面上浮现为极薄的金色漆层。\n\n记忆的消失顺序遵循「情感权重升序」——对象最不在意的一天最先消失。当吞食进行到对象的人格核心记忆时，对象通常已不记得自己为何站在匣子前。",
        "desc_en": "X-001 is a 20cm lacquered box with gold-line bestiary motifs from the Shan Hai Jing, likely late Ming dynasty. It has no physical compartments yet maintains a stable non-Euclidean interior.\n\nWhen opened under natural moonlight, the subject's shadow separates within 3–9 seconds and acts independently, seeking to 'devour' memories. Consumed memories vanish irreversibly and reappear as a thin gold layer inside the box.\n\nMemories disappear in ascending emotional weight — the day the subject cared least about goes first. By the time core identity is consumed, the subject no longer recalls why they stood before the box.",
        "procedure_cn": "X-001 须存放于无窗恒光收容室（照度 > 800 lux，全光谱），严禁接触自然月光或任何模拟月光光谱的光源。匣体以非接触式磁悬浮支架固定，禁止徒手开启。每月由 D 级人员于全光谱灯下执行开箱检查，检查时必须有两名观测员记录匣内金漆厚度。若金漆厚度单月增长超过 0.3 毫米，立即上报。",
        "procedure_en": "Store X-001 in a windowless, constantly lit cell (>800 lux, full spectrum). Never expose to natural moonlight or moonlight-spectrum sources. Mount on contactless magnetic suspension; manual opening forbidden. Monthly inspection by Class-D personnel under full-spectrum light with two observers recording gold-layer thickness. Report if thickness grows >0.3mm in a month.",
        "incident_cn": "事故 X-001-Δ：一名研究员声称「只是想知道里面装了什么」，在无月之夜用手电筒（色温 2700K）照射后开匣。手电筒的暖光不足以触发完整效应，但影子仍分离了四秒，吞食了对象对母亲面容的记忆。该研究员至今能描述母亲的声音，却无法在照片中认出她。",
        "incident_en": "Incident X-001-Δ: A researcher who 'just wanted to know what was inside' opened the box under a 2700K flashlight on a moonless night. The warm light was insufficient for full effect, but the shadow still separated for four seconds, consuming the subject's memory of their mother's face. He can still describe her voice but cannot recognize her in photographs.",
        "notes_cn": "附注：匣内金漆经取样，成分含有人类记忆所特有的「语义熵」结构——这是我们首次证明记忆具有可测量的物理质量。",
        "notes_en": "Note: Sampled gold layer contains 'semantic entropy' structures unique to human memory — our first proof that memory possesses measurable physical mass.",
    },
    {
        "id": "E-013", "universe": "erebus", "type": "anomaly",
        "name_cn": "凝视者", "name_en": "THE GAZER",
        "class": "Keter", "danger": "████░", "status": "收容中 / CONTAINED",
        "tags": ["视觉", "认知危害", "深海", "不可名状"],
        "summary_cn": "一幅会回看你的画。任何注视它超过十一秒的人，都会成为画的一部分——并非比喻，而是字面意义上的「进入」画布。",
        "summary_en": "A painting that looks back. Anyone who gazes at it for more than eleven seconds becomes part of the painting — not metaphorically, but literally inside the canvas.",
        "desc_cn": "E-013 为一幅 180×140 厘米的布面油画，无署名，画面内容为深海中一座无法辨认的建筑。画中建筑随着观看时间推移会「生长」出更多细节，尤其是窗户——每一扇窗后似乎都有一个正在向外张望的人形。\n\n核心异常：当观察者连续注视画作超过 11 秒，画中会出现一扇新的窗，窗后的人形与观察者容貌完全一致。此时观察者的主观体验为「自己正从画中向外看」。若注视持续超过 30 秒，观察者将从现实世界消失，其位置在画中新增的窗内被发现。\n\n已确认至少有 7 名受害者仍「存活」于画中，他们会周期性变换姿势，并在特定光照角度下做出求救口型。",
        "desc_en": "E-013 is a 180×140cm unsigned oil painting of an unidentifiable deep-sea structure. The building 'grows' more detail as it is watched — especially windows, each seemingly holding a human figure looking out.\n\nCore anomaly: after 11 seconds of continuous gaze, a new window appears containing a figure identical to the observer. The observer's subjective experience becomes 'looking outward from inside the painting'. Beyond 30 seconds, the observer vanishes from reality and is found in the new window.\n\nAt least 7 victims remain 'alive' in the painting, changing posture periodically and, at certain light angles, forming silent mouths calling for help.",
        "procedure_cn": "E-013 存放于完全黑暗的保险库，仅在远程摄像头监控下以红外成像观测（红外波段不触发效应）。任何人员不得以可见光直接观看，包括监控画面的截图与转绘。收容室门口安装 11 秒自动遮光计时器。若发现有人凝视画作超过 11 秒，立即启动遮光并隔离对象。",
        "procedure_en": "Store E-013 in total darkness. Observe only via infrared imaging (IR spectrum does not trigger the effect). No direct visible-light viewing, including screenshots or reproductions. An 11-second automatic blackout timer is installed. If anyone gazes >11 seconds, trigger blackout and isolate the subject immediately.",
        "incident_cn": "事故 E-013-Ω：一名清洁工在断电事故中暴露于应急灯下 34 秒。监控记录显示她在消失前伸手触摸画布，并说出一句无人听懂的话——语言学家分析后认为那是一句古腓尼基语的数字「十一」。",
        "incident_en": "Incident E-013-Ω: A cleaner was exposed to emergency lighting for 34 seconds during a power failure. Surveillance shows her reaching for the canvas before vanishing and speaking a phrase no one understood — linguists believe it was the ancient Phoenician number 'eleven'.",
        "notes_cn": "附注：不要在画作前数窗户。你已经数的那一扇，可能是你自己的。",
        "notes_en": "Note: Do not count the windows. The one you just counted may be your own.",
    },
    {
        "id": "A-042", "universe": "ashtower", "type": "anomaly",
        "name_cn": "永不结束的审批", "name_en": "THE ENDLESS APPROVAL",
        "class": "Euclid", "danger": "██░░░", "status": "已收容 / CONTAINED",
        "tags": ["文书", "官僚", "时间", "仪式"],
        "summary_cn": "一份永远填不完的表格。填写者会失去对时间的感知，直到表格的某个字段要求填写「你今天死亡的时间」。",
        "summary_en": "A form that can never be completed. The filler loses all perception of time until a field asks for 'the time of your death today'.",
        "desc_cn": "A-042 是一叠 A4 规格表格，首页标题为《异常事件人员行为备案表（甲种）》，共 47 个字段。表格会用钢笔自行补充填写者的个人信息，且信息往往精确到填写者本人都不知道的细节（如「童年第二次发烧的日期」）。\n\n异常效应：填写者在开始填写后，外界的 1 小时会被主观体验为 1 分钟。当填写至第 47 个字段时，字段内容变为「你今天死亡的时间」。若填写者填入了具体时间，该时间将成为预言并在当天兑现。\n\n历史上共有 3 人填至第 47 字段。一人填入「23:59」并在当日 23:59 因心脏骤停死亡；两人拒绝填写并撕毁表格，随后从所有记录中消失，但表格碎片上仍留有他们的笔迹。",
        "desc_en": "A-042 is a stack of A4 forms titled 'Anomalous Event Personnel Behavior Filing Form (Type A)' with 47 fields. The form fills in the subject's personal details in ink, often with precision the subject themselves does not possess.\n\nEffect: after beginning, 1 external hour is experienced as 1 minute. At field 47, the prompt changes to 'the time of your death today'. If a specific time is entered, it becomes prophecy and is fulfilled that day.\n\nThree people reached field 47. One entered '23:59' and died of cardiac arrest at 23:59. Two refused and tore the form; they vanished from all records, yet their handwriting remains on the fragments.",
        "procedure_cn": "A-042 存放于防篡改档案柜，仅限四级以上人员以「双人一镜」规则查阅。任何填写行为严格禁止。查阅时间上限 60 秒，由外部计时器强制终止。表格不得移出收容室，不得复印、扫描或拍照。",
        "procedure_en": "Store A-042 in a tamper-proof cabinet. Access limited to Level 4+ personnel under 'two persons, one camera' rule. Filling out is strictly forbidden. Viewing capped at 60 seconds by external timer. Do not remove, copy, scan or photograph.",
        "incident_cn": "事故 A-042-2：一名审计员质疑「为什么要填 47 个字段」，随即指着表格第 12 字段念出声。该字段写着他的名字，而他的档案中并无此名字——那是他出生时被登记、三天后被更改的原名。",
        "incident_en": "Incident A-042-2: An auditor questioned 'why 47 fields' and read field 12 aloud. It contained his name — a name absent from his file, his birth name changed three days after birth.",
        "notes_cn": "附注：第 47 字段从不在前 46 字段填完前出现。这是唯一的仁慈。",
        "notes_en": "Note: Field 47 never appears until the first 46 are complete. This is the only mercy.",
    },
    {
        "id": "M-007", "universe": "mirrorabyss", "type": "anomaly",
        "name_cn": "早到者", "name_en": "THE EARLY ONE",
        "class": "Keter", "danger": "████░", "status": "收容中 / CONTAINED",
        "tags": ["镜像", "身份", "替身", "自我"],
        "summary_cn": "一面镜子，里面的「你」总比你早做一步动作。它不是在模仿你——是你在模仿它，只是你慢了半秒。",
        "summary_en": "A mirror where 'you' always moves one step earlier. It isn't imitating you — you are imitating it, just half a second late.",
        "desc_cn": "M-007 为一面高 210 厘米的落地镜，银镜工艺，边框刻有「早」字。镜中影像与观察者外貌一致，但存在约 0.5 秒的行动提前量。\n\n关键异常：若观察者刻意跟随镜中影像的动作（而非自发行动），提前量会逐步扩大。当提前量超过 72 小时，镜中影像开始做出观察者「明天才会做」的动作。实验记录中，一名对象在镜中看到自己签署了一份三天后的死亡证明。\n\n最危险的阶段被称为「互换」：当镜中影像提前量达到一周，观察者与影像的身份发生对调。原观察者被困于镜中，成为新的「早到者」，等待下一个注视者。",
        "desc_en": "M-007 is a 210cm silvered standing mirror, its frame carved with the character '早' (early). The reflection matches the observer but acts ~0.5 seconds ahead.\n\nKey anomaly: if the observer deliberately follows the reflection's movements, the lead expands. Beyond 72 hours of lead, the reflection performs actions the observer 'will do tomorrow'. In one trial, a subject saw themselves sign a death certificate dated three days later.\n\nThe most dangerous phase is 'the Swap': at one week of lead, identities reverse. The observer is trapped inside, becoming the new Early One, waiting for the next gazer.",
        "procedure_cn": "M-007 以不反光黑布覆盖，存放于无镜面设施。任何人员不得在镜前停留超过 20 秒。禁止跟随、模仿或以任何方式回应镜中影像的动作。禁止在镜前说话——它会先你一步开口。",
        "procedure_en": "Cover M-007 with non-reflective black cloth; store in a mirror-free facility. No person may remain before it >20 seconds. Do not follow, mimic or respond to the reflection. Do not speak before it — it will speak first.",
        "incident_cn": "事故 M-007-早：一名看守在换班时对镜子说「明天见」。镜中影像同时说「昨天见」，并在次日清晨出现在另一名看守的工位上，穿着前一名看守的制服。",
        "incident_en": "Incident M-007-Early: A guard said 'see you tomorrow' to the mirror at shift change. The reflection said 'see you yesterday' simultaneously, and appeared at another guard's station the next morning wearing the first guard's uniform.",
        "notes_cn": "附注：如果你正在读这段话，而镜子里的你还没读完——快跑。",
        "notes_en": "Note: If you are reading this and your reflection hasn't finished — run.",
    },
    {
        "id": "B-019", "universe": "bureau", "type": "anomaly",
        "name_cn": "第三会议室", "name_en": "MEETING ROOM THREE",
        "class": "Euclid", "danger": "███░░", "status": "已收容 / CONTAINED",
        "tags": ["空间", "会议", "时间循环", "官僚"],
        "summary_cn": "一扇写着「第三会议室」的门。推门进去的人会参加一场永不结束的会议，出来时现实已过去三年，而他们仍记得会议上的每一句话。",
        "summary_en": "A door marked 'Meeting Room Three'. Those who enter attend a meeting that never ends, emerging three years later — remembering every word spoken.",
        "desc_cn": "B-019 外观为一扇普通的磨砂玻璃门，标牌为「第三会议室」，位于一座废弃办公楼的二层走廊尽头。门后为一间容纳十二人的会议室，内有圆桌、投影仪与十二把椅子。\n\n推门进入者会听到一个声音（无法定位来源）开始「会议」。会议内容琐碎且重复：讨论预算、纪要、下次会议时间。参与者无法离开——门在身后变为墙。\n\n当「会议」结束时（时长主观 20 至 400 小时不等），对象从门中走出，现实世界已过去约 3 年。对象保留全部记忆，但无法向他人复述会议内容——每次尝试复述，都会忘记其中一段。",
        "desc_en": "B-019 appears as an ordinary frosted-glass door marked 'Meeting Room Three' at the end of a second-floor corridor in an abandoned office building. Behind it is a twelve-person meeting room with round table, projector and chairs.\n\nThose entering hear a disembodied voice begin a 'meeting' — trivial and repetitive: budgets, minutes, the time of the next meeting. Participants cannot leave; the door becomes wall behind them.\n\nWhen the 'meeting' ends (subjective 20–400 hours), the object exits and ~3 years have passed. They retain all memories but cannot recount the meeting — each attempt erases a segment.",
        "procedure_cn": "B-019 所在走廊入口设置双重气闸与认知屏障，门把手已拆除并封焊。任何人员不得以任何理由进入该房间。建筑整体列入「灰区」封锁，外围由无人巡逻单位监控。",
        "procedure_en": "Install double airlocks and cognitive barriers at the corridor entrance; handle removed and welded shut. No person may enter under any pretext. The building is designated a Grey Zone, monitored by unmanned patrols.",
        "incident_cn": "事故 B-019-纪要：一名研究员在会议中偷偷记录了几行字。他三年后出来时，纸条上的字迹仍在，内容却变成了他自己的讣告，日期为「下次会议」。",
        "incident_en": "Incident B-019-Minutes: A researcher secretly jotted notes during the meeting. When he emerged three years later, the handwriting remained — but the content had become his own obituary, dated 'next meeting'.",
        "notes_cn": "附注：本平台的每一次版本更新会议，都在确认「第三会议室」仍然锁着。",
        "notes_en": "Note: Every version-update meeting of this platform confirms that 'Meeting Room Three' remains locked.",
    },
    {
        "id": "X-026", "universe": "xuanshu", "type": "anomaly",
        "name_cn": "纸人回魂", "name_en": "THE PAPER EFFIGY",
        "class": "Euclid", "danger": "███░░", "status": "已收容 / CONTAINED",
        "tags": ["民俗", "纸扎", "替身", "祭祀"],
        "summary_cn": "一具纸扎人偶。当你为它写下某个人的名字，它会在三日内「借」走此人的一段人生——而那人毫无察觉。",
        "summary_en": "A paper effigy. Write a person's name on it and within three days it 'borrows' a slice of their life — without them noticing.",
        "desc_cn": "X-026 为一具传统纸扎人偶，高约 170 厘米，工艺为河北某县非遗传承。人偶面部留白，胸口有一处可书写的方形区域。\n\n当人以墨笔在人偶胸口写下姓名，人偶会在三日内「借走」该对象的一段人生经历：被借走的时间段从对象记忆中平滑删除，对象会无意识地用其他记忆填补，形成轻微的、可被心理测评检出的「记忆缝合」痕迹。\n\n被借走的人生并未消失，而是转移到人偶上——人偶会逐渐表现出该对象的性格、口癖与小动作。若人偶被焚毁，被借走的人生将永久归还，但对象会同时失去与那段人生相关的所有社会关系记忆。",
        "desc_en": "X-026 is a traditional paper effigy ~170cm tall from a Hebei intangible-heritage lineage. Its face is blank; its chest bears a writable square.\n\nWrite a name in ink on its chest and within three days the effigy 'borrows' a slice of that person's life: the period is smoothly deleted from memory, unconsciously patched by other memories, leaving detectable 'memory-suture' traces.\n\nThe borrowed life transfers to the effigy, which gradually adopts the subject's personality, verbal tics and mannerisms. Burning the effigy permanently returns the life — but the subject loses all social memories tied to that period.",
        "procedure_cn": "X-026 存放于干燥恒湿收容室，胸口书写区以透明防护膜覆盖。严禁书写任何真实姓名。每周由人员以化名进行对照实验，记录人偶的行为变化。",
        "procedure_en": "Store X-026 in a dry, humidity-controlled cell; cover the writable area with a protective film. Writing real names is strictly forbidden. Weekly control experiments use pseudonyms only, recording behavioral changes.",
        "incident_cn": "事故 X-026-名：一名研究员愤怒之下写下了自己的名字。三日后他发现自己「借」给了人偶的是「爱上一个人」的整个夏天。他仍能认出那个人，却想不起为何心口发紧。",
        "incident_en": "Incident X-026-Name: An researcher wrote his own name in anger. Three days later he realized the 'borrowed' slice was an entire summer of falling in love. He could still recognize the person but not why his chest felt tight.",
        "notes_cn": "附注：纸扎匠人说，这人偶本来是用来替人挡灾的。问题是——它分不清「灾」和「最好的日子」。",
        "notes_en": "Note: The effigy maker said it was meant to absorb misfortune. The problem: it cannot tell 'misfortune' from 'the best days'.",
    },
    {
        "id": "E-031", "universe": "erebus", "type": "anomaly",
        "name_cn": "回声井", "name_en": "THE ECHO WELL",
        "class": "Safe", "danger": "██░░░", "status": "已收容 / CONTAINED",
        "tags": ["声音", "预言", "深海", "认知"],
        "summary_cn": "一口枯井。你对它喊什么，它会在七天后原样喊回——但用的是你七天后的声音。",
        "summary_en": "A dry well. Shout into it and in seven days it shouts back — in the voice you will have then.",
        "desc_cn": "E-031 为一口直径 1.2 米、深约 18 米的枯井，位于某海岛灯塔旁。井壁为未经雕琢的玄武岩。\n\n任何人在井口发声后，声音会在精确的 168 小时后从井中返回，内容与原话逐字一致，但音色属于「七天后的发声者」。实验显示，若七天后发声者已死亡，回声将使用其死亡时的声音。\n\n最令人不安的记录：一名研究员在井边喊「我还活着」。七天后，回声说「我还活着」，语调却属于一个已被确认溺亡的人。",
        "desc_en": "E-031 is a 1.2m-diameter, ~18m-deep dry well beside an island lighthouse, its walls raw basalt.\n\nAny sound made at the mouth returns after exactly 168 hours, word-for-word identical, but in the voice of the speaker 'seven days from now'. If the speaker is dead by then, the echo uses their voice at the moment of death.\n\nMost unsettling record: a researcher shouted 'I am still alive'. Seven days later the echo said 'I am still alive' — in the tone of a man confirmed drowned.",
        "procedure_cn": "E-031 井口以铅盖封闭，仅限远程设备采集声学数据。禁止任何人员于井口 20 米内发声。采集到的回声须立即加密存档，不得播放。",
        "procedure_en": "Seal E-031 with a lead cover; only remote acoustic sampling permitted. No person may make sound within 20m. Collected echoes must be encrypted immediately and never played back.",
        "incident_cn": "事故 E-031-七：一名工程师打赌说「七天后的我会说 '别下来'」。七天后，回声说「别下来」，而他的尸体在井底被发现，手里攥着一张写着「他说别下来」的纸条。",
        "incident_en": "Incident E-031-Seven: An engineer bet that 'seven days from now I'll say don't come down'. Seven days later the echo said 'don't come down'; his body was found at the bottom clutching a note reading 'he said don't come down'.",
        "notes_cn": "附注：井底没有水。但我们从不向下看太久。",
        "notes_en": "Note: There is no water at the bottom. We still never look down for long.",
    },
    {
        "id": "A-108", "universe": "ashtower", "type": "anomaly",
        "name_cn": "第十三号实验体", "name_en": "SUBJECT THIRTEEN",
        "class": "Keter", "danger": "████░", "status": "活跃 / ACTIVE",
        "tags": ["实验体", "逃逸", "追踪", "收容失败"],
        "summary_cn": "一个从不会留下脚印的人。监控拍得到他，门禁记录不到他。他一直在往外走，却从未真正离开。",
        "summary_en": "A man who leaves no footprints. Cameras see him; access logs don't. He is always walking out, yet never truly leaves.",
        "desc_cn": "A-108 表现为一名穿灰色连体服的成年男性，外貌约 35 岁，无身份记录。其异常特性为「记录规避」：所有电子设备（监控、门禁、考勤）均无法保存关于他的数据——画面会在回放时变成空走廊，记录会自行删除。\n\n然而，人类的记忆可以保存他。见过 A-108 的人能清晰描述其样貌，且会在之后数日内反复「偶遇」他——在不同楼层、不同城市、甚至梦中。\n\nA-108 从不攻击，只会问一个问题：「出口在哪？」若得到回答，他会朝那个方向走，并在走远后于原地留下一个新鲜的、属于回答者的脚印。",
        "desc_en": "A-108 appears as an adult male in a grey jumpsuit, ~35 years old, no identity record. Its anomaly is 'record evasion': all electronic devices fail to retain data about it — footage replays as empty corridors, logs self-delete.\n\nHuman memory, however, retains it. Those who have seen A-108 can describe it vividly and will 'encounter' it repeatedly for days — on different floors, in different cities, even in dreams.\n\nA-108 never attacks; it asks one question: 'Where is the exit?' If answered, it walks in that direction and, once distant, leaves a fresh footprint belonging to the answerer.",
        "procedure_cn": "A-108 尚未被收容。所有人员接受培训：若遇见灰衣男子，不得与其对话，不得指明任何方向，立即报告并撤离。设施内所有「出口」标识已重新定义为「疏散节点 A/B/C」，以避免触发其提问。",
        "procedure_en": "A-108 is uncontained. All personnel trained: if encountered, do not speak, do not indicate any direction, report and evacuate immediately. All 'exit' signage has been redesignated 'Evacuation Node A/B/C' to avoid triggering its question.",
        "incident_cn": "事故 A-108-₉：一名实习生在走廊被问及出口，慌乱中指向消防通道。三日后，该实习生的脚印出现在距离设施 400 公里的一处海边，而人仍坐在办公桌前——只是从那天起，他再也没能记住海的样子。",
        "incident_en": "Incident A-108-₉: An intern, asked about the exit, panicked and pointed to the fire escape. Three days later his footprints appeared 400km away on a beach while he sat at his desk — but from that day he could never again recall what the sea looked like.",
        "notes_cn": "附注：如果你在走廊里遇到他，请记住——沉默是他唯一的锁。",
        "notes_en": "Note: If you meet him in the corridor, remember — silence is his only lock.",
    },
]

# =====================================================================
# 实体（人物 / 神祇 / 造物）
# =====================================================================
ENTITIES = [
    {
        "id": "ENT-01", "universe": "xuanshu", "type": "entity",
        "name_cn": "玄编", "name_en": "XUANBIAN",
        "role_cn": "档案编纂者 · 平台的「第一支笔」", "role_en": "The Archivist · The First Pen",
        "status": "在编 / ACTIVE", "align": "中立 · 观测者",
        "bio_cn": "据传是玄帷最初的编纂者，也是唯一能在不被异常影响的情况下记录异常的人。其真实身份不明，只以「玄编」署名留下海量档案。有人说他早已死去，档案只是自动续写；也有人说，他就是第一个被收容的异常。",
        "bio_en": "Said to be the first archivist of the Xuan Veil and the only one able to record anomalies without being affected. True identity unknown; he signs only 'Xuanbian'. Some say he is long dead and the archives write themselves; others say he was the first contained anomaly.",
        "quote_cn": "「记录，是唯一的收容。」", "quote_en": "'To record is the only containment.'",
    },
    {
        "id": "ENT-02", "universe": "xuanshu", "type": "entity",
        "name_cn": "司帷使者", "name_en": "THE VEIL ENVOY",
        "role_cn": "收容与观测总局 · 外勤主管", "role_en": "Ministry of Containment · Field Director",
        "status": "在编 / ACTIVE", "align": "秩序 · 守护",
        "bio_cn": "帷内司最高外勤官，负责在三界交界处回收异常。佩戴青铜面具，从不摘下。档案记载其处理过 1,204 起收容行动，无一次失败——但也没有任何一份行动报告留下他的面容。",
        "bio_en": "Chief field officer of the Veil Ministry, recovering anomalies at the seams of the three realms. Wears a bronze mask, never removed. Records credit him with 1,204 containment operations, zero failures — yet no report preserves his face.",
        "quote_cn": "「面具之下不是脸，是承诺。」", "quote_en": "'Beneath the mask is not a face, but a vow.'",
    },
    {
        "id": "ENT-03", "universe": "erebus", "type": "entity",
        "name_cn": "织梦之母", "name_en": "THE DREAMWEAVER MOTHER",
        "role_cn": "厄瑞波斯层 · 古老存在", "role_en": "Erebus Stratum · Elder Being",
        "status": "沉睡 / DORMANT", "align": "混沌 · 中立",
        "bio_cn": "一个以人类梦境为食的古老实体，据说沉睡于深海之下的珊瑚宫殿中。每当人类发明新的叙事形式（神话、小说、电影、游戏），她便苏醒一次，将这些故事织入现实——这就是「异常」的源头之一。",
        "bio_en": "An ancient entity feeding on human dreams, said to sleep in a coral palace beneath the deep sea. Each time humanity invents a new narrative form (myth, novel, film, game), she wakes and weaves those stories into reality — one source of 'anomalies'.",
        "quote_cn": "「你们称之为虚构，我称之为准备。」", "quote_en": "'You call it fiction. I call it preparation.'",
    },
    {
        "id": "ENT-04", "universe": "mirrorabyss", "type": "entity",
        "name_cn": "无面者", "name_en": "THE FACELESS",
        "role_cn": "镜渊 · 原住民", "role_en": "Mirror Abyss · Native",
        "status": "游荡 / ROAMING", "align": "未知 · 敌意",
        "bio_cn": "镜渊的原住实体，没有固定形态，会借用任何反射面中「最像人」的形象现身。它没有自我的概念，只能通过模仿他人来定义存在。被它模仿的人，会逐渐失去自己的面孔——先是照片，然后是镜子，最后是记忆。",
        "bio_en": "A native of the Mirror Abyss with no fixed form; it borrows the 'most human' image in any reflective surface. It has no concept of self and defines its existence by imitating others. Those it imitates lose their face — first in photos, then mirrors, finally memory.",
        "quote_cn": "「你的脸，借我一下。」", "quote_en": "'Your face — may I borrow it?'",
    },
    {
        "id": "ENT-05", "universe": "bureau", "type": "entity",
        "name_cn": "科长", "name_en": "THE SECTION CHIEF",
        "role_cn": "基建局 · 中层管理者", "role_en": "The Bureau · Middle Management",
        "status": "在编 / ACTIVE", "align": "秩序 · 恐怖",
        "bio_cn": "一个从未被看见、只被「流程」定义的存在。所有员工都听过他的声音（通过内部电话），却无人见过本人。他签发的文件具有绝对效力——包括「将此人从存在中删除」的人事调动单。",
        "bio_en": "A being never seen, defined only by 'procedure'. All staff have heard his voice (via internal phone); none have seen him. Documents he signs carry absolute authority — including personnel transfers that delete a person from existence.",
        "quote_cn": "「按流程办，你我都轻松。」", "quote_en": "'Follow procedure. It's easier for us both.'",
    },
]

# =====================================================================
# 地点
# =====================================================================
LOCATIONS = [
    {
        "id": "LOC-01", "universe": "xuanshu", "type": "location",
        "name_cn": "忘川旧渡", "name_en": "THE FORGOTTEN FERRY",
        "desc_cn": "一条不在任何地图上的渡口。船夫会载你过河，条件是留下一段记忆作为船资。对岸是玄枢界的入口。",
        "desc_en": "A ferry on no map. The boatman will carry you across — for the price of one memory. The far bank is the entrance to Xuan Shu.",
        "risk": "高 / HIGH", "access": "限三级以上 / LEVEL 3+",
    },
    {
        "id": "LOC-02", "universe": "erebus", "type": "location",
        "name_cn": "无光海沟", "name_en": "THE LIGHTLESS TRENCH",
        "desc_cn": "深度超过 11,000 米的海沟，探测器的灯光在 800 米处全部熄灭——不是坏了，是被「读」走了。",
        "desc_en": "A trench over 11,000m deep. Probe lights all go dark at 800m — not broken, but 'read' away.",
        "risk": "极高 / EXTREME", "access": "禁入 / RESTRICTED",
    },
    {
        "id": "LOC-03", "universe": "ashtower", "type": "location",
        "name_cn": "B2 层 · 未登记区", "name_en": "SUBLEVEL B2 · UNREGISTERED",
        "desc_cn": "灰塔的地下二层在图纸上不存在。电梯按钮只有 B1，但偶尔会停在「B2」。门开时，里面总是亮着灯。",
        "desc_en": "Sublevel B2 of the Ash Tower does not exist on any blueprint. The elevator has only a B1 button — but sometimes stops at 'B2'. When the doors open, the lights are always on.",
        "risk": "高 / HIGH", "access": "禁入 / RESTRICTED",
    },
    {
        "id": "LOC-04", "universe": "mirrorabyss", "type": "location",
        "name_cn": "倒悬城", "name_en": "THE INVERTED CITY",
        "desc_cn": "一座上下颠倒的城市，只存在于水面之下。你在水中看到的倒影，是另一座真实城市的正立面。",
        "desc_en": "An upside-down city existing only beneath water surfaces. The reflection you see is the true facade of another real city.",
        "risk": "极高 / EXTREME", "access": "禁入 / RESTRICTED",
    },
]

# =====================================================================
# 事件剧情
# =====================================================================
EVENTS = [
    {
        "id": "EVT-01", "universe": "ashtower", "type": "event",
        "name_cn": "帷幕初启事件", "name_en": "THE FIRST VEIL INCIDENT",
        "date": "20██年 ██月 ██日",
        "summary_cn": "灰塔成立后的第一次大规模收容失败，直接导致三界交界出现裂隙，玄帷计划由此启动。",
        "summary_en": "The Ash Tower's first large-scale containment failure, which tore a rift at the junction of the three realms and gave birth to Project Xuan Shu.",
        "body_cn": "事件起因于对 X-001 的初次转移。运输途中遭遇未知电磁干扰，收容室照明短暂失效——恰好 11 秒。待电力恢复，运输车上多出一个空座位，以及一份不属于任何人的笔迹：「我们已经在这里了。」\n\n此次事件造成 4 名人员记忆缺失、1 名人员失踪，并首次确认了「三界裂隙」的存在。玄编在事后报告中写下那句后来成为平台信条的话：记录，是唯一的收容。",
        "body_en": "The incident began during the first transfer of X-001. Unknown EM interference blacked out the cell lighting — for exactly 11 seconds. When power returned, the transport had one empty seat and a handwriting belonging to no one: 'We are already here.'\n\nFour personnel lost memories, one vanished, and the 'Three-Realm Rift' was confirmed for the first time. In the post-incident report, Xuanbian wrote the line that became the platform's creed: to record is the only containment.",
        "status": "已归档 / ARCHIVED",
    },
    {
        "id": "EVT-02", "universe": "xuanshu", "type": "event",
        "name_cn": "千灯夜", "name_en": "THE NIGHT OF A THOUSAND LANTERNS",
        "date": "农历七月十五",
        "summary_cn": "每年中元之夜，忘川旧渡会同时出现一千盏河灯，其中一盏属于仍在人世的人。",
        "summary_en": "Every Ghost Festival night, a thousand river lanterns appear at the Forgotten Ferry — one of which belongs to someone still alive.",
        "body_cn": "千灯夜是玄枢界最危险的周期性异常。当夜，忘川河面会浮起一千盏纸灯，每盏灯上写有一个名字。九百九十九个名字属于亡者，而第一千个名字属于一个活着的人——这个人的寿命会被「预支」。\n\n帷内司每年派出观测队记录灯名，但从不干预。因为历史上唯一一次试图扑灭第一千盏灯的动作，导致当年所有河灯上的名字全部对调。",
        "body_en": "The Night of a Thousand Lanterns is the most dangerous cyclical anomaly in Xuan Shu. On that night, a thousand paper lanterns float on the river, each bearing a name. 999 belong to the dead; the thousandth belongs to a living person — whose lifespan is 'advanced'.\n\nThe Ministry sends observation teams annually but never intervenes. The one time someone tried to extinguish the thousandth lantern, all names on all lanterns swapped places.",
        "status": "周期性 / CYCLICAL",
    },
]

# =====================================================================
# 器物
# =====================================================================
ARTIFACTS = [
    {
        "id": "ART-01", "universe": "xuanshu", "type": "artifact",
        "name_cn": "玄枢罗盘", "name_en": "THE XUANSHU COMPASS",
        "desc_cn": "不指向北方，而指向「最近的异常」。持有者称它会发热，越接近异常越烫。有记录显示它在一位母亲怀中持续发烫——她腹中的胎儿后来被确认为 M 系列异常载体。",
        "desc_en": "Points not north but to 'the nearest anomaly'. Holders report it grows hot with proximity. One record shows it burning in a mother's arms — her unborn child was later confirmed an M-Series carrier.",
        "class": "Euclid",
    },
    {
        "id": "ART-02", "universe": "ashtower", "type": "artifact",
        "name_cn": "编号印章", "name_en": "THE NUMBERING STAMP",
        "desc_cn": "一枚给异常「编号」的橡胶印章。被它盖过编号的物体会立刻获得对应的异常特性。编号是不可逆的——你无法把「001」改成「002」，因为印章会自己改回去。",
        "desc_en": "A rubber stamp that 'numbers' anomalies. Any object stamped gains the corresponding anomalous property. Numbering is irreversible — you cannot change '001' to '002'; the stamp changes it back.",
        "class": "Keter",
    },
]

# =====================================================================
# 组织
# =====================================================================
ORGS = [
    {
        "id": "ORG-01", "universe": "ashtower", "type": "org",
        "name_cn": "收容与观测总局", "name_en": "MINISTRY OF CONTAINMENT & OBSERVATION",
        "alias": "帷内司 / THE VEIL MINISTRY",
        "desc_cn": "横跨三界的异常收容机构，前身为「玄枢计划」。下设收容部、观测部、编纂部与「不可提及的第四部」。信条：记录，是唯一的收容。",
        "desc_en": "A cross-realm containment agency, formerly Project Xuan Shu. Divisions include Containment, Observation, Compilation, and 'the unmentionable Fourth Division'. Creed: to record is the only containment.",
        "motto_cn": "「记录，是唯一的收容。」", "motto_en": "'To record is the only containment.'",
    },
    {
        "id": "ORG-02", "universe": "erebus", "type": "org",
        "name_cn": "深潜者同盟", "name_en": "THE DEEPWARDEN COVENANT",
        "alias": "无光会 / THE LIGHTLESS",
        "desc_cn": "一个崇拜「凝视」的隐秘组织，认为理解异常的唯一方式是成为异常。他们主动寻找并融合 E 系列实体，成员名单以人类梦境的形式保存。",
        "desc_en": "A secret order worshipping 'the Gaze', believing the only way to understand anomalies is to become one. They actively seek and merge with E-Series entities; their membership is preserved as human dreams.",
        "motto_cn": "「看得越久，越接近真相。」", "motto_en": "'The longer you look, the closer to truth.'",
    },
]

# =====================================================================
# 世界观圣经（章节）
# =====================================================================
LORE_CHAPTERS = [
    {
        "num": "Ⅰ", "id": "cosmology",
        "title_cn": "宇宙论：三界与五层", "title_en": "COSMOLOGY: THREE REALMS, FIVE STRATA",
        "body_cn": "玄帷的宇宙并非单一，而是由「三界五层」构成的多重结构。三界为：玄枢界（东方志怪）、厄瑞波斯层（不可名状）、灰塔（现代理性）。五层为：玄枢、厄瑞波斯、灰塔、镜渊、基建局，彼此以「帷幕」相隔。\n\n帷幕是一种认知与物理的双重边界。它让人类能够继续相信世界是理性的，同时容纳那些不该存在的东西。异常，本质上是帷幕的「渗漏」——当某个故事被足够多的人相信，它就会从帷幕另一侧渗入现实。这就是为什么「织梦之母」以叙事为食，也是为什么本平台选择让所有人自由创作：每一个被写下并传播的故事，都在加厚——或撕裂——帷幕。",
        "body_en": "The Xuan Veil cosmos is not singular but a multiple structure of 'Three Realms, Five Strata'. The Three Realms are Xuan Shu (Eastern weird), Erebus (unnameable), and the Ash Tower (modern reason). The Five Strata add Mirror Abyss and the Bureau, separated by 'the Veil'.\n\nThe Veil is a cognitive and physical boundary allowing humanity to keep believing in a rational world while housing what should not exist. Anomalies are 'seepage' through the Veil — when a story is believed by enough people, it bleeds through from the other side. This is why the Dreamweaver Mother feeds on narrative, and why this platform lets everyone create freely: every story written and shared thickens — or tears — the Veil.",
    },
    {
        "num": "Ⅱ", "id": "classification",
        "title_cn": "收容分级", "title_en": "CONTAINMENT CLASSES",
        "body_cn": "异常按收容难度分为四级：Safe（安全，可常规收容）、Euclid（欧几里得，需特殊程序）、Keter（Keter，极难收容，需持续监控）、Apollyon（不可收容，只能缓解）。\n\n危险度以五格标识，██ 越多越危险。本平台所有档案均标注分级，供创作者与读者共同遵守——但请记住：分级本身也是一种叙述，而叙述可以被改写。",
        "body_en": "Anomalies are graded by containment difficulty: Safe, Euclid, Keter, and Apollyon (uncontainable, only mitigable). Danger is shown in five blocks — more █ means more dangerous.\n\nEvery file on this platform bears a class, a shared contract between creators and readers — but remember: classification is itself a narrative, and narrative can be rewritten.",
    },
    {
        "num": "Ⅲ", "id": "history",
        "title_cn": "年表：帷幕编年", "title_en": "CHRONICLE: THE VEIL ANNALS",
        "body_cn": "█前 3,000 年：织梦之母第一次苏醒，神话时代开始。\n█前 500 年：玄枢界道术体系成型，首次系统性收容记录。\n19██ 年：灰塔建立，现代收容体系诞生。\n20██ 年：帷幕初启事件，三界裂隙出现，玄枢计划启动。\n20██+3 年：玄编发布第一份公开档案，提出「记录即收容」。\n当下：玄帷开放档案平台上线上线，任何人都可以书写新的帷幕。",
        "body_en": "3,000 █BP: The Dreamweaver Mother first wakes; the age of myth begins.\n500 █BP: Xuan Shu Taoic systematizes; first systematic containment records.\n19██: The Ash Tower is founded; modern containment is born.\n20██: The First Veil Incident; the Three-Realm Rift appears; Project Xuan Shu launches.\n20██+3: Xuanbian publishes the first public file, coining 'to record is to contain'.\nNow: The Xuan Veil open archive goes live — anyone may write a new veil.",
    },
    {
        "num": "Ⅳ", "id": "lexicon",
        "title_cn": "术语与戒律", "title_en": "LEXICON & TABOOS",
        "body_cn": "「帷幕」：分隔现实与异常的认知边界。\n「渗漏」：异常突破帷幕进入现实的现象。\n「观测污染」：观测者因接触异常而被改变的现象——记住，观测本身也是一种接触。\n「三不戒」：不直视、不复述、不命名。许多异常的触发条件正是这三者之一。\n\n本平台用户守则：创作自由，但请在虚构与现实的边界上保持敬畏。你写下的每一个名字，都可能在某处被听见。",
        "body_en": "Veil: the cognitive boundary separating reality from anomaly. Seepage: anomalies breaching the Veil. Observation Contamination: observers altered by contact — remember, observation is itself contact. The Three Taboos: do not stare, do not recount, do not name. Many anomalies are triggered by exactly one of these.\n\nUser code: create freely, but keep reverence at the edge of fiction and reality. Every name you write may be heard somewhere.",
    },
    {
        "num": "Ⅴ", "id": "manifesto",
        "title_cn": "玄编宣言：开放即收容", "title_en": "THE XUANBIAN MANIFESTO: OPENNESS AS CONTAINMENT",
        "body_cn": "为什么要把档案公之于众？因为封闭的档案会腐烂，而公开的档案会被无数双眼睛校对、续写、证伪。一个人的记录会失真，一万个人的记录会趋近真相。\n\n玄帷不是一座博物馆，而是一台正在运行的收容装置。每一位注册者都是它的观测员，每一份提交的作品都是新的收容记录。合适的作品将被编纂部选中，升格为「官方档案」——不是因为它更真实，而是因为它被更多人相信。\n\n所以，写吧。你写的不是故事，是帷幕本身。",
        "body_en": "Why make the archives public? Because sealed archives rot, while public ones are corrected, continued and falsified by countless eyes. One person's record distorts; ten thousand converge on truth.\n\nThe Xuan Veil is not a museum but a running containment device. Every registrant is an observer; every submission a new containment record. Worthy works are selected by the Compilation Division and elevated to 'Official Archive' — not because they are truer, but because more people believe them.\n\nSo write. You are not writing a story. You are writing the Veil itself.",
    },
]

# =====================================================================
# 首页动态 / 公告
# =====================================================================
BULLETINS = [
    {"tag": "系统", "cn": "玄帷 v1.1「深潜卷」上线：第五编纂卷新增 12 份异常档案与 13 个条目，档案库扩容至 46 份。", "en": "Xuan Veil v1.1 'Deep Dive': the fifth compilation volume adds 12 anomalies and 13 entries — 46 files in total.", "time": "刚刚"},
    {"tag": "收容", "cn": "A-108 仍处于活跃状态。如遇灰衣男子，请勿指明方向。", "en": "A-108 remains active. If you meet the grey man, indicate no direction.", "time": "██ 分钟前"},
    {"tag": "编纂", "cn": "本期《官方档案》遴选开始，优秀作品将被永久收录。", "en": "Official Archive selection is open. Outstanding works will be permanently enshrined.", "time": "1 小时前"},
]


# =====================================================================
# 第二编纂卷：扩展内容合并
# =====================================================================
try:
    from . import content_extra as X
    ANOMALIES = ANOMALIES + X.ANOMALIES_EXTRA
except Exception:
    X = None
try:
    from . import content_extra2 as X2
    ANOMALIES = ANOMALIES + X2.ANOMALIES_EXTRA2
except Exception:
    X2 = None
try:
    from . import content_extra3 as X3
    ANOMALIES = ANOMALIES + X3.ANOMALIES_EXTRA3
    ENTITIES += X3.ENTITIES_EXTRA3
    LOCATIONS += X3.LOCATIONS_EXTRA3
    ARTIFACTS += X3.ARTIFACTS_EXTRA3
    EVENTS += X3.EVENTS_EXTRA3
    LORE_CHAPTERS += X3.LORE_EXTRA3
except Exception as _e:
    X3 = None
    print("[content] extra3 load failed:", _e)
try:
    from . import content_extra4 as X4
    ANOMALIES = ANOMALIES + X4.ANOMALIES_EXTRA4
    ENTITIES += X4.ENTITIES_EXTRA4
    LOCATIONS += X4.LOCATIONS_EXTRA4
    ARTIFACTS += X4.ARTIFACTS_EXTRA4
    EVENTS += X4.EVENTS_EXTRA4
    LORE_CHAPTERS += X4.LORE_EXTRA4
except Exception as _e:
    X4 = None
    print("[content] extra4 load failed:", _e)


# 追加实体 / 地点 / 器物 / 事件（第二卷）
ENTITIES += [
    {"id":"ENT-06","universe":"xuanshu","type":"entity","name_cn":"摆渡人","name_en":"THE FERRYMAN",
     "role_cn":"忘川旧渡 · 船夫","role_en":"Forgotten Ferry · Boatman","status":"在编 / ACTIVE","align":"中立 · 交易",
     "bio_cn":"一个划了三千年船的老人。他不收钱，只收记忆。他记得每一位乘客的船资，却记不得自己为何从未上岸。有人说，他自己就是被某位乘客当掉的记忆。",
     "bio_en":"An old man who has rowed for three thousand years. He takes no money, only memories. He remembers every passenger's fare but not why he never disembarks. Some say he is himself a memory once pawned by a passenger.",
     "quote_cn":"「过河吗？一段记忆就好。」","quote_en":"'Crossing? One memory will do.'"},
    {"id":"ENT-07","universe":"erebus","type":"entity","name_cn":"第十二位听众","name_en":"THE TWELFTH LISTENER",
     "role_cn":"沉船合唱团 · 隐形成员","role_en":"Sunken Choir · Invisible Member","status":"游荡 / ROAMING","align":"未知 · 诱导",
     "bio_cn":"沉船合唱团有十二个声部，但只有十一个人被记录。第十二个声部从不唱歌，只负责倾听——听那些听见合唱的人，在忘记名字前最后念出的那个字。",
     "bio_en":"The Sunken Choir has twelve voices, but only eleven are recorded. The twelfth never sings — it only listens to the last syllable the hearers utter before forgetting their names.",
     "quote_cn":"「嘘，我在听你说你的名字。」","quote_en":"'Hush. I am listening to you say your name.'"},
    {"id":"ENT-08","universe":"bureau","type":"entity","name_cn":"人事科科员","name_en":"THE PERSONNEL CLERK",
     "role_cn":"基建局 · 档案管理者","role_en":"The Bureau · Records Keeper","status":"在编 / ACTIVE","align":"秩序 · 冷漠",
     "bio_cn":"负责维护所有「已被删除者」的档案。他坚称自己从未删除过任何人——「是表格自己把他们抹掉的」。他的办公桌上有一台永远打字的打字机，纸带上全是名字。",
     "bio_en":"Custodian of files on all 'deleted persons'. He insists he never deleted anyone — 'the forms erased them themselves'. A typewriter on his desk types endlessly, its paper full of names.",
     "quote_cn":"「你的名字？我查一下……哦，查无此人。」","quote_en":"'Your name? Let me check... Oh, no such person.'"},
]

LOCATIONS += [
    {"id":"LOC-05","universe":"xuanshu","type":"location","name_cn":"借寿铺旧址","name_en":"SITE OF THE PAWNSHOP",
     "desc_cn":"那条老街的拐角，白天是一面空白的墙。子夜零点，墙会变成一扇门，门后透出昏黄的灯光。","desc_en":"The corner of that old street is a blank wall by day. At midnight it becomes a door, with warm light spilling out.",
     "risk":"极高 / EXTREME","access":"禁入 / RESTRICTED"},
    {"id":"LOC-06","universe":"mirrorabyss","type":"location","name_cn":"无声剧场","name_en":"THE SILENT THEATRE",
     "desc_cn":"一座没有观众的剧场，座椅上坐着的全是「观众的倒影」。每当有人入场，倒影们会同时转头。","desc_en":"A theatre with no audience — the seats hold only reflections of audience members. When someone enters, all reflections turn their heads at once.",
     "risk":"高 / HIGH","access":"限三级以上 / LEVEL 3+"},
]

ARTIFACTS += [
    {"id":"ART-03","universe":"xuanshu","type":"artifact","name_cn":"问魂灯","name_en":"THE SOUL-ASKING LANTERN",
     "desc_cn":"一盏只在真心发问时亮起的纸灯。它总会回答，但答案往往是你最不想听的那个。（见异常档案 X-047）","desc_en":"A paper lantern that lights only on sincere questions. It always answers — with what you least wish to hear. (See X-047)","class":"Euclid"},
    {"id":"ART-04","universe":"erebus","type":"artifact","name_cn":"骨导耳机","name_en":"THE BONE-CONDUCTION HEADSET",
     "desc_cn":"一副能从深海接收合唱的老式耳机。戴上它的人能在寂静中听见歌声，随后开始忘记自己的名字。","desc_en":"An old headset receiving the chorus from the deep. Wearers hear singing in silence, then begin to forget their names.","class":"Euclid"},
]

EVENTS += [
    {"id":"EVT-03","universe":"erebus","type":"event","name_cn":"第一次沉船合唱","name_en":"THE FIRST SUNKEN CHOIR",
     "date":"19██年 深海勘探","summary_cn":"一支深潜队首次记录到 E-058 合唱，全员在三个月内忘记自己的名字。","summary_en":"A deep-dive team first recorded the E-058 chorus; all members forgot their names within three months.",
     "body_cn":"深潜队在无光海沟 800 米处首次通过骨导设备接收到合唱。最初无人重视，直到返航后队员开始在日志中签下彼此的名字，却签不出自己的。三个月内，七名队员全部失去姓名记忆，成为 E-058 的第一批传播节点。\n\n此次事件促使灰塔设立「身份完整性」收容标准。","body_en":"At 800m in the lightless trench, the team first received the chorus via bone-conduction gear. It was ignored until, after return, members began signing each other's names in logs but not their own. Within three months all seven lost name-memory, becoming E-058's first transmission nodes.\n\nThis led the Ash Tower to establish 'identity integrity' containment standards.",
     "status":"已归档 / ARCHIVED"},
]


# =====================================================================
# 深潜档案层（程序化生成，v1.2 深渊卷）—— 1500+ 份双语异常档案
# 手工编纂卷始终排在前面，程序化条目按编号顺序追加，保证首页与检索体验。
# =====================================================================
DEEP_ENABLED = False
try:
    from . import content_deep as DEEP
    ANOMALIES = ANOMALIES + DEEP.ANOMALIES_DEEP
    ENTITIES += DEEP.ENTITIES_DEEP
    LOCATIONS += DEEP.LOCATIONS_DEEP
    ARTIFACTS += DEEP.ARTIFACTS_DEEP
    EVENTS += DEEP.EVENTS_DEEP
    DEEP_ENABLED = True
except Exception as _e:
    DEEP = None
    print("[content] deep archive load failed:", _e)


def all_entries():
    """汇总所有条目，供 API 与搜索使用。"""
    items = []
    for key, coll in [
        ("anomaly", ANOMALIES), ("entity", ENTITIES), ("location", LOCATIONS),
        ("event", EVENTS), ("artifact", ARTIFACTS), ("org", ORGS),
    ]:
        for e in coll:
            d = dict(e)
            d["category"] = key
            items.append(d)
    return items


def find_entry(entry_id):
    """按编号精确查找任意条目（不区分大小写），供对战等模块使用。"""
    if not entry_id:
        return None
    target = str(entry_id).lower()
    for coll in (ANOMALIES, ENTITIES, LOCATIONS, EVENTS, ARTIFACTS, ORGS):
        for e in coll:
            if str(e.get("id", "")).lower() == target:
                d = dict(e)
                d.setdefault("name_cn", d.get("name", ""))
                return d
    return None
