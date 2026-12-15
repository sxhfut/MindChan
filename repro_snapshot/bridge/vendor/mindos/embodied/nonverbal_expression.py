"""
非语言表达模块 (Non-verbal Expression Module, NEM)
将心智状态（PAD情绪向量）映射为面部表情（FACS动作单元）和肢体动作指令

FACS 动作单元 (Action Units) 说明：
  AU1  - 内眉上扬 (Inner Brow Raise)       → 担忧、悲伤
  AU2  - 外眉上扬 (Outer Brow Raise)       → 惊讶
  AU4  - 皱眉 (Brow Lowerer)               → 愤怒、困惑
  AU5  - 上眼睑抬起 (Upper Lid Raiser)     → 惊讶、恐惧
  AU6  - 颧肌收缩 (Cheek Raiser)           → 真实微笑
  AU7  - 眼睑收紧 (Lid Tightener)          → 愤怒、专注
  AU9  - 鼻皱 (Nose Wrinkler)              → 厌恶
  AU12 - 嘴角上扬 (Lip Corner Puller)      → 微笑
  AU15 - 嘴角下拉 (Lip Corner Depressor)   → 悲伤
  AU17 - 下巴抬起 (Chin Raiser)            → 轻蔑、不满
  AU20 - 嘴唇横向拉伸 (Lip Stretcher)      → 恐惧
  AU23 - 嘴唇收紧 (Lip Tightener)          → 愤怒
  AU25 - 嘴唇分开 (Lips Part)              → 惊讶、说话
  AU26 - 下颌下降 (Jaw Drop)               → 极度惊讶
  AU43 - 眼睛微闭 (Eyes Closed)            → 思考、疲惫
  AU45 - 眨眼 (Blink)                      → 自然眨眼
"""

import random
import re
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any


@dataclass
class PADVector:
    """PAD 情绪向量"""
    valence: float = 0.0     # 愉悦度 [-1, 1]
    arousal: float = 0.0     # 唤醒度 [-1, 1]
    dominance: float = 0.0   # 支配度 [-1, 1]


@dataclass
class ExpressionFrame:
    """单帧表情状态"""
    facs: Dict[str, float] = field(default_factory=dict)  # AU -> 强度 [0, 1]
    duration_ms: int = 500
    label: str = ""


@dataclass
class ActionCommand:
    """肢体动作指令"""
    action_type: str      # 动作类型
    intensity: float      # 强度 [0, 1]
    duration_ms: int      # 持续时间
    description: str      # 中文描述


@dataclass
class MultimodalInstruction:
    """多模态指令（时序对齐的表情+动作+语音）"""
    timestamp_ms: int
    instruction_type: str   # "expression" | "action" | "speech" | "pause"
    content: dict
    description: str = ""


class NonverbalExpressionModule:
    """
    非语言表达模块
    
    核心功能：
    1. PAD → FACS 映射（情绪到面部表情）
    2. 副语言行为 → 动作映射（停顿/犹豫 → 肢体动作）
    3. 多模态时序对齐（生成可执行的指令序列）
    """

    # ============================================================
    # PAD 情绪 → FACS 动作单元映射表
    # 基于 Ekman 基本情绪理论 + Russell 环形情绪模型
    # ============================================================
    EMOTION_FACS_MAP = {
        # 情绪名称: (PAD区间判断函数, FACS字典, 中文描述)
        "joy": {
            "condition": lambda p: p.valence > 0.4 and p.arousal > 0.1,
            "facs": {"AU6": 0.7, "AU12": 0.8, "AU25": 0.3},
            "label": "喜悦"
        },
        "content": {
            "condition": lambda p: p.valence > 0.2 and -0.2 < p.arousal < 0.2,
            "facs": {"AU6": 0.4, "AU12": 0.5},
            "label": "满足"
        },
        "surprise": {
            "condition": lambda p: p.arousal > 0.6 and abs(p.valence) < 0.4,
            "facs": {"AU1": 0.7, "AU2": 0.8, "AU5": 0.7, "AU25": 0.6, "AU26": 0.4},
            "label": "惊讶"
        },
        "fear": {
            "condition": lambda p: p.valence < -0.3 and p.arousal > 0.4 and p.dominance < -0.2,
            "facs": {"AU1": 0.8, "AU4": 0.5, "AU5": 0.7, "AU20": 0.6, "AU25": 0.5},
            "label": "恐惧"
        },
        "anger": {
            "condition": lambda p: p.valence < -0.3 and p.arousal > 0.3 and p.dominance > 0.0,
            "facs": {"AU4": 0.9, "AU5": 0.4, "AU7": 0.7, "AU23": 0.6, "AU25": 0.4},
            "label": "愤怒"
        },
        "sadness": {
            "condition": lambda p: p.valence < -0.3 and p.arousal < 0.0,
            "facs": {"AU1": 0.7, "AU4": 0.4, "AU15": 0.6, "AU17": 0.3, "AU43": 0.4},
            "label": "悲伤"
        },
        "disgust": {
            "condition": lambda p: p.valence < -0.4 and p.dominance > 0.1,
            "facs": {"AU9": 0.8, "AU15": 0.4, "AU17": 0.5},
            "label": "厌恶"
        },
        "contempt": {
            "condition": lambda p: p.valence < -0.2 and p.dominance > 0.4,
            "facs": {"AU12": 0.3, "AU14": 0.7, "AU17": 0.4},
            "label": "轻蔑"
        },
        "anxiety": {
            "condition": lambda p: p.valence < -0.1 and p.arousal > 0.2 and p.dominance < 0.0,
            "facs": {"AU1": 0.5, "AU4": 0.4, "AU7": 0.4, "AU20": 0.3},
            "label": "焦虑"
        },
        "thinking": {
            "condition": lambda p: abs(p.valence) < 0.2 and p.arousal < 0.1,
            "facs": {"AU4": 0.3, "AU43": 0.5, "AU17": 0.2},
            "label": "思考"
        },
        "neutral": {
            "condition": lambda p: True,  # 默认
            "facs": {"AU45": 0.3},
            "label": "中性"
        }
    }

    # ============================================================
    # 副语言行为 → 肢体动作映射
    # ============================================================
    PARALANGUAGE_ACTIONS = {
        "hesitation": [
            ActionCommand("gaze_away", 0.6, 400, "目光短暂移开（向上或向侧）"),
            ActionCommand("head_tilt", 0.4, 300, "头部轻微侧倾"),
            ActionCommand("lip_press", 0.5, 200, "嘴唇轻微收紧"),
        ],
        "pause": [
            ActionCommand("gaze_down", 0.5, 500, "目光向下（思考状）"),
            ActionCommand("slow_blink", 0.4, 300, "缓慢眨眼"),
            ActionCommand("slight_nod", 0.3, 400, "轻微点头"),
        ],
        "stutter": [
            ActionCommand("micro_expression_tension", 0.7, 200, "面部微表情紧张"),
            ActionCommand("hand_gesture_stop", 0.4, 300, "手势短暂停顿"),
        ],
        "self_correction": [
            ActionCommand("head_shake_slight", 0.5, 400, "轻微摇头（否定自己）"),
            ActionCommand("hand_gesture_wave", 0.4, 300, "手势挥动（否定）"),
            ActionCommand("gaze_away", 0.4, 200, "目光短暂移开"),
        ],
        "filler": [
            ActionCommand("eyebrow_raise_slight", 0.3, 200, "眉毛轻微上扬"),
            ActionCommand("hand_gesture_open", 0.4, 400, "手掌张开（表示开放）"),
        ],
        "lengthening": [
            ActionCommand("gaze_up", 0.5, 600, "目光向上（回忆/思考）"),
            ActionCommand("slow_exhale", 0.4, 500, "缓慢呼气（可见肩部下沉）"),
        ],
    }

    # ============================================================
    # 情绪强度 → 动作幅度映射
    # ============================================================
    EMOTION_BODY_ACTIONS = {
        "joy": [
            ActionCommand("smile_with_eyes", 0.8, 1000, "眼角上扬的真实微笑"),
            ActionCommand("slight_lean_forward", 0.5, 500, "身体微微前倾（参与感）"),
            ActionCommand("open_gesture", 0.6, 600, "手势开放舒展"),
        ],
        "sadness": [
            ActionCommand("shoulders_drop", 0.7, 1500, "肩膀下沉"),
            ActionCommand("gaze_down", 0.6, 800, "目光向下"),
            ActionCommand("slow_breathing", 0.5, 2000, "呼吸变缓"),
        ],
        "anger": [
            ActionCommand("jaw_tighten", 0.8, 500, "下颌收紧"),
            ActionCommand("posture_stiffen", 0.7, 800, "身体姿态变硬"),
            ActionCommand("gaze_direct", 0.9, 1000, "目光直视（对抗性）"),
        ],
        "fear": [
            ActionCommand("body_tense", 0.8, 600, "身体紧绷"),
            ActionCommand("gaze_dart", 0.7, 400, "目光快速移动"),
            ActionCommand("slight_lean_back", 0.6, 500, "身体微微后仰（回避）"),
        ],
        "anxiety": [
            ActionCommand("hand_fidget", 0.6, 2000, "手部小动作（摩挲、搓手）"),
            ActionCommand("weight_shift", 0.5, 1000, "重心轻微转移"),
            ActionCommand("gaze_avoid", 0.5, 600, "目光回避"),
        ],
        "thinking": [
            ActionCommand("chin_touch", 0.5, 1000, "手触下巴（思考姿态）"),
            ActionCommand("gaze_up_left", 0.6, 800, "目光向上左方（视觉回忆）"),
            ActionCommand("slow_nod", 0.4, 600, "缓慢点头"),
        ],
        "neutral": [
            ActionCommand("natural_blink", 0.3, 200, "自然眨眼"),
            ActionCommand("relaxed_posture", 0.5, 1000, "放松的姿态"),
        ],
    }

    def __init__(self, personality: Optional[Any] = None):
        """
        Args:
            personality: OCEANPersonality 实例（来自 hls/stimulus_perception.py）。
                         传入后，FACS 强度和肢体动作将根据个体人格特质进行调制：
                         - neuroticism（神经质）：放大负性情绪的面部表达强度
                         - extraversion（外向性）：放大表情整体幅度和肢体动作频率
                         - agreeableness（宜人性）：增强共情类表情（AU6 真实微笑）
                         - openness（开放性）：增加表情的多样性和自发动作
                         - conscientiousness（尽责性）：抑制冲动性表达，增加表情控制
        """
        self.personality = personality  # OCEANPersonality | None

    def _get_personality_modulation(self) -> Dict[str, float]:
        """计算人格调制系数字典（v26.2 新增）
        
        返回各维度的调制系数，用于在 pad_to_facs 和 get_body_actions 中
        对基础强度进行个性化缩放。
        """
        if self.personality is None:
            return {
                "expression_amplifier": 1.0,   # 表情整体幅度
                "negative_amplifier": 1.0,     # 负性情绪放大
                "empathy_boost": 0.0,           # 共情表情增益（AU6）
                "impulse_suppressor": 0.0,      # 冲动抑制（尽责性）
                "action_frequency": 1.0,        # 肢体动作频率
                "expression_diversity": 0.5,    # 表情多样性
            }
        p = self.personality
        return {
            # 外向性高 → 表情幅度更大、更外显
            "expression_amplifier": 0.7 + 0.6 * p.extraversion,
            # 神经质高 → 负性情绪（焦虑/恐惧/悲伤）的面部表达更强烈
            "negative_amplifier": 1.0 + 0.5 * p.neuroticism,
            # 宜人性高 → AU6（颧肌收缩，真实微笑）更容易被激活
            "empathy_boost": 0.3 * p.agreeableness,
            # 尽责性高 → 情绪表达更受控，抑制冲动性表情
            "impulse_suppressor": 0.3 * p.conscientiousness,
            # 外向性高 → 肢体动作更频繁
            "action_frequency": 0.5 + 1.0 * p.extraversion,
            # 开放性高 → 表情更丰富多样（随机扰动范围更大）
            "expression_diversity": p.openness,
        }

    def detect_emotion(self, pad: PADVector) -> str:
        """根据 PAD 向量检测主导情绪"""
        for emotion_name, emotion_data in self.EMOTION_FACS_MAP.items():
            if emotion_name == "neutral":
                continue
            if emotion_data["condition"](pad):
                return emotion_name
        return "neutral"

    def pad_to_facs(self, pad: PADVector) -> ExpressionFrame:
        """将 PAD 情绪向量转化为 FACS 表情帧（v26.2：人格条件化调制）"""
        emotion = self.detect_emotion(pad)
        emotion_data = self.EMOTION_FACS_MAP[emotion]
        # 根据情绪强度（PAD向量模长）调整 AU 强度
        intensity = min(1.0, (pad.valence**2 + pad.arousal**2 + pad.dominance**2) ** 0.5)
        # [v26.2] 获取人格调制系数
        mod = self._get_personality_modulation()
        # 判断是否为负性情绪（用于 negative_amplifier）
        is_negative = emotion in ("fear", "anger", "sadness", "disgust", "anxiety", "contempt")
        # 判断是否为冲动性情绪（用于 impulse_suppressor）
        is_impulsive = emotion in ("anger", "disgust", "contempt")
        facs = {}
        for au, base_intensity in emotion_data["facs"].items():
            # 基础强度 × 情绪强度
            au_val = base_intensity * intensity
            # [v26.2] 人格调制：外向性放大整体幅度
            au_val *= mod["expression_amplifier"]
            # [v26.2] 神经质放大负性情绪表达
            if is_negative:
                au_val *= mod["negative_amplifier"]
            # [v26.2] 尽责性抑制冲动性表情
            if is_impulsive:
                au_val *= (1.0 - mod["impulse_suppressor"] * 0.5)
            # [v26.2] 开放性决定随机扰动范围（更开放 = 更多样化）
            noise_range = 0.03 + 0.08 * mod["expression_diversity"]
            noise = random.uniform(-noise_range, noise_range)
            facs[au] = max(0.0, min(1.0, au_val + noise))
        # [v26.2] 宜人性增益：高宜人性个体在正向情绪下 AU6（真实微笑）更强
        if emotion in ("joy", "content") and mod["empathy_boost"] > 0:
            facs["AU6"] = min(1.0, facs.get("AU6", 0.0) + mod["empathy_boost"])
        # 始终保留自然眨眼（眨眼频率也受神经质影响：高神经质 → 更频繁眨眼）
        blink_base = 0.3
        if self.personality is not None:
            blink_base += 0.15 * self.personality.neuroticism
        facs["AU45"] = min(1.0, blink_base)
        # [v26.2] 表情持续时间：外向性高 → 表情持续更长；内向者表情更短促
        duration_base = 400 + int(300 * (mod["expression_amplifier"] - 0.7) / 0.6)
        duration = max(300, min(1200, duration_base + random.randint(-80, 80)))
        return ExpressionFrame(
            facs=facs,
            duration_ms=duration,
            label=emotion_data["label"]
        )

    def get_body_actions(self, pad: PADVector) -> List[ActionCommand]:
        """根据情绪状态获取肢体动作（v26.2：人格条件化动作频率调制）"""
        emotion = self.detect_emotion(pad)
        actions = self.EMOTION_BODY_ACTIONS.get(emotion, self.EMOTION_BODY_ACTIONS["neutral"])
        # [v26.2] 外向性决定动作数量：高外向 → 更多肢体动作；内向 → 更克制
        mod = self._get_personality_modulation()
        freq = mod["action_frequency"]  # [0.5, 1.5]
        # 基础动作数 1-2，外向性高可达 3
        max_actions = 1 if freq < 0.7 else (2 if freq < 1.1 else 3)
        n = random.randint(1, min(max_actions, len(actions)))
        selected = random.sample(actions, n)
        # [v26.2] 对每个动作的强度进行人格调制
        modulated = []
        for act in selected:
            new_intensity = max(0.1, min(1.0, act.intensity * freq))
            modulated.append(ActionCommand(
                action_type=act.action_type,
                intensity=new_intensity,
                duration_ms=act.duration_ms,
                description=act.description,
            ))
        return modulated

    def get_paralanguage_actions(self, behaviors: List[str]) -> List[ActionCommand]:
        """根据副语言行为获取对应动作"""
        actions = []
        for behavior in behaviors:
            if behavior in self.PARALANGUAGE_ACTIONS:
                # 每种行为随机选取 1 个动作
                action = random.choice(self.PARALANGUAGE_ACTIONS[behavior])
                actions.append(action)
        return actions

    def generate_multimodal_sequence(
        self,
        spoken_text: str,
        behaviors: List[str],
        pad: PADVector
    ) -> List[MultimodalInstruction]:
        """
        生成时序对齐的多模态指令序列
        
        Args:
            spoken_text: VRM 处理后的口语化文本（含 [pause:Xms] 标签）
            behaviors: VRM 检测到的副语言行为列表
            pad: 当前 PAD 情绪向量
            
        Returns:
            时序对齐的多模态指令序列（JSON 可序列化）
        """
        sequence = []
        current_time = 0

        # 1. 开场表情（在开口说话前先展示情绪）
        expression_frame = self.pad_to_facs(pad)
        sequence.append(MultimodalInstruction(
            timestamp_ms=current_time,
            instruction_type="expression",
            content={
                "facs": expression_frame.facs,
                "duration_ms": expression_frame.duration_ms,
                "emotion_label": expression_frame.label
            },
            description=f"开场表情：{expression_frame.label}"
        ))
        current_time += 100

        # 2. 开场肢体动作
        body_actions = self.get_body_actions(pad)
        for action in body_actions:
            sequence.append(MultimodalInstruction(
                timestamp_ms=current_time,
                instruction_type="action",
                content={
                    "action_type": action.action_type,
                    "intensity": action.intensity,
                    "duration_ms": action.duration_ms
                },
                description=action.description
            ))
        current_time += 200

        # 3. 解析口语文本，处理停顿标签
        parts = re.split(r'(\[pause:\d+ms\])', spoken_text)
        for part in parts:
            pause_match = re.match(r'\[pause:(\d+)ms\]', part)
            if pause_match:
                pause_ms = int(pause_match.group(1))
                # 停顿时添加对应动作
                sequence.append(MultimodalInstruction(
                    timestamp_ms=current_time,
                    instruction_type="pause",
                    content={"duration_ms": pause_ms},
                    description=f"停顿 {pause_ms}ms"
                ))
                # 停顿期间的动作
                pause_action = random.choice(self.PARALANGUAGE_ACTIONS["pause"])
                sequence.append(MultimodalInstruction(
                    timestamp_ms=current_time,
                    instruction_type="action",
                    content={
                        "action_type": pause_action.action_type,
                        "intensity": pause_action.intensity,
                        "duration_ms": pause_ms
                    },
                    description=pause_action.description
                ))
                current_time += pause_ms
            elif part.strip():
                # 正常语音片段
                # 估算语音时长（中文约 5 字/秒）
                char_count = len(re.sub(r'\s', '', part))
                speech_duration = max(500, char_count * 200)
                sequence.append(MultimodalInstruction(
                    timestamp_ms=current_time,
                    instruction_type="speech",
                    content={"text": part, "duration_ms": speech_duration},
                    description=f"说话：{part[:20]}..."
                ))
                current_time += speech_duration

        # 4. 副语言行为对应的动作
        para_actions = self.get_paralanguage_actions(behaviors)
        for i, action in enumerate(para_actions):
            # 分散在对话过程中
            action_time = int(current_time * (i + 1) / (len(para_actions) + 1))
            sequence.append(MultimodalInstruction(
                timestamp_ms=action_time,
                instruction_type="action",
                content={
                    "action_type": action.action_type,
                    "intensity": action.intensity,
                    "duration_ms": action.duration_ms
                },
                description=action.description
            ))

        # 5. 结尾表情（回归基线）
        sequence.append(MultimodalInstruction(
            timestamp_ms=current_time + 200,
            instruction_type="expression",
            content={
                "facs": {"AU45": 0.3, "AU12": 0.2 if pad.valence > 0 else 0.0},
                "duration_ms": 500,
                "emotion_label": "回归基线"
            },
            description="表情回归基线"
        ))

        # 按时间戳排序
        sequence.sort(key=lambda x: x.timestamp_ms)
        return sequence

    def format_sequence_for_display(self, sequence: List[MultimodalInstruction]) -> str:
        """将多模态指令序列格式化为可读文本"""
        lines = []
        for inst in sequence:
            t = inst.timestamp_ms
            if inst.instruction_type == "expression":
                facs_str = ", ".join([f"{k}={v:.2f}" for k, v in inst.content["facs"].items()])
                lines.append(f"[{t:5d}ms] 😊 表情 [{inst.content.get('emotion_label', '')}]: {facs_str}")
            elif inst.instruction_type == "action":
                lines.append(f"[{t:5d}ms] 🤸 动作: {inst.description} (强度={inst.content['intensity']:.1f})")
            elif inst.instruction_type == "speech":
                text_preview = inst.content['text'][:30].replace('\n', ' ')
                lines.append(f"[{t:5d}ms] 💬 语音: 「{text_preview}」")
            elif inst.instruction_type == "pause":
                lines.append(f"[{t:5d}ms] ⏸️  停顿: {inst.content['duration_ms']}ms")
        return "\n".join(lines)


# ============================================================
# 快速演示
# ============================================================
if __name__ == "__main__":
    nem = NonverbalExpressionModule()

    test_cases = [
        {
            "label": "场景1：焦虑状态",
            "pad": PADVector(valence=-0.3, arousal=0.6, dominance=-0.4),
            "spoken_text": "那个...那个... 我...我觉得[pause:500ms]这件事，你知道的，[pause:300ms]可能需要再想想。",
            "behaviors": ["hesitation", "stutter", "pause", "filler"]
        },
        {
            "label": "场景2：喜悦状态",
            "pad": PADVector(valence=0.7, arousal=0.5, dominance=0.4),
            "spoken_text": "哎！就是！今天天气真的很好，我们一起去公园走走吧！",
            "behaviors": ["hesitation"]
        },
        {
            "label": "场景3：深度思考",
            "pad": PADVector(valence=0.0, arousal=-0.2, dominance=0.2),
            "spoken_text": "让我想想... 这个嘛...[pause:800ms]从理论上来说，不对，我的意思是，[pause:400ms]实际上这个问题很复杂。",
            "behaviors": ["hesitation", "pause", "self_correction"]
        },
    ]

    print("=" * 70)
    print("非语言表达模块 (NEM) 演示")
    print("=" * 70)

    for case in test_cases:
        print(f"\n【{case['label']}】")
        print(f"口语文本：{case['spoken_text']}")
        emotion = nem.detect_emotion(case["pad"])
        print(f"检测情绪：{nem.EMOTION_FACS_MAP[emotion]['label']} ({emotion})")
        expression = nem.pad_to_facs(case["pad"])
        facs_str = ", ".join([f"{k}={v:.2f}" for k, v in expression.facs.items()])
        print(f"FACS表情：{facs_str}")
        print(f"\n多模态指令序列：")
        sequence = nem.generate_multimodal_sequence(
            case["spoken_text"], case["behaviors"], case["pad"]
        )
        print(nem.format_sequence_for_display(sequence))
        print("-" * 70)
