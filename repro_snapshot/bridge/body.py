#!/usr/bin/env python3
"""MindOS 的 ActionCommand → 这台机器真实的自由度。

问题
----
MindOS 的肢体动作是按**人**写的：`shoulders_drop`（肩膀下沉）、`hand_fidget`
（搓手）、`chin_touch`（手触下巴）。StackChan 没有肩、没有手、没有下巴，
它只有一个 2 自由度云台（yaw/pitch）、一对眼睛、一张嘴、一圈白灯、一个触摸点。

三条落法，一条都不许含糊
------------------------
1. **直接映射** —— 机器真能做：`gaze_down` → 俯仰下压；`head_shake_slight` → yaw
   左右摆（摇头在这台机器上是真的，不是比喻）。
2. **降级映射** —— 器官没有，但语义有别的出口：`shoulders_drop` 没有肩，
   但"整个人塌下去"可以用 俯仰下压 + 呼吸变浅 + 灯变暗 表达；`hand_fidget`
   没有手，但"不安分"可以用低频微颤表达。降级必须写出**换成了什么**。
3. **无法表达** —— 连降级都牵强：`chin_touch`、`open_gesture`、`hand_gesture_*`。
   这一类**显式登记为不可表达**，绝不静默丢弃 —— 静默丢弃的结果是
   "情绪好像少了点什么"但查不出来，这是最难查的一类缺陷。

第 5 类（面部动作）不进这里
--------------------------
`lip_press` / `jaw_tighten` / `eyebrow_raise_slight` / `smile_with_eyes` 本质是
脸部动作，它们被转成**合成 AU**（见 `FACIAL_ACTION_AU`），汇进 FACS 流，
和 NonverbalExpressionModule 给的 AU 一起走 `facs.py`。
理由：脸只有一条通路，两条通路各自去改脸会打架。
"""
from __future__ import annotations

from dataclasses import dataclass, field

try:                                    # 包内导入 / 直接 import body 都能用
    from . import facs as _facs
except ImportError:                     # pragma: no cover
    import facs as _facs

# 这张表能改的脸字段只允许是 facs 认识的那些（见 facs.SEND_ORDER）。
# 这类错最难查：字段名打错一个字母，固件 faceSetField 返回 false，
# 我们把 bad 计数报出来但没人看，于是那一维永远是 neutral。
_FACE_FIELDS = set(_facs.SEND_ORDER)

# ── 面部动作 → 合成 AU（汇入 FACS 流，不单独下发） ────────────────────
FACIAL_ACTION_AU: dict[str, dict] = {
    "lip_press":              {"AU23": 1.00},
    "jaw_tighten":            {"AU23": 0.80},
    "eyebrow_raise_slight":   {"AU2":  0.40},
    "smile_with_eyes":        {"AU6":  0.80},
    "micro_expression_tension": {"AU7": 0.50, "AU4": 0.45},
    "slow_blink":             {"AU43": 0.50},
    "natural_blink":          {},                 # 固件节律自己管，这里不动
}

# ── 非面部动作 → 身体通道（呼吸/姿态/微颤/注视/LED/速度）或序列命令 ──
# set 里的键就是固件 body: 的字段；hold 是这次动作持续多久。
BODY_MAP: dict[str, dict] = {
    # —— 注视：这台机器最强的通道之一，相机注视之外还能主动偏移
    "gaze_away":        {"set": {"gx": 0.55, "gy": -0.10}, "hold": 550},
    "gaze_avoid":       {"set": {"gx": 0.62, "gy": -0.25}, "hold": 700},
    "gaze_down":        {"set": {"gy": -0.55},             "hold": 800},
    "gaze_up":          {"set": {"gy": 0.50},              "hold": 700},
    "gaze_up_left":     {"set": {"gx": -0.40, "gy": 0.45}, "hold": 800},
    "gaze_direct":      {"set": {"gx": 0.0, "gy": 0.05, "lean": 8}, "hold": 1000},
    "gaze_dart":        {"set": {"gx": 0.52, "spd": 2.2}, "hold": 320,
                         "note": "无 gazeseq 命令。降级为 一次快速侧转 + hold 到期自动回中，"
                                 "靠 body 的 hold 过期回落形成『扫一眼再回来』"},

    # —— 头：yaw/pitch 真能做，不需要比喻
    "head_tilt":        {"set": {"lean": 6}, "face": {"tilt": 0.34}, "hold": 350,
                         "note": "无 roll 轴。歪头用脸的 tilt（眼睛倾斜）+ 微仰代替"},
    "slight_nod":       {"cmds": ["nod:520"], "hold": 520},
    "slow_nod":         {"cmds": ["nod:900"], "hold": 900},
    "head_shake_slight": {"cmds": ["shake:520"], "hold": 520},

    # —— 姿态与呼吸：躯干不存在，但"整个人"的状态可以表达
    "shoulders_drop":   {"set": {"lean": -26, "amp": 0.18, "hz": 0.15, "glow": 0.55},
                         "hold": 2200,
                         "note": "无肩。降级为 俯仰下压 + 呼吸变浅变慢 + 灯变暗"},
    "slow_breathing":   {"set": {"amp": 0.55, "hz": 0.14}, "hold": 2600},
    "slow_exhale":      {"set": {"amp": 0.62, "hz": 0.11, "lean": -9, "glow": 0.82},
                         "hold": 1800,
                         "note": "无肺无肩。降级为 一次深而慢的起伏 + 轻微下压 + 灯略暗"},
    "relaxed_posture":  {"set": {"amp": 0.32, "hz": 0.18, "trem": 0.0, "spd": 0.8},
                         "hold": 2200},
    "slight_lean_forward": {"set": {"lean": 14}, "hold": 700},
    "slight_lean_back": {"set": {"lean": -16}, "hold": 700},
    "weight_shift":     {"set": {"gx": 0.18, "spd": 0.75}, "hold": 1000,
                         "note": "无重心。降级为视线与转动速度的缓移"},

    # —— 紧张度：恐惧/愤怒的"共振"在这里，不是把脸拧得更凶
    "body_tense":       {"set": {"trem": 0.42, "amp": 0.12, "hz": 0.55, "spd": 1.5},
                         "hold": 800},
    "posture_stiffen":  {"set": {"trem": 0.22, "amp": 0.10, "spd": 1.4}, "hold": 900},
    "hand_fidget":      {"set": {"trem": 0.18, "hz": 0.30}, "hold": 2000,
                         "note": "无手。降级为低频微颤（'不安分'而不是'发抖'）"},
}

# ── 明确不可表达（绝不静默丢弃） ─────────────────────────────────────
NO_BODY: dict[str, str] = {
    "chin_touch":        "无手无下巴",
    "open_gesture":      "无手",
    "hand_gesture_stop": "无手",
    "hand_gesture_wave": "无手",
    "hand_gesture_open": "无手",
}

# 出厂默认（等价于"没有身体通道"）
DEFAULT = {"amp": 0.0, "hz": 0.24, "lean": 0.0, "trem": 0.0,
           "gx": 0.0, "gy": 0.0, "glow": 1.0, "spd": 1.0}

# 固件真正认识的 body 字段（`mindchan.ino` 的 `body:` 分支）。
# 拿它当白名单，是因为这里最容易犯的错不是"映射错了"，而是"发了个不存在的字段"——
# 固件会静默忽略，界面上什么都没变，日志上也什么都没有。
BODY_FIELDS = set(DEFAULT)

# 固件真正认识的序列命令（`mindchan.ino` 的 `strncmp(buf, ...)` 分支）。
# 之前这里写过 "gazeseq"，固件里根本没有这条命令 —— 而且是静默无视。
# 现在把它当白名单，写错了 check() 直接报。
#
# `padshock` 与 `pad` 是两条命令，别合并：`pad` 是验收注入（设定 p/a、顺手清
# moodBias 与表情覆盖），`padshock` 是运行时冲击（只加、不设、不碰别的）。
# 拿 `pad` 当运行时通道每轮发一次，跨会话情绪基线会被永久抹平 ——
# 「被冷落一夜，第二天先哀怨」这条就作废了。
CMDS = {"nod", "shake", "bargein", "listen", "end", "voc", "cue", "say", "int",
        "face", "body", "faceoff", "bodyoff", "emo", "pad", "padshock",
        "rel", "bootnow", "auto"}


@dataclass
class BodyPlan:
    """一次身体下发要用的东西。字段有名字，因为解包元组时最容易看错位置。"""
    params: dict = field(default_factory=dict)   # body: 字段（已按 intensity 缩放）
    cmds: list = field(default_factory=list)     # 序列命令（nod:520 / shake:520 …）
    au: dict = field(default_factory=dict)       # 合成 AU，汇入 FACS 流
    face: dict = field(default_factory=dict)     # 直接改脸字段（没有 AU 对应的，如 tilt）
    hold_ms: int = 1200
    unexpressed: list = field(default_factory=list)   # [(动作, 原因)]
    notes: list = field(default_factory=list)         # [(动作, 降级说明)]

    def empty(self) -> bool:
        return not (self.params or self.cmds or self.au or self.face)


def plan(actions, hold_ms: int = 1200) -> BodyPlan:
    """把一批 ActionCommand 合成一次身体下发。

    叠加策略：同一字段取"绝对值最大"而不是相加 —— 两个动作都说"往下看"，
    加起来就是看穿地板；取较大者才是人体的做法。

    返回的 hold_ms 取这批动作里最长的那个 duration_ms（再兜一个下限）：
    主循环按这个节拍刷新，脸和身体才不会一个到了、一个还在。
    """
    p = BodyPlan(hold_ms=hold_ms)

    for a in actions or []:
        name = getattr(a, "action_type", None) or (a.get("action_type") if isinstance(a, dict) else None)
        if not name:
            continue
        inten = float(getattr(a, "intensity", None) or (a.get("intensity", 1.0) if isinstance(a, dict) else 1.0))
        inten = max(0.0, min(1.0, inten))

        if name in FACIAL_ACTION_AU:
            for au, w in FACIAL_ACTION_AU[name].items():
                p.au[au] = max(p.au.get(au, 0.0), w * inten)
            continue

        spec = BODY_MAP.get(name)
        if spec is None:
            p.unexpressed.append((name, NO_BODY.get(name, "未登记的动作类型")))
            continue

        for k, v in spec.get("set", {}).items():
            base = DEFAULT[k]
            # 从默认值往目标值推，推多少看 intensity
            target = base + (v - base) * inten
            if k in ("glow", "spd", "hz", "amp"):
                # 这几个是"围绕 1.0 / 0.24 缩放"的量，用较大偏移胜出
                if abs(target - DEFAULT[k]) > abs(p.params.get(k, DEFAULT[k]) - DEFAULT[k]):
                    p.params[k] = target
            else:
                if abs(target) > abs(p.params.get(k, 0.0)):
                    p.params[k] = target

        for k, v in spec.get("face", {}).items():
            if abs(v * inten) > abs(p.face.get(k, 0.0)):
                p.face[k] = v * inten

        p.cmds.extend(spec.get("cmds", []))
        dur = float(getattr(a, "duration_ms", 0) or (a.get("duration_ms", 0) if isinstance(a, dict) else 0))
        if dur:
            p.hold_ms = max(p.hold_ms, int(dur) + 250)
        if spec.get("note"):
            p.notes.append((name, spec["note"]))

    return p


def to_command(params: dict, hold_ms: int = 1200) -> str | None:
    """body 参数字典 → `body:` 报文。空字典返回 None（不下发，别刷空包）。"""
    if not params:
        return None
    body = ",".join("%s=%.3f" % (k, v) for k, v in params.items() if k in BODY_FIELDS)
    if not body:
        return None
    return "body:%d:%s" % (hold_ms, body)


def coverage(mindos_action_types) -> dict:
    """验收用：MindOS 用到的每个动作类型，是否都落进了三类之一。

    这条检查存在的理由：MindOS 以后会加新动作（它在演进）。加进来之后如果
    这个桥接层没跟上，动作会**静默消失** —— 情绪看起来"少了点什么"，
    但日志上什么都没有。所以宁可每次跑验收时对一遍账。
    """
    known = set(FACIAL_ACTION_AU) | set(BODY_MAP) | set(NO_BODY)
    return {
        "missing": sorted(set(mindos_action_types) - known),
        "known": sorted(known & set(mindos_action_types)),
        "unmappable": sorted(set(NO_BODY) & set(mindos_action_types)),
    }


def check() -> list:
    """决策表自检。返回 [(级别, 说明)]，空列表 = 全通过。

    这里查的都是「写错了也不会报错」的东西：
      · body 字段不在固件白名单   → 固件静默忽略，界面一动不动、日志一片干净
      · 序列命令固件没有          → 同上（真踩过：gazeseq）
      · face 字段不在 facs.SEND_ORDER → 脸的那一维永远是 neutral
      · 只有 note 没有落点        → 一句漂亮的降级说明，实际什么都没发生
    """
    out = []
    for name, spec in BODY_MAP.items():
        for k in spec.get("set", {}):
            if k not in BODY_FIELDS:
                out.append(("FAIL", "%s 用了固件不认识的 body 字段 %s" % (name, k)))
        for c in spec.get("cmds", []):
            stem = c.split(":")[0]
            if stem not in CMDS:
                out.append(("FAIL", "%s 发了固件不存在的命令 %r" % (name, c)))
        for k in spec.get("face", {}):
            if k not in _FACE_FIELDS:
                out.append(("FAIL", "%s 改脸用的字段 %s 不在 SEND_ORDER 里" % (name, k)))
        if spec.get("note") and not (spec.get("set") or spec.get("cmds")
                                     or spec.get("face") or spec.get("au")):
            out.append(("FAIL", "%s 只写了降级说明，没有任何落点" % name))
    for name, why in NO_BODY.items():
        if name in BODY_MAP or name in FACIAL_ACTION_AU:
            out.append(("FAIL", "%s 同时登记为可表达和不可表达" % name))
        if not why:
            out.append(("FAIL", "%s 登记为不可表达但没写理由" % name))
    return out
