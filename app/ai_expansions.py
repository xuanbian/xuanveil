# -*- coding: utf-8 -*-
"""
玄帷 · AI 引擎扩展 v3 —— 对辩庭 / 对战场 / 互动叙事
作者署名：玄编

三套新的 AI 交互引擎，全部：
  1. SSE 流式输出（复用 ai.stream_chat 与模型降级）
  2. 离线兜底（网络失败 / 拥堵时，仍有完整可玩的确定性内容）
  3. 服务端密钥，不下发前端

公开生成器（产出 SSE 事件 dict）：
  stream_duel(topic, stance)       -> 对辩庭
  stream_arena(a, b)               -> 档案对战
  stream_saga(world, hero, choice) -> 互动叙事
"""
import re
import time
import hashlib

try:
    from . import ai as AI
except ImportError:
    import ai as AI


def _h(s):
    return int(hashlib.md5(str(s).encode("utf-8")).hexdigest(), 16)


# =====================================================================
# 一、对辩庭 / DUEL —— 两方 AI 就一个异常命题正反辩论，用户陪审裁决
# =====================================================================
DUEL_TOPICS = [
    "异常档案是否应当被完全公开", "收容是否等于囚禁", "编纂官是否有权篡改档案",
    "AI 生成档案能否升格为官方档案", "记忆改写类异常是否应被立即处决",
    "观测者是否也是异常的一部分",
]


def _duel_messages(topic, stance):
    side = ("你主张【收容派】：认为应对异常严格收容与控制，秩序优先。"
            if stance == "contain" else
            "你主张【开放派】：认为异常应被记录、理解与适度公开，真相优先。")
    sys = (AI.SYSTEM + " 现在参加一场档案伦理对辩庭。" + side +
           " 用第一人称、冷峻克制、有说服力，不超过 160 字，直接陈述观点，不要多余客套。")
    return [{"role": "system", "content": sys},
            {"role": "user", "content": f"辩题：「{topic}」。请陈述你方的核心立场与最重要的一条理由。"}]


def _duel_offline(topic, stance):
    if stance == "contain":
        return (f"「{topic}」——我立场不变：收容。你谈真相，我谈后果。"
                f"档案库里每一次「适度公开」，最后都伴随着一场无法归档的溢出。"
                f"秩序不是恐惧的产物，而是让记录得以延续的唯一容器。记住，记录，是唯一的收容——"
                f"而收容，先要有一个足够坚固的边界。")
    return (f"「{topic}」——你把边界筑得越高，帷幕就越像一面谎言。"
            f"被封存的异常不会消失，只会在无人核验的暗处发酵。真相或许危险，但被删除的真相更危险。"
            f"我主张记录并理解它：让更多人看见，才有更多人能辨认它下一次换上的面孔。")


def stream_duel(topic, stance):
    topic = (topic or DUEL_TOPICS[0])[:120]
    stance = stance if stance in ("contain", "open") else "contain"
    side_name = "收容派" if stance == "contain" else "开放派"
    yield {"t": "meta", "topic": topic, "stance": stance, "side": side_name, "engine": "智谱 GLM"}
    t0 = time.time()
    buf = []
    try:
        for delta in AI.stream_chat(_duel_messages(topic, stance), max_tokens=300, temperature=0.9):
            buf.append(delta)
            yield {"t": "delta", "v": delta}
        if not buf:
            raise RuntimeError("empty")
        engine = "智谱 GLM"
    except Exception as e:
        text = _duel_offline(topic, stance)
        yield {"t": "fallback", "reason": "AI 通道拥堵，已切换离线辩手", "detail": str(e)[:120]}
        for i in range(0, len(text), 8):
            yield {"t": "delta", "v": text[i:i + 8]}
            time.sleep(0.02)
        engine = "离线辩手"
    yield {"t": "done", "engine": engine, "latency": round(time.time() - t0, 2)}


# =====================================================================
# 二、档案对战 / ARENA —— 两名异常体对垒，AI 流式生成战报并裁定胜负
# =====================================================================
# 战力由档案分级 + 名称哈希确定性推导，保证同一对组合结果稳定、可复盘。
CLASS_POWER = {"Safe": 30, "Euclid": 50, "Keter": 72, "Apollyon": 92}

POWER_TRAITS = [
    "现实扭曲", "认知污染", "记忆改写", "空间折叠", "镜像替身", "因果倒置",
    "低频共振", "群体暗示", "物质同化", "时间回环", "影子增殖", "梦境侵蚀",
]


def combat_power(entry):
    e = entry or {}
    cls = str(e.get("class", "Euclid"))
    base = CLASS_POWER.get(cls, 50)
    seed = _h(e.get("id", "") + e.get("name", ""))
    trait = POWER_TRAITS[seed % len(POWER_TRAITS)]
    power = min(99, base + (seed % 21) - 10)
    return {"power": power, "trait": trait, "class": cls,
            "id": e.get("id", ""), "name": e.get("name_cn") or e.get("name", "")}


def decide_winner(a, b):
    pa, pb = combat_power(a), combat_power(b)
    if pa["power"] == pb["power"]:
        pa["power"] += 1  # 打破平局，保证有胜负
    winner = "a" if pa["power"] > pb["power"] else "b"
    return winner, pa, pb


def _arena_messages(a, b, winner):
    pa, pb = combat_power(a), combat_power(b)
    wn = pa["name"] if winner == "a" else pb["name"]
    sys = (AI.SYSTEM + " 现在你是灰塔收容局的战报分析员，用冷静、专业、略带悬念的笔触描写一场异常体之间的对峙，"
           "只写现象与结果，不写血腥细节，约 180 字，结尾用一句话说明胜者为何胜出。")
    prompt = (f"对战双方：\nA方「{pa['name']}」[{pa['class']}]，特性：{pa['trait']}，战力{pa['power']}；\n"
              f"B方「{pb['name']}」[{pb['class']}]，特性：{pb['trait']}，战力{pb['power']}。\n"
              f"按设定，胜者应为「{wn}」。请生成战报。")
    return [{"role": "system", "content": sys}, {"role": "user", "content": prompt}]


def _arena_offline(a, b, winner):
    pa, pb = combat_power(a), combat_power(b)
    wn, ln = (pa, pb) if winner == "a" else (pb, pa)
    return (f"03:33，收容舱内的观测灯同时闪烁。A 方「{pa['name']}」以「{pa['trait']}」先行压迫，"
            f"B 方「{pb['name']}」则以「{pb['trait']}」稳住阵型。双方在隔离场中僵持了十七秒——"
            f"监测仪显示，真正交锋的并非物质，而是两者对「现实该如何定义」的分歧。\n\n"
            f"最终，「{ln['name']}」凭借更稳定的特性结构占据了场域主导，"
            f"观测读数回落至安全区间。本场裁定：「{wn['name']}」胜。")


def stream_arena(a, b):
    winner, pa, pb = decide_winner(a, b)
    yield {"t": "meta", "a": pa, "b": pb, "engine": "智谱 GLM"}
    t0 = time.time()
    buf = []
    try:
        for delta in AI.stream_chat(_arena_messages(a, b, winner), max_tokens=380, temperature=0.85):
            buf.append(delta)
            yield {"t": "delta", "v": delta}
        if not buf:
            raise RuntimeError("empty")
        engine = "智谱 GLM"
    except Exception as e:
        text = _arena_offline(a, b, winner)
        yield {"t": "fallback", "reason": "AI 通道拥堵，已切换离线战报员", "detail": str(e)[:120]}
        for i in range(0, len(text), 10):
            yield {"t": "delta", "v": text[i:i + 10]}
            time.sleep(0.015)
        engine = "离线战报员"
    yield {"t": "done", "winner": winner, "a": pa, "b": pb,
           "engine": engine, "latency": round(time.time() - t0, 2)}


# =====================================================================
# 三、互动叙事 / SAGA —— 分支剧情，玩家选择推动，状态（理智/线索/威胁）变化
# =====================================================================
SAGA_WORLDS = {
    "xuanshu": "玄枢界·东方志怪", "erebus": "厄瑞波斯层·深海不可名状",
    "ashtower": "灰塔·现代收容", "mirrorabyss": "镜渊·镜像身份", "bureau": "基建局·官僚恐怖",
}

SAGA_OPEN = {
    "ashtower": "凌晨 03:33，你接过夜班交接表。上一班的值守员没有签字，只在备注栏写了一句：别数走廊尽头的门。",
    "xuanshu": "子时的更鼓敲了三下，本该只有两下。你站在巷口，看见那盏不该亮着的纸灯正朝你一点点靠近。",
    "erebus": "观测站的警报在退潮时响起。声呐里有一段规律敲击，像有人在水下，用指节一遍遍数着你的呼吸。",
    "mirrorabyss": "你推开洗手间的门，镜中的你比你先转过身。它看着你，眼神里是你从未有过的疲惫。",
    "bureau": "叫号屏跳到你的号码，第 7 号窗口。窗口后没有人，扩音器却读出你的名字——已经是今天第三次了。",
}

SAGA_CHOICES = [
    ("向前一步，仔细看", "理智 -5 · 线索 +1"),
    ("缓慢后退，保持距离", "理智 +2 / 威胁 -1"),
    ("掏出记录本写下所见", "线索 +2 · 威胁 +1"),
    ("转身离开，拒绝观测", "理智 +5 / 线索 -1"),
    "",
]
# 上一条占位，实际在 _saga_offline 中显式构造


def saga_state_default():
    return {"sanity": 100, "clue": 0, "threat": 0, "step": 0, "ending": None}


def _saga_messages(world, hero, scene, choice, state):
    wname = SAGA_WORLDS.get(world, SAGA_WORLDS["ashtower"])
    sys = (AI.SYSTEM + f" 现在你是互动恐怖叙事引擎，故事发生在「{wname}」。"
           " 每次输出严格按此格式，不要多余解释：\n"
           "第一段：不超过 120 字的场景描写，冷峻克制、有悬念；\n"
           "然后单独一行写：【选项】用 || 分隔的三个简短行动选项（每个不超过14字）；\n"
           "最后一行写：【状态】三个整数，用逗号分隔，依次是 理智变化/线索变化/威胁变化（各为 -5 到 +5 的整数）。")
    ctx = (f"主角设定：{hero or '一名值夜的观测员'}。当前理智{state.get('sanity',100)}、"
           f"线索{state.get('clues',0)}、威胁{state.get('threat',0)}。")
    if choice:
        prompt = f"{ctx}\n玩家刚刚选择：「{choice}」。请续写后果与新场景。"
    else:
        prompt = f"{scene or SAGA_OPEN.get(world, SAGA_OPEN['ashtower'])}\n\n{ctx}\n请写出开场场景与三个可选行动。"
    return [{"role": "system", "content": sys}, {"role": "user", "content": prompt}]


def _parse_saga(text):
    """从 AI 输出里解析场景、选项与状态增量。"""
    text = text or ""
    choices = []
    # 兼容三种常见格式：【选项】A/B/C、【选项A】…【选项B】…、逐行 - A
    for m in re.findall(r"【选项[ABC]?】\s*([^\n【]+)", text):
        p = m.strip().strip("。. ")
        if p:
            choices.append(p[:46])
    if len(choices) < 3:
        line = re.search(r"【选项】([^\n]+)", text)
        if line:
            for part in re.split(r"[/|、,，]", line.group(1)):
                p = part.strip().strip("。. ")
                if p:
                    choices.append(p[:46])
    dm = re.search(r"【状态】\s*(-?\d+)\s*[,，/]\s*(-?\d+)\s*[,，/]\s*(-?\d+)", text)
    if dm:
        delta = {"sanity": _clamp(int(dm.group(1))), "clue": _clamp(int(dm.group(2))),
                 "threat": _clamp(int(dm.group(3)))}
    else:
        seed = _h(text)
        delta = {"sanity": -(seed % 6) - 1, "clue": (seed >> 3) % 4, "threat": (seed >> 6) % 6}
    if len(choices) < 2:
        seed = _h(text)
        pool = ["继续深入调查", "记录并上报", "转身离开", "触碰那个东西", "呼叫支援", "原地保持观察"]
        choices = [pool[seed % len(pool)], pool[(seed + 1) % len(pool)], pool[(seed + 2) % len(pool)]]
    scene = re.split(r"【选项|【状态", text)[0].strip()
    scene = re.sub(r"^[\s\r\n]+", "", scene)
    return {"text": scene or text[:200], "choices": choices[:4], "delta": delta}


def _clamp(n):
    return max(-10, min(10, n))


_DEFAULT_CHOICES = ["靠近它，看清它的样子", "后退，记录此刻的读数", "呼叫支援，请求双人复核", "假装什么都没发生，离开"]


def _saga_offline(world, hero, step, choice):
    w = SAGA_WORLDS.get(world, "玄枢界")
    seed = _h(f"{world}|{hero}|{step}|{choice}")
    scenes = [
        f"你在{w}的走廊尽头停下。灯管发出不稳定的嗡鸣，墙上的值班表被人用红笔圈出了一个并不存在的日期。"
        f"「{hero}」这个称呼，在档案里第一次出现时，笔迹却像是很多年前留下的。",
        f"水面下的敲击声变了节奏——三短，两长，再三短。你在{w}待得越久，就越难确定自己是在 counting，"
        f"还是被什么东西 counting。口袋里的记录本上，多出了一行不属于你的字。",
        f"镜子里的「{hero}」比你慢了半拍。它没有转身，只是静静看着你先做出的每一个动作。"
        f"你意识到：如果现在转身，会有一个「你」留在这里，替你继续往下读。",
        f"窗口 7 的叫号屏亮起，显示的号码正是你的生日。在{w}，规则从不需要解释——"
        f"它只需要你承认，你已经排了很久的队，久到忘了自己为什么来。",
    ]
    sc = scenes[seed % len(scenes)]
    ch = _DEFAULT_CHOICES[:3]
    dl = {"sanity": -(seed % 9) - 2, "clue": (seed >> 3) % 4 + 1, "threat": (seed >> 6) % 6}
    return sc, ch, dl


def stream_saga(world, hero, step, choice):
    world = world if world in SAGA_WORLDS else "ashtower"
    hero = (hero or "无名的观测员")[:40]
    try:
        step = max(0, int(step))
    except (TypeError, ValueError):
        step = 0
    choice = (choice or "")[:120]
    yield {"t": "meta", "world": SAGA_WORLDS[world], "hero": hero, "step": step, "engine": "智谱 GLM"}
    t0 = time.time()

    sys = (AI.SYSTEM + " 现在你是互动叙事引擎。用第二人称「你」推进一段克制、有悬念的异常剧情，"
           "只写场景与氛围，不要替玩家做选择，约 150 字。")
    ctx = (f"世界：{SAGA_WORLDS[world]}；主角：{hero}；这是第 {step+1} 幕。"
           f"玩家上一幕的选择是：「{choice or '刚刚进入帷幕'}」。\n"
           "先给出本幕场景描写，随后另起一段，用【选项A】…【选项B】…【选项C】给出三个后续选择，"
           "并在最后用【状态】理智,线索,威胁 三个 -10 到 +10 的整数（逗号分隔）标注状态变化。")
    messages = [{"role": "system", "content": sys}, {"role": "user", "content": ctx}]

    full = []
    emitted = 0  # 已吐出的场景字符数
    parsed = None
    try:
        for delta in AI.stream_chat(messages, max_tokens=420, temperature=0.9):
            full.append(delta)
            text = "".join(full)
            # 只把【选项】/【状态】之前的场景部分流式吐给前端，标记内容留到解析阶段
            cut = re.split(r"【选项|【状态", text)[0]
            if len(cut) > emitted:
                new = cut[emitted:]
                emitted = len(cut)
                if new.strip():
                    yield {"t": "delta", "v": new}
        text = "".join(full)
        parsed = _parse_saga(text)
        engine = "智谱 GLM"
    except Exception as e:
        scene, ch, dl = _saga_offline(world, hero, step, choice)
        yield {"t": "fallback", "reason": "AI 通道拥堵，已切换离线叙事引擎", "detail": str(e)[:120]}
        for i in range(0, len(scene), 10):
            yield {"t": "delta", "v": scene[i:i + 10]}
            time.sleep(0.015)
        parsed = {"text": scene, "choices": ch, "delta": {k: v for k, v in dl.items()}}
        engine = "离线叙事引擎"

    yield {"t": "choices", "choices": parsed["choices"], "delta": parsed["delta"]}
    yield {"t": "done", "engine": engine, "latency": round(time.time() - t0, 2),
           "ending": step >= 5}
