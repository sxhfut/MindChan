// 由 tools/emo_table.py 生成，**不要手改**。改表请改那个脚本。
// 71 张脸的族与梯度；优先级 = 数组顺序。
#pragma once

// 标量枚举：固件里用 float sv[EMO_NS] 承载，下标即语义。
// 为什么不用 strcmp 查名：24 个标量 × 5Hz 不是性能问题，
// 是**拼错一个字母就静默落到 0** 的问题 —— 枚举让编译器先骂一遍。
enum EmoScalar : uint8_t {
    EMO_alert = 0,
    EMO_attend = 1,
    EMO_cog = 2,
    EMO_joy = 3,
    EMO_play = 4,
    EMO_pride = 5,
    EMO_arousal_hi = 6,
    EMO_care = 7,
    EMO_down = 8,
    EMO_grief = 9,
    EMO_resign = 10,
    EMO_annoy = 11,
    EMO_anger = 12,
    EMO_disgust = 13,
    EMO_fear = 14,
    EMO_selfc = 15,
    EMO_body_tire = 16,
    EMO_body_dizzy = 17,
    EMO_body_comfort = 18,
    EMO_body_pain = 19,
    EMO_tempcold = 20,
    EMO_temphot = 21,
    EMO_resolve = 22,
    EMO_startle_now = 23,
    EMO_NS
};

struct EmoLevel { const char* name; float hi; };
struct EmoFamily { const char* scalar; uint8_t idx; float enter;
                   const EmoLevel* lv; int n; bool hard; };

static const EmoLevel kLv0[] = {
    {"startled", 9.90f},
};
static const EmoLevel kLv1[] = {
    {"in_pain", 9.90f},
};
static const EmoLevel kLv2[] = {
    {"uneasy", 0.30f},
    {"anxious", 0.48f},
    {"afraid", 0.66f},
    {"panicked", 0.84f},
    {"horrified", 9.90f},
};
static const EmoLevel kLv3[] = {
    {"dizzy", 0.72f},
    {"fainting", 0.88f},
    {"sick", 9.90f},
};
static const EmoLevel kLv4[] = {
    {"content", 0.52f},
    {"drowsy", 0.66f},
    {"sleepy", 0.80f},
    {"waking", 0.90f},
    {"relieved", 9.90f},
};
static const EmoLevel kLv5[] = {
    {"tired", 0.72f},
    {"resigned", 0.88f},
    {"waking", 9.90f},
};
static const EmoLevel kLv6[] = {
    {"hot", 9.90f},
};
static const EmoLevel kLv7[] = {
    {"cold", 9.90f},
};
static const EmoLevel kLv8[] = {
    {"annoyed", 0.28f},
    {"irritated", 0.46f},
    {"impatient", 0.60f},
    {"indignant", 0.72f},
    {"angry", 0.84f},
    {"furious", 0.94f},
    {"contemptuous", 9.90f},
};
static const EmoLevel kLv9[] = {
    {"disgusted", 9.90f},
};
static const EmoLevel kLv10[] = {
    {"awkward", 0.50f},
    {"skeptical", 0.72f},
    {"sarcastic", 9.90f},
};
static const EmoLevel kLv11[] = {
    {"melancholy", 0.35f},
    {"pity", 0.55f},
    {"sad", 0.72f},
    {"grieving", 0.86f},
    {"regretful", 9.90f},
};
static const EmoLevel kLv12[] = {
    {"down", 0.38f},
    {"disappointed", 0.56f},
    {"lonely", 0.74f},
    {"ashamed", 0.87f},
    {"guilty", 9.90f},
};
static const EmoLevel kLv13[] = {
    {"blank", 0.68f},
    {"bored", 0.82f},
    {"calm", 9.90f},
};
static const EmoLevel kLv14[] = {
    {"shy", 0.45f},
    {"embarrassed", 0.70f},
    {"awkward", 9.90f},
};
static const EmoLevel kLv15[] = {
    {"thinking", 0.30f},
    {"curious", 0.44f},
    {"confused", 0.56f},
    {"bewildered", 0.68f},
    {"surprised", 0.78f},
    {"astonished", 0.87f},
    {"awe", 0.94f},
    {"impressed", 9.90f},
};
static const EmoLevel kLv16[] = {
    {"amused", 0.45f},
    {"playful", 0.60f},
    {"teasing", 0.76f},
    {"smug", 0.88f},
    {"sarcastic", 9.90f},
};
static const EmoLevel kLv17[] = {
    {"proud", 0.62f},
    {"smug", 9.90f},
};
static const EmoLevel kLv18[] = {
    {"eager", 0.60f},
    {"excited", 0.80f},
    {"ecstatic", 9.90f},
};
static const EmoLevel kLv19[] = {
    {"grateful", 0.38f},
    {"touched", 0.58f},
    {"love", 0.76f},
    {"relieved", 9.90f},
};
static const EmoLevel kLv20[] = {
    {"content", 0.30f},
    {"smile", 0.46f},
    {"happy", 0.62f},
    {"delighted", 0.80f},
    {"ecstatic", 9.90f},
};
static const EmoLevel kLv21[] = {
    {"determined", 9.90f},
};
static const EmoLevel kLv22[] = {
    {"attentive", 0.60f},
    {"focused", 9.90f},
};
static const EmoLevel kLv23[] = {
    {"blank", 0.15f},
    {"calm", 0.35f},
    {"neutral", 9.90f},
};

static const EmoFamily kFamilies[] = {
    {"startle_now", EMO_startle_now, 0.05f, kLv0, 1, true},
    {"body_pain", EMO_body_pain, 0.15f, kLv1, 1, true},
    {"fear", EMO_fear, 0.18f, kLv2, 5, true},
    {"body_dizzy", EMO_body_dizzy, 0.15f, kLv3, 3, true},
    {"body_comfort", EMO_body_comfort, 0.40f, kLv4, 5, false},
    {"body_tire", EMO_body_tire, 0.55f, kLv5, 3, false},
    {"temphot", EMO_temphot, 0.50f, kLv6, 1, false},
    {"tempcold", EMO_tempcold, 0.50f, kLv7, 1, false},
    {"anger", EMO_anger, 0.20f, kLv8, 7, false},
    {"disgust", EMO_disgust, 0.30f, kLv9, 1, false},
    {"annoy", EMO_annoy, 0.35f, kLv10, 3, false},
    {"grief", EMO_grief, 0.25f, kLv11, 5, false},
    {"down", EMO_down, 0.25f, kLv12, 5, false},
    {"resign", EMO_resign, 0.55f, kLv13, 3, false},
    {"selfc", EMO_selfc, 0.30f, kLv14, 3, false},
    {"cog", EMO_cog, 0.15f, kLv15, 8, false},
    {"play", EMO_play, 0.30f, kLv16, 5, false},
    {"pride", EMO_pride, 0.45f, kLv17, 2, false},
    {"arousal_hi", EMO_arousal_hi, 0.45f, kLv18, 3, false},
    {"care", EMO_care, 0.25f, kLv19, 4, false},
    {"joy", EMO_joy, 0.18f, kLv20, 5, false},
    {"resolve", EMO_resolve, 0.50f, kLv21, 1, false},
    {"attend", EMO_attend, 0.40f, kLv22, 2, false},
    {"alert", EMO_alert, 0.00f, kLv23, 3, false},
};
static const int kFamilyN = 24;
static const int kScalarN = 24;

// 选脸：族按顺序竞争，第一个「进来了」的族决定脸，族内按标量选档。
// 这是**唯一**允许把标量变表情名的地方 —— 出口只有一个，才谈得上协调。
static inline const char* emoSelect(const float* sv, const char** famOut)
{
    for (int f = 0; f < kFamilyN; f++) {
        const EmoFamily& F = kFamilies[f];
        const float v = sv[F.idx];
        if (v < F.enter) continue;
        for (int i = 0; i < F.n; i++) {
            if (v < F.lv[i].hi) {
                if (famOut) *famOut = F.scalar;
                return F.lv[i].name;
            }
        }
    }
    if (famOut) *famOut = "alert";
    return "neutral";
}

// 这一族按 liftTo 选档；族没激活返回 nullptr。
// 为什么是**设定**而不是 max(环境值, 意图值)：
// 意图表达的是「此刻在做什么」，不是「此刻心情总和」。人正笑着，被问一句
// 也会先收住表情再回答。取大会让同一句 intent 在不同心情下给出不同的脸，
// 于是「模型说 smalltalk → 设备给 content」这件事就永远无法被断言。
// 注意只是选档时用了 liftTo，sv 本身不被改写 —— 环境量保持干净。
static inline const char* emoSelectIn(const float* sv, uint8_t scalarIdx,
                                       float liftTo, const char** famOut)
{
    for (int f = 0; f < kFamilyN; f++) {
        const EmoFamily& F = kFamilies[f];
        if (F.idx != scalarIdx) continue;
        const float v = liftTo;      // **设定**，不是取大。
        if (v < F.enter) return nullptr;
        for (int i = 0; i < F.n; i++)
            if (v < F.lv[i].hi) { if (famOut) *famOut = F.scalar; return F.lv[i].name; }
    }
    return nullptr;
}

// 层级的落地：L0 反射 > L2 意图 > L1 环境。
// 有意图时只在**它自己那一族**里选档，除非某个 hard 族（惊吓/挤压/恐惧/前庭）
// 已越过门槛 —— 身体在说「现在有事」的时候，演什么都假。
static inline const char* emoSelectIntent(const float* sv, bool intentOn,
                                           uint8_t actScalar, float intentVal,
                                           const char** famOut)
{
    if (intentOn) {
        bool body = false;
        for (int f = 0; f < kFamilyN; f++) {
            const EmoFamily& F = kFamilies[f];
            if (F.hard && sv[F.idx] >= F.enter) { body = true; break; }
        }
        if (!body) {
            const char* n = emoSelectIn(sv, actScalar, intentVal, famOut);
            if (n) return n;
        }
    }
    return emoSelect(sv, famOut);
}

// ── L2 意图：act 是语义，不是脸名。v = lo + lvl*(hi-lo)，抬标量、不占覆盖槽。
enum IntentAct : uint8_t {
    ACT_ask = 0,
    ACT_admit = 1,
    ACT_propose = 2,
    ACT_comfort = 3,
    ACT_think = 4,
    ACT_greet = 5,
    ACT_smalltalk = 6,
    ACT_answer = 7,
    ACT_listen = 8,
    ACT_ack = 9,
    ACT_NS
};
struct ActDef { const char* name; uint8_t idx; float lo, hi; uint8_t flags; };
static const uint8_t ACTF_TURN_LISTEN = 1;   // 这条意图还要把话轮推进 Listening
static const ActDef kActs[] = {
    {"ask", EMO_cog, 0.32f, 0.43f, 0},
    {"admit", EMO_cog, 0.18f, 0.29f, 0},
    {"propose", EMO_arousal_hi, 0.46f, 0.59f, 0},
    {"comfort", EMO_care, 0.40f, 0.57f, 0},
    {"think", EMO_cog, 0.20f, 0.28f, 0},
    {"greet", EMO_joy, 0.32f, 0.78f, 0},
    {"smalltalk", EMO_joy, 0.20f, 0.45f, 0},
    {"answer", EMO_attend, 0.42f, 0.58f, 0},
    {"listen", EMO_attend, 0.42f, 0.55f, ACTF_TURN_LISTEN},
    {"ack", EMO_attend, 0.41f, 0.50f, 0},
};
static const int kActN = 10;

/* ── act 的**姿态**：一句话期间身体是什么形状 ────────────────────────────
 *
 * 原来 act 只管脸。于是"它说'我想想'"这句话，脸是塌下来的困惑，
 * 身体却停在上一句话的姿势里 —— 因为姿态只有宿主拼 `body:` 帧才有。
 * 宿主没拼（或者根本不知道这种场合该配什么姿势），它就只剩一张贴纸。
 *
 * 这张表和 `kActs` **同序同长**（`verify_envelope.py` 有断言：两处按名字逐条对齐），
 * 因为它们是同一件事的两个面：act 决定**脸**，也决定**身体**。
 *
 * 单位与符号（和 `body:` 那套一致，别另造尺子）：
 *   lean  raw pitch 偏置，**正 = 抬头**（pitch 增大 = 镜头上抬，实测过）。
 *         ±150 ≈ ±30°，取 30~70 已经是"看得出塌下去/抬起来"的量级。
 *   gy    注视俯仰偏移 -1..1（×170 raw）。正 = 看上：思考、追问、迎上去。
 *         负 = 垂下：示弱、被安慰、认输。**这一条比任何脸都更像"人在想事"**。
 *   gx    注视偏航 -1..1（×230 raw）。负 = 往一侧偏（思考时视线离开对方）。
 *   amp   呼吸幅度 0..1（×46 raw）。紧张起伏大，低落浅。
 *   hz    呼吸频率 Hz。平静 0.22 左右，兴致上来升到 0.36。
 *   trem  微颤 0..1。只有 `admit` 给一点：认输时手是不稳的，别的都不给 ——
 *         微颤一旦常驻就成了"机体故障"，而不是情绪。
 *
 * 数值是**占位值**（按上面那张量表拍的），现场看观感再调；
 * 但它们的**符号和相对关系**是有理由的，改之前先读这段。
 */
struct ActMotion {
    float lean, gx, gy, amp, hz, trem;
    /* 手势：这条 act 装上的**同时**点一下头（0 = 不点）。连续姿态是"身子是什么形状"，
     * 手势是"这一下做了什么动作"——两件事，所以分两个字段。
     * 只给 greet / ack：打招呼和附和本质上就是"点一下头"。
     * 不给 propose（它是"迎上来"）、不给 listen（它已经在抬着头听）。 */
    int16_t nodMs;
};
static const ActMotion kActMotion[] = {
    /* ask      */ {  20.0f,  0.00f,  0.30f, 0.28f, 0.28f, 0.00f,    0},
    /* admit    */ { -55.0f, -0.25f, -0.30f, 0.22f, 0.20f, 0.12f,    0},
    /* propose  */ {  45.0f,  0.10f,  0.15f, 0.42f, 0.36f, 0.00f,    0},
    /* comfort  */ { -65.0f, -0.20f, -0.20f, 0.20f, 0.18f, 0.00f,    0},
    /* think    */ { -10.0f, -0.35f,  0.45f, 0.30f, 0.22f, 0.00f,    0},
    /* greet    */ {  35.0f,  0.00f,  0.20f, 0.40f, 0.34f, 0.00f,  760},
    /* smalltalk*/ {  10.0f,  0.00f,  0.00f, 0.30f, 0.26f, 0.00f,    0},
    /* answer   */ {  15.0f,  0.00f,  0.10f, 0.32f, 0.30f, 0.00f,    0},
    /* listen   */ {  30.0f,  0.00f,  0.08f, 0.26f, 0.22f, 0.00f,    0},
    /* ack      */ {   8.0f,  0.00f,  0.00f, 0.28f, 0.30f, 0.00f,  460},
};
static const int kActMotionN = sizeof(kActMotion) / sizeof(kActMotion[0]);

