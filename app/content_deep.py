# -*- coding: utf-8 -*-
"""
玄帷 · 深潜档案层 (DEEP ARCHIVE LAYER) — 程序化内容内核
作者署名：玄编
=====================================================================
以确定性种子 + 巨型语义词库 + 组合式叙事，生成海量「可读、连贯、
双语、分级完整」的原创异常档案与各类型条目。同一版本下每次启动
生成的编号与内容完全一致（可复现），便于搜索引擎收录与引用稳定。

所有条目结构均与 content.py 的主档案字段完全兼容，可直接进入
/archive/{id} 详情、全站搜索、开放 API、sitemap 与社群收藏。
"""
import random

_R = random.Random(20241217)

# ---------------------------------------------------------------------
# 宇宙编号前缀：从 1000 起，避开手工卷 X-001..X-3xx 等既有编号
# ---------------------------------------------------------------------
_PREFIX = {
    "xuanshu": "X", "erebus": "E", "ashtower": "A",
    "mirrorabyss": "M", "bureau": "B",
}
_UNIVERSES = list(_PREFIX.keys())

# 每个宇宙的“物件/现象”名词库（中/英）
_OBJECTS = {
    "xuanshu": [
        ("青铜铃", "BRONZE BELL"), ("族谱残页", "TORN GENEALOGY LEAF"), ("描金匣", "GILDED CASKET"),
        ("纸扎童女", "PAPER EFFIGY GIRL"), ("镇宅石敢当", "HOUSE-WARDING STELE"), ("香灰盏", "INCENSE-ASH BOWL"),
        ("玉蝉", "JADE CICADA"), ("油纸伞", "OILED PAPER UMBRELLA"), ("铜镜", "BRONZE MIRROR"),
        ("算盘", "ABACUS"), ("长明灯", "ETERNAL LAMP"), ("红绳", "RED THREAD"),
        ("门神画", "DOOR-GOD PRINT"), ("风水罗盘", "FENG SHUI COMPASS"), ("招魂幡", "SOUL-SUMMONING BANNER"),
        ("老秤", "OLD STEELYARD"), ("瓦当", "ROOF TILE"), ("绣花鞋", "EMBROIDERED SHOE"),
        ("竹简", "BAMBOO SLIP"), ("陶俑", "CLAY FIGURINE"), ("铜钱串", "STRING OF COINS"),
        ("珠帘", "BEAD CURTAIN"), ("木鱼", "WOODEN FISH"), ("黄符", "YELLOW TALISMAN"),
    ],
    "erebus": [
        ("声呐回波", "SONAR ECHO"), ("潜水钟", "DIVING BELL"), ("深海珊瑚", "ABYSSAL CORAL"),
        ("沉船锚链", "SUNKEN ANCHOR CHAIN"), ("发光水母", "LUMINOUS JELLYFISH"), ("海沟裂缝", "TRENCH FISSURE"),
        ("鲸骨", "WHALE BONE"), ("盐晶", "SALT CRYSTAL"), ("潮汐表", "TIDE TABLE"),
        ("锈蚀罗盘", "RUSTED COMPASS"), ("海底电报", "SEABED TELEGRAM"), ("黑色珍珠", "BLACK PEARL"),
        ("潜水服", "DIVING SUIT"), ("海藻标本", "SEAWEED SPECIMEN"), ("船钟", "SHIP BELL"),
        ("海妖螺", "SIREN CONCH"), ("磷光鱼群", "PHOSPHORESCENT SCHOOL"), ("沉没日记", "SUNKEN DIARY"),
        ("礁石人像", "REEF FIGURE"), ("海雾", "SEA FOG"), ("锚", "ANCHOR"), ("浮标", "BUOY"),
        ("海螺听筒", "CONCH RECEIVER"), ("深压计", "DEPTH GAUGE"),
    ],
    "ashtower": [
        ("培养皿", "PETRI DISH"), ("观测目镜", "OBSERVATION EYEPIECE"), ("合金隔离门", "ALLOY SEALED DOOR"),
        ("培养舱", "CULTURE POD"), ("记忆磁带", "MEMORY TAPE"), ("实验鼠", "LAB RAT"),
        ("离心机", "CENTRIFUGE"), ("低温冷柜", "CRYO FREEZER"), ("监控屏", "SURVEILLANCE SCREEN"),
        ("标本瓶", "SPECIMEN JAR"), ("辐射计", "RADIOMETER"), ("神经接口", "NEURAL INTERFACE"),
        ("培养液", "CULTURE MEDIUM"), ("隔离服", "CONTAINMENT SUIT"), ("数据磁鼓", "DATA DRUM"),
        ("手术灯", "SURGICAL LAMP"), ("示波器", "OSCILLOSCOPE"), ("档案卡", "ARCHIVE CARD"),
        ("休眠仓", "HIBERNATION CHAMBER"), ("粒子计数器", "PARTICLE COUNTER"), ("培养箱", "INCUBATOR"),
        ("引力秤", "GRAVITY SCALE"), ("中子探针", "NEUTRON PROBE"), ("封存胶", "SEALANT GEL"),
    ],
    "mirrorabyss": [
        ("手镜", "HAND MIRROR"), ("倒影湖", "REFLECTION LAKE"), ("玻璃幕墙", "GLASS CURTAIN WALL"),
        ("抛光银盘", "POLISHED SILVER DISC"), ("镜中门", "MIRROR DOOR"), ("水面", "WATER SURFACE"),
        ("棱镜", "PRISM"), ("镜子碎片", "MIRROR SHARD"), ("婚纱照", "WEDDING PORTRAIT"),
        ("瞳仁", "IRIS"), ("镀铬立柱", "CHROME PILLAR"), ("反光地砖", "REFLECTIVE TILE"),
        ("双面镜", "TWO-WAY MIRROR"), ("琥珀", "AMBER"), ("镜框", "MIRROR FRAME"),
        ("冰面", "ICE SURFACE"), ("黑曜石", "OBSIDIAN"), ("镜面书", "MIRROR BOOK"),
        ("自拍杆", "SELFIE STICK"), ("望远镜", "TELESCOPE"), ("镜中时钟", "MIRROR CLOCK"),
        ("镀银汤匙", "SILVERED SPOON"), ("水母缸", "JELLYFISH TANK"), ("反光眼镜", "REFLECTIVE GLASSES"),
    ],
    "bureau": [
        (" obsolete表格", "OBSOLETE FORM"), ("公章", "OFFICIAL SEAL"), ("档案柜", "FILE CABINET"),
        ("工牌", "BADGE"), ("打卡机", "TIME CLOCK"), ("红头文件", "RED-HEAD DOCUMENT"),
        ("订书机", "STAPLER"), ("旧电话", "OLD TELEPHONE"), ("传达室登记簿", "GUEST LEDGER"),
        ("钢印", "STEEL SEAL"), ("保密协议", "NDA FORM"), ("考勤表", "ATTENDANCE SHEET"),
        ("介绍信", "LETTER OF INTRODUCTION"), ("站台票", "PLATFORM TICKET"), ("调令", "TRANSFER ORDER"),
        ("印章台", "STAMP PAD"), ("打字机", "TYPEWRITER"), ("牛皮纸袋", "KRAFT ENVELOPE"),
        ("值班表", "DUTY ROSTER"), ("出入证", "ACCESS PASS"), ("旧钥匙", "OLD KEY"),
        ("文件筐", "DOCUMENT TRAY"), ("公章印泥", "SEAL INK"), ("作废章", "VOID STAMP"),
    ],
}

# 通用修饰词（中/英）
_ADJ = [
    ("无声的", "SILENT"), ("倒悬的", "INVERTED"), ("第九号", "NUMBER NINE"), ("褪色的", "FADED"),
    ("借来的", "BORROWED"), ("饥饿的", "HUNGRY"), ("午夜的", "MIDNIGHT"), ("陌生的", "UNFAMILIAR"),
    ("第三只", "THIRD"), ("褪色的", "WORN"), ("被遗忘的", "FORGOTTEN"), ("倒数的", "COUNTING-DOWN"),
    ("双生的", "TWINNED"), ("生锈的", "RUSTED"), ("失眠的", "SLEEPLESS"), ("肿胀的", "SWOLLEN"),
    ("谦卑的", "HUMBLE"), ("走失的", "STRAY"), ("缄默的", "MUTE"), ("第二个", "SECOND"),
    ("温热的", "WARM"), ("不存在的", "NONEXISTENT"), ("借尸的", "BORROWED-FLESH"), ("逆时的", "TIME-REVERSED"),
]

# 效果/机制库：effect_cn, effect_en, twist_cn, twist_en, tag
_EFFECTS = [
    ("会在无人的夜里自行转动，指向某个已经消失的方位。", "turns by itself at night, pointing toward a direction that no longer exists.", "被它指到的人，会在梦里反复走一条走不到头的路。", "those it points at dream of an endless road.", "方位"),
    ("每当有人对它说谎，表面便渗出一层薄薄的水。", "exudes a thin film of water whenever someone lies to it.", "水会记住谎话，并在三天后原样说给说谎者的亲人听。", "the water remembers the lie and repeats it to the liar's family three days later.", "谎言"),
    ("只有独处时才会显出真正的样子，有人靠近便恢复平凡。", "reveals its true form only in solitude, returning to mundane when approached.", "目击者事后都坚称自己从未见过异样，除非他们再次独处。", "witnesses insist they saw nothing — until they are alone again.", "孤独"),
    ("会精确预言持有者下一次失去重要之物的时刻。", "predicts precisely when the holder will next lose something precious.", "预言从不说是什么，只说「你会感激它离开」。", "it never says what, only 'you will be grateful it left'.", "预言"),
    ("被它记录下名字的人，会逐渐被所有人称作另一个名字。", "those whose names it records are gradually called by another name by everyone.", "只有被改名者自己还记得原名，直到他也忘了。", "only the renamed remembers the old name — until they forget too.", "身份"),
    ("在月末会吞掉持有者一天的记忆，作为「保管费」。", "devours one day of the holder's memory each month as a 'custody fee'.", "被吞掉的那一天里，往往藏着 holder 最想保留的人。", "that lost day often holds the one person the holder most wanted to keep.", "记忆"),
    ("只有在雨里才会发出声音，声音内容是尚未发生的对话。", "sounds only in rain, speaking conversations that have not yet happened.", "听过它的人会在真实对话发生时，不自觉复述那些台词。", "those who hear it unconsciously recite those lines when the real conversation occurs.", "未来"),
    ("会把照见它的第一个人的影子，缝进自己的内部。", "sews the shadow of its first observer into its interior.", "失去影子的人不会被察觉，除非有人数影子时多数出一个。", "the shadowless go unnoticed — unless someone counts and finds one extra.", "影子"),
    ("每当整点，内部都会传来一声与外界完全相同的钟响。", "at each hour, a chime identical to the outside world's rings from within.", "若外界停摆，它会继续响——响的是「本该发生」的时间。", "if the world stops, it keeps chiming the time that 'should have been'.", "时间"),
    ("能回答任何问题，但答案总是用提问者最不愿面对的措辞。", "answers any question, always in the phrasing the asker least wants to face.", "它从不说谎；它只是把真相调成了最难听的音量。", "it never lies; it only turns the truth up to the harshest volume.", "真相"),
    ("只在有人真心许愿时发亮，愿望实现的方式却全然走样。", "glows only on a sincere wish, which is granted in a wholly distorted way.", "它从不违约，只是重新定义了「实现」。", "it never breaks its word — it merely redefines 'granted'.", "愿望"),
    ("会把持有者的梦，逐一替换成同一个陌生人的梦。", "replaces the holder's dreams one by one with those of the same stranger.", "某天持有者醒来，发现自己正以那个陌生人的身份生活。", "one day the holder wakes up living as that stranger.", "梦境"),
    ("被擦拭得越干净，表面浮现的文字就越多。", "the cleaner it is wiped, the more writing surfaces.", "最后浮现的那行，永远是擦拭者的名字与日期。", "the final line is always the wiper's name and a date.", "文字"),
    ("会替持有者承担一次本该降临的灾祸，代价是一段关系。", "absorbs one calamity meant for the holder, at the cost of a relationship.", "被抹去的关系里，对方仍记得你，只是再也叫不出你的名字。", "in the erased relationship, the other still remembers you but cannot say your name.", "代价"),
    ("在镜面里比现实中多出一个动作，慢半拍。", "performs one extra movement in reflections, half a beat behind.", "那半拍里发生的事，会真切地留在现实里。", "what happens in that half-beat leaves a real mark on reality.", "镜像"),
    ("只有被单数人数注视时才运转，双数时彻底静止。", "operates only when watched by an odd number of people; still when even.", "曾有观测组为让它停下，刻意凑齐两人——从此再也凑不齐了。", "a team once paired up to stop it; from then on they could never pair again.", "计数"),
    ("会收藏持有者弄丢的东西，并在某个不经意的日子归还。", "collects things the holder loses and returns them on an unguarded day.", "归还的东西总比丢失时新一点，也陌生一点。", "returned items are always a little newer, and a little more unfamiliar.", "失物"),
    ("每逢有人呼唤它的名字，它就向呼唤者靠近一厘米。", "moves one centimetre toward anyone who calls its name.", "当它贴到你耳边时，会用你的声音回答「我在」。", "when it reaches your ear, it answers 'I am here' in your own voice.", "呼唤"),
]

# 收容措施库
_PROC = [
    ("存放于无窗独立库房，内部恒温恒湿，禁止任何人员单独进入。每日以固定 declarative 句式记录状态，句式不得更改。", "Store in a windowless, climate-controlled vault; no solitary entry. Log status daily in an unalterable declarative sentence."),
    ("以三层铅箔包裹后置于惰性气体环境中，观测须通过远程摄像完成，禁止直接目视超过三秒。", "Wrap in triple lead foil under inert gas; observe via remote camera only; never look directly for more than three seconds."),
    ("编号登记后封入编号一致的密封箱，钥匙由两名编纂员分别保管，开启须双人在场并全程录像。", "Seal in a matching-numbered crate; two archivists hold separate keys; opening requires both and full video record."),
    ("置于持续流动的清水之上，水位低于警戒线即视为收容失效，须立即启动二级封锁。", "Keep above continuously flowing water; a drop below the mark is a containment breach requiring Level-2 lockdown."),
    ("禁止在任何文档中书写其完整名称，索引以编号代替。凡误写者，该页须即刻焚毁并报备。", "Never write its full name in any document; index by number only. Any miswritten page must be burned and reported."),
    ("收容间内不得出现镜面、水面或任何反光物，照明采用漫射冷光，家具固定且无尖锐棱角。", "No mirrors, water or reflective surfaces in the cell; use diffuse cold light; fixed, rounded furniture."),
    ("每周以标准问题集进行一次状态问询，问询须由甲状腺检测合格人员执行，记录留存七年。", "Run a standardized question set weekly, administered by thyroid-cleared personnel; retain records seven years."),
    ("与其他异常隔离至少五十米，运输须在夜间完成且路线不得重复，抵达后立即复检封印完整性。", "Isolate 50m from other anomalies; transport only at night along non-repeating routes; recheck seals on arrival."),
]

# 事故库（{ID} 占位）
_INCIDENT = [
    ("事故 {ID}-Δ：一名夜班观测员在日志末尾无意写下了自己的全名。次日，他的名字从所有在册文件中消失，包括他的任命书。他仍来上班，只是没有人认得他。", "Incident {ID}-Delta: a night observer absentmindedly wrote their full name at the end of a log. Next day their name vanished from every file, including their appointment letter. They still came to work; no one recognized them."),
    ("事故 {ID}-Ω：收容间温度异常升高 2.4°C，持续十一分钟。期间监控录像出现一段无法解释的第四人影。事后清点，观测组由三人变为四人，无人能说明第四人的来历。", "Incident {ID}-Omega: cell temperature rose 2.4°C for eleven minutes; footage shows an unexplainable fourth figure. Afterwards the three-person team became four; no one could account for the fourth."),
    ("事故 {ID}-Λ：一位实习生违禁直视对象四秒，当晚开始逐字复述一段从未学过的语言。第七天，他能流利地用该语言说出实习生的名字——而那名字，从此没人再敢叫。", "Incident {ID}-Lambda: an intern stared four seconds too long and began reciting an unknown language verbatim. By day seven they spoke the intern's name in it — a name no one dared speak again."),
    ("事故 {ID}-Σ：对象在无人操作时自行移位 1.7 米，方向正对值班室。值班室门牌自此显示为一个陌生姓氏，维修三次后恢复，但值班员已换人。", "Incident {ID}-Sigma: the object moved 1.7m unattended, toward the duty room. The room's nameplate then showed a strange surname; after three repairs it reverted — with a new duty officer."),
    ("事故 {ID}-Θ：一次常规擦拭后，对象表面出现观测员手写的笔迹，内容为其三年前遗失的一封未寄信。信被取下归档，观测员当日起拒绝再进入收容区。", "Incident {ID}-Theta: after routine cleaning, the object bore the observer's own handwriting — an unsent letter lost three years ago. The letter was filed; the observer refused entry from that day."),
]

# 附注库（cn/en）
_NOTES = [
    ("附注：编号是给活人看的。它自己从不承认自己有编号。", "Note: the number is for the living. It never acknowledges having one."),
    ("附注：所有「已收容」都是暂时共识。帷幕的另一侧，仍在记录。", "Note: every 'contained' is a temporary consensus. Beyond the veil, the record continues."),
    ("附注：如果你读到这里感到一阵寒意，请检查你身后是否多了一道影子。", "Note: if a chill grips you here, check whether an extra shadow stands behind you."),
    ("附注：本档案的编纂者拒绝署名，理由是「它已经知道我的名字了」。", "Note: the archivist declined attribution — 'it already knows my name'."),
    ("附注：记录，是唯一的收容。遗忘，才是最深的失守。", "Note: recording is the only containment. Forgetting is the deepest breach."),
    ("附注：请勿在午夜阅读本档案。上一次违反此条的人，成了下一条附注。", "Note: do not read this file at midnight. The last person who did became this note."),
    ("附注：本条目经三次降级处理，原始等级已无从查证。", "Note: this entry was downgraded three times; the original class is unrecoverable."),
    ("附注：玄编批注——写得越多，帷幕越薄。但我们仍要写下去。", "Note: Xuanbian's annotation — the more we write, the thinner the veil. Yet we must keep writing."),
]

# 标签池（cn）
_TAGS = ["异常", "收容", "观测", "因果", "记忆", "身份", "时间", "镜像", "声音", "光", "影子", "梦境", "预言", "器物", "地点", "群体", "深海", "民俗", "官僚", "实验", "未解", "Keter", "Euclid", "Safe"]

_CLASSES = ["Safe", "Euclid", "Euclid", "Euclid", "Keter"]
_DANGER = ["██░░░", "███░░", "███░░", "████░"]
_STATUS = ["已收容 / CONTAINED", "观测中 / OBSERVED", "封存中 / SEALED", "收容中 / CONTAINED", "调查中 / INVESTIGATING"]


def _pick(seq):
    return seq[_R.randrange(len(seq))]


def _tags_for(effect_tag, universe):
    tags = [effect_tag, _pick(_TAGS), _pick(_TAGS)]
    # 加入宇宙气质标签
    flavor = {"xuanshu": "民俗", "erebus": "深海", "ashtower": "实验", "mirrorabyss": "镜像", "bureau": "官僚"}[universe]
    if flavor not in tags:
        tags.append(flavor)
    # 去重保序
    out = []
    for t in tags:
        if t not in out:
            out.append(t)
    return out[:5]


def _build_anomaly(universe, serial):
    prefix = _PREFIX[universe]
    aid = f"{prefix}-{serial:04d}"
    obj_cn, obj_en = _pick(_OBJECTS[universe])
    adj_cn, adj_en = _pick(_ADJ)
    name_cn = adj_cn + obj_cn
    name_en = "THE " + adj_en + " " + obj_en
    eff_cn, eff_en, twist_cn, twist_en, etag = _pick(_EFFECTS)
    proc_cn, proc_en = _pick(_PROC)
    inc_cn, inc_en = _pick(_INCIDENT)
    inc_cn = inc_cn.replace("{ID}", aid)
    inc_en = inc_en.replace("{ID}", aid)
    note_cn, note_en = _pick(_NOTES)
    cls = _pick(_CLASSES)
    danger = _pick(_DANGER)
    status = _pick(_STATUS)
    tags = _tags_for(etag, universe)

    summary_cn = f"{name_cn}，{eff_cn}"
    summary_en = f"{name_en.capitalize()} {eff_en}"
    desc_cn = (
        f"{aid} 表现为一件名为「{name_cn}」的物件或现象。初步登记于玄帷{uverse_cn(universe)}分区，"
        f"具体来源已不可考。\n\n经持续观测，{eff_cn}{twist_cn}\n\n"
        f"编纂部认为，对象本身或许并无「恶意」，但它遵循的规则与人类对因果的常识相悖。"
        f"所有接触记录均已归档，建议以编号指代，避免直呼其名。"
    )
    desc_en = (
        f"{aid} manifests as an object or phenomenon designated '{name_en}'. First registered in the "
        f"{universe} stratum of the Xuan Veil; its origin is unrecoverable.\n\n"
        f"Under observation, it {eff_en} {twist_en}\n\n"
        f"The Compilation Department holds that the object may not be 'malevolent', yet the rules it follows "
        f"contradict common human causality. All contact logs are archived; refer to it only by number."
    )
    return {
        "id": aid, "universe": universe, "type": "anomaly",
        "name_cn": name_cn, "name_en": name_en,
        "class": cls, "danger": danger, "status": status, "tags": tags,
        "summary_cn": summary_cn, "summary_en": summary_en,
        "desc_cn": desc_cn, "desc_en": desc_en,
        "procedure_cn": proc_cn, "procedure_en": proc_en,
        "incident_cn": inc_cn, "incident_en": inc_en,
        "notes_cn": note_cn, "notes_en": note_en,
    }


def _build_simple(kind, universe, serial):
    """生成实体/地点/器物/事件的简化但完整条目。"""
    obj_cn, obj_en = _pick(_OBJECTS[universe])
    adj_cn, adj_en = _pick(_ADJ)
    eff_cn, eff_en, twist_cn, twist_en, etag = _pick(_EFFECTS)
    pre = {"entity": "ENT", "location": "LOC", "artifact": "ART", "event": "EVT"}[kind]
    eid = f"{pre}-D{serial:04d}"
    name_cn = adj_cn + obj_cn
    name_en = "THE " + adj_en + " " + obj_en
    if kind == "entity":
        return {"id": eid, "universe": universe, "type": "entity", "name_cn": name_cn, "name_en": name_en,
                "role_cn": "深潜层 · 未编级存在", "role_en": "Deep Archive · Unclassified", "status": "观测中 / OBSERVED",
                "align": "未知 / UNKNOWN", "bio_cn": eff_cn + twist_cn, "bio_en": eff_en + " " + twist_en,
                "quote_cn": "「你确定，你记得我？」", "quote_en": "'Are you sure you remember me?'"}
    if kind == "location":
        return {"id": eid, "universe": universe, "type": "location", "name_cn": name_cn + "遗址", "name_en": "SITE OF THE " + obj_en,
                "desc_cn": eff_cn + twist_cn, "desc_en": eff_en + " " + twist_en,
                "risk": _pick(["高 / HIGH", "极高 / EXTREME", "中 / MODERATE"]), "access": _pick(["限三级以上 / LEVEL 3+", "禁入 / RESTRICTED", "观察区 / OBSERVATION"])}
    if kind == "artifact":
        return {"id": eid, "universe": universe, "type": "artifact", "name_cn": name_cn, "name_en": name_en,
                "desc_cn": eff_cn + twist_cn, "desc_en": eff_en + " " + twist_en, "class": _pick(_CLASSES)}
    # event
    return {"id": eid, "universe": universe, "type": "event", "name_cn": name_cn + "事件", "name_en": "THE " + obj_en + " INCIDENT",
            "date": f"19{_R.randrange(10,99)}年 第{_R.randrange(1,13)}月", "summary_cn": eff_cn, "summary_en": eff_en,
            "body_cn": eff_cn + "\n\n" + twist_cn, "body_en": eff_en + "\n\n" + twist_en, "status": "已归档 / ARCHIVED"}


def uverse_cn(u):
    return {"xuanshu": "玄枢界", "erebus": "厄瑞波斯层", "ashtower": "灰塔", "mirrorabyss": "镜渊", "bureau": "基建局"}[u]


# ---------------------------------------------------------------------
# 生成入口：每个宇宙生成 PER_UNIVERSE 份档案 + 各类型补充条目
# ---------------------------------------------------------------------
PER_UNIVERSE = 300

ANOMALIES_DEEP = []
ENTITIES_DEEP = []
LOCATIONS_DEEP = []
ARTIFACTS_DEEP = []
EVENTS_DEEP = []

_serial = {u: 1000 for u in _UNIVERSES}
for _u in _UNIVERSES:
    for _ in range(PER_UNIVERSE):
        _serial[_u] += 1
        ANOMALIES_DEEP.append(_build_anomaly(_u, _serial[_u]))

# 补充各类型：每个宇宙 12 实体 / 10 地点 / 10 器物 / 8 事件
for _u in _UNIVERSES:
    for _i in range(12):
        ENTITIES_DEEP.append(_build_simple("entity", _u, _i + 1))
    for _i in range(10):
        LOCATIONS_DEEP.append(_build_simple("location", _u, _i + 1))
    for _i in range(10):
        ARTIFACTS_DEEP.append(_build_simple("artifact", _u, _i + 1))
    for _i in range(8):
        EVENTS_DEEP.append(_build_simple("event", _u, _i + 1))

TOTAL_DEEP = len(ANOMALIES_DEEP) + len(ENTITIES_DEEP) + len(LOCATIONS_DEEP) + len(ARTIFACTS_DEEP) + len(EVENTS_DEEP)
