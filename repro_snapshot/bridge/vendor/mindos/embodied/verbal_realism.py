"""
口语化真实感模块 (Verbal Realism Module, VRM)
将书面化的 LLM 输出转化为具有副语言行为的口语化表达

副语言行为包括：
- 犹豫词 (Hesitation): "嗯..."、"那个..."、"这个..."
- 停顿 (Pause): [pause: Xms]
- 重复/口吃 (Repetition/Stutter): 重复首词
- 自我修正 (Self-correction): "不对，应该是..."
- 填充词 (Filler): "你知道的"、"就是说"
- 语气词 (Interjection): "哎"、"哦"
- 尾音拖长 (Lengthening): "这个——"
"""

import random
import re
from dataclasses import dataclass
from typing import Optional


@dataclass
class MindState:
    """心智状态快照（VRM 关注的维度）"""
    # PAD 情绪向量 [-1, 1]
    valence: float = 0.0        # 愉悦度：正=高兴，负=悲伤/愤怒
    arousal: float = 0.0        # 唤醒度：正=激动，负=平静/低落
    dominance: float = 0.0      # 支配度：正=自信，负=顺从/紧张

    # 认知状态 [0, 1]
    cognitive_load: float = 0.3  # 认知负荷：高=思考困难
    confidence: float = 0.7      # 自信度：低=不确定

    # 人格特质 [0, 1]
    extraversion: float = 0.5    # 外向性：高=话多，低=话少
    conscientiousness: float = 0.5  # 责任心：高=谨慎，低=随意

    # 关系状态
    intimacy: float = 0.3        # 亲密度：高=更口语化
    social_anxiety: float = 0.2  # 社交焦虑：高=更多犹豫


class VerbalRealismModule:
    """
    口语化真实感模块
    
    核心逻辑：根据心智状态动态调整副语言行为的触发概率和强度
    """

    # 中文犹豫词库（按情绪分类）
    HESITATION_WORDS = {
        "neutral":   ["嗯...", "那个...", "这个...", "就是...", "怎么说呢..."],
        "anxious":   ["那个...那个...", "我...嗯...", "这...这个...", "诶..."],
        "thinking":  ["让我想想...", "嗯，怎么说...", "这个嘛...", "这..."],
        "uncertain": ["可能...吧", "我觉得...不确定", "应该是...吧"],
        "excited":   ["哎！", "哦！", "就是！", "对对对！"],
    }

    # 填充词库
    FILLER_WORDS = {
        "casual":   ["你知道的", "就是说", "反正", "大概", "差不多"],
        "formal":   ["也就是说", "换言之", "从某种程度上"],
        "anxious":  ["对吧", "你明白吗", "是不是"],
    }

    # 自我修正模板
    SELF_CORRECTION_TEMPLATES = [
        "不对，我的意思是",
        "等等，应该说",
        "哦，不是，我是说",
        "嗯...不，其实",
        "让我重新说，",
    ]

    # 停顿标签（毫秒）
    PAUSE_SHORT = 200
    PAUSE_MEDIUM = 500
    PAUSE_LONG = 800

    def __init__(self, mind_state: Optional[MindState] = None):
        self.mind_state = mind_state or MindState()
        self._compute_probabilities()

    def update_state(self, mind_state: MindState):
        """更新心智状态，重新计算触发概率"""
        self.mind_state = mind_state
        self._compute_probabilities()

    def _compute_probabilities(self):
        """根据心智状态计算各副语言行为的触发概率"""
        ms = self.mind_state

        # 犹豫词触发概率：认知负荷高、自信度低、焦虑高时增加
        self.p_hesitation = (
            0.1
            + ms.cognitive_load * 0.3
            + (1 - ms.confidence) * 0.25
            + ms.social_anxiety * 0.2
            - ms.extraversion * 0.1
        )
        self.p_hesitation = max(0.05, min(0.85, self.p_hesitation))

        # 停顿触发概率：低唤醒、高认知负荷时增加
        self.p_pause = (
            0.1
            + ms.cognitive_load * 0.25
            + (1 - ms.arousal) * 0.15
            + ms.social_anxiety * 0.1
        )
        self.p_pause = max(0.05, min(0.7, self.p_pause))

        # 重复/口吃触发概率：高认知负荷+低自信时触发
        self.p_stutter = (
            ms.cognitive_load * 0.2
            + (1 - ms.confidence) * 0.15
            + ms.social_anxiety * 0.15
        )
        self.p_stutter = max(0.0, min(0.5, self.p_stutter))

        # 填充词触发概率：低责任心、高亲密度时增加
        self.p_filler = (
            0.05
            + (1 - ms.conscientiousness) * 0.2
            + ms.intimacy * 0.15
            + ms.extraversion * 0.1
        )
        self.p_filler = max(0.02, min(0.5, self.p_filler))

        # 自我修正触发概率：高认知负荷时增加
        self.p_self_correction = ms.cognitive_load * 0.15
        self.p_self_correction = max(0.0, min(0.3, self.p_self_correction))

        # 尾音拖长触发概率：低唤醒、低支配度时增加
        self.p_lengthening = (
            (1 - ms.arousal) * 0.1
            + (1 - ms.dominance) * 0.1
        )
        self.p_lengthening = max(0.0, min(0.3, self.p_lengthening))

    def _get_hesitation_type(self) -> str:
        """根据心智状态选择犹豫词类型"""
        ms = self.mind_state
        if ms.social_anxiety > 0.6:
            return "anxious"
        elif ms.cognitive_load > 0.7:
            return "thinking"
        elif ms.confidence < 0.4:
            return "uncertain"
        elif ms.arousal > 0.6 and ms.valence > 0.3:
            return "excited"
        else:
            return "neutral"

    def _add_hesitation_to_sentence(self, sentence: str) -> str:
        """在句首添加犹豫词"""
        if random.random() < self.p_hesitation:
            htype = self._get_hesitation_type()
            word = random.choice(self.HESITATION_WORDS[htype])
            # 避免重复添加
            for h_list in self.HESITATION_WORDS.values():
                for h in h_list:
                    if sentence.startswith(h):
                        return sentence
            return f"{word} {sentence}"
        return sentence

    def _add_stutter(self, sentence: str) -> str:
        """在句首添加口吃/重复效果"""
        if random.random() < self.p_stutter and len(sentence) > 2:
            # 取第一个词（1-3个字）
            first_word_len = random.randint(1, min(3, len(sentence)))
            first_word = sentence[:first_word_len]
            return f"{first_word}...{sentence}"
        return sentence

    def _add_pause_after_clause(self, text: str) -> str:
        """在从句后添加停顿标签"""
        if random.random() < self.p_pause:
            # 在逗号后随机添加停顿
            clauses = text.split("，")
            if len(clauses) > 1:
                insert_pos = random.randint(0, len(clauses) - 2)
                ms = self.mind_state
                if ms.cognitive_load > 0.7:
                    pause_ms = self.PAUSE_LONG
                elif ms.arousal < 0.2:
                    pause_ms = self.PAUSE_MEDIUM
                else:
                    pause_ms = self.PAUSE_SHORT
                clauses[insert_pos] += f"[pause:{pause_ms}ms]"
                return "，".join(clauses)
        return text

    def _add_filler(self, text: str) -> str:
        """在句尾或句中随机插入填充词"""
        if random.random() < self.p_filler:
            ms = self.mind_state
            if ms.social_anxiety > 0.5:
                ftype = "anxious"
            elif ms.conscientiousness > 0.6:
                ftype = "formal"
            else:
                ftype = "casual"
            filler = random.choice(self.FILLER_WORDS[ftype])
            # 在句尾添加
            if text.endswith("。") or text.endswith("！") or text.endswith("？"):
                return text[:-1] + f"，{filler}" + text[-1]
            else:
                return text + f"，{filler}"
        return text

    def _add_self_correction(self, text: str) -> str:
        """以一定概率触发自我修正"""
        if random.random() < self.p_self_correction:
            # 找一个逗号分隔的从句，在其后插入修正
            clauses = text.split("，")
            if len(clauses) >= 2:
                correction_template = random.choice(self.SELF_CORRECTION_TEMPLATES)
                insert_pos = random.randint(0, len(clauses) - 2)
                clauses[insert_pos] += f"...{correction_template}"
                return "，".join(clauses)
        return text

    def _add_lengthening(self, text: str) -> str:
        """在某些词后添加尾音拖长"""
        if random.random() < self.p_lengthening:
            # 在"这"、"那"、"就"等词后添加拖长
            trigger_words = ["这", "那", "就", "嗯", "哦"]
            for word in trigger_words:
                if word in text:
                    text = text.replace(word, f"{word}——", 1)
                    break
        return text

    def process(self, original_text: str, mind_state: Optional[MindState] = None) -> dict:
        """
        主处理函数：将书面文本转化为口语化文本
        
        Args:
            original_text: LLM 生成的原始书面回复
            mind_state: 可选，更新心智状态
            
        Returns:
            dict: {
                "spoken_text": 带副语言标签的口语化文本,
                "behaviors": 触发的副语言行为列表,
                "probabilities": 各行为触发概率（用于调试）
            }
        """
        if mind_state:
            self.update_state(mind_state)

        ms = self.mind_state
        behaviors_triggered = []
        
        # 按句子分割处理
        sentences = re.split(r'([。！？])', original_text)
        processed_sentences = []
        
        for i in range(0, len(sentences) - 1, 2):
            sentence = sentences[i]
            punct = sentences[i + 1] if i + 1 < len(sentences) else ""
            
            if not sentence.strip():
                continue

            original_sentence = sentence

            # 1. 口吃/重复（优先级最高，在句首处理）
            sentence = self._add_stutter(sentence)
            if sentence != original_sentence:
                behaviors_triggered.append("stutter")

            # 2. 犹豫词（在句首添加）
            before = sentence
            sentence = self._add_hesitation_to_sentence(sentence)
            if sentence != before:
                behaviors_triggered.append("hesitation")

            # 3. 停顿（在从句后添加）
            before = sentence
            sentence = self._add_pause_after_clause(sentence)
            if sentence != before:
                behaviors_triggered.append("pause")

            # 4. 自我修正
            before = sentence
            sentence = self._add_self_correction(sentence)
            if sentence != before:
                behaviors_triggered.append("self_correction")

            # 5. 尾音拖长
            before = sentence
            sentence = self._add_lengthening(sentence)
            if sentence != before:
                behaviors_triggered.append("lengthening")

            # 6. 填充词（在句尾添加）
            before = sentence + punct
            full = self._add_filler(sentence + punct)
            if full != before:
                behaviors_triggered.append("filler")
                processed_sentences.append(full)
            else:
                processed_sentences.append(sentence + punct)

        spoken_text = "".join(processed_sentences)
        
        return {
            "spoken_text": spoken_text,
            "behaviors": list(set(behaviors_triggered)),
            "probabilities": {
                "hesitation": round(self.p_hesitation, 3),
                "pause": round(self.p_pause, 3),
                "stutter": round(self.p_stutter, 3),
                "filler": round(self.p_filler, 3),
                "self_correction": round(self.p_self_correction, 3),
                "lengthening": round(self.p_lengthening, 3),
            }
        }


# ============================================================
# 快速演示
# ============================================================
if __name__ == "__main__":
    vrm = VerbalRealismModule()

    test_cases = [
        {
            "label": "场景1：高度紧张（高认知负荷 + 高焦虑 + 低自信）",
            "state": MindState(
                valence=-0.3, arousal=0.7, dominance=-0.5,
                cognitive_load=0.85, confidence=0.2,
                social_anxiety=0.8, extraversion=0.3
            ),
            "text": "我觉得这件事情确实很复杂，需要从多个角度来考虑，不能简单地下结论。"
        },
        {
            "label": "场景2：轻松愉快（低认知负荷 + 高亲密度 + 高外向）",
            "state": MindState(
                valence=0.7, arousal=0.5, dominance=0.4,
                cognitive_load=0.2, confidence=0.8,
                intimacy=0.8, extraversion=0.8, conscientiousness=0.3
            ),
            "text": "今天天气真的很好，我们一起去公园走走吧，放松一下心情。"
        },
        {
            "label": "场景3：深度思考（高认知负荷 + 低唤醒 + 中等自信）",
            "state": MindState(
                valence=0.0, arousal=0.2, dominance=0.3,
                cognitive_load=0.75, confidence=0.5,
                social_anxiety=0.3, conscientiousness=0.7
            ),
            "text": "从理论上来说，这个方案有其合理性，但实际执行中可能会遇到一些问题。"
        },
        {
            "label": "场景4：悲伤低落（负愉悦 + 低唤醒 + 低支配）",
            "state": MindState(
                valence=-0.6, arousal=-0.4, dominance=-0.4,
                cognitive_load=0.4, confidence=0.35,
                social_anxiety=0.5, intimacy=0.6
            ),
            "text": "我最近状态不太好，感觉很多事情都不顺利，有点不知道该怎么办。"
        },
    ]

    print("=" * 70)
    print("口语化真实感模块 (VRM) 演示")
    print("=" * 70)

    for case in test_cases:
        print(f"\n【{case['label']}】")
        print(f"原始文本：{case['text']}")
        result = vrm.process(case["text"], case["state"])
        print(f"口语输出：{result['spoken_text']}")
        print(f"触发行为：{', '.join(result['behaviors']) if result['behaviors'] else '无'}")
        print(f"触发概率：犹豫={result['probabilities']['hesitation']:.2f}, "
              f"停顿={result['probabilities']['pause']:.2f}, "
              f"口吃={result['probabilities']['stutter']:.2f}, "
              f"填充={result['probabilities']['filler']:.2f}")
        print("-" * 70)
