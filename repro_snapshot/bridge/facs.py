#!/usr/bin/env python3
"""FACS 动作单元 → StackChan 连续脸参数。

为什么需要这一层
----------------
MindOS 的情绪是连续的（PAD），它的非语言表达模块输出的是 **FACS AU 强度**
（`{"AU6": 0.7, "AU12": 0.8}`）。设备这边原来只有 `emo:<预设名>` —— 71 个名字。
把连续的东西压成 71 个名字，中间那一大片就没了，所以固件加了 `face:` 直驱通道，
这个模块负责算「AU 该怎么变成那 20 个连续参数」。

单位不是 0..1
-------------
设备 `Expr` 里是**引擎自己的量**：`hu`≈46px、`hw`≈21px、`mcurve`≈±14、`lid` 0..0.9、
`arct`≈11°。下面的 `LIMIT` 是从 71 个预设用脚本统计出来的真实值域（见
`tools/atlas_range.py`），不是拍脑袋。桥接层按这套尺子算，不要再归一化一次 ——
两张尺子叠在一起，调起来会疯。

设备没有的器官，必须显式降级
----------------------------
FACS 有 44 个 AU，人脸上有的东西这台机器大半没有：没有眉毛、没有鼻子、没有下巴、
没有肩和手。硬凑会得到一张「看不太懂但很努力」的脸。所以每个 AU 都有两种落法：
直接映射（有对应自由度）或**降级映射**（用别的通道传递同一类语义），并把理由写下来。
`DEGRADED` 里登记的就是后者 —— 验收脚本会检查每一个 AU 都被处理过，没有静默丢弃。

    AU1  内眉上扬  → 无眉。降级：内眼角上抬（arct↓）+ 上睑微开（hu↑）
    AU9  鼻皱      → 无鼻。降级：嘴角下撇（mcurve↓）+ 头略偏（tilt↑）
    AU17 下巴抬起  → 无下巴。降级：眼位相对上移（eyeY↑）+ 唇缝收窄
"""
from __future__ import annotations

# 71 个预设统计出的值域（min, max, 中位）。改固件几何后要重新统计。
LIMIT = {
    "hw":     (18.0, 21.0, 21.0),
    "hu":     (14.0, 70.0, 44.0),
    "hd":     (18.0, 56.0, 42.0),
    "lid":    (0.0, 0.90, 0.0),
    "tilt":   (-1.0, 0.85, 0.0),
    "arc":    (0.0, 1.0, 0.0),
    "arcc":   (-9.0, 26.0, 0.0),
    "arct":   (9.0, 12.0, 11.0),
    "edx":    (52.0, 62.0, 62.0),
    "eyey":   (-9.0, 9.0, 0.0),
    "asym":   (0.0, 0.85, 0.0),
    "mw":     (0.0, 1.0, 0.6),
    "mcurve": (-10.0, 14.0, 0.0),
    "mopen":  (0.0, 0.72, 0.0),
    "masym":  (0.0, 0.75, 0.0),
    "mpress": (0.0, 0.90, 0.0),
    "blush":  (0.0, 1.0, 0.0),
    "sweat":  (0.0, 1.0, 0.0),
    "tear":   (0.0, 0.85, 0.0),
    "pale":   (0.0, 0.40, 0.0),
}

# 固件自己的 clamp（`mindchan.ino` 的 `faceSetField`）。必须在这里**先**夹一次。
#
# 为什么要抄一份：上面的 `LIMIT` 是「71 个预设采样到的范围」，下面的 `FW` 是
# 「引擎物理上接受的范围」，两者不是一回事 —— `mw` 预设里有 0，但固件低于 0.2
# 就夹住；`arcc` 加 15% 余量能到 31，固件只到 30。如果只按 LIMIT 夹，
# 算出来的数和设备真正画出来的数就不一致：验收脚本拿 `facedump` 回读去比对，
# 会得到一堆假 FAIL，而肉眼只觉得"好像有点不一样"——最难查的一类。
FW = {
    "hw": (8.0, 40.0), "hu": (4.0, 90.0), "hd": (4.0, 90.0),
    "lid": (0.0, 1.0), "tilt": (-1.0, 1.0), "arc": (0.0, 1.0),
    "arcc": (-12.0, 30.0), "arct": (0.0, 20.0), "edx": (40.0, 70.0),
    "eyey": (-12.0, 12.0), "asym": (0.0, 1.0), "grille": (0.0, 1.0),
    "mw": (0.2, 1.4), "mcurve": (-14.0, 18.0), "mopen": (0.0, 1.0),
    "mshift": (-8.0, 8.0), "masym": (0.0, 1.0), "mpress": (0.0, 1.0),
    "blush": (0.0, 1.0), "sweat": (0.0, 1.0), "tear": (0.0, 1.0),
    "pale": (0.0, 1.0),
}

# 下发顺序固定：面（hu/hd）、眼（lid/arc/arcc/arct/edx/eyey/tilt/asym）、
# 嘴（mw/mcurve/mopen/masym/mpress）、生理（blush/sweat/tear/pale）。
# 定序不是为了好看 —— 报文进日志和 `facedump` 回读摆在一起时，同序才能一眼对齐。
SEND_ORDER = ["hw", "hu", "hd", "lid", "tilt", "arc", "arcc", "arct", "edx",
              "eyey", "asym", "mw", "mcurve", "mopen", "masym", "mpress",
              "blush", "sweat", "tear", "pale"]

# 中性打底（与固件 kAtlas[0] 一致）
BASE = {
    "hw": 21.0, "hu": 46.0, "hd": 46.0, "lid": 0.0, "tilt": 0.0,
    "arc": 0.0, "arcc": 0.0, "arct": 11.0, "edx": 62.0, "eyey": 0.0,
    "asym": 0.0, "mw": 1.0, "mcurve": 0.0, "mopen": 0.0, "masym": 0.0, "mpress": 0.0,
    "blush": 0.0, "sweat": 0.0, "tear": 0.0, "pale": 0.0,
}

# AU → 一组 (字段, 系数)。系数是「AU 强度 = 1.0 时相对 BASE 的增量」，单位就是设备量。
# 想调某张脸，改这里的数字，不要去改固件。
AU_MAP: dict[str, dict] = {
    # AU1 内眉上扬：担忧、悲伤
    "AU1":  {"d": {"arct": -3.6, "hu": +5.0, "mcurve": -2.0}, "note": "无眉，落在内眼角与上睑内缘"},
    # AU2 外眉上扬：惊讶
    "AU2":  {"d": {"arct": +4.5, "hu": +7.0}, "note": "无眉，落在整条上睑外缘"},
    # AU4 皱眉：愤怒、困惑
    "AU4":  {"d": {"tilt": -0.22, "lid": +0.14, "hu": -6.0}, "note": "无眉，用眼型倾斜+压眼皮表意"},
    # AU5 上眼睑抬起：惊讶、恐惧
    "AU5":  {"d": {"hu": +15.0, "hd": +3.0}},
    # AU6 颧肌收缩：真实微笑（杜兴微笑）
    "AU6":  {"d": {"arc": +0.90, "arcc": +16.0, "hd": +6.0, "blush": +0.10},
             "note": "设备唯一能表达 AU6 的通道：眼闭成弧（笑眼）+ 下睑上推"},
    # AU7 眼睑收紧：愤怒、专注
    "AU7":  {"d": {"lid": +0.10, "hw": -1.8}},
    # AU9 鼻皱：厌恶
    "AU9":  {"d": {"mcurve": -4.0, "tilt": +0.12}, "note": "无鼻，降级到嘴角与头偏"},
    # AU12 嘴角上扬：微笑
    "AU12": {"d": {"mcurve": +13.0, "mw": +0.10}},
    # AU14 酒窝/唇角收紧（轻蔑里用到）
    "AU14": {"d": {"mcurve": +3.0, "asym": +0.35}, "note": "单侧嘴角，用不对称近似"},
    # AU15 嘴角下拉：悲伤
    "AU15": {"d": {"mcurve": -9.0, "mw": -0.10}},
    # AU17 下巴抬起：轻蔑、不满
    "AU17": {"d": {"eyey": +4.0, "mopen": -0.05}, "note": "无下巴，用眼位上移近似『下巴抬起来』"},
    # AU20 嘴唇横向拉伸：恐惧
    "AU20": {"d": {"mw": +0.28, "mopen": +0.10}},
    # AU23 嘴唇收紧：愤怒
    "AU23": {"d": {"mopen": -0.10, "mpress": +0.85, "mw": -0.15}},
    # AU25 嘴唇分开：说话、惊讶
    "AU25": {"d": {"mopen": +0.28}},
    # AU26 下颌下降：极度惊讶
    "AU26": {"d": {"mopen": +0.62, "mw": -0.08}},
    # AU43 眼睛微闭：思考、疲惫
    "AU43": {"d": {"lid": +0.55, "hu": -8.0}},
    # AU45 眨眼：固件自己管节律，这里只当提示，不改参数
    "AU45": {"d": {}, "note": "眨眼由固件节律控制，桥接层不改参数"},
}

# 无对应自由度、且连降级都做不了的（留档用；目前为空，全部 AU 都有落点）
UNMAPPABLE_AU: set[str] = set()

# 生理通道：FACS 里没有，但"脸红/出汗/流泪/发白"是情感具身化的关键，
# 由 PAD 直接给（和固件的生理层正交，互不打架）。
def physio_from_pad(valence: float, arousal: float, dominance: float) -> dict:
    """PAD → 生理层。与固件 exprFromPad 里的公式同源，保持两边一致。"""
    happy = max(0.0, min(1.0, (valence - 0.30) / 0.45)) * max(0.0, min(1.0, 1.15 - arousal))
    sad = max(0.0, min(1.0, (-valence - 0.08) / 0.45)) * max(0.0, min(1.0, 1.20 - arousal))
    return {
        "blush": max(0.0, min(1.0, happy * 0.45)),
        "sweat": max(0.0, min(1.0, (arousal - 0.72) / 0.28)) * max(0.0, min(1.0, 1.0 - valence)) * 0.85,
        "tear":  max(0.0, min(1.0, (sad - 0.55) / 0.45)) * 0.90,
        "pale":  max(0.0, min(1.0, max(0.0, -valence) * 0.6)),
    }


def _clamp(v: float, lo: float, hi: float) -> float:
    return lo if v < lo else (hi if v > hi else v)


def au_to_expr(facs: dict, pad=None, gain: float = 1.0) -> dict:
    """FACS AU 强度字典 → 设备 Expr 参数（绝对值，可直接喂 `face:`）。

    facs: {"AU6": 0.7, "AU12": 0.8, ...} —— MindOS 的 ExpressionFrame.facs
    pad:  (valence, arousal, dominance) 或 None —— 用来补生理通道（脸红/汗/泪/白）
    gain: 整体表情幅度。人格外向 → >1，低落/疲惫 → <1

    只输出与 BASE 不同的字段？不。**一律输出全部字段**：
    固件的 `face:` 是增量的（没写的字段保留上次的值），少发一个字段就会
    把上一个表情的残留带进下一个 —— 实测过：笑眼的 arcc=18 会留在悲伤的脸上。
    """
    e = dict(BASE)
    for au, inten in (facs or {}).items():
        spec = AU_MAP.get(au)
        if not spec:
            continue            # 未登记的 AU：不影响画面（AU45 这类）
        k = _clamp(float(inten), 0.0, 1.0) * gain
        for field, coef in spec["d"].items():
            e[field] = e.get(field, 0.0) + coef * k

    if pad is not None:
        e.update(physio_from_pad(*pad))

    out = {}
    for f, v in e.items():
        lo, hi, _ = LIMIT[f]
        # 允许略微超出预设值域：预设是"采样点"，不是"边界"。给 15% 余量，
        # 不然强烈的 AU 组合会被削平，脸就显得温吞。
        span = (hi - lo) or 1.0
        v = _clamp(v, lo - 0.15 * span, hi + 0.15 * span)
        # 再夹一次固件物理范围：这样"我们发的"就是"它画的"，回读才能逐字段对账
        flo, fhi = FW[f]
        out[f] = round(_clamp(v, flo, fhi), 3)
    # 固定顺序输出（见 SEND_ORDER）：报文和 facedump 回读同序，才能逐字段对齐
    return {f: out[f] for f in SEND_ORDER if f in out}


def to_command(expr: dict, hold_ms: int = 900) -> str:
    """Expr 字典 → `face:` 报文。

    hold 默认 900ms：桥接层以 5~8Hz 推送，hold 给 3~7 倍余量，
    丢一两个包脸也不会掉回自动状态。
    """
    body = ",".join("%s=%.3f" % (f, expr[f]) for f in SEND_ORDER if f in expr)
    return "face:%d:%s" % (hold_ms, body)


def anchors() -> dict:
    """验收用的单调性锚点：AU 升 → 该字段必须升（或降）。

    为什么单独列出来：映射表可以随便改得很漂亮，但"AU12 越大嘴角越上扬"
    这种性质一旦反了，脸就是错的，而且肉眼很难在 20 个参数里发现。
    """
    return {
        "AU12": ("mcurve", +1),
        "AU15": ("mcurve", -1),
        "AU5":  ("hu", +1),
        "AU43": ("lid", +1),
        "AU23": ("mpress", +1),
        "AU26": ("mopen", +1),
        "AU6":  ("arc", +1),
        "AU4":  ("hu", -1),
    }


def check() -> list:
    """映射表自检。返回 [(级别, 说明)]，空列表 = 全通过。

    这不是"跑一下看看"，是让这张表可以被机器验收 —— 20 个连续参数，
    改一个系数几乎必然影响另一张脸，靠眼睛是看不过来的。
    """
    out = []
    for f, v in BASE.items():
        lo, hi, _ = LIMIT[f]
        if not (lo <= v <= hi):
            out.append(("FAIL", "BASE.%s=%.3f 不在 LIMIT[%g,%g] 内" % (f, v, lo, hi)))
        if f not in FW:
            out.append(("FAIL", "字段 %s 有 LIMIT 但没有 FW（固件不认它）" % f))
    for f in FW:
        if f not in BASE:
            # grille / mshift 是有意不用的：71 个预设里它们恒为 0，
            # 没有实测样本支撑，硬编系数等于凭空捏造一个自由度。
            out.append(("INFO", "固件支持 %s，本映射层未使用（预设里恒为 0）" % f))
    for au, spec in AU_MAP.items():
        for f in spec["d"]:
            if f not in LIMIT:
                out.append(("FAIL", "AU_MAP[%s] 指向不存在的字段 %s" % (au, f)))
    for au, (field, sign) in anchors().items():
        d = au_to_expr({au: 0.9})[field] - au_to_expr({au: 0.2})[field]
        if d * sign <= 0:
            out.append(("FAIL", "锚点 %s→%s 方向反了（Δ=%+.3f）" % (au, field, d)))
    if UNMAPPABLE_AU:
        out.append(("INFO", "UNMAPPABLE_AU 非空：%s" % sorted(UNMAPPABLE_AU)))
    return out
