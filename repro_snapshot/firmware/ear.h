/* ────────────────────────────────────────── 听觉在场感（ear）· 双工版
 *
 * 目标不是语音识别，是**在场感**：它知道此刻有没有人在附近说话、有没有突然的响动。
 * 这两个判断足以支撑「被叫到会看过去」「被吓到会一抖」这类让人感到"它在注意我"
 * 的行为，而且不需要云端。
 *
 * ── 这一版为什么整个重写 ──────────────────────────────────────────────
 * 前十版全都建立在 `M5.Mic.record()` 上，而那条路**原理性不可靠**：
 * M5Unified 的 Speaker_Class.inl 与 Mic_Class.inl 各自先 uninstall I2S 端口再
 * 只建单方向通道，两者共用 CoreS3 的 BCLK34/WS33/DIN14/DOUT13 —— 后 begin 的
 * 那个必然把先 begin 的掀掉。于是出现了「静场 rms 9500、zcr 0.39、人说话只涨 5%」
 * 这种怪象，那是**通道错位的白噪声**，不是房间里的声音。
 * 实测对照（同一颗麦、同一个房间）：
 *     M5Unified 路径：静场 rms 9500~10292，zcr 0.39
 *     duplex 路径   ：静场 rms 50~80，     zcr 0.15
 * 相差约 130 倍。**麦克风从头到尾都是好的**，坏的是那层封装。
 *
 * 之前为绕开噪声写的一大堆补丁，在这一版里全部删掉，因为它们治的是症状：
 *   · 一次录 1024ms 来"减少 re-arm"        → 现在根本不 re-arm，通道一直开着
 *   · 丢第一个子块（重建期）               → 没有重建期了
 *   · bang 只看"比前一块高 3 倍"防自激      → 保留这条判据，但自激的根没了
 *   · `M5.Speaker.end()` 后必须重建麦      → 不再 end 功放，靠 TX 自动补零静音
 *   · `Speaker.end()` 会顺手杀死麦克风      → 双工通道下 TX/RX 各自独立开关
 *
 * ── 现在的结构 ─────────────────────────────────────────────────────
 *   capTask（core 0，优先级 6）：只管 `duplex::readMono()` 按 64ms 切块塞队列，
 *                                不做任何判定。队列满就丢最旧的 —— 宁可丢音频
 *                                也不能让 I2S 停（停了 DMA 就要重新起振，起振
 *                                那一下就是要命的爆音）。
 *   tick()（主循环调用）：把队列里的块**全部**取走依次分析，然后判有无人在说话。
 *                                不阻塞、不 delay，表情舵机触摸照跑。
 *
 * 为什么块长从 128ms 缩到 64ms：延迟。对话里 1 秒的响应延迟等于"它没在听"。
 * 现在从开口到它抬头最长 3 块（onset 需连续 2 块）+ 主循环间隔 ≈ 150ms。
 * 分析成本：1536 样本 × 每样本两次乘加 ≈ 20µs，可以忽略。
 */
#pragma once
#include <Arduino.h>
#include <math.h>
#include "audio_duplex.h"
#include "audio_stream.h"
#include "barge.h"

namespace ear {

constexpr int kRate  = duplex::kRate;              // 24000（实测定标，见 audio_duplex.h）
constexpr int kSubMs = 64;                         // 一个分析块 64ms
constexpr int kSubN  = kRate * kSubMs / 1000;      // 1536 样本

/* 队列深度 4 块 = 256ms 的余量。
 * 主循环里还有表情动画、舵机缓动、UDP 收发，偶发的一两百毫秒卡顿是常态；
 * 队列太浅会在卡顿时丢音频（表现为"它偶尔听漏一两个字"），太深则延迟变大。
 * 4 块是延迟（≤256ms）与抗卡顿的折中。 */
constexpr int kQN = 4;

struct Snap {
    float rms;        // 本块 RMS（去直流后）
    float rawRms;     // 与 rms 同值，保留字段以兼容旧遥测
    float headRms;    // 本块前半段 RMS —— 用来判"是不是刚起来"
    float floorRms;   // 自适应底噪
    float zcr;        // 过零率 0..1
    float lowRatio;   // 900Hz 以下能量占比
    bool  voice;      // 判定为"有人在说话"
    bool  bang;       // 判定为"突然的响动"
};

/* ── 采集队列 ─────────────────────────────────────────────────────── */
/* 队列放 PSRAM：4×1536×2 = 12KB。开机实测内部堆只剩 8KB，WiFi 因此会掉线 ——
 * 这不是猜测，是「串口里 host_lost 之后再也收不到 UDP」的直接原因。
 * 分析只是在 RAM 里读，不涉及 DMA，放外部内存不影响任何实时性。 */
static int16_t* s_q = nullptr;
static volatile int s_qHead = 0;      // 写指针（capTask 独占推进）
static volatile int s_qTail = 0;      // 读指针（tick 独占推进）
static volatile uint32_t s_dropped = 0;
static volatile uint32_t s_blocks  = 0;
/* 累计「从 RX 读到的样本数」。存在的唯一理由是 AEC：
 * 参考环（我们写进 tx 的）和麦克风（我们从 rx 读的）是两个计数器，
 * 两者的差就是回声延迟 —— 前提是两者都以 24000/s 在走。
 * 一旦采集真的断过（resetRx、超时重读），这个差会被永久污染，
 * 所以它必须是**单调累计**而不是"每块重置"。 */
static volatile uint32_t s_micTotal = 0;

inline uint32_t micTotal() { return s_micTotal; }

static inline int16_t* qslot(int i) { return s_q + (size_t)i * kSubN; }

/* 独占录音：诊断命令（声学自检 / 时长核对）要拿到**连续不掺**的 PCM，
 * 而这跟「按块切给注意力用」是互斥的 —— 两边同时读同一条 RX，谁也拿不到
 * 完整数据，测出来的时长会正好差一半（踩过：声学时长恒为设计值的 55%）。
 * 所以 tap 一开，capTask 让路；用完必须 tapEnd()，否则耳朵永远停摆。 */
static volatile bool s_tap = false;
static volatile bool s_capBusy = false;

static void capTask(void*)
{
    while (true) {
        if (s_tap) { vTaskDelay(pdMS_TO_TICKS(2)); continue; }
        int h = s_qHead;
        int next = (h + 1) % kQN;
        if (next == s_qTail) {              // 满：丢最旧的，绝不阻塞在写端
            s_qTail = (s_qTail + 1) % kQN;
            s_dropped++;
        }
        s_capBusy = true;
        int got = duplex::readMono(qslot(h), kSubN, 200);
        s_capBusy = false;
        if (got < kSubN) { vTaskDelay(pdMS_TO_TICKS(4)); continue; }
        /* 送给 ASR。放在这里而不是另起一路读 I2S：同一条 RX 只有一次命，
         * 两边都读会让各拿一半（踩过：声学时长恒为设计值的 55%）。
         * feed() 自己在流没开时立刻返回，开销是零。 */
        astream::feed(qslot(h), kSubN);
        s_micTotal += (uint32_t)kSubN;
        s_qHead = next;
        s_blocks++;
    }
}

/* ── 状态 ─────────────────────────────────────────────────────────── */
static float    floorRms = 60.f;
static float    baseRms  = 60.f;      // ~2s 慢基线
static bool     baseInit = false;
static Snap     last     = {0, 0, 0, 60.f, 0, 0, false, false};
static bool     initialized = false;

static bool     voiceNow    = false;
static uint32_t voiceSince  = 0;
static uint32_t lastVoiceMs = 0;
static int      voiceBlocks = 0;
static int      quietBlocks = 0;
static bool     gate        = true;
static uint32_t bangCount   = 0;
static uint32_t speechOnsets = 0;
static uint32_t speechEnds   = 0;
static uint32_t ackLen       = 0;
static bool     ackValid     = false;
static uint32_t recoveries   = 0;
static uint32_t selfDiscards = 0;

inline uint32_t recovers() { return recoveries; }
inline uint32_t discards() { return selfDiscards; }
inline uint32_t dropped()  { return s_dropped; }
inline uint32_t blocks()   { return s_blocks; }

/* 机身自己在动（舵机刚下过指令）。存在的理由是两个实测：
 *   ① 静音状态下（mute，一声都不出）仍然每几秒一次 ear_bang，rms 714~2927；
 *   ② 同一时间 `eardump` 的静场子块只有 64~150。
 * 也就是说那几声不是空气里的声音，是**舵机**：电机与机腔刚性连接，转一下，
 * 麦克风就收到一次 2000 量级的冲击。机器人被自己的动作吓到，是这类设备
 * 最典型的假阳性，而且会自激：吓到 → flinch（舵机再动一下）→ 又被吓到。
 * 只用来抑制 bang，**不抑制 voice** —— 说话的人不怕它在动。 */
static uint32_t lastMotionMs = 0;
inline void noteMotion() { lastMotionMs = millis(); barge::noteMotion(); }
inline bool bodySettling() { return (uint32_t)(millis() - lastMotionMs) < 180; }

/* 自己出声期间的处理。
 * 双工通道下 RX 一直是开的，所以它说话时麦克风里**必然**是自己（机身内自录，
 * 比底噪高两个数量级）。这里不是"关麦"，是"不采信"：队列里的块全部丢掉，
 * 并且让静默期延续到发声结束之后一点（扬声器出完最后一个字节，机腔内还有
 * 几十毫秒的余响）。代价是每次说话结束后 ~120ms 听不见 —— 它本来也不该在
 * 这时候抢话。
 * `s_reseed` 让恢复后的第一块不参与"比前一块高 3 倍"的比较：跨越整段自我
 * 发声的两块之间没有可比性，否则恢复的第一帧就成了"突然一响"。 */
static bool     s_reseed    = false;
static uint32_t quietUntil  = 0;

inline bool ready()       { return initialized; }
inline float level()      { return last.rms; }
inline float headRms()    { return last.headRms; }
inline float zcr()        { return last.zcr; }
inline float floorLevel() { return floorRms; }
inline bool  gateOn()     { return gate; }
inline void  setGate(bool g) { gate = g; }
inline uint32_t bangs()   { return bangCount; }
inline uint32_t onsets()  { return speechOnsets; }
inline uint32_t ends()    { return speechEnds; }
inline bool  voiceActive(){ return voiceNow; }
inline bool  lastBang()   { return last.bang; }
inline bool  lastVoice()  { return last.voice; }
inline float lowRatio()   { return last.lowRatio; }
inline uint32_t sinceVoiceMs() { return millis() - lastVoiceMs; }
inline uint32_t rate()    { return kRate; }

/* 最近 8 块（512ms）的 rms，只给 `eardump` 诊断用。
 * 保留 8 这个数字是为了不动固件里那一串 subRmsAt(0..7)。 */
constexpr int kDumpN = 8;
static float s_dump[kDumpN] = {0};
static int   s_dumpPos      = 0;      // 下一个写入位置 = 最旧的一项
static bool  dumpFresh      = false;
static bool  dumpWant       = false;
inline void  requestDump() { dumpWant = true; }
inline bool  dumpReady()   { return dumpFresh; }
inline void  clearDump()   { dumpFresh = false; }
/* i=0 是最旧的一块（512ms 前），i=7 是刚刚分析完的那块。 */
inline float subRmsAt(int i)
{
    if (i < 0 || i >= kDumpN) return 0.f;
    return s_dump[(s_dumpPos + i) % kDumpN];
}

/* 6 块 = 384ms 没声才算说完。
 * 原来是 6×128=768ms。块变短了但"说完"的物理含义没变，所以块数要跟着放大 ——
 * 384ms 比人说话的正常停顿（200~500ms）略短，靠下面那条 900ms 时间兜底再兜一层。
 * 太短会把对方换气当成"说完了"，太长则它反应迟钝。 */
constexpr int kQuietNeed = 6;

/* 起音要连续几块（64ms/块）。
 * 2026-11-10 实测：静场 60 秒里 7 次误判成"有人在说话"，其中 4 次的
 * ear_end 只有 64ms —— 也就是说它只"听到"了一块。真人说一个字是 200ms 起。
 * 三块 = 192ms 是"一个音节"的下限，一条线就把桌面响动挡在外面，
 * 而代价只是起音判决晚 128ms —— 在 200ms 量级的反应里可以接受。 */
constexpr int kVoiceOnset = 3;

/* ── 低频能量占比：人声 vs 宽带噪声 ──────────────────────────────────
 * 噪声已经没了（那是库的 bug），这条判据从"唯一能用的判据"降级成"保险丝"：
 * 专门挡门缝风、空调、键盘连击这类**宽带持续声**，它们的 zcr 高、低频占比低。
 *
 * 阈值要在 24k 干净通道上**重新定标**（16k 那批数据不能直接搬，因为低通
 * 相对 Nyquist 的位置变了）。现场流程：
 *   1) 静场连跑 20 秒 `eardump`，记 lr
 *   2) 用 Mac 合成人声说 4~5 句，再记 lr
 *   3) 取两组之间的空档，填进 kLowVoiced
 * 在定标完成前先取一个宽的值（0.30）：宁可放过，不可错杀 ——
 * 能量 + 过零率两关已经足够把真正的说话声挑出来。 */
constexpr float kLpHz      = 900.f;
constexpr float kLowVoiced = 0.30f;

static float lpB0 = 1.f, lpB1 = 0.f, lpB2 = 0.f, lpA1 = 0.f, lpA2 = 0.f;
static bool  lpReady = false;
static float lpZ1 = 0.f, lpZ2 = 0.f;
static float dcHat = 0.f;

static inline void lpInit()
{
    // RBJ lowpass, Q = 0.707（Butterworth）
    float w0 = 2.f * 3.14159265f * kLpHz / (float)kRate;
    float cw = cosf(w0), sw = sinf(w0);
    float alpha = sw / (2.f * 0.7071f);
    float a0 = 1.f + alpha;
    lpB0 = (1.f - cw) * 0.5f / a0;
    lpB1 = (1.f - cw) / a0;
    lpB2 = lpB0;
    lpA1 = -2.f * cw / a0;
    lpA2 = (1.f - alpha) / a0;
    lpReady = true;
    /* 直流估计的一阶高通系数：2π·fc/rate。
     * 16k 时写死 0.0006（fc≈1.5Hz），24k 下同样写死会让 fc 变成 2.3Hz。
     * 这无所谓 —— 这个高通的唯一职责是别让 DC 偏置把 lowRatio 抬到 1.0，
     * 1.5Hz 还是 2.3Hz 都对"能不能听懂人说话"没有影响。 */
    dcHat = 0.f;
    lpZ1 = lpZ2 = 0.f;
}

static float prevSubRms = 0.f;    // 上一块的 rms（连续流，不再按段清零）

/* 只算 rms 与过零率，不动任何状态。
 * 给"播放期间"用：那时 analyze() 不能跑（它会把回声记进底噪和 bang 计数），
 * 但打断检测恰恰需要这些块的能量 —— 所以单开一个无副作用的统计。
 * 成本：1536 样本 × 2 次乘加 ≈ 15µs，和 analyze 同一量级。 */
static inline void rmsZcr(const int16_t* p, int n, float& rms, float& zcr)
{
    double acc = 0, sum = 0;
    int    zc  = 0;
    int16_t prev = p[0];
    for (int i = 0; i < n; i++) {
        int16_t v = p[i];
        acc += (double)v * v;
        sum += (double)v;
        if ((v >= 0) != (prev >= 0)) zc++;
        prev = v;
    }
    double mean = sum / n;
    rms = (float)sqrt(fmax(0.0, acc / n - mean * mean));
    zcr = (float)zc / (float)n;
}

/* 分析一块。所有判定都收敛到这里，tick 只负责调度。 */
static inline void analyze(const int16_t* p, int n)
{
    double acc = 0, accHead = 0, sum = 0, sumHead = 0, accLow = 0;
    int    zc = 0;
    int    half = n / 2;
    int16_t prev = p[0];
    if (!lpReady) lpInit();
    float z1 = lpZ1, z2 = lpZ2;
    for (int i = 0; i < n; i++) {
        int16_t v = p[i];
        acc  += (double)v * v;
        sum  += (double)v;
        if (i < half) { accHead += (double)v * v; sumHead += (double)v; }
        if ((v >= 0) != (prev >= 0)) zc++;
        prev = v;
        /* 先减直流再低通：否则 DC 偏置会被 900Hz 低通原样保留，
         * lowRatio 就被一个常数抬到 1.0，判据彻底失效。 */
        float x  = (float)v;
        dcHat   += (x - dcHat) * 0.0004f;
        x       -= dcHat;
        float y  = lpB0 * x + z1;
        z1       = lpB1 * x - lpA1 * y + z2;
        z2       = lpB2 * x - lpA2 * y;
        accLow  += (double)y * y;
    }
    lpZ1 = z1; lpZ2 = z2;

    double mean     = sum / n;
    double meanHead = sumHead / half;
    float  rms      = (float)sqrt(fmax(0.0, acc / n - mean * mean));
    float  rmsHead  = (float)sqrt(fmax(0.0, accHead / half - meanHead * meanHead));

    last.rawRms  = rms;
    last.rms     = rms;
    last.headRms = rmsHead;
    last.zcr     = (float)zc / (float)n;
    float lowRms = (float)sqrt(fmax(0.0, accLow / n));
    last.lowRatio = (rms > 1.f) ? (lowRms / rms) : 0.f;

    /* 底噪：~2 秒慢基线（64ms 一块，系数 0.03 ≈ 32 块）。
     * 热块**一点都不更新** —— 人声永远不许进底噪。这条是前面几版最贵的教训：
     * 基线一旦追到人声身上，你越说越长，它越早认为你说完了。 */
    if (!baseInit) { baseRms = rms; baseInit = true; }
    float hotThr = fmaxf(baseRms * 1.6f, 180.f);
    if (rms < baseRms)      baseRms += (rms - baseRms) * 0.12f;
    else if (rms < hotThr)  baseRms += (rms - baseRms) * 0.03f;
    // rms >= hotThr：基线冻结。**这一行是空的，是故意的。**
    if (baseRms < 30.f) baseRms = 30.f;   // 干净通道的静场在 50~80，30 是地板
    floorRms = baseRms;
    last.floorRms = floorRms;

    /* 语音判据：相对基线 1.8 倍 + 绝对下限 300。
     * 绝对下限原来是 180，那是给噪声房定的（当时底噪 9500，180 谁也碰不到）。
     * 干净通道下底噪只有 70~150，于是桌面的一点响动（实测 rms 187）就能被判成
     * 「有人在说话」，然后 ear_end 报一段 132ms 的"话"。300 在静场 2 倍以上，
     * 而一米外的人说话是 2800 —— 两边都留着足够余量。 */
    float thr = fmaxf(baseRms * 1.8f, 300.f);
    last.voice = (rms > thr)
              && (last.zcr > 0.008f) && (last.zcr < 0.30f)
              && (last.lowRatio > kLowVoiced)
              && !bodySettling();

    /* 「突然一响」比前一块高 3 倍。真实的拍手/关门只高一块，前后邻居是安静的；
     * 采集链路的噪声是整段一起高 —— 这条判据本来就是为区分两者而写的。
     *
     * 2026-11-10 再加两条，都是被实测逼出来的（静音房间、一声都不出，
     * 仍然每几秒一次 rms 714~2927 的 ear_bang）：
     *   ① `zcr > 0.06`：舵机是**窄带**的（几百 Hz 的电机啸叫，过零率 = 2f/fs
     *      ≈ 0.02~0.05），拍手/关门/东西掉了是**宽带**的（0.2~0.5）。
     *      一条门槛就把电机声挡在外面，比任何阈值调参都干净。
     *   ② 刚下过舵机指令的 180ms 内不判 bang：那一下的机械冲击还没停。
     *      它自己动的时候被自己吓到，会让「受惊 → flinch → 再受惊」自激。
     *   ③ 绝对门槛从 700 抬到 1200。700 是噪声房里定的（当时底噪 9500），
     *      干净通道下底噪只有 70~150，于是**敲键盘**（实测 rms 778~913）
     *      就能让它抽一口气。60 秒独处里 3 次抽气全是这个。
     *      真实的「突然一响」量级：拍手 5000+、关门 3000+、人说话峰值 3000~4000。
     *      1200 落在"桌上的日常响动"与"真的被吓一跳"之间。
     *   ④ `!last.voice`：**开口本身不是惊吓**。人在它面前说第一句话时，
     *      那一块的 rms 从 110 跳到 3000，既满足"有人在说话"也满足"比前一块高
     *      3 倍"。两条同时成立时，earReact 会先设 attentive、紧接着又设
     *      startled —— 脸在两毫秒内被后一条盖掉，验收里"听得见→看得出来"就挂。
     *      更根本的是它**错了**：有人开口，正确的反应是看过去，不是被吓一跳。
     */
    bool sudden = (prevSubRms > 1.f) && (rms > prevSubRms * 3.0f);
    last.bang  = sudden && (rms > fmaxf(baseRms * 3.0f, 1200.f))
                      && (last.zcr > 0.06f) && !bodySettling() && !last.voice;
    prevSubRms = rms;
    if (last.bang) { bangCount++; quietBlocks = 0; }

    s_dump[s_dumpPos] = rms;
    s_dumpPos = (s_dumpPos + 1) % kDumpN;

    if (last.voice) {
        voiceBlocks++;
        quietBlocks = 0;
        lastVoiceMs = millis();
        if (!voiceNow && voiceBlocks >= kVoiceOnset) {   // 连续三块（192ms）才算"有人开口"
            voiceNow   = true;
            voiceSince = millis() - (uint32_t)(voiceBlocks - 1) * kSubMs;
            speechOnsets++;
        }
    } else {
        quietBlocks++;
        voiceBlocks = 0;
        if (voiceNow && quietBlocks >= kQuietNeed) {
            voiceNow = false;
            ackLen   = lastVoiceMs - voiceSince;
            ackValid = true;
            speechEnds++;
        }
    }
}

/* 采集 + 判定。busy = 它自己在发声 / 正在说话。 */
inline void tick(bool busy)
{
    if (!initialized) return;

    /* 出声期间的"不采信"。注意仍然要让 capTask 一直读 —— 它读它的，我们丢我们的。
     * 如果这里改成"让 capTask 停下"，I2S 的 DMA 会积压到溢出，重新开始时
     * 第一批数据是几百毫秒前的旧声音，表现为它答非所问。 */
    if (busy && gate) {
        /* ── 播放期间：块不再"整块白丢" ────────────────────────────────
         * 只做一件事：算能量，交给 barge 判"有没有人在插嘴"。
         * 为什么不能跑 analyze()：回声会被记进底噪和 bang 计数，
         * 越放越"聋"（前面十几版反复栽在这里）。
         * 但也绝不能什么都不算 —— 那正是旧版"说话时听不见"的物理原因，
         * 也是三份社区实证共同的死法（§9）。能量判决不需要线性，
         * 削顶也不影响，这就是路线 D 能在同一块板子上成立的原因。 */
        {
            /* 只取**最新**那一块（队列尾往前一格），不逐块、也不取这一批的最大值。
             * 为什么：参考电平是"此刻"的，麦克风块是排过队的。
             * 拿最老的块去比（早 256ms）→ 一段话刚说完，老的响块对上新的静块，
             * 比值必然爆 → 12 秒误报 2 次（第一版）。
             * 拿这一批的最大值去比 → 同样偏保守地高估人声。
             * 最新块最接近"此刻"，剩下的 DMA 那 85ms 由 barge 里的 kRefBack 补。 */
            if (s_qHead != s_qTail) {
                int newest = (s_qHead + kQN - 1) % kQN;
                float r, z;
                rmsZcr(qslot(newest), kSubN, r, z);
                barge::feed(r, z, baseInit ? baseRms : 120.f, s_micTotal);
            }
        }
        selfDiscards += (uint32_t)((s_qHead + kQN - s_qTail) % kQN);   // 先记再清
        s_qTail   = s_qHead;
        s_reseed  = true;
        quietUntil = millis() + 120;
        if (voiceNow && millis() - lastVoiceMs > 900) {
            voiceNow = false;
            ackLen   = lastVoiceMs - voiceSince;
            ackValid = true;
            speechEnds++;
        }
        return;
    }
    if ((int32_t)(millis() - quietUntil) < 0) {
        s_qTail  = s_qHead;
        s_reseed = true;
        return;
    }

    for (;;) {
        int t = s_qTail;
        if (t == s_qHead) break;
        if (s_reseed) { s_reseed = false; prevSubRms = 0.f; }   // 跨越自我发声，不可比
        analyze(qslot(t), kSubN);
        /* 不播放时也要喂 barge：打断一旦判成，主机通常会立刻停掉 TTS 流，
         * 于是 busy 变假、gate 分支不再执行 —— 而"观察窗里有没有人声"
         * 恰恰是在那之后才要判的。少了这一行，画面就永远停在 settled，
         * 表现是「打断之后它一直不说话了」（实测踩到过）。 */
        barge::feed(last.rms, last.zcr, floorRms, s_micTotal);
        if (s_qTail == t) s_qTail = (t + 1) % kQN;
    }

    /* 收声的时间兜底：900ms 没有新的语音块就认为说完了。
     * 这条比数块数稳 —— 人说话本来就有停顿，数块数会被一次换气打断。 */
    if (voiceNow && (int32_t)(millis() - lastVoiceMs) > 900) {
        voiceNow = false;
        ackLen   = lastVoiceMs - voiceSince;
        ackValid = true;
        speechEnds++;
    }
    if (dumpWant) { dumpWant = false; dumpFresh = true; }
}

inline void begin()
{
    if (initialized) return;
    if (!duplex::begin()) {
        Serial.println("{\"ev\":\"ear\",\"err\":\"duplex_begin\"}");
        return;
    }
    if (!s_q) {
        s_q = (int16_t*)ps_malloc((size_t)kQN * kSubN * sizeof(int16_t));
        if (!s_q) {
            Serial.println("{\"ev\":\"ear\",\"err\":\"no_psram_q\"}");
            return;
        }
    }
    xTaskCreatePinnedToCore(capTask, "deap", 4096, nullptr, 6, nullptr, 0);
    /* 头几块是通道刚起振的数据（DMA 里是未初始化的旧内容），
     * 直接丢 200ms，让基线从一个真实的静场开始。 */
    quietUntil  = millis() + 200;
    s_reseed    = true;
    baseInit    = false;
    initialized = true;
}

/* 通道重建。双工通道正常情况下不需要 —— 没有 re-arm，没有开合。
 * 保留这个入口是给"真死掉"的情形（I2S 描述符耗尽 / 供电瞬断）留一条命：
 * 重开 RX 比重新烧固件强。 */
inline void rebuild()
{
    if (!initialized) { begin(); return; }
    duplex::resetRx();
    s_qHead = s_qTail = 0;
    s_reseed   = true;
    baseInit   = false;
    baseRms    = 60.f;
    last.rms = last.headRms = 0.f; last.zcr = 0.f; last.lowRatio = 0.f;
    quietUntil = millis() + 200;
    recoveries++;
}

inline bool takeSpeechEnd(uint32_t& durMs)
{
    if (!ackValid) return false;
    ackValid = false;
    durMs = ackLen;
    return true;
}

/* ── 独占录音（诊断专用）─────────────────────────────────────────────
 * 用法：
 *     ear::tapBegin();
 *     vocal::say(vocal::SIGH);              // 先让它出声
 *     int got = duplex::readMono(buf, n, 1500);   // 再连着读满
 *     ear::tapEnd();
 * 顺序和旧代码相反（旧的是"先起录再出声"），因为旧接口 record() 是异步的、
 * 起录本身要等前一队列块收完；readMono 是同步的，第一帧就开始读，
 * 声音晚到几十毫秒反而让 onset 更好找 —— 那段粗分帧逻辑本来就在找它。 */
inline void tapBegin()
{
    s_tap = true;
    uint32_t t0 = millis();
    while (s_capBusy && (millis() - t0) < 260) delay(1);   // 等手上这一块读完
}
inline void tapEnd()
{
    s_qHead = s_qTail = 0;
    s_reseed = true;
    baseInit = false;                       // 隔了一段，基线不作数了
    quietUntil = millis() + 80;
    s_tap = false;
}
}  // namespace ear
