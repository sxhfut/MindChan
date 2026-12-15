#!/usr/bin/env python3
"""心智基座驱动层：把 MindOS 的契约接到这台机器上。

它不是"又一个桥接脚本"，而是把三件**已经有契约**的东西串成一条链：

    MindOS VerbalRealismModule (VRM)   书面语 → 带副语言标签的口语
    MindOS NonverbalExpressionModule (NEM)   PAD → FACS + 时序对齐的肢体动作
    MindOS embodied 契约 (MindState / PADVector / ActionCommand)
        ↓  本文件（facs.py / body.py 负责落到设备真实自由度）
    设备 face: 连续脸参数 / body: 身体通道 / nod: shake: / say: / v:

为什么要用 vendored 的真代码而不是自己重写
------------------------------------------
「基座驱动」如果只是把 PAD 除以几再乘个系数，那叫什么基座。
VRM 里那句 `p_hesitation = 0.1 + cognitive_load*0.3 + (1-confidence)*0.25 + ...`
是**心智状态决定说话方式**的可执行形态；NEM 里 `AU6 + arc` 是**微笑要用眼睛才算真的**。
这些公式是有立场的，抄过来比自己另编一套强，而且它们会随 MindOS 演进。
所以 `bridge/vendor/mindos/embodied/` 是原样拷贝，不改一行。见该目录 README。

本文件**唯一**新增的东西，是三件基座没有、而这台机器必须有的：

1. **MindState 从哪来。** 基座要 `cognitive_load / confidence / intimacy /
   social_anxiety`，但没人告诉你这些数从哪测。这里用一个可审计的映射从设备
   遥测（`bond / lon / energy / gap`）和这一句话本身推出来，每条都写了依据。
   这不是"调参"，是"定义"——写下来就能被人反驳，改起来也有据。

2. **时间轴以真实音频为准。** NEM 给的时序是「按中文字数估 200ms/字」，
   而我们真的在放一段音频。所以：停顿用**包络里的零段**定位（真的没声音、
   嘴真的在闭着），动作挂在停顿起点；开场动作挂在 t=0。估出来的时间只用来
   排"句中"那些动作。这样脸上发生的事和耳朵听到的事是同一件事。

3. **脸只有一条通路。** NEM 既给 FACS 又给 `lip_press` 这类面部动作，两条都
   去改脸就会打架。所以面部动作先折成合成 AU（body.FACIAL_ACTION_AU），
   和 NEM 的 AU 合并成一次 `face:`。一次说话只下发 1~2 个脸包 ——
   这条链路只有 27 包/秒的预算，25Hz 的嘴型包络已经吃掉大头了。
"""
from __future__ import annotations

import math
import re
import threading
import time
from dataclasses import dataclass, field

try:
    from . import body as body_mod
    from . import episode as ep_mod
    from . import facs as facs_mod
    from .vendor.mindos.embodied.nonverbal_expression import (
        MultimodalInstruction, NonverbalExpressionModule, PADVector)
    from .vendor.mindos.embodied.verbal_realism import MindState, VerbalRealismModule
except ImportError:                        # 直接 python3 bridge/mindos.py 时
    import os
    import sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from bridge import body as body_mod
    from bridge import episode as ep_mod
    from bridge import facs as facs_mod
    from bridge.vendor.mindos.embodied.nonverbal_expression import (
        MultimodalInstruction, NonverbalExpressionModule, PADVector)
    from bridge.vendor.mindos.embodied.verbal_realism import MindState, VerbalRealismModule


# ═══════════════════════════════════════════════════════════════ 标定
# 实测：这台机器静息时 `a` 就在 0.02~0.08（连采 10 次，无人无事件）。
# 所以静息锚点取 0.09 —— 空档的上沿，不是中位。原因是 NEM 的情绪判据把
# arousal=0 当作分界（悲伤要 <0、喜悦要 >0.1），如果锚在中位 0.05，
# 静息读数会在 ±0.06 之间随机跳动，同一台机器同一时刻一会儿算悲伤一会儿算中性。
# 锚在上沿则单调：静息一律略负，一有互动就转正。**标定要量，不要猜。**
A_REST = 0.09
A_SPAN = 2.0            # 每 0.5 个设备单位换 1.0 个 PAD 单位（a=0.55 → arousal≈0.92）

# 设备的 `d`（支配度）恒为 0 —— 固件里它只有衰减没有驱动源。而 NEM 有五种情绪
# 靠 d 区分（恐惧 d<-0.2、愤怒 d>0、轻蔑 d>0.4、厌恶 d>0.1），d 恒零就等于
# 「它这辈子不会生气，也不会怕」。所以这里给 d 一个**可审计的来源**：
#   熟（bond）→ 有底气；被冷落（lon）→ 怯；凑近（apr）→ 主动；回避（av）→ 退。
# 数值不是调出来的，是"哪一项该往哪个方向推"定下来之后取的量级。
D_BOND, D_LON, D_APR, D_AV = 0.45, -0.55, 0.25, -0.18

# PAD 收敛时间常数。1.8s：比一次呼吸慢、比一轮对话快。
TAU_PAD = 1.8

# 冲击的「回显时延」：发出 `padshock` 之后，隔这么久再读到的遥测快照**一定**已经
# 包含它（LAN 单程 <5ms + 设备主循环 ~10ms，取 150ms 是留足）。
#
# 为什么不用「过期时间」而用「回显」：第一版按 0.6s 定时退休，实测出现双重计数 ——
# 设备已经吃下这一击回了 -0.17，而本地 pending 还挂着 -0.32，于是读到 -0.49，
# 脸比身体低了一整个档。时间窗猜不准"设备到底处理完了没有"，
# 而"我读到的那帧快照比这条命令新吗"是个能判的问题。
SHOCK_ECHO = 0.15

# 一句话值多少愉悦分量。负性词按次累加、正性词减半权、两头都夹住。
# 上一版的正性词表里有裸的「好」，而「好像 / 好吧 / 你好」全是垫话 ——
# 以前它只推 `tp` 且下一轮就被 `observe` 抹掉，所以没人发现；
# 一旦这个分量真的会落到身体上并停留几分钟，一个垫话就能换来一整个下午的好心情。
# 所以正性词表只留**明确的**好消息，且要求两字以上。
NEG_CUES = ("不行", "不对", "错了", "崩", "挂了", "烦", "好累", "太难", "来不及",
            "失败", "算了", "没用", "糟", "搞不定")
POS_CUES = ("谢谢", "太好了", "终于", "成了", "跑通", "通过", "顺利", "厉害", "棒")

# 表情 → 这个表情**应该**对应的 p。`on_reply` 用它做比例控制的目标。
EMOTION_P = {"delighted": 0.34, "happy": 0.30, "content": 0.16, "grateful": 0.20,
             "amused": 0.24, "curious": 0.10, "thinking": 0.0, "calm": 0.02,
             "relieved": 0.18, "impressed": 0.14, "determined": 0.06,
             "disappointed": -0.26, "tired": -0.14, "anxious": -0.20,
             "regretful": -0.22, "confused": -0.06, "lonely": -0.28, "shy": -0.06}


@dataclass
class Shock:
    """一句话值多少情绪**分量**。

    为什么是分量不是绝对值：设备那边已经是 τ=150s 的一阶动力学，主机再积一次
    就成了两个积分器串联 —— 同一句话算两遍、两个衰减速率，之后 p 的漂移
    谁也归不了因。所以主机只回答「加多少」，积分交给身体。

    `why` 不是装饰：验收失败时唯一能看的就是「它到底为什么变了」。
    """
    dp: float = 0.0
    da: float = 0.0
    why: str = ""

    def is_zero(self) -> bool:
        return abs(self.dp) < 5e-4 and abs(self.da) < 5e-4

    def cmd(self) -> str:
        return "padshock:%.3f,%.3f" % (self.dp, self.da)

    def __str__(self) -> str:
        return "%s p%+.3f a%+.3f" % (self.why or "中性", self.dp, self.da)


# 人格常数。这台机器是"话不多、不太外向、有点较真"的科研搭子。
# 换人格就改这里，VRM/NEM 会自己跟着变（它们真的读这些数）。
OCEAN = {"extraversion": 0.42, "conscientiousness": 0.72,
         "agreeableness": 0.62, "neuroticism": 0.38, "openness": 0.66}

RE_PAUSE = re.compile(r"\[pause:(\d+)ms\]")
RE_TAG_ANY = re.compile(r"\[pause:\d+ms\]|\[\[slnc \d+\]\]")


def to_say(text: str) -> str:
    """口语文本 → 给 `say` 的文本。`[pause:500ms]` 换成真的静音。

    macOS 的 `say` 支持 `[[slnc N]]`（毫秒静音），插在文本里就是真停顿：
    音频里那是真的 0，包络里也是真的 0，嘴会真的闭上。
    用分段合成再拼也能做到，但那样口型包络要自己拼、还可能拼出咔哒声；
    让它自己吐静音更干净。
    """
    return RE_PAUSE.sub(lambda m: "[[slnc %s]]" % m.group(1), text)


def display_text(text: str) -> str:
    """给人看/给日志的版本：把停顿标签拿掉，别把 `[pause:500ms]` 印在屏幕上。"""
    return re.sub(r"\s{2,}", " ", RE_TAG_ANY.sub("", text)).strip()


def _clamp(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)


# ═══════════════════════════════════════════════════════════ 心智状态
class MindStateBuilder:
    """设备遥测 + 这一句话 → MindState / PADVector。

    「它现在什么心情」不能每轮重设：那样它就是个变色龙，你说的每句话都把它
    清零。PAD 是一阶收敛，每轮只**推**一下，不覆盖。

    **p / a 的真值在设备上**（给了 `sink` 之后）。主机只回答"这句话值多少分量"，
    把增量用 `padshock:` 注入设备、再从遥测读回来渲染。这条分工是 S1 才立起来的：
    在那之前 `on_user()` 只推 `tp`，而 `tp` 下一轮就被 `observe()` 覆盖成设备值 ——
    也就是说"用户说了句难听话"这件事，从来没有到达过身体。见 docs/interaction-arch.md 附八。

    `d` 仍然是主机算的：设备那一维恒为 0（固件里它只有衰减没有驱动源），
    交给设备就等于「它这辈子不会生气也不会怕」。

    每个维度的来源都写在 `derive()` 里，改之前先看那句注释 ——
    这些数最后会变成"它说话犹不犹豫"，随手改一个会让它突然结巴或突然油滑。
    """

    def __init__(self, pad=(0.0, A_REST, 0.0), tau=TAU_PAD, sink=None,
                 echo_s=SHOCK_ECHO, appraiser=None):
        self.p, self.a, self.d = pad
        self.tp, self.ta, self.td = pad          # 目标
        self.tau = tau
        self.t_last = time.monotonic()
        self.tel = {}                             # 最近一次遥测
        self.bond = 0.0
        self.lon = 0.0
        self.ses = 1
        self.energy = 1.0
        self._seeded = False
        self._last_user = ""
        self._apr = 0.0
        self._av = 0.0
        # 语义评价：给了就用模型（bridge/appraisal.py），没给就只有词表。
        # 词表从此是**兜底**而不是主判据 —— 见 on_user 的注释。
        self.appraiser = appraiser
        self.last_src = ""                        # llm / lexicon —— 这一轮到底谁判的
        # sink(cmd_str) —— 给了它就等于「有设备」：设备 p 是唯一真值，
        # 主机只往里注入冲击、再读回来渲染（见 `_sync`）。没给就是「没设备」，
        # 主机自己当身体，退回本地积分。这两条路的差别不是省事，是**谁是真值**。
        self.sink = sink
        self.echo_s = echo_s
        self._dev_p = pad[0]                      # 最近一次遥测的原始 p
        self._dev_a = pad[1]
        self._pending = []                        # [(发出时刻, dp, da)] 说了但还没读回来
        # 两个线程都在动这个状态：`run_dialog` 在说话循环里，`Initiative` 在
        # 「它自己开口」的线程里。`_pending` 是 list（append 与重建不是原子的），
        # 不用锁的话最坏会丢一条冲击 —— 而"情绪没送到身体上"正是 S1 要修的那件事。
        self._lock = threading.RLock()
        self.last_shock = None                    # 最近一次冲击，给日志和验收看
        self.last_err = None

    # -- 观测 ------------------------------------------------------
    def observe(self, state: dict):
        """拉一次设备遥测。字段名对应 `mindchan.ino` 的 buildState。

        读不到就保持上一次的值 —— 编一个假状态比没有状态更坏：
        模型会认真照着它演，而我们以为那是真的。

        **第一次**取数直接对齐（seed），之后才是"往目标收敛"。
        否则开机头几轮它总是从 (0, 0.3, 0) 慢慢爬向设备真实心情 ——
        而那几轮正是人第一眼看到的。
        """
        if not state:
            return
        self.tel = state
        p = _clamp(float(state.get("p", self.p)), -1, 1)
        a = _clamp(float(state.get("a", self.a)), 0, 1)
        d = _clamp(float(state.get("d", self.d)), -1, 1)
        if "bond" in state: self.bond = _clamp(float(state["bond"]), 0, 1)
        if "lon" in state: self.lon = _clamp(float(state["lon"]), 0, 1)
        if "ses" in state: self.ses = int(state.get("ses") or 1)
        if "e" in state: self.energy = _clamp(float(state["e"]), 0, 1)
        self._apr = _clamp(float(state.get("apr", 0)), 0, 1)
        self._av = _clamp(float(state.get("av", 0)), 0, 1)
        self._dev_p, self._dev_a = p, a
        # 支配度：设备给 0 就自己推（见文件头 D_* 那段），给了非零值就信设备
        d_dev = d
        d = d_dev if abs(d_dev) > 0.02 else _clamp(
            D_BOND * self.bond + D_LON * self.lon + D_APR * self._apr + D_AV * self._av,
            -1, 1)
        if not self._seeded:
            self.p, self.a, self.d = p, a, d
            self.tp, self.ta, self.td = p, a, d
            self._pending.clear()                 # 重对齐了，在途的就不用再顶着了
            self._seeded = True
            self.t_last = time.monotonic()
            return
        self.tp, self.ta, self.td = p, a, d
        self._retire()
        self._sync()

    # -- 结算 ------------------------------------------------------
    def _sync(self):
        """把 p/a 重算成「设备读数 + 已发出、遥测还没体现的冲击」。

        **这不是积分。** 积分在设备里（固件 `baseP` 那一阶动力学，τ≈150s）。
        主机在这里再积一次，同一句话就被算两遍、还带两个衰减率，
        于是 p 的每一次漂移都再也归不了因 —— 而"它为什么变成这样"
        正是这套东西唯一的验收点。

        所以有设备时主机只做加法；没有设备（sink 为空）时才退回积分。
        """
        if self.sink is None:
            return
        with self._lock:
            dp = sum(x[1] for x in self._pending)
            da = sum(x[2] for x in self._pending)
        self.p = _clamp(self._dev_p + dp, -1, 1)
        self.a = _clamp(self._dev_a + da, 0, 1)
        self.tp, self.ta = self.p, self.a

    def _retire(self):
        """把「已经能读回来」的冲击从 pending 里划掉。

        条件是**读到一帧足够新的遥测**，不是定时器到期。定时器的版本实测会
        双重计数：设备已经吃下 -0.32 回了 -0.17，本地还挂着 -0.32，读到 -0.49 ——
        脸比身体低整整一档，而这正是最难看的那种错（"它凭什么这么丧"）。
        """
        if not self._pending:
            return
        now = time.monotonic()
        with self._lock:
            self._pending = [x for x in self._pending if now - x[0] < self.echo_s]

    def _shock(self, sh: Shock) -> Shock:
        """记下并（有设备时）发出这一击。

        零冲击不发 —— 每轮往 27 包/秒的预算里塞一条 `padshock:0.000,0.000`
        不但浪费，还会让串口日志里全是噪声，真出事时看不出哪一条是真的。
        """
        if sh is None or sh.is_zero():
            return sh or Shock()
        self.last_shock = sh
        if self.sink is None:
            # 没设备：主机自己就是身体，推目标、让 step 去收敛（旧行为，别改）
            self.tp = _clamp(self.tp + sh.dp, -1, 1)
            self.ta = _clamp(self.ta + sh.da, 0, 1)
            return sh
        with self._lock:
            self._pending.append((time.monotonic(), sh.dp, sh.da))
        try:
            self.sink(sh.cmd())
        except Exception as e:                    # 网断了也得能继续说话
            self.last_err = e
        self._sync()
        return sh

    # -- 冲击 ------------------------------------------------------
    def on_user(self, text: str) -> Shock:
        """用户这句话值多少情绪分量。返回冲击，**不再直接改目标**。

        ## 两条路：模型优先，词表兜底（S9，2026-11-12）

        以前只有词表，注释还写着「4B 都做不好的事，用规则反而稳定可解释」。
        那句话在 S1 之后就不成立了：S1 把这个增量真的送到了身体上，于是它的
        **质量**第一次被看见 —— 「那个假设可能站不住」一个负性词都没有，词表
        给 0，它毫无反应；「谢谢」词表给 +0.12，而客套话天天出现，那是把它养成
        一个廉价乐观的机器。反讽、否定、条件句、自我否定，词表全抓不到。
        这不是调词表能修的 —— 问题在语境里，而词表是字面匹配。

        所以现在先问本地 4B（`bridge/appraisal.py`：只出增量、夹 ±0.20、
        必须给理由），超时/连不上/不合 schema 才退回词表。
        `last_src` 记下这一轮是谁判的 —— 分不清来源，验收就只能靠猜。
        """
        t = text or ""
        if self.appraiser is not None:
            try:
                # ctx 给**上一句**：解指代和反讽要用，但不能把当前这句塞进去。
                # `_last_user` 由 set_context() 在本轮结束后更新，所以此刻正是上一句。
                ap = self.appraiser(t, ctx=self._last_user or None)
            except Exception as e:            # 评价是副产物，绝不能弄断一轮对话
                self.last_err = e
                ap = None
            if ap is not None:
                self.last_src = ap.src
                why = ap.why or "模型判断"
                if ap.ms:
                    why = "%s·%dms" % (why, ap.ms)
                return self._shock(Shock(ap.dp, ap.da, why))
            self.last_src = "lexicon"
        else:
            self.last_src = "lexicon"

        neg = sum(t.count(k) for k in NEG_CUES)
        pos = sum(t.count(k) for k in POS_CUES)
        dp = _clamp(-0.13 * neg + 0.12 * pos, -0.32, 0.22)
        da = _clamp(0.08 * neg + 0.04 * pos, 0.0, 0.20)
        why = []
        if neg:
            why.append("负性词×%d" % neg)
        if pos:
            why.append("正性词×%d" % pos)
        if t.rstrip().endswith(("？", "?")):
            dp = _clamp(dp - 0.025, -1, 1)
            da = _clamp(da + 0.04, 0, 1)
            why.append("问句")
        return self._shock(Shock(dp, da, "词表·" + "、".join(why) if why else "词表·无命中"))

    def on_reply(self, text: str, emo: str = "") -> Shock:
        """它自己说完这句之后，内心要不要朝表情靠一点。

        情绪不必和表情一致，但相悖太多下一轮就会自相矛盾。
        改成**比例控制 + 死区**，因为原来是「每轮 tp += pmap[emo]*0.5」：
        以前 tp 每轮被 observe 抹掉，所以看不出问题；一旦这个分量真的会
        落到身体上，那就是个棘轮 —— 连着十轮 happy 会把 p 顶到 +1 下不来，
        而它其实一直很正常。「内心与表情相悖」才是要修的，不是「内心不够 happy」。
        """
        target = EMOTION_P.get(emo, 0.0)
        gap = target - self.p
        if abs(gap) <= 0.10:                      # 死区：差得不多就别动它
            return Shock()
        dp = _clamp(0.28 * gap, -0.10, 0.10)
        return self._shock(Shock(dp, 0.0, "表情 %s 缺口 %+.2f" % (emo, gap)))

    # -- 收敛 ------------------------------------------------------
    def step(self, dt=None):
        dt = dt if dt is not None else max(1e-3, time.monotonic() - self.t_last)
        self.t_last = time.monotonic()
        k = 1.0 - math.exp(-dt / self.tau)
        if self.sink is not None:
            # p/a 归设备管，这里只结算"发出去了但遥测还没体现"的那一段
            self._sync()
        else:
            self.p += (self.tp - self.p) * k
            self.a += (self.ta - self.a) * k
        self.d += (self.td - self.d) * k

    # -- 输出 ------------------------------------------------------
    def pad(self) -> PADVector:
        # 取状态前先推进一步：这套 PAD 是**连续**的，不是每轮重设。
        # 不调 step 就会一直读到初始值（0, A_REST, 0），于是"它现在什么心情"
        # 永远等于"刚开机"，而脸上照样有表情 —— 那种错最难看出来。
        self.step()
        return PADVector(valence=round(self.p, 3),
                         arousal=round(_clamp((self.a - A_REST) * A_SPAN, -1, 1), 3),
                         dominance=round(self.d, 3))

    def mind_state(self) -> MindState:
        """推导 VRM 要的那四个认知/关系量。**每个都写了从哪来。**

        cognitive_load  「现在脑子有多满」
            · 用户这句话长、带多个待办/疑问 → 高
            · 设备电量低（energy<0.5）→ 略高（它自己也累）
            · 亲密度高 → 低一点（熟了不用费劲组织语言）
        confidence     「它有多确定自己说得对」
            · bond 高（熟）→ 高；loneliness 高（被冷落）→ 低（先怯一下）
            · 用户语气是问句 → 低
        intimacy       「我们多熟」= 设备的 bond（有 NVS，跨会话累积，不是我编的）
        social_anxiety 「怕说错」= 不熟 + 被冷落 + 用户刚在抱怨
        """
        self.step()
        last_user = getattr(self, "_last_user", "") or ""
        n_q = last_user.count("？") + last_user.count("?")
        n_todo = sum(last_user.count(k) for k in ep_mod.OPEN_CUES)
        length = len(last_user)

        load = 0.24 + 0.30 * min(1.0, length / 40.0) + 0.12 * min(2, n_todo)
        load += 0.16 * (1.0 - self.energy) - 0.14 * self.bond
        load = _clamp(load, 0.05, 0.95)

        conf = 0.52 + 0.34 * self.bond - 0.30 * self.lon - 0.16 * min(1, n_q)
        conf = _clamp(conf, 0.10, 0.95)

        anx = _clamp(0.55 * (1.0 - self.bond) + 0.45 * self.lon, 0.02, 0.92)

        return MindState(
            valence=round(self.p, 3),
            arousal=round(_clamp((self.a - A_REST) * A_SPAN, -1, 1), 3),
            dominance=round(self.d, 3),
            cognitive_load=round(load, 3),
            confidence=round(conf, 3),
            extraversion=OCEAN["extraversion"],
            conscientiousness=OCEAN["conscientiousness"],
            intimacy=round(self.bond, 3),
            social_anxiety=round(anx, 3),
        )

    def set_context(self, user_text: str):
        self._last_user = user_text or ""


class Personality:
    """NEM 要的 OCEAN，只要这几个属性名对得上（它是鸭子类型）。"""

    def __init__(self, **kw):
        d = dict(OCEAN)
        d.update(kw)
        self.extraversion = d["extraversion"]
        self.conscientiousness = d["conscientiousness"]
        self.agreeableness = d["agreeableness"]
        self.neuroticism = d["neuroticism"]
        self.openness = d["openness"]


# ═══════════════════════════════════════════════════════ 一轮的时间轴
@dataclass
class Beat:
    """时间轴上的一拍。at 单位毫秒，从开口那刻算起。"""
    at: int
    kind: str          # "face" | "body" | "cmd"
    payload: object
    why: str = ""


@dataclass
class Turn:
    """一次开口的完整计划。先算完再演，不边算边发 ——
    边算边发会在计算耗时里把时间轴拉歪，脸上的动作就落在错的地方。"""
    spoken: str = ""                  # 带停顿标签的口语文本（设备/日志看这个）
    plain: str = ""                   # 给人看/给 TTS 的干净文本
    say_text: str = ""                # 真正送进 `say` 的（含 [[slnc]]）
    behaviors: list = field(default_factory=list)
    probabilities: dict = field(default_factory=dict)
    expression: dict = field(default_factory=dict)   # 实际下发的 face 参数
    emotion: str = ""
    beats: list = field(default_factory=list)
    unexpressed: list = field(default_factory=list)
    notes: list = field(default_factory=list)
    dur_ms: int = 0
    pauses: list = field(default_factory=list)       # [(start_ms, end_ms)]


class Driver:
    """把「一句话 + 当前心智状态」算成一串 Beat。纯计算，不碰网络。

    分开的理由：纯函数才能被验证。`verify_embodied.py` 里大半检查都是
    「给定这个状态，它该产出什么」——如果这一步里嵌了 socket，就只能连设备测，
    那验收就变成了手工活。
    """

    def __init__(self, personality=None, seed=None, deterministic=False):
        self.nem = NonverbalExpressionModule(personality=personality or Personality())
        self.vrm = VerbalRealismModule()
        self._det = seed if deterministic else None
        if seed is not None:
            import random
            random.seed(seed)

    # -- 文本层 ----------------------------------------------------
    def verbalize(self, text: str, ms: MindState):
        """书面 → 口语。**两个边界必须自己补，vendored 模块不管：**

        ① 文本不以 。！？ 结尾时，`re.split(r'([。！？])')` 分出来的最后一段
           进不了循环 —— 整句话会被吞掉，返回空串。这不是猜测，是它的实现
           决定的：`for i in range(0, len(sentences)-1, 2)`。
           所以进来先补一个句号。
        ② 它会在句首加「嗯... 」「那个...」并在其后留一个空格，
           给 `say` 念成停顿刚好；但连在一起会变成「嗯... 我觉得」中间多一个空格，
           文本显示时要折掉。

        `deterministic=True` 时每次调用前重设随机种子 —— 验收要的是
        「同一个输入必定同一个输出」，而 NEM/VRM 内部都用了 `random`。
        现场跑的时候不要开，否则每句的动作都一样，像卡带。
        """
        if self._det is not None:
            import random
            random.seed(self._det)
        t = (text or "").strip()
        if not t:
            return {"spoken_text": "", "behaviors": [], "probabilities": {}}
        if not t.endswith(("。", "！", "？", ".", "!", "?")):
            t += "。"
        return self.vrm.process(t, ms)

    # -- 计划 ------------------------------------------------------
    def plan(self, reply_text: str, ms: MindState, pad: PADVector,
             dur_ms: int, pauses=()) -> Turn:
        """算出一轮的全部 Beat。

        dur_ms / pauses 来自**真实音频**（包络），不是估算：
        这里只负责把"什么时候做什么"排进去。
        """
        vr = self.verbalize(reply_text, ms)
        tn = Turn(
            spoken=vr["spoken_text"],
            plain=display_text(vr["spoken_text"]),
            say_text=to_say(vr["spoken_text"]),
            behaviors=list(vr["behaviors"]),
            probabilities=vr["probabilities"],
            dur_ms=int(dur_ms),
            pauses=list(pauses),
        )
        if not tn.spoken:
            return tn

        # 1) 表情：NEM 从 PAD 推 FACS，人格已在 NEM 内部调制过
        frame = self.nem.pad_to_facs(pad)
        tn.emotion = frame.label

        # 2) 肢体动作：开场动作（NEM 说"在开口说话前先展示情绪"）+ 副语言动作
        opening = self.nem.get_body_actions(pad)
        para = self.nem.get_paralanguage_actions(tn.behaviors)
        pa = body_mod.plan(opening + para, hold_ms=max(900, dur_ms))

        # 3) 面部动作折成合成 AU，和 NEM 的 AU 合并 —— 脸只走一条通路
        au = dict(frame.facs)
        for k, v in pa.au.items():
            au[k] = max(au.get(k, 0.0), v)
        expr = facs_mod.au_to_expr(au, (pad.valence, pad.arousal, pad.dominance))
        for k, v in pa.face.items():
            if k in expr:
                expr[k] = round(facs_mod._clamp(
                    expr[k] + v, *facs_mod.FW.get(k, (-1e9, 1e9))), 3)
        tn.expression = expr
        tn.unexpressed = list(pa.unexpressed)
        tn.notes = list(pa.notes)

        # 4) 排拍子
        #    脸：hold 覆盖整句话 +1.5s，中途不刷新 —— 27 包/秒的预算里，
        #        25Hz 的嘴型包络已经吃掉大头，脸每 400ms 刷一次会把缓冲顶满。
        #
        #    **中性就不发脸**。基座对"中性"没有意见（只有 AU45 眨眼），
        #    这时候设备自己按 PAD 连续推出来的那张脸，比我们硬盖一个 neutral 更像它。
        #    盖上去的后果是：明明它自己已经在微微上扬，被我们按平了 ——
        #    "基座驱动"反而让脸变穷。所以没意见时就闭嘴，把脸还给它。
        neutral_expr = facs_mod.au_to_expr({}, (pad.valence, pad.arousal, pad.dominance))
        if expr == neutral_expr:
            tn.notes.append(("face", "基座判为中性，脸交回设备自推"))
        else:
            hold_face = int(min(10000, max(1200, dur_ms + 1500)))
            tn.beats.append(Beat(0, "face", {"expr": expr, "hold": hold_face}, "开场表情"))

        #    身体：先说，后动。开口前 120ms 把姿态摆好，人才觉得"它是想了才说的"
        bp = body_mod.to_command(pa.params, hold_ms=max(900, min(6000, dur_ms + 400)))
        if bp:
            tn.beats.append(Beat(0, "body", bp, "姿态先到位"))
        for c in pa.cmds:
            tn.beats.append(Beat(120, "cmd", c, "头/身体动作"))

        #    副语言动作挂到**真实停顿**上：只有真的没声音的时候才移开视线，
        #    这才是"想一下"，不是"说着说着突然看别处"。
        #
        #    代价控制：这条链路只有 27 包/秒，25Hz 的嘴型包络吃掉大头，
        #    所以**整轮最多只加一个脸部换帧**（在第一个停顿上），
        #    而且它是"基础表情 + 停顿动作"的合并版，不是另一张脸 ——
        #    否则笑到一半会突然变成思考，中间没有过渡，像换了个头。
        slots = [int(s) for s, _ in tn.pauses][:3]
        pool = list(self.nem.PARALANGUAGE_ACTIONS.get("pause", []))
        mid_sent = False
        for i, s in enumerate(slots):
            if not pool:
                break
            act = pool[i % len(pool)]
            pp = body_mod.plan([act], hold_ms=700)
            cmd = body_mod.to_command(pp.params, hold_ms=700)
            if cmd:
                tn.beats.append(Beat(s + 40, "body", cmd, "停顿里换姿态：" + act.action_type))
            for c in pp.cmds:
                tn.beats.append(Beat(s + 40, "cmd", c, "停顿里点头：" + act.action_type))
            if not (pp.au or pp.face) or mid_sent:
                continue
            mid_sent = True
            # 合并：基础 AU 与停顿 AU 取大，脸部直接增量
            au_mid = dict(au)
            for k, v in pp.au.items():
                au_mid[k] = max(au_mid.get(k, 0.0), v)
            e2 = facs_mod.au_to_expr(au_mid, (pad.valence, pad.arousal, pad.dominance))
            for k, v in pp.face.items():
                if k in e2:
                    e2[k] = round(facs_mod._clamp(
                        e2[k] + v, *facs_mod.FW.get(k, (-1e9, 1e9))), 3)
            tn.expression = e2
            expr = e2
            rest = max(900, min(9000, dur_ms - s + 900))
            tn.beats.append(Beat(s + 60, "face", {"expr": e2, "hold": rest},
                                 "停顿里换脸：" + act.action_type))
        # 句中若很长（>4.5s）且没有停顿可用，补一次轻微视线偏移，避免整段僵住
        if dur_ms > 4500 and not slots:
            pp = body_mod.plan([{"action_type": "weight_shift", "intensity": 0.5}])
            cmd = body_mod.to_command(pp.params, hold_ms=1200)
            if cmd:
                tn.beats.append(Beat(int(dur_ms * 0.55), "body", cmd, "长句中途缓移"))

        tn.beats.sort(key=lambda b: b.at)
        return tn


# ═══════════════════════════════════════════════ 执行（要桥和扬声器）
class EmbodiedSpeaker:
    """真的把它演出来：TTS → 包络 → 25Hz 嘴型 + 按时间轴下发脸和身体。

    与 `voice_loop.Speaker` 的关系：它管"出声 + 对口型"，这里在它上面加一层
    "表情与身体按心智基座算出来的时间轴走"。所以这里**复用**它的 synth/envelope，
    不另写一套 TTS —— 两套 TTS 意味着两种音量、两种断句，一听就露。
    """

    def __init__(self, bridge, speaker, driver: Driver, msb: MindStateBuilder,
                 store=None, verbose=True):
        self.bridge = bridge
        self.spk = speaker
        self.drv = driver
        self.msb = msb
        self.store = store
        self.verbose = verbose
        self.last_turn: Turn | None = None
        self.log = []

    # -- 静音段检测 ------------------------------------------------
    @staticmethod
    def find_pauses(env, frame_s=0.04, min_ms=280):
        """从包络里找真正的静音段。返回 [(start_ms, end_ms)]。

        为什么不解析 `[pause:Nms]` 标签：标签是"想静多久"，包络是"真的静了多久"。
        `say` 自己还会在句号处插自然停顿，那些标签里没有，但耳朵听得见、
        嘴也真的闭上了。以耳朵为准。

        短于 min_ms 的零段不算停顿 —— 那是字与字之间的塞音闭合，
        不是"它在想"。在那上面挂动作会显得抽搐。
        """
        runs, start = [], None
        for i, v in enumerate(env):
            if v <= 0.001:
                if start is None:
                    start = i
            elif start is not None:
                runs.append((start, i))
                start = None
        if start is not None:
            runs.append((start, len(env)))
        out = []
        for a, b in runs:
            ms = (b - a) * frame_s * 1000.0
            if ms >= min_ms:
                out.append((int(a * frame_s * 1000), int(b * frame_s * 1000)))
        return out

    # -- 说话 ------------------------------------------------------
    def speak(self, text: str, emo: str = "", pad: PADVector | None = None) -> Turn:
        pad = pad or self.msb.pad()
        ms = self.msb.mind_state()

        # 先合成音频，拿到真实时长和包络 —— 时间轴以它为准
        vr = self.drv.verbalize(text, ms)
        say_text = to_say(vr["spoken_text"]) if vr["spoken_text"] else text
        wav = self.spk.synth(say_text)
        env = self.spk.envelope(wav)
        dur = len(env) * self.spk.FRAME
        pauses = self.find_pauses(env, frame_s=self.spk.FRAME)

        tn = self.drv.plan(text, ms, pad, int(dur * 1000), pauses)
        # plan 里会再跑一次 verbalize（纯函数、几乎不耗时），保持 Turn 自洽
        tn.say_text, tn.plain = say_text, display_text(vr["spoken_text"] or text)
        self.last_turn = tn

        if self.verbose:
            print("  \033[90m[基座] %s  P=%.2f A=%.2f D=%.2f  负荷%.2f 自信%.2f 熟%.2f 焦虑%.2f"
                  % (tn.emotion, pad.valence, pad.arousal, pad.dominance,
                     ms.cognitive_load, ms.confidence, ms.intimacy, ms.social_anxiety))
            if tn.behaviors:
                print("  \033[90m[副语言] %s（犹豫%.0f%% 停顿%.0f%% 口吃%.0f%%）\033[0m"
                      % ("/".join(tn.behaviors), 100 * tn.probabilities.get("hesitation", 0),
                         100 * tn.probabilities.get("pause", 0),
                         100 * tn.probabilities.get("stutter", 0)))
            if tn.unexpressed:
                print("  \033[90m[做不到] %s\033[0m"
                      % "、".join("%s(%s)" % (a, w) for a, w in tn.unexpressed))

        self._run(tn, wav, env, emo)
        self.log.append(tn)
        return tn

    def _run(self, tn: Turn, wav: str, env, emo: str = ""):
        """按时间轴执行。25Hz 的嘴型 + 到点就发的脸/身体。

        这里的时间基准用 `time.monotonic()` 减去 afplay 启动时刻，
        不是累加 sleep —— 累加会漂，几十拍之后脸就落在错的地方。
        """
        import subprocess

        # 话轮握手：`say:` 不只是"摆个脸"，它把设备切进 Speaking 状态机
        # （turnUntil 计时、放下期待、说话时眼皮不垂）。**不发它，设备就一直在
        # idle 里放包络** —— 嘴照样动，但话轮是假的，`end` 也不会 arm 期待。
        # 这条是踩过的：遥测里 turn 从头到尾没进过 2。
        #
        # `emo` 是**中文情绪标签**（"开心"），不是表情名。以前这样：
        #     name = emo if emo and emo.isascii() else "calm"
        # 中文永远过不了 isascii，于是**每一句话都发 "calm"** —— 表情名恒为 calm，
        # 而且主机侧看不出这是"兜底"还是"真的平静"。2026-11-13 改成：
        # 名字留空（`say::<ms>`）＝这句话不指定脸，交给设备的状态层；
        # 只有真的是表情名（ascii，且在 71 张表里）才带上去当"这句话的脸"。
        ms = int(tn.dur_ms) + 2500
        if emo and emo.isascii():
            self.bridge.cmd("say:%s:%d" % (emo, ms), times=2)
        else:
            self.bridge.cmd("say::%d" % ms, times=2)
        time.sleep(0.10)                      # 先切成 Speaking，再压脸，顺序不能反

        # 开口前把脸和姿态摆好（人也是先有表情再有话）
        for b in [x for x in tn.beats if x.at == 0]:
            self._emit(b)

        self.spk._barge.clear()
        t0 = time.monotonic()
        proc = subprocess.Popen(["afplay", wav])
        self.spk._proc = proc
        pending = [b for b in tn.beats if b.at > 0]

        while True:
            if self.spk._barge.is_set():
                proc.kill()
                break
            if proc.poll() is not None:
                break
            el = time.monotonic() - t0
            i = min(len(env) - 1, int(el / self.spk.FRAME))
            self.bridge.cmd("v:%d" % int(env[i] * 100), times=1)
            now_ms = el * 1000.0
            while pending and pending[0].at <= now_ms:
                self._emit(pending.pop(0))
            nxt = t0 + (i + 1) * self.spk.FRAME
            time.sleep(max(0.0, nxt - time.monotonic()))

        for b in pending:                  # 尾巴没跑完的（被打断/音频短）也补上
            if b.kind == "face":
                continue                   # 脸不必补，反正要交回自动
            self._emit(b)
        self.bridge.cmd("v:0", times=1)
        time.sleep(0.12)
        self.spk.end_turn()

    def _emit(self, b: Beat):
        if b.kind == "face":
            self.bridge.cmd(facs_mod.to_command(b.payload["expr"], b.payload["hold"]), times=1)
        elif b.kind == "body":
            self.bridge.cmd(b.payload, times=1)
        elif b.kind == "cmd":
            # 序列命令带两个冒号的形式（nod:520）不重复发：设备侧是边沿触发
            self.bridge.cmd(b.payload, times=2)

    # -- 交回自动 --------------------------------------------------
    def release(self, wait_ms=900):
        """把脸交还给设备自己的自主循环。

        为什么不等 hold 自然过期：hold 到期那一下是**跳**回来的，
        虽然固件用 PAD 回灌做了软化，但一句说完立刻"脸变回原样"还是显得被拔了插头。
        主动 faceoff 反而没差别（同样走 PAD 回灌），但能保证下一轮的开场脸
        不是从上一轮的表情上叠上去的。
        """
        time.sleep(wait_ms / 1000.0)
        self.bridge.cmd("faceoff", times=2)


# ═══════════════════════════════════════════════════ 主动发起（有 why）
INITIATE_TMPL = {
    "open": "对了，{ago}你说{what}，后来弄好了吗。",
    "warm": "刚才说到{what}，你当时听着就挺费劲的。",
    "lonely": "……你忙你的。我在这儿。",
}


def initiative_line(store, state=None, now=None, brain=None, query="", min_age=180.0):
    """挑一条值得主动提起的事，并给出「凭什么提」的说明。

    返回 {"text","why","episode","src"} 或 None（没有可提的）。

    两条来源，标在 src 里，绝不混着算：
      · "episode" —— 库里真有这条事，带上它的原话
      · "state"   —— 只是它自己被冷落了，没有具体事可提（这时绝不编事）

    `min_age` 默认 180s：刚说完就问"你那个弄完了吗"很蠢。
    演示时把它调小（例如 `--min-age 20`），是为了让"它记得"这件事在三分种内
    能看见 —— 这是**演示参数，不是新行为**，所以必须从命令行显式给，且日志里
    照样打印真实龄期，不假装成"很久以前"。
    """
    now = now or time.time()
    if store is not None:
        cands = store.pending(now=now, min_age=min_age)
        if cands:
            it = cands[0]
            # 只取"事"那部分，别把整句复读一遍。
            # 先切第一个小句（"…30%，我还没顾上修" → "…30%"），再限长 ——
            # 不切的话它会把对方原话连后半句一起念出来，像复读机而不是想起。
            what = re.sub(r"^(那个|就是|我跟你说|其实)[，,]?", "", it["text"]).strip("，。 ")
            what = re.split(r"[，,。；;]", what)[0].strip()
            if len(what) > 22:
                what = what[:22] + "…"
            line = INITIATE_TMPL["open"].format(
                ago=ep_mod.Store.ago(it["t"], now), what=what)
            return {"text": line,
                    "why": "未完结 + 分 %.2f（%s）" % (it.get("_score", 0), it.get("_why", "")),
                    "episode": it, "src": "episode"}
    # 没有具体事可提：只能说"我在"。这一句不带任何事实断言，所以不算编造。
    lon = float((state or {}).get("lon") or 0.0)
    if lon >= 0.55:
        return {"text": INITIATE_TMPL["lonely"], "why": "lon=%.2f，冷落够久了" % lon,
                "episode": None, "src": "state"}
    return None


# ═══════════════════════════════════════════════════════════ 自检
def check() -> list:
    """本层自检。返回 [(级别, 说明)]，空列表 = 通过。

    查的都是"不会报错、只会看起来怪"的东西：
      · 口语化把文本吞掉（vendored 模块的边界）
      · 停顿没变成真静音（那"犹豫"就只是屏幕上几个字）
      · 脸的时间轴落在音频长度之外（动作全挤在最后一拍）
      · 认不出的动作被静默丢掉
    """
    out = []
    drv = Driver(seed=7)

    # 1) 不以句号结尾的文本，不能被吞
    vr = drv.verbalize("我把那个回路改完了", MindState())
    if not vr["spoken_text"].strip():
        out.append(("FAIL", "不以句号结尾时口语化返回空 —— vendored 模块会吞掉整句"))

    # 2) 括号标签必须变成真静音
    if to_say("这个[pause:600ms]我觉得") != "这个[[slnc 600]]我觉得":
        out.append(("FAIL", "pause 标签没转成 say 的静音命令，停顿不会真的存在"))
    if "[pause" in display_text("这个[pause:600ms]我觉得"):
        out.append(("FAIL", "给人看的文本里还带着标签"))

    # 3) 语病：极短文本也要能产出合法计划
    tn = drv.plan("嗯。", MindState(), PADVector(), 700, ())
    if not tn.beats or tn.beats[0].kind != "face":
        out.append(("FAIL", "第一拍不是表情：脸会晚于声音出现"))

    # 4) 时间轴不能越界
    tn = drv.plan("这个方案我觉得还行，不过有几个地方得再想想。", MindState(),
                  PADVector(0.1, 0.0, 0.1), 3200, ((1200, 1700),))
    for b in tn.beats:
        if b.at > tn.dur_ms + 200:
            out.append(("FAIL", "拍子 %s 落在音频之外（%d > %d）" % (b.kind, b.at, tn.dur_ms)))
    if not any(b.kind == "body" and b.at >= 1200 for b in tn.beats):
        out.append(("WARN", "有停顿但停顿里没有动作 —— 会显得像网络卡了"))

    # 5) 表情必须是完整 20 字段（少一个就会带上一张脸的残留）
    if len(tn.expression) != len(facs_mod.SEND_ORDER):
        out.append(("FAIL", "表情字段 %d 个，应为 %d" % (len(tn.expression), len(facs_mod.SEND_ORDER))))

    # 6) 同一个心智状态 + 同一个种子，必须产出同一个计划（可复现才可验收）
    a = Driver(seed=11).plan("我想了一下，这事能成。", MindState(), PADVector(0.4, 0.3, 0.2), 2000, ())
    b = Driver(seed=11).plan("我想了一下，这事能成。", MindState(), PADVector(0.4, 0.3, 0.2), 2000, ())
    if [x.kind for x in a.beats] != [x.kind for x in b.beats]:
        out.append(("WARN", "同种子不同结果（NEM 内部有随机，验收要按集合比不按序列比）"))

    # 7) 心情不同 → 口语化行为概率必须不同（否则"基座驱动"是假的）
    happy = Driver(seed=3)
    sad = Driver(seed=3)
    t1 = happy.plan("这事能成。", MindState(cognitive_load=0.2, confidence=0.85, intimacy=0.8,
                                           social_anxiety=0.1), PADVector(0.6, 0.2, 0.3), 1500, ())
    t2 = sad.plan("这事能成。", MindState(cognitive_load=0.85, confidence=0.2, intimacy=0.1,
                                          social_anxiety=0.8), PADVector(-0.4, -0.2, -0.3), 1500, ())
    if t1.probabilities.get("hesitation", 0) >= t2.probabilities.get("hesitation", 0):
        out.append(("FAIL", "高负荷低自信时犹豫概率没有上升 —— 心智状态没接进 VRM"))
    if t1.emotion == t2.emotion:
        out.append(("FAIL", "快乐与低落算出同一个表情：%s" % t1.emotion))

    # 8) 主动发起不许在库里没有事的时候编事
    r = initiative_line(None, {"lon": 0.0})
    if r is not None:
        out.append(("FAIL", "没有记忆、也不孤单的时候还在主动发起 —— 会开始胡编"))
    return out


if __name__ == "__main__":
    for lv, msg in check():
        print("%-4s %s" % (lv, msg))
    if not check():
        print("全部通过")
