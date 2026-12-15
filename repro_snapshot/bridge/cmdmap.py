"""cmdmap — 命令面分层：哪些是运行期发的，哪些是验收注入的，哪些只是读数。

## 为什么要有这一层

固件现在有 50 多条命令分支，全在同一个 UDP 入口上。这在开发期是对的
（少一层封装，试一条新命令不用改三处），但它有一个后果：

    **生产线代码和验收脚本，用的是同一个口。**

于是「刚才那次行为是不是被注入污染的」只能靠人记。真出过事：关系档案那次，
`forget` 既是用户指令又是验收用来模拟"换板子"的手段，两个意图在设备侧完全一样，
结果第一次跑 verify_relation 就把真档案清了 —— 判别失败的根源不是代码写错，
是**两种意图共用一个命令，而谁都没说清自己是哪一种**。

所以分成三层：

| 层 | 谁发 | 会改变真实状态吗 | 例子 |
|---|---|---|---|
| `run` | 生产运行（对话主循环、关系握手、自主发起） | 会，但那是"它自己的行为" | `v:` `emo:` `body:` `padshock:` `rel:` |
| `inject` | **只有验收/演示** | 会，而且是**伪造**的：直接把状态改成"好像经历过" | `sim:` `pad:` `lon:` `bond:` `bootnow:` |
| `probe` | **只有诊断** | 不会（或只是为了读而临时开一下） | `vstat` `facedump` `recap` `bench:` |

分层的判据是**「谁会发」**，不是「会不会改状态」：`q` 和 `whoami` 都只读，
但生产真的会发（取遥测 / 启动握手问名字），所以归 `run`。反过来 `inject`
的定义也不是"会改状态"，而是"**伪造一段它没经历过的状态**"—— 这是为什么
`name:`（改自己的身份）在 `run`，而 `bond:`（假装跟你很熟）在 `inject`。

一条硬规则：**`run` 层代码不许发 `inject` 命令。**
不是风格问题 —— 一条 `lon:` 发出去，它就会"记得"自己被冷落过一晚；
这种脏状态会写进 NVS、被 recap 如实上报、并在下一次开机选择表情时生效。
换句话说，注入漏进生产，就是让一台机器产生**它没经历过的记忆**。

## 这张表怎么维护

不手抄命令清单。`audit()` 每次现场读 `mindchan.ino`，把 `strncmp(buf, "…")` /
`strcmp(buf, "…")` 的字面量抽出来，跟本表对账：

- 固件里有、表里没有 → `unclassified`：**新命令没归类**，必须补；
- 表里有、固件里没有 → `ghost`：命令被删了/拼错了，表在骗人；
- 表里两层登记不一致 → 结构性错误。

这样固件加一条命令时，验收会红，而不是悄悄多出一个谁也不知道归哪层的口子。
"""
from __future__ import annotations

import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
FW = os.path.join(os.path.dirname(HERE), "mindchan", "mindchan.ino")

RUN, INJECT, PROBE = "run", "inject", "probe"
LAYERS = (RUN, INJECT, PROBE)

LAYER_ZH = {RUN: "运行期", INJECT: "验收注入", PROBE: "诊断读数"}

# ── 分类表 ────────────────────────────────────────────────────────────
# 键是**归并后的词干**：`barge on` / `barge off` / `vol ` / `vol:` /
# `micstream on|off` / `micstream:1|0` 都归到同一个词干，因为它们在固件里
# 就是同一个 if 分支的两种写法。归并规则写在 `_stem()` 里，别在这里手写别名。
#
# 每条都必须有 note，说明"它到底改什么"。没有 note 的分类等于没分类 ——
# 三个月后没人知道当初为什么把它放在这一层。
TABLE = {
    # ───── run：生产运行真的会发 ─────
    "q":         (RUN, "读遥测（主循环每轮的起点）"),
    "v":         (RUN, "25Hz 口型包络，说话时逐帧发"),
    "cue":       (RUN, "非言语发声编排（叹气/抽气/嗯）"),
    "say":       (RUN, "开始说一句话。两种写法：say:<ms> 只开话轮（脸交给状态层，新）；"
                       "say:<emo>:<ms> 兼容老链路，顺带点名一张脸"),
    "int":       (RUN, "L2 语义意图：act→抬一个标量（不点名脸）/ face→表演强指定（占 perform 槽）"),
    "voc":       (RUN, "合成一声非言语音"),
    "vocvol":    (RUN, "非言语音的增益"),
    "listen":    (RUN, "进入聆听（注视、抬眼皮、前倾）"),
    "called":    (RUN, "被叫名字（S6）：社交账本里唯一由语音记的一笔，不伪造状态"),
    "end":       (RUN, "结束话轮，回到 idle"),
    "emo":       (RUN, "点名一张表情，带保持时长"),
    "face":      (RUN, "连续脸参数（FACS 落点）"),
    "faceoff":   (RUN, "把脸交回自动节律"),
    "body":      (RUN, "身体自由度（呼吸/俯仰/微颤/注视/灯）"),
    "bodyoff":   (RUN, "把身体交回自动节律"),
    "nod":       (RUN, "点头（真做，不是比喻）"),
    "shake":     (RUN, "摇头"),
    "barge":     (RUN, "打断状态机开关"),
    "bargein":   (RUN, "打断事件上报（设备→主机）"),
    "duck":      (RUN, "临时压低喇叭（说话时给人让路）"),
    "vol":       (RUN, "喇叭音量"),
    "spkon":     (RUN, "喇叭开"),
    "spkoff":    (RUN, "喇叭关"),
    "mute":      (RUN, "麦克风静音 / 取消静音"),
    "rel":       (RUN, "关系整包握手（S2：一条命令交回六个数）"),
    "padshock":  (RUN, "增量情绪冲击（S1：只加、不设、不碰别的）"),
    "forget":    (RUN, "忘掉（真清 NVS；用户指令，不是读数；名字随后写回）"),
    "name":      (RUN, "给它改名并写进 NVS（S6：改的是它自己的身份，真实写入，不伪造经历）"),
    "whoami":    (RUN, "自报名字 + NVS 是否真存了；**启动握手会问一次**，把 ASR 判据切过去（只读，和 q 同类）"),
    "auto":      (RUN, "表情交回自动"),
    "resume":    (RUN, "恢复被 duck/shutup 压住的状态"),
    "shutup":    (RUN, "立刻停止说话"),
    "tcfg":      (RUN, "触摸去抖：读回或设置（用户可当场调）"),
    "perk":      (RUN, "抬头脉冲：生产用它'独自待着时抬一下头'，验收用它绕开耳朵单验舵机"
                       "—— 两者都是真实动作，不伪造任何状态，所以不在注入层"),
    "reboot":    (RUN, "重启（运维动作：真实发生，不伪造状态；verify_relation 靠它测重启）"),
    "micinit":   (RUN, "在线重刷 ES7210 寄存器表（与 reboot 同类的运维恢复动作："
                       "真实写硬件、不伪造经历；真断电后配置丢了不必重烧）"),

    # ───── inject：只有验收/演示会发，生产绝不许 ─────
    "sim":       (INJECT, "伪造输入事件（触摸/人脸面积突变），演示与验收用"),
    "pad":       (INJECT, "直接设定 PAD 绝对值（会清 moodBias 与表情覆盖）"),
    "lon":       (INJECT, "改写孤独感（伪造'被冷落了一晚'）"),
    "mbp":       (INJECT, "改写心情偏置 P"),
    "bond":      (INJECT, "直接设熟悉度（绕过真实的相处累积）"),
    "sess":      (INJECT, "直接设见面次数"),
    "bootnow":   (INJECT, "立刻执行一次开场，可注入'隔了多久'（演示用）"),
    "rst":       (INJECT, "回到出厂心态（验收前清基线）"),

    # ───── probe：只读 / 诊断，生产不发 ─────
    "vstat":     (PROBE, "音频通道统计（欠载/丢包/入环）"),
    "audinfo":   (PROBE, "音频硬件信息"),
    "eardump":   (PROBE, "下一段采集的 8 个子块 rms 原样回传"),
    "bodydump":  (PROBE, "当前身体自由度实际值"),
    "facedump":  (PROBE, "当前脸的每个字段实际值"),
    "recap":     (PROBE, "让它自报'我记得什么'（握手要对账的就是这几个数）"),
    "bench":     (PROBE, "绕过闸门连画 N 毫秒，量真实渲染吞吐"),
    "spkrate":   (PROBE, "喇叭采样率：问一句、报实际（改不了，双工定死）"),
    "recstride": (PROBE, "强制录音通道步长（诊断）"),
    "vocprobe":  (PROBE, "声学自检：放一声并同时录，回传两条包络"),
    "micstream": (PROBE, "把麦克风 PCM 推到主机（标定/探针用，生产不开）"),
    "micdiag":   (PROBE, "独占读 200ms 立体声，报非零样本/rms/peak/ES7210 读回值"
                         "（为了读临时切一下 tap，不改状态；全零假流的取证口）"),
    "micmag":    (PROBE, "只回一条'固定由双工通道管'——**历史遗留空操作**"),
    "eargate":   (PROBE, "关掉自听门（诊断：拿喇叭当声源验听觉）"),
    "bootplan":  (PROBE, "只算一次开机计划并回报，不改状态"),
    "sv":        (PROBE, "手动把某个标量压到指定值（压测期其余标量清零）—— 走的是和自动链路"
                         "同一条 emoSelect 路径，所以验的是选择层，不是开了一个显示后门"),
    "emodbg":    (PROBE, "标量遥测开关（emo_sv / body_sv；默认关，24 个浮点每秒一次会挤占上行）"),
}

# 生产运行时会加载的模块。它们只能发 run 层命令。
# verify_* / *_probe / calibrate / selftest 是工具，不受这条约束。
RUNTIME_FILES = (
    "host/voice_loop.py",
    "host/decide.py",
    "host/presence.py",
    "host/anticipate.py",
    "bridge/mindos.py",
    "bridge/relation.py",
    "bridge/episode.py",
    "bridge/body.py",
    "bridge/facs.py",
    "bridge/intent.py",
)

# 调用形态：cmd("x") / send("x") / sendto(..., "x") / sendall("x")，允许 f-string 前缀
CALL_RE = re.compile(r'\b(?:cmd|send|sendto|sendall)\(\s*f?["\']([^"\']*)')
LIT_RE = re.compile(r'(?:strncmp|strcmp)\(\s*buf\s*,\s*"([^"]*)"')


def _stem(lit):
    """固件字面量 → 词干。

    `barge off` / `barge on` → barge；`vol ` / `vol:` → vol；
    `micstream:1` → micstream；`unmute` → mute（固件里这两条在同一个 if 里）。
    规则只有这几条，写在这里免得每个别名各写一遍。
    """
    s = lit.strip()
    if s.startswith("micstream"):
        return "micstream"
    if s == "unmute":
        return "mute"
    s = s.split(":", 1)[0]
    s = s.split(" ", 1)[0]
    return s


# 单字符命令：`if (buf[0] == 'q')`。只认**条件式**的写法 ——
# `bool on = (buf[0] == 'm')` 是分支内部在判 on/off，不是一条新命令（mute 那条）。
ONE_RE = re.compile(r"if\s*\(\s*buf\[0\]\s*==\s*'([^'])'")


def firmware_stems(path=FW):
    """现场读固件，抽出所有命令词干。读不到就返回空集（调用方据此跳过）。"""
    try:
        with open(path, "r", encoding="utf-8") as f:
            src = f.read()
    except OSError:
        return set()
    out = set()
    for lit in LIT_RE.findall(src):
        s = _stem(lit)
        if s:
            out.add(s)
    for ch in ONE_RE.findall(src):
        out.add(ch)
    return out


def audit(path=FW, runtime_files=RUNTIME_FILES, root=None):
    """对账：固件 vs 表 vs 生产代码。返回结构化结果。"""
    root = root or os.path.dirname(HERE)
    fw = firmware_stems(path)
    table = set(TABLE)
    res = {
        "firmware": len(fw),
        "table": len(table),
        "unclassified": sorted(fw - table),      # 固件有、表里没有
        "ghost": sorted(table - fw),             # 表里有、固件没有
        "violations": [],                        # 生产代码发了 inject
        "dynamic": [],                          # 拼出来的命令（无法静态判定）
        "files_scanned": 0,
    }
    for rel in runtime_files:
        fp = os.path.join(root, rel)
        try:
            lines = open(fp, "r", encoding="utf-8").read().splitlines()
        except OSError:
            continue
        res["files_scanned"] += 1
        for i, line in enumerate(lines, 1):
            stripped = line.lstrip()
            if stripped.startswith("#"):         # 注释里的命令不算调用
                continue
            for lit in CALL_RE.findall(line):
                if not lit:
                    continue
                # 先看**冒号之前**能不能认出词干：`say:%s:%d` 的 stem 是 say，
                # 参数是动态的不影响分层判断。只有连词干都是拼出来的
                # （如 f"{k}:1"）才算"无法静态判定"，那种要人看。
                head = re.split(r"[:{% ]", lit, 1)[0]
                stem = _stem(head) if head else ""
                if stem not in TABLE:
                    res["dynamic"].append((rel, i, lit[:40]))
                    continue
                if TABLE[stem][0] == INJECT:
                    res["violations"].append((rel, i, stem, lit[:40]))
    return res


def check(path=FW):
    """给验收用的判据。返回 [(级别, 说明)]，空列表 = 全通过。"""
    r = audit(path)
    out = []
    if r["firmware"] == 0:
        return [("FAIL", "读不到固件 %s —— 命令面无法对账" % path)]
    for s in r["unclassified"]:
        out.append(("FAIL", "固件有命令 `%s`，表里没分类（新命令必须归层）" % s))
    for s in r["ghost"]:
        out.append(("FAIL", "表里登记了 `%s`，固件里没有（命令删了还是拼错了）" % s))
    for rel, ln, stem, lit in r["violations"]:
        out.append(("FAIL", "%s:%d 生产代码发了注入命令 `%s`（%s）"
                    % (rel, ln, stem, TABLE[stem][1])))
    for layer in LAYERS:
        if not any(v[0] == layer for v in TABLE.values()):
            out.append(("FAIL", "`%s` 层一条命令都没有 —— 分层退化了" % layer))
    for k, (layer, note) in TABLE.items():
        if layer not in LAYERS:
            out.append(("FAIL", "%s 的层 `%s` 不认识" % (k, layer)))
        if not note.strip():
            out.append(("FAIL", "%s 没有说明它改什么" % k))
    return out


def table_text(path=FW):
    """三栏表（给人看）。按层分组，同层内按字母序。"""
    fw = firmware_stems(path)
    lines = []
    for layer in (RUN, INJECT, PROBE):
        rows = sorted((k, v[1]) for k, v in TABLE.items() if v[0] == layer)
        lines.append("── %s（%s）：%d 条 %s" % (
            LAYER_ZH[layer], layer, len(rows),
            "—— 生产运行会发" if layer == RUN else
            "—— 只有验收/演示会发，生产绝不许" if layer == INJECT else
            "—— 只读/诊断，生产不发"))
        for k, note in rows:
            mark = "" if k in fw else "  ⚠固件里没有"
            lines.append("   %-11s %s%s" % (k, note, mark))
        lines.append("")
    lines.append("固件分支 %d 条 · 表内 %d 条 · 未归类 %d"
                 % (len(fw), len(TABLE), len(fw - set(TABLE))))
    return "\n".join(lines)


if __name__ == "__main__":
    import sys
    print(table_text())
    bad = check()
    print()
    if bad:
        for lvl, msg in bad:
            print("%s %s" % (lvl, msg))
        sys.exit(1)
    print("对账通过：固件每条命令都归了层，生产代码没有发注入命令。")
