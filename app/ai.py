# -*- coding: utf-8 -*-
"""
玄帷 · AI 引擎 v2（智谱 GLM 服务端代理 + 流式输出 + 离线兜底）
设计目标：
  1. 快：SSE 流式输出，首个字 1-3 秒内到达；缩短 max_tokens；模型自动降级。
  2. 稳：请求失败 / 超时 / 限流时自动切换到内置「离线编纂引擎」，永远有结果。
  3. 安全：密钥只从服务端 _ai_config 读取，绝不下发前端；所有调用不阻塞事件循环。

所有公开函数：
  stream_generate(topic, universe, language) -> 生成器，产出 SSE 事件 dict
  stream_oracle(question, history)           -> 生成器，产出 SSE 事件 dict
  generate_file(topic, universe, language)   -> (parsed, meta) 一次性返回（兼容旧调用）
  oracle_ask(question, history)              -> (text, usage)
  polish(text, mode)                         -> (text, usage)
"""
import json
import re
import time
import hashlib
import requests

try:
    from . import _ai_config as cfg
except ImportError:
    # 部署/CI 环境不含 _ai_config.py（含密钥、被 git 忽略）。
    # 用环境变量兜底；无密钥时 AI 走离线编纂引擎，站点仍可正常启动与部署。
    import os as _os
    class _FallbackCfg:
        ZHIPU_API_KEY = _os.environ.get("ZHIPU_API_KEY", "")
        ZHIPU_API_URL = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
        ZHIPU_MODEL = _os.environ.get("ZHIPU_MODEL", "glm-4-flash-250414")
    cfg = _FallbackCfg()

# 首选快速模型，失败自动回退
MODELS = [cfg.ZHIPU_MODEL] + [m for m in ("glm-4-flash-250414", "glm-4-flash") if m != cfg.ZHIPU_MODEL]

# ---------------------------------------------------------------------
# 模型注册表（v3 · 自选模型 + 思考程度）
# 每个模型标注：中文名、是否免费、是否支持深度思考、推理强度档位、说明。
# 免费模型：当前密钥可用；旗舰模型：需对应账户额度，选中后由 API 决定是否可用。
# ---------------------------------------------------------------------
MODEL_REGISTRY = [
    {"id": "glm-4-flash-250414", "name": "GLM-4-Flash 极速版", "provider": "zhipu", "tier": "free", "thinking": False, "efforts": [], "desc": "智谱免费 · 最快"},
    {"id": "glm-4-flash", "name": "GLM-4-Flash", "provider": "zhipu", "tier": "free", "thinking": False, "efforts": [], "desc": "智谱免费 · 稳定"},
    {"id": "glm-4.5-flash", "name": "GLM-4.5-Flash", "provider": "zhipu", "tier": "maybe", "thinking": True, "efforts": ["low", "high", "max"], "desc": "智谱 · 混合推理"},
    {"id": "glm-4.5-air", "name": "GLM-4.5-Air", "provider": "zhipu", "tier": "paid", "thinking": True, "efforts": ["low", "high", "max"], "desc": "智谱 · 旗舰轻量"},
    {"id": "glm-4.5", "name": "GLM-4.5", "provider": "zhipu", "tier": "paid", "thinking": True, "efforts": ["low", "high", "max"], "desc": "智谱 · 旗舰 355B"},
    {"id": "glm-4.6", "name": "GLM-4.6", "provider": "zhipu", "tier": "paid", "thinking": True, "efforts": ["low", "high", "max"], "desc": "智谱 · 旗舰 200K"},
    {"id": "glm-4.6x", "name": "GLM-4.6X 终极推理", "provider": "zhipu", "tier": "paid", "thinking": True, "efforts": ["low", "high", "max", "xhigh"], "desc": "智谱 · 最牛推理旗舰"},
    {"id": "glm-4.5-x", "name": "GLM-4.5-X 高阶推理", "provider": "zhipu", "tier": "paid", "thinking": True, "efforts": ["low", "high", "max"], "desc": "智谱 · 深度推理"},
    {"id": "deepseek-chat", "name": "DeepSeek-V3 Chat", "provider": "deepseek", "tier": "paid", "thinking": False, "efforts": [], "desc": "DeepSeek · 通用"},
    {"id": "deepseek-v3.1", "name": "DeepSeek-V3.1 混合推理", "provider": "deepseek", "tier": "paid", "thinking": True, "efforts": ["low", "high"], "desc": "DeepSeek · 最新混合推理"},
    {"id": "deepseek-reasoner", "name": "DeepSeek-R1 推理", "provider": "deepseek", "tier": "paid", "thinking": True, "efforts": [], "desc": "DeepSeek · 推理"},
    {"id": "qwen-plus", "name": "通义千问 Plus", "provider": "qwen", "tier": "paid", "thinking": False, "efforts": [], "desc": "阿里 · 通用旗舰"},
    {"id": "qwen-max", "name": "通义千问 Max", "provider": "qwen", "tier": "paid", "thinking": False, "efforts": [], "desc": "阿里 · 最强"},
    {"id": "qwen3-235b-a22b", "name": "Qwen3 235B", "provider": "qwen", "tier": "paid", "thinking": True, "efforts": ["low", "high", "max"], "desc": "阿里 · 混合推理"},
    {"id": "moonshot-v1-8k", "name": "Kimi 8K", "provider": "moonshot", "tier": "paid", "thinking": False, "efforts": [], "desc": "Moonshot · 长文本"},
    {"id": "kimi-k2-thinking", "name": "Kimi K2 思考", "provider": "moonshot", "tier": "paid", "thinking": True, "efforts": [], "desc": "Moonshot · 推理"},
    {"id": "gpt-4o", "name": "GPT-4o", "provider": "openai", "tier": "paid", "thinking": False, "efforts": [], "desc": "OpenAI · 多模态"},
    {"id": "gpt-4o-mini", "name": "GPT-4o-mini", "provider": "openai", "tier": "paid", "thinking": False, "efforts": [], "desc": "OpenAI · 轻量"},
]
_MODEL_MAP = {m["id"]: m for m in MODEL_REGISTRY}
FREE_MODELS = [m["id"] for m in MODEL_REGISTRY if m["tier"] == "free"]


def model_info(model_id):
    return _MODEL_MAP.get(model_id, {"id": model_id, "name": model_id, "provider": "zhipu", "tier": "unknown",
                                      "thinking": False, "efforts": [], "desc": "自定义模型"})


def available_models():
    """返回给前端的模型注册表（含能力元数据）。"""
    return {"models": MODEL_REGISTRY, "default": cfg.ZHIPU_MODEL, "free": FREE_MODELS}


def _build_extra(model, thinking, effort):
    """按模型能力构造 thinking / reasoning 请求参数。"""
    info = model_info(model)
    extra = {}
    if info.get("thinking") and thinking:
        extra["thinking"] = {"type": "enabled"}
        if effort and effort in ("low", "high", "max", "xhigh", "medium", "minimal"):
            extra["reasoning_effort"] = effort
    return extra


CONNECT_TIMEOUT = 4
READ_TIMEOUT = 14
FIRST_TOKEN_TIMEOUT = 9

SYSTEM = (
    "你是「玄帷 THE XUAN VEIL」异常档案库的编纂AI，风格冷峻克制、中西合璧、绝不血腥猎奇。"
    "世界观三界五层：玄枢界(东方志怪)、厄瑞波斯层(深海不可名状)、灰塔(现代收容)、镜渊(镜像身份)、基建局(官僚恐怖)。"
    "信条：记录，是唯一的收容。档案要专业、有细节、有悬念。"
)

UNI_NAMES = {
    "xuanshu": "玄枢界·东方志怪", "erebus": "厄瑞波斯层·深海不可名状",
    "ashtower": "灰塔·现代收容", "mirrorabyss": "镜渊·镜像身份", "bureau": "基建局·官僚恐怖",
}
UNI_PREFIX = {"xuanshu": "X", "erebus": "E", "ashtower": "A", "mirrorabyss": "M", "bureau": "B"}


# ---------------------------------------------------------------------
# 底层：非流式与流式调用
# ---------------------------------------------------------------------
def _headers():
    return {"Authorization": "Bearer " + cfg.ZHIPU_API_KEY, "Content-Type": "application/json",
            "Accept": "application/json"}


def _call(messages, max_tokens=900, temperature=0.8, timeout=READ_TIMEOUT,
          model=None, thinking=False, effort=None, reasoning=False):
    """非流式调用。指定 model 时仅用该模型；否则按 MODELS 降级链逐个尝试。"""
    last = None
    chain = [model] if model else MODELS
    for m in chain:
        try:
            payload = {"model": m, "messages": messages, "max_tokens": max_tokens,
                       "temperature": temperature, "top_p": 0.9}
            payload.update(_build_extra(m, thinking, effort))
            resp = requests.post(
                cfg.ZHIPU_API_URL, headers=_headers(), json=payload,
                timeout=(CONNECT_TIMEOUT, timeout),
            )
            if resp.status_code in (429, 400, 404, 500, 503):
                last = RuntimeError(f"{m} HTTP {resp.status_code}")
                continue
            resp.raise_for_status()
            data = resp.json()
            msg = data["choices"][0]["message"]
            if reasoning:
                return {"content": msg.get("content", ""),
                        "reasoning": msg.get("reasoning_content", "")}, data.get("usage", {})
            return msg.get("content", ""), data.get("usage", {})
        except Exception as e:  # noqa
            last = e
            continue
    raise RuntimeError(f"GLM unavailable: {last}")


def stream_chat(messages, max_tokens=900, temperature=0.8,
                model=None, thinking=False, effort=None, with_reasoning=False):
    """流式调用。yield 文本段；with_reasoning=True 时 yield (kind, text) 二元组。
    首字超时或任何异常都会抛出，由上层兜底。"""
    last = None
    chain = [model] if model else MODELS
    for m in chain:
        started = time.time()
        try:
            payload = {"model": m, "messages": messages, "max_tokens": max_tokens,
                       "temperature": temperature, "top_p": 0.9, "stream": True}
            payload.update(_build_extra(m, thinking, effort))
            resp = requests.post(
                cfg.ZHIPU_API_URL,
                headers={**_headers(), "Accept": "text/event-stream"},
                json=payload,
                stream=True, timeout=(CONNECT_TIMEOUT, FIRST_TOKEN_TIMEOUT),
            )
            if resp.status_code != 200:
                last = RuntimeError(f"{m} HTTP {resp.status_code}")
                resp.close()
                continue
            got_any = False
            for raw in resp.iter_lines(decode_unicode=True):
                if raw is None:
                    continue
                line = raw.strip()
                if not line or not line.startswith("data:"):
                    continue
                payload = line[5:].strip()
                if payload == "[DONE]":
                    break
                try:
                    obj = json.loads(payload)
                except Exception:
                    continue
                choices = obj.get("choices") or []
                if not choices:
                    continue
                d = choices[0].get("delta") or {}
                content = d.get("content") or ""
                reasoning_txt = d.get("reasoning_content") or ""
                if with_reasoning:
                    if reasoning_txt:
                        got_any = True
                        yield ("reasoning", reasoning_txt)
                    if content:
                        got_any = True
                        yield ("content", content)
                else:
                    if content:
                        got_any = True
                        yield content
            resp.close()
            if got_any:
                return
            last = RuntimeError(f"{m} empty stream")
        except Exception as e:  # noqa
            last = e
            if time.time() - started < FIRST_TOKEN_TIMEOUT:
                continue
            break
    raise RuntimeError(f"GLM stream unavailable: {last}")


# ---------------------------------------------------------------------
# 解析
# ---------------------------------------------------------------------
def _parse_file(text):
    result = {"raw": text}
    marks = {"编号": "id", "名称": "name", "分级": "class",
             "摘要": "summary", "描述": "desc", "收容程序": "procedure", "事故记录": "incident"}
    parts = re.compile(r"【([^】]+)】").split(text or "")
    for i in range(1, len(parts) - 1, 2):
        key = parts[i].strip()
        val = parts[i + 1].strip()
        if key in marks and val:
            result[marks[key]] = val
    # 兜底：若模型没按格式输出，尝试按行首标记提取
    if "name" not in result and text:
        for k, v in marks.items():
            m = re.search(rf"{k}[】\]：:\s]+([^\n]+)", text)
            if m and v not in result:
                result[v] = m.group(1).strip()
    if "name" in result and " / " in result["name"]:
        cn, en = result["name"].split(" / ", 1)
        result["name_cn"], result["name_en"] = cn.strip(), en.strip()
    # AI 锻造档案使用独立命名空间 AV-，杜绝与官方 X-/ENT-/LOC-/ART- 编号冲突。
    # 无论模型返回什么编号，都归一化到 AV-xxx；raw 文本中的旧编号也一并替换，保持一致。
    import re as _re
    raw_id = result.get("id", "")
    m = _re.search(r"(\d+)", raw_id or "")
    av = "AV-" + (m.group(1)[-3:].zfill(3) if m else _re.sub(r"\D", "", str(abs(_h(text or ''))))[-3:].zfill(3))
    result["id"] = av
    if "raw" in result and raw_id and raw_id != av:
        result["raw"] = result["raw"].replace(raw_id, av)
    return result


# ---------------------------------------------------------------------
# 离线编纂引擎（本地兜底，不依赖网络，毫秒级）
# ---------------------------------------------------------------------
_BANK = {
    "xuanshu": {
        "objects": ["更鼓", "纸扎", "铜镜", "祠堂的牌位", "半截红烛", "戏台的水袖", "无主的伞", "停摆的日晷"],
        "places": ["城南老巷", "一座没有名字的义庄", "河埠头的旧渡口", "山腰的破庙"],
        "rule": ["子时之后，不可应答任何呼唤", "听见自己的名字，不可回头", "香火不能断，断了就要补上一个人的名字",
                 "镜面朝墙，红纸封门", "每逢初一十五，须在门槛外撒一把生米"],
        "senses": ["像有人隔着一层湿纸在看你", "带着陈年香灰与雨水的气味", "像被许多年前的一双眼睛记住"],
        "entity": ["一位穿旧戏服、没有影子的看客", "一张不该出现在族谱上的脸", "一个总在数数的老人"],
    },
    "erebus": {
        "objects": ["退潮后的鲸骨", "一盏不亮的灯塔", "装有海水嗓音的贝壳", "沉船里的航海日志", "盐结晶成的第二个你"],
        "places": ["北纬 31° 的无人海域", "海平面以下四百米的观测站", "终年起雾的渔村"],
        "rule": ["不可在涨潮时回应水下的敲击声", "不要数浪，浪会数回来", "所有镜面与水面必须遮蔽",
                 "任何情况下不得向深海说出自己的真名"],
        "senses": ["令耳膜深处持续回响低频潮声", "让周围的空气变得像海水一样沉重", "使观测者产生被巨大事物注视的错觉"],
        "entity": ["一个具有人形轮廓的潮间带投影", "一群用鳃呼吸的观测员", "没有面孔的灯塔看守"],
    },
    "ashtower": {
        "objects": ["编号 A-00 的工牌", "一台永远显示 03:33 的打卡机", "收容间 B-7 的铁门", "次日到达的值班表"],
        "places": ["灰塔地下三层", "没有出口的档案走廊", "编号缺失的收容区"],
        "rule": ["值班期间不得翻阅不属于本班的档案", "若收到自己签名的调令，立即上报", "走廊灯灭时原地站立，不可奔跑",
                 "对讲机里的声音若叫出你的小名，立即切断电源"],
        "senses": ["像被一整套流程温柔地吞没", "让时间感固定在同一分钟", "令人分不清这是第几遍值班"],
        "entity": ["一名从不换班的值守员", "档案里多出来的第九位研究员", "穿着旧制服的清洁工"],
    },
    "mirrorabyss": {
        "objects": ["一面晚了一秒的镜子", "倒着播放的家庭录像", "多出来的那张合影", "会先眨眼的肖像"],
        "places": ["商场负一层的试衣间", "一间没有镜子的卧室", "凌晨四点的洗手间"],
        "rule": ["不可与倒影对视超过十一秒", "发现镜像先动，应缓慢后退而非转身", "所有镜子夜里必须朝下放置",
                 "不可对镜子说「我不是你」"],
        "senses": ["像多了一个共享你记忆的陌生人", "让人怀疑哪一边才是原件", "让照片里的人显得比你更熟悉你"],
        "entity": ["先到一步的另一个你", "镜中总在收拾行李的房客", "一个没有原型的倒影"],
    },
    "bureau": {
        "objects": ["一枚不需要蘸印泥的公章", "一份自动补全的申请表", "窗口 7 的取号纸", "盖了章却不存在的批文"],
        "places": ["行政服务中心负一层", "只有一个窗口的办事大厅", "永远在排队的 7 号窗口"],
        "rule": ["不可代他人取号", "若叫号屏显示你的名字超过三次，请立刻离开", "不得在申请表上写下真实愿望",
                 "任何口头承诺，都会被视为已受理"],
        "senses": ["让一切荒诞都显得合乎规定", "使人产生「再等一会儿就轮到我」的错觉", "把恐惧伪装成耐心"],
        "entity": ["窗口后看不清面孔的办事员", "一位总说「材料不齐」的引导员", "排在队伍最前面的无名者"],
    },
}
_GENERIC = _BANK["ashtower"]


def _h(s):
    return int(hashlib.md5(s.encode("utf-8")).hexdigest(), 16)


def local_generate(topic, universe="xuanshu", language="cn"):
    """离线编纂引擎：根据主题生成一份结构完整、可读可用的异常档案。"""
    topic = (topic or "无名异常").strip()
    uni = universe if universe in _BANK else "xuanshu"
    bank = _BANK.get(uni, _GENERIC)
    hs = _h(topic + uni)
    obj = bank["objects"][hs % len(bank["objects"])]
    place = bank["places"][(hs >> 4) % len(bank["places"])]
    rule1 = bank["rule"][(hs >> 8) % len(bank["rule"])]
    rule2 = bank["rule"][(hs >> 12) % len(bank["rule"])]
    sense = bank["senses"][(hs >> 16) % len(bank["senses"])]
    ent = bank["entity"][(hs >> 20) % len(bank["entity"])]
    cls = ["Euclid", "Keter", "Safe"][hs % 3]
    if cls == "Safe":
        cls = "Euclid"
    num = 100 + hs % 900
    fid = f"AV-{num:03d}"   # AI 锻造专属命名空间，避免与官方档案撞号
    uni_cn = UNI_NAMES.get(uni, "玄枢界")
    summary = (f"「{topic}」并非一件物品，而是一种在{place}反复出现的现象。"
               f"凡与其发生关联者，都会在某个时刻发现自己记住了一件从未发生过的事。")
    desc = (
        f"{fid} 的外观并不固定，观测记录中它常表现为{obj}，但所有目击者都坚称自己看到的正是「{topic}」本身。\n\n"
        f"该异常通常出现在{place}，出现时周围环境会{sense}。对其拍摄的影像会在冲洗后多出一格曝光，画面中站着{ent}。\n\n"
        f"更值得警惕的是它对记忆的改写：与{fid}接触超过三分钟后，对象会开始把「{topic}」当作自己生活里早已存在的一部分，"
        f"并能详细描述与之相关的童年片段——而这些片段在所有档案、照片与亲属证词中均不存在。\n\n"
        f"目前认为，{fid}并不主动攻击人类；它只是需要一个被记住的位置。当一个人开始替它作证，它便在该人的过去里安了家。"
    )
    procedure = (
        f"1. {fid} 的目击报告一律按 {cls} 级异常处理，由{uni_cn}分区归档。\n"
        f"2. 收容区域内执行如下规程：{rule1}；{rule2}。\n"
        f"3. 接触者须在 24 小时内接受记忆锚定问询，重点核查其是否能提供「{topic}」存在过的第三方证据。\n"
        f"4. 任何试图为 {fid} 补充细节的行为（包括撰写、拍照、口述）均视为风险行为，需双人复核并留档。"
    )
    incident = (
        f"事故 {fid}-甲：一名调查员在{place}连续值守两夜后，向编纂部提交了一份长达十一页的补充报告，"
        f"详细描述了「{topic}」如何陪伴他度过整个童年。第三天，他的母亲打来电话，问儿子为什么在电话里反复说起一个家里从来没有过的东西。\n\n"
        f"事后调查发现，该调查员本人并无异常，异常的是报告——报告的第 7 页在无人翻动的情况下，自己多出了一行字："
        f"「你们也记得它，对吗？」"
    )
    raw = (f"【编号】{fid}\n【名称】{topic} / {topic}\n【分级】{cls}\n【摘要】{summary}\n"
           f"【描述】{desc}\n【收容程序】{procedure}\n【事故记录】{incident}")
    return {"id": fid, "name": f"{topic} / {topic}", "name_cn": topic, "class": cls,
            "summary": summary, "desc": desc, "procedure": procedure, "incident": incident, "raw": raw}


def local_oracle(question):
    q = (question or "").strip()
    key = _h(q) % 3
    replies = [
        f"「{q[:24]}」——你把这个问题带到了帷幕前，它便不再只属于你。档案库里没有现成的答案，只有一条相近的记录：凡是追问到底的人，最后都成了记录的一部分。",
        f"我翻阅了五层档案，关于「{q[:24]}」的记载被人为撕去了三页。残留的边角上只有一句话：不要相信第一个回答你的人，包括我。",
        f"你问的是「{q[:24]}」。在玄枢界，这类问题要上香问；在灰塔，这类问题要填三份表。而在这里，你只需要记住：记录，是唯一的收容。",
    ]
    return replies[key]


# ---------------------------------------------------------------------
# 对外：档案生成
# ---------------------------------------------------------------------
def _gen_messages(topic, universe, language):
    uni_name = UNI_NAMES.get(universe, "玄枢界")
    lang = "中文" if language == "cn" else "English"
    prompt = (
        f"以「{topic}」为核心，在「{uni_name}」分区创作一份全新的异常档案，用{lang}撰写。\n"
        "严格按以下标记输出，不要任何多余解释：\n"
        "【编号】以 AV- 开头的三位序号(如 AV-317；这是 AI 锻造专属编号，切勿使用 X- 或 ENT- 等官方编号)\n【名称】中文名 / English Name\n【分级】Safe/Euclid/Keter 之一\n"
        "【摘要】2 句以内\n【描述】详细异常特性，约 180 字\n【收容程序】专业收容措施，约 100 字\n【事故记录】一次简短事故，约 100 字\n"
        "要求原创、克制、有细节和悬念。"
    )
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}]


def generate_file(topic, universe="xuanshu", language="cn"):
    """非流式生成（兼容旧调用），失败自动使用离线编纂引擎。返回 (parsed, meta)。"""
    t0 = time.time()
    try:
        text, usage = _call(_gen_messages(topic, universe, language), max_tokens=900, temperature=0.85)
        parsed = _parse_file(text)
        if "name" not in parsed or len(parsed.get("desc", "")) < 30:
            raise RuntimeError("格式不完整")
        parsed["source"] = "glm"
        return parsed, {"usage": usage, "latency": round(time.time() - t0, 2), "engine": "智谱 GLM"}
    except Exception as e:
        parsed = local_generate(topic, universe, language)
        parsed["source"] = "local"
        return parsed, {"usage": {}, "latency": round(time.time() - t0, 2),
                        "engine": "离线编纂引擎", "fallback_reason": str(e)[:120]}


def stream_generate(topic, universe="xuanshu", language="cn"):
    """生成 SSE 事件流：meta → delta* → done（或 fallback 后快速吐字）。"""
    t0 = time.time()
    yield {"t": "meta", "engine": "智谱 GLM", "model": MODELS[0]}
    buf = []
    failed = False
    try:
        for delta in stream_chat(_gen_messages(topic, universe, language), max_tokens=900, temperature=0.85):
            buf.append(delta)
            yield {"t": "delta", "v": delta}
        text = "".join(buf)
        parsed = _parse_file(text)
        if "name" not in parsed or len(parsed.get("desc", "")) < 30:
            raise RuntimeError("格式不完整")
    except Exception as e:  # noqa
        failed = True
        parsed = local_generate(topic, universe, language)
        parsed["source"] = "local"
        yield {"t": "fallback", "reason": "AI 通道拥堵，已切换离线编纂引擎", "detail": str(e)[:120]}
        # 把离线档案按段快速吐出，前端体验一致
        raw = parsed["raw"]
        step = 24
        for i in range(0, len(raw), step):
            yield {"t": "delta", "v": raw[i:i + step]}
            time.sleep(0.015)
    if not failed:
        parsed["source"] = "glm"
    yield {"t": "done", "data": parsed,
           "meta": {"engine": "离线编纂引擎" if failed else "智谱 GLM",
                    "latency": round(time.time() - t0, 2), "source": parsed.get("source")}}


# ---------------------------------------------------------------------
# 对外：帷幕编纂官
# ---------------------------------------------------------------------
def _oracle_messages(question, history=None):
    msgs = [{"role": "system", "content": SYSTEM +
             " 现在扮演档案库的编纂官『玄帷』，用第一人称、简短而神秘地回答访客，不超过 120 字。"}]
    if history:
        for h in history[-4:]:
            role = "user" if h.get("role") == "user" else "assistant"
            msgs.append({"role": role, "content": str(h.get("content", ""))[:300]})
    msgs.append({"role": "user", "content": str(question)[:400]})
    return msgs


def oracle_ask(question, history=None):
    try:
        text, usage = _call(_oracle_messages(question, history), max_tokens=320, temperature=0.9, timeout=10)
        return text, usage
    except Exception:
        return local_oracle(question), {"fallback": True}


def stream_oracle(question, history=None):
    yield {"t": "meta", "engine": "智谱 GLM"}
    buf = []
    try:
        for delta in stream_chat(_oracle_messages(question, history), max_tokens=320, temperature=0.9):
            buf.append(delta)
            yield {"t": "delta", "v": delta}
        if not buf:
            raise RuntimeError("empty")
    except Exception:
        answer = local_oracle(question)
        yield {"t": "fallback", "reason": "已切换离线编纂官"}
        for i in range(0, len(answer), 6):
            yield {"t": "delta", "v": answer[i:i + 6]}
            time.sleep(0.02)
    yield {"t": "done"}


def polish(text, mode="continue"):
    if mode == "continue":
        instruction = "请续写以下档案草稿，保持冷峻恐怖的文风，续写 250 字左右：\n"
    elif mode in ("polish", " Polish"):
        instruction = "请润色以下档案文字，使其更冷峻、专业、有悬念，保持原意：\n"
    else:
        instruction = "请润色并完善以下档案文字：\n"
    try:
        out, usage = _call([
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": instruction + str(text)[:1200]},
        ], max_tokens=600, temperature=0.8, timeout=14)
        return out, usage
    except Exception:
        base = str(text).strip()
        tail = ("\n\n（离线编纂引擎）它没有结束。最后一位读者翻到这一页时，注意到页脚的编号比正文里的少了一位——"
                "像是有人提前替它删去了一段不该被记住的结尾。")
        return (base + tail) if mode == "continue" else base + "\n\n（离线润色）以上文字已按最谨慎的方式保留原意，未作任何增添。", {"fallback": True}


# ---------------------------------------------------------------------
# v3 通用高层 API：带完整模型/思考配置的流式对话（含 reasoning + 离线兜底）
# 供后端 /api/ai/chat/stream 使用；浏览器直连场景则由前端 xv_ai.js 复用同一语义。
# ---------------------------------------------------------------------
def stream_chat_v3(user_text, system=SYSTEM, model=None, thinking=False,
                   effort=None, max_tokens=900, temperature=0.9, history=None):
    """SSE 事件流：meta → reasoning* → delta* → done。失败自动离线兜底。
    事件类型：
      meta      {model, thinking, effort, engine}
      reasoning {v}   思考过程片段（仅推理模型+开启思考时）
      delta     {v}   正文片段
      fallback  {reason}
      done      {engine, source}
    """
    t0 = time.time()
    chosen = model or cfg.ZHIPU_MODEL
    info = model_info(chosen)
    yield {"t": "meta", "model": chosen, "model_name": info.get("name", chosen),
           "thinking": bool(info.get("thinking") and thinking), "effort": effort, "engine": "智谱 GLM"}
    msgs = [{"role": "system", "content": system}]
    if history:
        for h in history[-6:]:
            role = "user" if h.get("role") == "user" else "assistant"
            msgs.append({"role": role, "content": str(h.get("content", ""))[:600]})
    msgs.append({"role": "user", "content": str(user_text)[:2000]})
    buf = []
    got = False
    try:
        for kind, txt in stream_chat(msgs, max_tokens=max_tokens, temperature=temperature,
                                     model=chosen, thinking=thinking, effort=effort,
                                     with_reasoning=True):
            got = True
            if kind == "reasoning":
                yield {"t": "reasoning", "v": txt}
            else:
                buf.append(txt)
                yield {"t": "delta", "v": txt}
        if not buf:
            raise RuntimeError("empty content")
    except Exception as e:  # noqa
        answer = local_oracle(user_text)
        yield {"t": "fallback", "reason": "AI 通道不可用，已切换离线编纂官", "detail": str(e)[:120]}
        for i in range(0, len(answer), 6):
            yield {"t": "delta", "v": answer[i:i + 6]}
            time.sleep(0.02)
    yield {"t": "done", "engine": "智谱 GLM" if got else "离线编纂引擎",
           "source": "glm" if got else "local", "latency": round(time.time() - t0, 2)}


def test_model(model=None, thinking=False, effort=None):
    """连通性自检：返回指定模型是否可用及延迟。"""
    t0 = time.time()
    try:
        out, usage = _call([{"role": "user", "content": "回复 OK 两个字母"}],
                           max_tokens=10, model=model, thinking=thinking, effort=effort, timeout=10)
        return {"ok": True, "model": model, "latency": round(time.time() - t0, 2),
                "reply": str(out)[:40], "usage": usage}
    except Exception as e:
        return {"ok": False, "model": model, "latency": round(time.time() - t0, 2),
                "error": str(e)[:160]}
