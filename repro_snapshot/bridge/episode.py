#!/usr/bin/env python3
"""情景记忆：记「事」，不记「数」。

为什么不用向量库
----------------
「它记得我」这句话要能兑现，最低要求是：**它提得起那件事**，而且提得起
**是哪一次**。向量库能算相似度，但它给不出「三天前你在这儿说实验崩了」这种
带时间的引用。所以这里存的是一条条事件（谁、什么时候、说了什么、当时什么情绪），
检索是三条可解释的分数加权，权重写在代码里，谁都能拿去质问。

三个分数，缺一不可
------------------
   时近性   exp(-Δt/τ)        刚说过的更容易被想起。τ 分「今天/这周/更久」三档
   显著度   情绪 × 具体性      带数字、专名、身体感的句子更容易被记住
   词面重叠 关键词交并集       「你刚才又提到 532nm」
时间近但没内容（"嗯""好"）不该被想起；内容精彩但半年前也不该抢今天的注意力。
三项各自可单独关闭，便于验收时定位是哪一维在起作用。

「未完结」是一等公民
--------------------
主动提起最有价值的不是复述旧事，是**追问没结果的事**：
"后来那个 532nm 修好了吗" / "你说明天要交的那份，弄完了吗"。
所以每条事件带 `open` 标记（句子里出现「还没 / 回头 / 待会 / 明天 / 再说」这类
未完结线索），主动引擎优先挑 open 的，且**过一段时间再问**才不算聒噪。

不编造
------
`recall()` 只返回真实存在的条目；库里没有就返回 None。绝不用模板拼一句
"我记得你上次说过……"——那是骗人，而且一眼能看穿。
"""
from __future__ import annotations

import json
import math
import os
import re
import time
import hashlib

# ── 时间尺度：τ 越大衰减越慢 ─────────────────────────────────────────
TAU_HOUR = 5.0          # 半天内的事：几乎是"刚才"
TAU_DAY = 60.0          # 一周内：还记得
TAU_LONG = 400.0        # 更久：除非很显著，否则淡出

# ── 三条分数的权重。和为 1 只是为了好读，不是必须 ────────────────────
W_TIME = 0.40
W_SAL = 0.34
W_LEX = 0.26

# 低于这个分就不提 —— 宁可沉默，也别硬凑一句"我们上次聊过"
RECALL_MIN = 0.34
INITIATE_MIN = 0.30

# 同一件事最多主动问几次；两次之间至少隔多久。
#
# 原来是 `hit >= 1 → 永不再提`。那等于**只要他没接话，这件事就废了** ——
# 而"没接话"最常见的原因是他在忙、或者没听见，不是"不关心"。
# 现在的规则更像人：问了没回音，隔半天再问一次；还是没有，就真的放下。
MAX_ASK = 2
REPEAT_AFTER = 6 * 3600.0
# 词表看不见任何关键词时的最后一道：**连续 4 个字一模一样**。
#
# 为什么要这一道（2026-11-19 清完记忆才看出来的）：日常话里几乎没有词表词 ——
# 「你能听到我说话吗」的每一组二字都含虚词，`_kw()` 返回空，于是这条记录写得进、
# 永远召不回。9 条真实记录里 6 条是这样。而 4 个连续汉字已经是一个短语，
# 两句话随机撞上 4 个连续字的概率极低；3 个字会撞（「我今天」「你刚才」），
# 所以门槛定在 4。
VERBATIM_MIN = 4
# "不是片段蹭到，而是一句话被重复了"的分界。低于它只认整句重复。
# 为什么不是 4：中文里「我今天特别」「我觉得这个」「你刚才说的」这类
# 5 字常用开头，是最会撞的一类 —— 2026-11-24「特别累 → 特别开心」撞出来的。
VERBATIM_STRONG = 6

# ── 具体性：这几类东西人脑会优先记住，也让"复述"听起来是真的 ────────
RE_NUM = re.compile(r"\d+(?:\.\d+)?\s*(?:nm|ms|hz|khz|mhz|ghz|mm|cm|km|kg|g|ml|l|%|℃|度|倍|篇|个|次|天|小时|分钟|秒|周|月|年|万|亿)?")
RE_LATIN = re.compile(r"[A-Za-z][A-Za-z0-9_\-]{1,15}")
RE_QUOTE = re.compile(r"[「『\"“](.{2,30})[」』\"”]")
RE_CJK = re.compile(r"[\u4e00-\u9fff]+")
# 假名 / 谚文 / 西里尔 / 希伯来 —— ASR 把听不懂的音按外语谐音吐出来的典型产物
RE_FOREIGN = re.compile(r"[\u3040-\u30ff\uac00-\ud7af\u0400-\u04ff\u0590-\u05ff]")
# 计算"中文占比"时要扣掉的**正常**符号。凡是这里没有的字符都算"怪字符"。
RE_PUNCT = re.compile(r"[\s，。！？、,.!?…—\-_·「」『』\"“”'':;；：（）()\[\]【】《》<>~～]|\|")


def is_junk(text) -> tuple:
    """这句话像不像人话。返回 (是不是垃圾, 凭什么)。

    ## 为什么需要这一道

    2026-11-24 数真库（1363 条）：544 条用户话里 **21% 是 ASR 乱码** ——
    「議員議員議員議員議員議員議員」「lemeinku」「дела」「越南无关必须
    Ultimate记载 就lave的是」。这些不是"她记错了"，是**她根本没听清**，
    却当成他说过的话记了下来。后果有两层：

      ① 元问题「你记得我说过什么」会**照着乱码复述**（它取最近的 user 原话）
      ② 乱码的 kw 是一堆垃圾二字组，污染检索分母

    ## 判据宁可放过，不可错杀

    误杀一句真话 = 她凭空失忆（比"多记一行噪声"贵得多）。所以三条都取得很保守，
    每条都能指着具体字符讲清楚：

      ① 怪字符占比 > 30%      —— 「дела」「Yo mu은 nummer si có 이고요」
      ② 同一 2~4 字片段连续 3 次 —— 「議員議員議員」「对对对对对」
      ③ 一个汉字都没有、也不是像样的英文词 —— 「lemeinku」「跟éis».

    **故意不做**的事：中英混杂（「使用Coaching memorial使用」是真的在说术语，
    ASR 切得难看而已）、单字短句（「嗯」由 add() 的别处挡）、
    拼音（分不清人名和乱码）。
    """
    t = str(text or "").strip()
    if not t:
        return True, "空"
    cjk = sum(len(m) for m in RE_CJK.findall(t))
    latin = len(re.findall(r"[A-Za-z]", t))
    digit = len(re.findall(r"\d", t))
    foreign = len(RE_FOREIGN.findall(t))
    normal = cjk + latin + digit + len(RE_PUNCT.findall(t))
    weird = len(t) - normal
    # ① 怪字符（含假名/谚文/西里尔，它们不算"正常"）
    if len(t) >= 4 and (weird + foreign) / float(len(t)) > 0.30:
        return True, "怪字符 %.0f%%" % (100.0 * (weird + foreign) / len(t))
    # ② 同一片段连续三次
    m = re.search(r"(.{2,4})\1{2,}", t)
    if m:
        return True, "重复片段「%s」" % m.group(1)
    # ③ 无汉字、又不是像样的英文 —— 只可能是"拼音被当成英文吐出来"。
    #    放过三种：带空格的多词英文句、极短词（OK / yes，长度门在 add 里）、
    #    以及 7 个字母以内的单个词（google / chrome 这类，宁可放过）。
    if cjk == 0 and digit == 0:
        _words = re.findall(r"[A-Za-z]{3,}", t)
        if not (" " in t and len(_words) >= 2) and len(t) > 7:
            return True, "无汉字且不像词"
    return False, ""

# 语境词表：这台机器现在是在谁的桌上、聊什么事。
#
# 为什么要一张词表：中文没有空格，纯滑窗会切出「纳米掉」「稿子周」这种半截词，
# 拿去讲「我记得你说过 X」当场穿帮。词表命中一定是**完整、可读**的词；
# 词表外的主题靠二字组兜底（检索仍然有效），但**不参与 `why` 的展示** ——
# 宁可少说一句，不说一句半截话。
#
# 这张表随人长：孙老师换课题，这里就该加词。加词不影响历史记忆。
LEXICON = {
    # 科研日常
    "实验", "数据", "结果", "论文", "稿子", "投稿", "审稿", "修改", "返修", "录用",
    "项目", "申报", "申请书", "结题", "预算", "评审", "会议", "组会", "答辩",
    "学生", "师兄", "师姐", "合作", "团队", "汇报", "deadline", "截止", "进度",
    "模型", "训练", "推理", "代码", "报错", "编译", "服务器", "集群", "显卡",
    "激光器", "光谱", "波长", "纳米", "信号", "采样", "噪声", "标定", "电极",
    "样本", "被试", "问卷", "量表", "统计", "显著", "相关", "回归", "基线",
    # 这台机器自己的世界
    "情绪", "情感", "心智", "意识", "记忆", "回路", "表情", "语气", "注视",
    "舵机", "麦克风", "扬声器", "触摸", "屏幕", "电池", "固件", "验收",
    # 生活
    "累了", "睡觉", "熬夜", "吃饭", "咖啡", "办公室", "实验室", "出差", "高铁",
    "医院", "身体", "体检", "家里", "孩子", "周末", "天气", "感冒", "头疼",
}

# 未完结线索：出现这些，这条事件就是"悬着的"，值得过一会儿再问
OPEN_CUES = ("还没", "没弄完", "没搞定", "待会", "回头", "明天", "下周", "再说",
             "等会", "等一下", "接着", "改天", "要不", "打算", "准备", "计划",
             "没跑完", "没写完", "没交", "没回")

# 「悬着的事」判据的三个词表，见 openness()。**与 OPEN_CUES 分开**：
# OPEN_CUES 只用来判"这条有多值得记"（salience），判"要不要主动追问"另有一套，
# 因为两件事的代价不对称 —— 记多了只是库里多点噪声，追问错了是当面说蠢话。
UNFINISHED = ("没弄完", "没搞定", "没跑完", "没写完", "没交", "没回", "没修")
# 「没 + 动词 + 完」是一个开放集合：没整理完 / 没弄完 / 没看完 / 没测完…
# 用一条正则吃掉它，而不是把动词一个个列进表里 —— 列表永远漏，
# 而漏掉的正是最自然的那句话（"数据没整理完"就是这样漏的）。
#
# 2026-11-24：补上「没做成 / 没做好」，并把独立的「没做」从 UNFINISHED 里拿掉。
# 它太宽，实测两条误判都出在它身上：
#   「我们今天还有什么任务没做」← 他在问你，不是有件事悬着
#   「我又没做到答应你的事」    ← 他在自责，追问「后来弄好了吗」等于揭伤口
RE_NOT_DONE = re.compile(r"没[^，。！？,.!?\s]{1,3}完|没做成|没做好")
# 问句不是待办。宁可不提，也不要拿一句问话去追问"后来弄好了吗"。
_RE_ASK = re.compile(r"[？?]|吗[。！!]?$|呢[。！!]?$|什么|怎么|为什么|几点|多少|哪个")
# 「没说完 / 没讲完 / 没聊完」是**话**没完，不是**事**没完。
# 拿它去追问（"你刚才说没说完，后来弄好了吗"）会把一句插话当成待办。
NOT_A_TASK = ("没说完", "没讲完", "没聊完", "没笑完")
PENDING = ("还没", "还没有")          # 光有它不算事，必须配一个待办动词
FUTURE = ("明天", "后天", "待会", "等会", "回头", "下周", "改天", "一会儿", "晚上")
TODO = ("弄", "做", "写", "交", "跑", "改", "修", "搞", "准备", "整理", "处理", "装", "测")

# 停用词：这些字不进二字组，否则「我在的」「就是说」会被当成关键词
STOP = set("的 了 是 在 我 你 他 她 它 们 这 那 就 都 也 和 与 但 而 又 还 很 太 更 吗 呢 吧 啊 呀 哦 嗯 个 有 没 不 要 会 能 把 被 给 对 从 到 让 说 做 用 一 二 三 上 下 里 外 好 真 挺".split())

WHO_USER = "user"
WHO_ME = "me"


def _readable(w: str) -> bool:
    """这个词能不能直接展示给人看。数字、英文、词表命中 —— 可以。二字组 —— 不行。"""
    if w in LEXICON:
        return True
    if RE_NUM.fullmatch(w) or RE_LATIN.fullmatch(w):
        return True
    return False


def _now() -> float:
    return time.time()


def _flat(text: str) -> str:
    """去掉标点与空白、统一小写 —— 只给"逐字比对"用，不给展示用。"""
    return re.sub(r"[\s，。！？、,.!?…\-—_·「」『』\"“”'']+", "", (text or "")).lower()


def _lcs_len(a: str, b: str) -> int:
    """最长**公共子串**（连续），不是公共子序列。

    子序列会把「我今天去了实验室」和「我去了实验室一下」算成 7 个字一样，
    而它们只是几个词碰巧同序；子串要求连续，才是"这句话被重复了一遍"的证据。
    """
    if not a or not b:
        return 0
    if len(a) > len(b):
        a, b = b, a
    prev = [0] * (len(b) + 1)
    best = 0
    for ca in a:
        cur = [0] * (len(b) + 1)
        for j, cb in enumerate(b, 1):
            if ca == cb:
                v = prev[j - 1] + 1
                cur[j] = v
                if v > best:
                    best = v
        prev = cur
    return best


def _lex_evidence(query_kw, item_kw) -> tuple:
    """词面证据。返回 (强度, 级别)。

    分两级，因为两者的可信度差得很远 —— 这一条是 2026-11-24 七问零命中
    查出来的：原来的写法是**一个交并集**，而二字组会把分母撑到 6~8，
    于是一个真词命中也被稀释成 0.15（「代码改得怎么样了」就这样哑掉了）。

      "word"   —— query 里的**可读词**（词表词 / 数字 / 英文 / 引号内容）
                  在记录里也出现了。这类词一出现，就是在说同一件事。
                  强度用**召回率**：query 说出的可读词被覆盖多少。
                  不用交并集 —— 「代码」这个铁证不该被「码改」「得怎」
                  这些半截词拉到 1/6。

      "bigram" —— 只有二字组沾边。中文里两句随便什么话都能撞上
                  「怎么」「什么」，所以它只能说明"话题沾边"，
                  不能说明"同一件事"。

      "none"   —— 一点不沾。**query 有可读词但记录一个都没有，也算 none**：
                  这不是"沾一点"，这是"不是这件事"（问「论文」时不该提「天气」）。
    """
    qr = {w for w in query_kw if _readable(w)}
    ir = {w for w in item_kw if _readable(w)}
    if qr:
        hit = qr & ir
        if hit:
            return len(hit) / float(len(qr)), "word"
        return 0.0, "none"
    a, b = set(query_kw), set(item_kw)
    inter = len(a & b)
    if not inter:
        return 0.0, "none"
    return inter / float(max(1, len(a | b))), "bigram"


def _kw(text: str) -> list:
    """取检索用的关键词。

    三层，按可信度排：
      1. 数字+单位、英文标识符、引号里的内容 —— 天然是"事"的骨头，脱离语境也成立
      2. 语境词表命中 —— 完整可读的词
      3. 词表不够时，用中文二字组兜底 —— 检索有效，但不展示（半截词会穿帮）

    不做词性、不做外部分词，因为**「凭什么记得」要能被指着代码回答**。
    """
    out = []
    for m in RE_NUM.findall(text):
        out.append(m.strip())
    for m in RE_LATIN.findall(text):
        out.append(m.lower())
    for m in RE_QUOTE.findall(text):
        out.append(m.strip())
    for w in sorted(LEXICON, key=len, reverse=True):
        if w in text:
            out.append(w)

    seen, uniq = set(), []
    for w in out:
        if w and w not in seen:
            seen.add(w)
            uniq.append(w)
    # 去掉被更长命中完全包含的（"投稿" 被 "投稿" 自己，或 "稿子" 被 "投稿"）——
    # 只在**长的也在本文里**时才算包含，否则 "稿子" 不该因为词表里有 "投稿" 被删
    uniq = [w for w in uniq if not any(w != o and w in o and o in text for o in uniq)]

    if len([w for w in uniq if _readable(w)]) < 2:
        # 兜底：中文二字组。跳过含停用字的组合（那是虚词碎片）
        for run in RE_CJK.findall(text):
            for i in range(len(run) - 1):
                bg = run[i:i + 2]
                if any(c in STOP for c in bg) or bg in seen:
                    continue
                seen.add(bg)
                uniq.append(bg)
    return uniq[:32]


def openness(text: str) -> tuple[bool, str]:
    """这句话里有没有「悬着没结果的事」。返回 (是不是, 凭什么)。

    ## 为什么不能只看未来词

    原来的写法是 `open = any(c in text for c in OPEN_CUES)`，而 OPEN_CUES 里
    有「明天 / 待会 / 回头 / 要不 / 打算」这些**泛时间词**。真实语料里
    「明天会下雨吗要带伞吗」就这样被判成未完结，然后四分钟后她开口问：
    「对了，4 分钟前你说明天会下雨吗要带伞吗，后来弄好了吗。」
    —— 这不是"她记得"，这是把天气当成待办。模板那句「后来弄好了吗」
    只能接**事**，接不住一句话、一个疑问、一个天气。

    ## 两条路，任一成立才算

      ① 自带事的未完成标记：没弄完 / 没跑完 / 没写完 / 没交 / 没回 / 没做 …
      ② 「还没」+ 待办动词：「还没修」「还没交」算；「还没吃饭」「还没睡」不算
         （"还没"本身只说明"尚未"，不说明"有件事"——吃饭不是待办）
      ③ 未来标记 + 待办动词：「明天」+「交」、「回头」+「改」

    判据宁可窄：漏掉一件事的代价是"她没追问"，判错的代价是
    "她开口说了句蠢话" —— 后者才是演示现场真正会扣分的那种。
    """
    t = (text or "").strip()
    # 长句不是待办。真待办是「实验又崩了，我还没修」这种十几字的短句；
    # 40 字以上多半是他边走神边说的碎话（ASR 不断句，一长串没标点），
    # 里面随便夹个「回头」+「做」就被判成"有件事没办"，然后她张口念出来
    # 就是一段胡话。2026-11-24 库里悬着的 4 条里 2 条是这种。
    if len(t) > 40:
        return False, ""
    if _RE_ASK.search(t):
        return False, ""
    for c in UNFINISHED:
        if c in t:
            return True, "未完成「%s」" % c
    m = RE_NOT_DONE.search(t)
    if m and m.group(0) not in NOT_A_TASK:
        return True, "未完成「%s」" % m.group(0)
    todo = next((c for c in TODO if c in t), "")
    if todo:
        mark = next((c for c in PENDING if c in t), "")
        if mark:
            return True, "未完成「%s」+ 待办「%s」" % (mark, todo)
        fut = next((c for c in FUTURE if c in t), "")
        if fut:
            return True, "未来「%s」+ 待办「%s」" % (fut, todo)
    return False, ""


def salience(text: str, emo: float = 0.35, said_by=WHO_USER) -> float:
    """这条有多值得记。0..1。

    emo 是当时的情绪强度（0..1）；具体性看数字/英文/引号/长度。
    「具体」比「长」重要：一句 8 字带数字的话，比 40 字的感慨更该被记住。
    """
    spec = 0.0
    spec += 0.32 * min(1.0, len(RE_NUM.findall(text)) / 2.0)
    spec += 0.22 * min(1.0, len(RE_LATIN.findall(text)) / 2.0)
    spec += 0.18 * min(1.0, len(RE_QUOTE.findall(text)) / 1.0)
    spec += 0.16 * min(1.0, max(0, len(text) - 6) / 26.0)
    if any(c in text for c in OPEN_CUES):
        spec += 0.20                       # 悬着的事，天然更重要
    s = 0.52 * float(max(0.0, min(1.0, emo))) + 0.48 * min(1.0, spec)
    return round(max(0.0, min(1.0, s)), 3)


class Store:
    """一个 JSONL 文件就是全部记忆。没有数据库，没有索引，`cat` 就能审。"""

    def __init__(self, path, autosave=True):
        self.path = path
        self.auto = autosave and bool(path)
        self.items: list = []
        if self.auto:
            self.load()

    # -- 落盘 ------------------------------------------------------
    # 读进来的每一条都要有这几样，否则后面的代码会在**对话主循环里**炸：
    #   id    `add()` 查重和 `mark_open()` 都写的是 `it["id"]`；
    #   t/who/text/kw/sal/open/hit  检索与排序都要用。
    # 缺一个就 KeyError，而调用点在 `run_dialog()` 中间 —— 一条坏记录能把
    # 整轮说话打断，且报的是 `KeyError: 'id'`，看不出是"记忆文件里有一条旧格式"。
    # 所以在读入处补齐，而不是在十处用到的地方各写一遍防御。
    _DEFAULTS = {"who": WHO_USER, "text": "", "kw": [], "sal": 0.3,
                 "open": False, "open_why": "", "emo": "", "tag": "talk",
                 "hit": 0, "t": 0.0}

    def _repair(self, it):
        if not isinstance(it, dict):
            return None
        for k, v in self._DEFAULTS.items():
            if k not in it or it[k] is None:
                it[k] = v
        if not it.get("id"):
            it["id"] = hashlib.sha1(
                (str(it.get("text", "")) + str(it.get("t", ""))).encode("utf-8")
            ).hexdigest()[:10]
        try:
            it["t"] = float(it["t"])
        except (TypeError, ValueError):
            it["t"] = 0.0
        return it

    def load(self):
        self.items = []
        if not os.path.exists(self.path):
            return
        with open(self.path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    it = self._repair(json.loads(line))
                except ValueError:
                    continue           # 半行（进程被杀）不该毁掉整本记忆
                if it is not None:
                    self.items.append(it)

    def save(self):
        os.makedirs(os.path.dirname(os.path.abspath(self.path)) or ".", exist_ok=True)
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            for it in self.items:
                f.write(json.dumps(it, ensure_ascii=False) + "\n")
        os.replace(tmp, self.path)     # 原子替换：写一半断电也不会丢整本

    # -- 写入 ------------------------------------------------------
    def add(self, text, who=WHO_USER, emo=0.35, mood=None, ts=None, tag="talk"):
        """记一件事。空话、问候、系统话术不进库。

        过滤是必须的：否则「嗯」「好的」会把时间近的那一档全部占满，
        真有事的时候反而检索不出来 —— 看起来像"忘了"，其实是"垃圾太多"。
        """
        text = (text or "").strip()
        if len(text) < 4:
            return None
        if text in ("嗯", "嗯。", "好。", "好的。", "在。", "记下了。"):
            return None
        # 纯寒暄不值得占位
        small = ("你好", "在吗", "hello", "hi", "早上好", "晚安")
        if len(text) <= 6 and any(k in text for k in small):
            return None
        # 听都没听清的话不该被当成"他说过"。见 `is_junk` 的三条判据。
        junk, why = is_junk(text)
        if junk:
            return None
        eid = hashlib.sha1((text + str(ts or _now())[:14]).encode("utf-8")).hexdigest()[:10]
        if any(it["id"] == eid for it in self.items):
            return None
        is_open, open_why = openness(text)
        it = {
            "id": eid,
            "t": float(ts or _now()),
            "who": who,
            "text": text[:200],
            "kw": _kw(text),
            "sal": salience(text, emo, who),
            "open": is_open,
            # 凭什么算悬着 —— `pending()` 挑中它之后要能当场解释，
            # 否则日志里只有一句"未完结"，说不清是哪条规则命中的
            "open_why": open_why,
            "emo": mood or "",
            "tag": tag,
            "hit": 0,                 # 被提起过几次：提过一次就别再提第二次
        }
        self.items.append(it)
        if self.auto:
            self.save()
        return it

    def mark_open(self, eid, value=False):
        for it in self.items:
            if it["id"] == eid:
                it["open"] = value
                if self.auto:
                    self.save()
                return it
        return None

    def bump(self, eid, now=None):
        for it in self.items:
            if it["id"] == eid:
                it["hit"] = int(it.get("hit", 0)) + 1
                # 记下"上一次是什么时候问的"。没有它，`pending()` 只知道
                # "问过"，不知道"多久之前问的"，只能一刀切成永不再提。
                it["hit_t"] = float(now or _now())
                if self.auto:
                    self.save()
                return

    # -- 时间衰减 --------------------------------------------------
    @staticmethod
    def _decay(it, now):
        """越久衰减越慢：今天掉得快，这一周掉得慢，更久几乎不动。

        **按速率积分，不是按年龄换曲线。** 老写法是
        `tau = 5 if dt<=12h else 60`，于是曲线在 12 小时处断开 ——
        11.9 小时的记忆衰减到 0.09，12.1 小时的反而回到 0.82。
        后果很具体：晚上问「我今天上午说的那个」她搜不到，
        而二十小时前一句无关的话反而更"新鲜"。2026-11-19 做逐字召回时撞出来的。

        现在每段的斜率不同、接缝处的值相同，所以单调、连续：
            1h → 0.82    12h → 0.09    1 天 → 0.077    8 天 → 0.0045
        而词面完全命中时（lex=1）分数仍然是 base 本身，所以
        "半年前的 532nm"照样能被提起来 —— 衰减压的是随手闲聊，不是要紧事。
        """
        dt_h = max(0.0, (now - float(it["t"])) / 3600.0)
        acc, done = 0.0, 0.0
        for span, tau in ((12.0, TAU_HOUR), (24 * 8 - 12.0, TAU_DAY)):
            if dt_h <= done:
                break
            take = min(dt_h - done, span)
            acc += take / tau
            done += take
        if dt_h > done:
            acc += (dt_h - done) / TAU_LONG
        return math.exp(-acc)

    # -- 检索 ------------------------------------------------------
    def score(self, it, query_kw, now=None, use_time=True, use_sal=True, use_lex=True,
              lex_override=None, floor=True):
        """0..1。**词面完全不沾边时最高只给 0.25**（低于所有阈值）。

        这一条是这套记忆的底线：时间新 + 当时很激动 ≠ 跟现在这句话有关。
        如果只做加权平均，一个显著的旧事会靠"新近 + 显著"两项把分数顶到 0.9，
        于是你问"下午几点开会"它也回一句"你上次说激光器掉了" ——
        那不是记得，那是缠人。所以词面是**闸门**，不是一项加分。

        `lex_override` 给"逐字比对"用：`_kw()` 看不见任何词时，词面这一维
        交白卷，但 `recall()` 可能找到了一段连续 4 个字一样的证据。
        它替换的是同一个位置（不是额外加分），所以闸门的性质没变。

        `floor=False` 给 `pending()` 用：那里 query 传的是记录自己的 `kw`，
        词面恒为 1.0，**不是证据，是自证**。让它享受地板，9 条悬着的事
        会统统变成 0.60，排序就只剩时间 —— 那等于把"该不该问"退化成"谁更早"。
        """
        now = now or _now()
        lex, kind = 0.0, "none"
        if use_lex:
            lex, kind = _lex_evidence(query_kw, it.get("kw", []))
        if lex_override is not None:
            lex = float(lex_override)
            # 逐字命中（连续 >= 4 字一样）也是"同一件事"的硬证据，级别同 word。
            # 不这样标的话，「你能听到我说话吗」一字不差地问，隔两天也照样
            # 想不起来 —— 2026-11-24 实测 0.27 < RECALL_MIN。
            kind = "word" if lex >= 0.5 else "bigram"

        base, wsum = 0.0, 0.0
        if use_time:
            base += 0.50 * self._decay(it, now); wsum += 0.50
        if use_sal:
            # 显著度做成压缩：显著的记得牢，但不会盖过时间
            base += 0.50 * (0.35 + 0.65 * float(it.get("sal", 0.3))); wsum += 0.50
        base = (base / wsum) if wsum else 0.5

        s = base * (0.40 + 0.60 * lex)
        if use_lex and floor and kind == "word":
            # 可读词 / 逐字命中 = "我们确实在说同一件事"。这件事**不会被时间抹掉**。
            # 时间只该把它打折，不该让"一字不差地问"变成"我不记得" ——
            # 原来 s = base * (0.4+0.6lex)，而 base 的天花板 12 小时后就只有
            # 0.09~0.28，于是这个乘法让**这台机器只记得半天内的事**。
            # 下限 RECALL_MIN + 0.06 = 刚好过线；再加 0.20*lex 让全命中更靠前。
            # 不设更高，因为排序还要靠 base（新鲜的排在旧的前面）。
            s = max(s, RECALL_MIN + 0.06 + 0.20 * lex)
        elif use_lex and lex == 0.0:
            s = min(s, 0.25)          # 闸门：沾不上边就别提
        # 已经提过的降权：同一个人反复问同一件事，不是"记得"，是"卡住"
        return max(0.0, s - 0.10 * float(it.get("hit", 0)))

    def recall(self, query, now=None, min_score=RECALL_MIN, include_me=True):
        """按一句话找一条最该被想起的事。找不到返回 None —— 不许编。

        两遍，第二遍只在第一遍落空时跑：

        1. 词面（关键词交并集）—— 原有那道，命中就一定可信
        2. 逐字（连续 VERBATIM_MIN 个字一样）—— 兜住"日常话没有关键词"这一类。
           不为它单开一条阈值：走同一个 `score()`、同一个 `RECALL_MIN`，
           所以时间一久照样淡出，不会变成缠人的复读机。
        """
        qk = _kw(query)
        best, best_s = None, 0.0
        for it in self.items:
            if not include_me and it["who"] == WHO_ME:
                continue
            s = self.score(it, qk, now)
            if s > best_s:
                best, best_s = it, s
        if best is not None and best_s >= min_score:
            out = dict(best)
            out["_score"] = round(best_s, 3)
            out["_why"] = self.why(best, qk, now)
            return out

        q = _flat(query)
        if len(q) < VERBATIM_MIN:
            return None
        hit, hit_s, hit_n = None, 0.0, 0
        for it in self.items:
            if not include_me and it["who"] == WHO_ME:
                continue
            t = _flat(it.get("text") or "")
            if not t:
                continue
            n = _lcs_len(q, t)
            if n < VERBATIM_MIN:
                continue
            short = min(len(q), len(t))
            ratio = n / max(1, short)
            # 三档，按"这段相同的字证明了多少"分：
            #   n < 6   —— 只有**整句被重复**才算（n == 较短那句的全部）。
            #              否则「我今天特别」这种 5 字常用开头会把
            #              "特别累"接到"特别开心"上（2026-11-24 实测）。
            #   6 <= n < 10 —— 还要覆盖较短那句的三分之二。
            #   n >= 10 —— 硬证据，不看比例。
            if n < VERBATIM_STRONG:
                if n < short:
                    continue
            elif n < 10 and ratio < 0.66:
                continue
            s = self.score(it, qk, now, lex_override=ratio)
            if s > hit_s:
                hit, hit_s, hit_n = it, s, n
        if hit is None or hit_s < min_score:
            return None
        out = dict(hit)
        out["_score"] = round(hit_s, 3)
        out["_why"] = "%s，有 %d 个字跟刚说的一模一样" % (self.ago(hit["t"], now), hit_n)
        return out

    #: 他这句话是不是在说"那件事办完了"。
    #: 只认这些**明确的完成词**，不认"还在弄""差不多了" —— 后者要接着跟。
    DONE_WORDS = ("弄好了", "弄完了", "做完了", "写完了", "改好了", "修好了",
                  "跑完了", "搞定了", "完事了", "完成了", "解决了",
                  "弄成了", "做完啦", "交稿了", "通过了")

    def close_if_done(self, eid, text):
        """他答了、而且答的是「办完了」→ 把那条悬着的关掉。返回 (关了没, 凭什么)。

        为什么必须有这条出口（2026-11-24）：`mark_open()` 定义了整整一版
        **没有任何调用方**。她问过「后来弄好了吗」，他答「弄好了」，
        那条记录永远 open、hit=1 —— 7 天窗口里既不再提，也关不掉。
        结果是库里的"未完结"一天天攒成噪音：实测 1371 条里悬着的 4 条，
        全是这种"问过、答过、没收尾"的残留。

        判据故意窄：**只认完成词**。他说"还在弄"也是回应，但那条要继续跟，
        不该关；他说"今天天气不错"跟这事没关系，更不该关。
        """
        t = str(text or "")
        if not t:
            return False, ""
        hit = next((w for w in self.DONE_WORDS if w in t), "")
        if not hit:
            return False, ""
        it = self.mark_open(eid, False)
        if it is None:
            return False, ""
        return True, "他说「%s」" % hit

    def pending(self, now=None, min_score=INITIATE_MIN, min_age=180.0, max_age=7 * 86400):
        """悬着没结果的事 —— 主动提起的原料。

        `min_age` 是关键：刚说完就问"你那个弄完了吗"很蠢。至少隔三分钟。
        `max_age` 也关键：一周前的事再追问，只会显得没在听。
        """
        now = now or _now()
        out = []
        for it in self.items:
            if not it.get("open") or it["who"] != WHO_USER:
                continue
            # 按**今天的**判据复核一遍。判据收紧过（长句不算、纯提问不算），
            # 而库里 open=True 的记录是按老版本判的 —— 复核一次就不用写迁移
            # 脚本去动真库：不合规的自动沉底。
            if not openness(it.get("text") or "")[0]:
                continue
            age = now - float(it["t"])
            if age < min_age or age > max_age:
                continue
            if it.get("hit", 0) >= MAX_ASK:    # 问过两次，够了
                continue
            # 问过一次、但还没隔够半天 → 别再追。原来的写法是
            # `hit >= 1: continue`，等于**问过一次就永远不提**：他没接话
            # （可能在忙、可能没听见），这件事就再也不出现了。
            if (int(it.get("hit", 0)) >= 1
                    and now - float(it.get("hit_t") or it["t"]) < REPEAT_AFTER):
                continue
            # 自证不算证据（见 `score` 的 `floor` 说明）。
            #
            # 准入分**不含时间衰减**：时间窗口已经由 min_age / max_age 管了，
            # 再乘一次衰减等于"越老越不提"，而且方向是反的 —— 悬了三天的事
            # 恰恰更该问。原来的写法（含衰减 + 门槛 0.30）实测 7 小时后就
            # 掉到 0.2，于是一条事只要他当天没接话就永远沉底。
            # 衰减仍然算，但只用来**排序**（越近的排前面）。
            s_now = self.score(it, it.get("kw", []), now, floor=False, use_time=False)
            if s_now < min_score:
                continue
            s = self.score(it, it.get("kw", []), now, floor=False)
            out.append((s, it))
        out.sort(key=lambda x: -x[0])
        # 也把 `_why` 带上：主动发起时要打印"凭什么提这条"，
        # 少了它日志里就是一句空的括号，等于没解释。
        return [dict(it, _score=round(s, 3), _why=self.why(it, it.get("kw", []), now))
                for s, it in out]

    # -- 解释 ------------------------------------------------------
    @staticmethod
    def ago(ts, now=None):
        d = max(0.0, (now or _now()) - float(ts))
        if d < 90:
            return "刚刚"
        if d < 3600:
            return "%d 分钟前" % int(d // 60)
        if d < 86400:
            return "%d 小时前" % int(d // 3600)
        if d < 86400 * 2:
            return "昨天"
        return "%d 天前" % int(d // 86400)

    def why(self, it, query_kw, now=None):
        """一句话说清"凭什么提这条"。每条都对应一个真实算出来的量。

        只展示**可读的**重合词（数字 / 英文 / 词表命中的整词）。
        二字组是兜底检索用的，拿来讲给人听就是半截话。
        """
        now = now or _now()
        a, b = set(query_kw), set(it.get("kw", []))
        overlap = [w for w in it.get("kw", []) if w in a and _readable(w)]
        bits = [self.ago(it["t"], now)]
        if overlap:
            bits.append("都提到「%s」" % "/".join(dict.fromkeys(overlap))[:18])
        if it.get("sal", 0) >= 0.6:
            bits.append("当时说得挺重")
        if it.get("open"):
            bits.append("这事当时还没完")
        return "，".join(bits)

    # -- 给 prompt 用 ----------------------------------------------
    def prompt_block(self, query, now=None, limit=2):
        """把检索结果翻成 prompt 里的一段。返回空串表示没有相关记忆。

        注意措辞：给模型的是「事实 + 时间」，不是「你应该提起它」。
        提不提由对话模型决定 —— 硬塞会让它每句都往回拽。
        """
        lines = []
        qk = _kw(query)
        ranked = sorted(self.items, key=lambda it: -self.score(it, qk, now))[:limit]
        for it in ranked:
            s = self.score(it, qk, now)
            if s < RECALL_MIN:
                continue
            who = "他" if it["who"] == WHO_USER else "你"
            lines.append("- %s，%s说：「%s」（%s）" % (
                self.ago(it["t"], now), who, it["text"][:60], self.why(it, qk, now)))
        if not lines:
            return ""
        return "\n你记得这些（是回忆，不是台词。真相关就接一句，不相关就别硬提）：\n" + "\n".join(lines)

    def stats(self):
        return {
            "n": len(self.items),
            "open": sum(1 for it in self.items if it.get("open")),
            "user": sum(1 for it in self.items if it["who"] == WHO_USER),
            "hit": sum(int(it.get("hit", 0)) for it in self.items),
        }


def check(store=None) -> list:
    """自检：返回 [(级别, 说明)]。空列表 = 通过。"""
    out = []
    now = _now()
    if store is None:
        store = Store(None, autosave=False)
        store.items = [
            # 2026-12-06：原 fixture 是「激光器 532 纳米掉了 30%」+ 手写 open=True ——
            # 按**现在的** `openness()` 它本来就该是 False（"掉了 30%"是一个已发生的
            # 状态，不是一件悬着没办的事），于是 pending() 复核时把它滤掉，判据 5 红。
            # 换成一个真待办，而不是放宽判据：`openness` 收紧的理由（别把天气/
            # 疑问/碎话当待办）比这条测试数据重要得多。
            {"id": "a", "t": now - 600, "who": WHO_USER, "text": "激光器 532 纳米还没修好",
             "kw": _kw("激光器 532 纳米还没修好"), "sal": 0.8, "open": True, "hit": 0},
            {"id": "b", "t": now - 7200, "who": WHO_USER, "text": "今天有点累",
             "kw": _kw("今天有点累"), "sal": 0.3, "open": False, "hit": 0},
            {"id": "c", "t": now - 86400 * 5, "who": WHO_USER, "text": "我换了办公室",
             "kw": _kw("我换了办公室"), "sal": 0.5, "open": False, "hit": 0},
        ]
    # 1) 词面命中必须赢过时间新近
    r = store.recall("532 纳米那个事怎么办", now=now)
    if not r or "532" not in r["text"]:
        out.append(("FAIL", "词面命中没赢过新近：%s" % (r and r["text"])))
    # 2) 无关的话不能召回
    if store.recall("下午三点开会", now=now) is not None:
        out.append(("FAIL", "无关查询召回了记忆（阈值太松，会硬凑）"))
    # 3) 空库必须返回 None，不许编
    empty = Store(None, autosave=False)
    if empty.recall("532 纳米", now=now) is not None:
        out.append(("FAIL", "空库召回了东西 —— 这是编造"))
    # 4) 未完结过滤：太新不问
    if any(x["id"] == "a" for x in store.pending(now=now, min_age=1800)):
        out.append(("FAIL", "10 分钟前刚说过的事被列为可追问"))
    # 5) 未完结过滤：老到该问就一定要出现
    p = store.pending(now=now, min_age=300)
    if not p or p[0]["id"] != "a":
        out.append(("FAIL", "该追问的未完结事件没被挑出来：%s" % [x["id"] for x in p]))
    # 6) 提过一次就不再追问
    p2 = store.pending(now=now + 400, min_age=300)
    if p2:
        p2[0]["_probe"] = True
    store.bump("a")
    p3 = store.pending(now=now + 400, min_age=300)
    if any(x["id"] == "a" for x in p3):
        out.append(("FAIL", "提过一次的还在候选里（会反复问同一件事）"))
    # 7) 关键词抽取不能把停用字当关键词
    k = _kw("我今天真的是有点累了")
    if any(len(w) == 1 for w in k):
        out.append(("WARN", "关键词里有单字：%s" % k))
    # 8) 显著度单调：带数字的必须高于空泛的
    if salience("激光器 532nm 掉了 30%") <= salience("有点累"):
        out.append(("FAIL", "显著度没区分具体与空泛"))
    return out


if __name__ == "__main__":
    import sys
    st = Store(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "..", "host", "logs", "episodes.jsonl"))
    print("库：%s  %s" % (st.path, st.stats()))
    for lv, msg in check():
        print("  %-4s %s" % (lv, msg))
    if len(sys.argv) > 1:
        print("\n查：", sys.argv[1])
        r = st.recall(sys.argv[1])
        print("  召回：", (r["text"], r["_score"], r["_why"]) if r else "（没有相关的，不回）")
        print("  追问：", [(x["text"][:24], x["_score"]) for x in st.pending()])
