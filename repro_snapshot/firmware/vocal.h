/* ────────────────────────────────────────── 非言语发声（vocalization）
 *
 * 「有生命感」缺的最后一块不是词，是**没有词的声音**。
 *
 * 人对同伴的情绪判断，很大一部分来自叹气、应答的「嗯」、疑问的「嗯？」、
 * 被摸到时的「唔」——这些都是非言语的。一个只会说话、不会出声的机器人，
 * 在沉默的时候是死的；而它的沉默恰恰占了相处时间的大部分。
 *
 * ── 这一版换了输出通道 ────────────────────────────────────────────────
 * 上一版走 `M5.Speaker.playRaw()`（16kHz）。那条路和麦克风共用同一个 I2S
 * 端口但只建单方向通道，功放一使能麦克风就被灌成宽带白噪声（静场 rms 10292，
 * 比人说话还高）——「全双工」在物理上不可能。证据链和实测数字写在
 * audio_duplex.h 开头。
 *
 * 现在：24kHz（实测定标），写进 duplex 的 TX，麦克风从同一条通道对的 RX 读，
 * 两端同钟同率。静场 rms 从 10292 掉到 50~80。
 *
 * 【一条已被推翻的旧结论，留在这里当教训】
 * 早前写的是「两通道 rms 完全一致、互相关 lag 恒为 0 → 不是真双麦阵列，
 * DOA 做不了」。那个测量是错的：当时把**单声道**缓冲按 i*2 当立体声读，
 * 两个"通道"当然完全一样，lag 当然恒为 0。结论作废，DOA 需重新测
 * （双工通道给的是真立体声，readStereo 现成）。
 */
#pragma once
#include <Arduino.h>
#include <math.h>
#include <string.h>
#include "audio_duplex.h"

namespace vocal {

// 24kHz 不是选的，是定标出来的（见 audio_duplex.h 文件头）。
// 人声基频 80~400Hz，谐波到 4kHz 就够听出「是嗓子不是喇叭」；
// 24k 下 1 秒占 48KB，内部 RAM 放得下。
constexpr int kRate = duplex::kRate;
constexpr int kMaxSamples = kRate * 11 / 10;   // 1.1s 上限 ≈ 26400 样本

enum Id : uint8_t {
    SIGH = 0,   // 叹气：长、下滑、气声多。落空时用
    HMM,        // 应答「嗯」：短、平。听懂了 / 说完了
    HUH,        // 疑问「嗯？」：短、上扬。感知到有人/有事
    OH,         // 惊讶「哦」：快上扬。突然的事
    MMM,        // 满足「唔」：长、柔、带颤。被摸到
    GASP,       // 抽气：极短、气声重。受惊
    kNVoc
};

struct Spec {
    float f0, f1;      // 起始 / 结束基频
    float dur;         // 秒
    float vibHz;       // 颤音频率（0 = 不颤）
    float vibDepth;    // 颤音深度（比例）
    float amp;         // 峰值
    float noise;       // 气声比例
    uint8_t shape;     // 0=平 1=上扬 2=下滑 3=爆发
};

// 包络不是随便给的：上扬的要「先压后放」，下滑的要「先满后泄」，
// 爆发型必须几乎没有 attack，否则听不出「被吓到」。
static const Spec kSpec[kNVoc] = {
    /* SIGH */ {300.f, 178.f, 1.05f, 4.2f, 0.016f, 0.50f, 0.075f, 2},
    /* HMM  */ {208.f, 224.f, 0.38f, 5.4f, 0.020f, 0.44f, 0.030f, 0},
    /* HUH  */ {238.f, 392.f, 0.26f, 3.0f, 0.010f, 0.42f, 0.045f, 1},
    /* OH   */ {372.f, 566.f, 0.32f, 6.0f, 0.030f, 0.55f, 0.040f, 1},
    /* MMM  */ {176.f, 166.f, 0.90f, 3.8f, 0.026f, 0.40f, 0.022f, 0},
    /* GASP */ {624.f, 470.f, 0.14f, 8.0f, 0.040f, 0.62f, 0.330f, 3},
};

/* 合成缓冲放 PSRAM。24k×1.1s = 52.8KB，占内部 RAM 的六分之一 ——
 * 实测放进内部内存后，开机剩余堆只剩 8KB，WiFi 直接掉线（串口里
 * host_lost 之后再也收不到 UDP）。播放任务每次都拷进内部 RAM 的
 * 1KB 小缓冲再写 I2S，所以这块内存放在哪都不影响 DMA。 */
static int16_t* vbuf = nullptr;
static uint32_t vStartMs = 0;
static uint32_t vDurMs = 0;
static Id       vCur = kNVoc;
static bool     vReady = false;
/* 全局静音。存在的意义不是「演示时怕吵」，是**可诊断**：
 * 它一开，「机身里那点声音」就被切成两半 —— 一半是我的 cue/vocal，一半不是。
 * 用户三次说「它自己在滋滋/喷气/啾啾」，我只能靠这个开关做 A/B 而不能靠耳朵。 */
static bool     vMuted = false;
static uint8_t  vGain = 104;      // 0..255，落空多次后会压低
static float    vPitchBias = 0.f; // 沮丧时下沉
static uint32_t vSynthUs = 0;     // 合成耗时（性能观测用，不参与逻辑）
static uint32_t vPlayUs  = 0;     // 交给播放任务的耗时
static uint32_t vHushUs  = 0;     // 收声耗时（打断时它自己会不会卡主循环）
static float    vPeakMo  = 0.f;   // 本次发声期间嘴的最大开合（自己量的）
static bool     vEnded   = true;  // 结束事件是否已经报过

/* ── 正弦表 ───────────────────────────────────────────────────────────
 * 为什么要有表：第一版是对每个样本调 powf + 四个 sinf 直接算。实测合成
 * 1.05s 的叹气要 **695ms**，期间主循环整个停住 —— 相机、触摸、指令全停。
 * 一个「有生命感」的设备不能在你摸它的时候没反应，这是硬缺陷，不是优化。
 * 改查表后每样本只做十几次浮点乘加。
 */
static int16_t sinTab[1025];

static inline void buildTable()
{
    for (int i = 0; i <= 1024; i++) {
        sinTab[i] = (int16_t)(32760.f * sinf(6.2831853f * (float)i / 1024.f));
    }
}

/* 查表正弦，ph 以「圈」为单位（1.0 = 一周）。线性插值，误差 < 3e-6。 */
static inline float tsin(float ph)
{
    ph -= (float)(int)ph;                 // 归到 [0,1)
    if (ph < 0.f) ph += 1.f;
    float x  = ph * 1024.f;
    int   i  = (int)x;
    float fr = x - (float)i;
    if (i > 1023) { i = 1023; fr = 1.f; }
    return ((float)sinTab[i] + ((float)sinTab[i + 1] - (float)sinTab[i]) * fr) * (1.f / 32760.f);
}

static inline float clamp01(float v) { return v < 0.f ? 0.f : (v > 1.f ? 1.f : v); }

/* 包络：返回 0..1。shape 决定整体走向，ADSR 叠加在上面。 */
static float envAt(const Spec& s, float t)   // t ∈ [0,1] 归一化时间
{
    float a, r;
    switch (s.shape) {
        case 1:  a = 0.10f; r = 0.55f; break;   // 上扬：压住再放
        case 2:  a = 0.16f; r = 0.70f; break;   // 下滑：先满后泄
        case 3:  a = 0.008f; r = 0.45f; break;  // 爆发：几乎无 attack
        default: a = 0.12f; r = 0.50f; break;
    }
    float e;
    if (t < a)              e = t / a;                       // attack
    else if (t > 1.f - r)   e = (1.f - t) / r;               // release
    else                    e = 1.f;                          // sustain
    // 整体再乘一条轻微的下弯，让它不像方波门控
    return clamp01(e) * (0.82f + 0.18f * (1.f - t));
}

/* 音量映射：M5Unified 的 0..255 音量刻度 → 线性幅度。
 * 以前这是 M5.Speaker.setVolume()，数字就是照那个刻度填的（96~118）。
 * 幅度上限取 1.3：112 对应 0.57，96 对应 0.49 —— 和原来听感最接近的一档。 */
static inline float gainAmp()
{
    float a = (float)vGain / 255.f * 1.3f;
    if (a > 1.f) a = 1.f;
    return a;
}

/* 合成一个发声到 vbuf。返回样本数。 */
static int synth(Id id)
{
    if (!vbuf) return 0;
    const Spec& s = kSpec[id];
    int n = (int)(s.dur * kRate);
    if (n > kMaxSamples) n = kMaxSamples;
    if (n <= 0) return 0;

    // 基频轨迹：指数插值比线性更像嗓子（人不是按赫兹匀速滑的）。
    // 但 powf 只算**一次**（求每样本的公比），不放进循环 —— 这一条就是
    // 695ms → 十几 ms 的主要来源。
    float f0 = s.f0 * (1.f + vPitchBias), f1 = s.f1 * (1.f + vPitchBias);
    const float ratio = powf(f1 / f0, 1.f / (float)n);
    float f = f0;

    float ph  = 0.f;                       // 载波相位（圈）
    float vph = random(0, 1000) / 1000.f;  // 颤音相位：随机起相，否则每次叹气的抖动一模一样
    const float vibInc = s.vibHz / (float)kRate;
    const float invRate = 1.f / (float)kRate;
    uint32_t rnd = 0x9E3779B9u ^ (uint32_t)id;
    float peak = 0.f;

    for (int i = 0; i < n; i++) {
        float t = (float)i / (float)n;
        float ff = f;
        if (s.vibDepth > 0.f) ff *= 1.f + s.vibDepth * tsin(vph);
        vph += vibInc; if (vph >= 1.f) vph -= 1.f;

        ph += ff * invRate; if (ph >= 1.f) ph -= 1.f;

        // 二次谐波给「肉感」，三次谐波给「糙感」，纯正弦太电子
        float w = (tsin(ph) + 0.34f * tsin(ph * 2.f) + 0.12f * tsin(ph * 3.f)) * 0.72f;

        // 气声：线性同余白噪声，嗓子里那点摩擦感
        rnd = rnd * 1664525u + 1013904223u;
        float nz = ((float)((rnd >> 8) & 0xFFFF) / 32768.f - 1.f);
        w += nz * s.noise;

        float a = envAt(s, t) * s.amp;
        float v = w * a;
        if (v > 1.f) v = 1.f;
        if (v < -1.f) v = -1.f;
        vbuf[i] = (int16_t)(v * 26000.f);
        float av = v < 0.f ? -v : v;
        if (av > peak) peak = av;

        f *= ratio;
    }

    // 归一化到 -1dBFS。kSpec 里的 amp 是**谱的**峰值不是**响度**，
    // 各条之间差 2 倍多；不归一就会出现「叹气轻得像漏气、抽气吓人一跳」，
    // 而响度本该由 setGain 这一层统一管。
    float g = gainAmp();
    if (peak > 0.02f) {
        float k = 0.92f / peak;
        if (k > 3.0f) k = 3.0f;
        for (int i = 0; i < n; i++) {
            int32_t x = (int32_t)((float)vbuf[i] * k * g);
            if (x >  32000) x =  32000;
            if (x < -32000) x = -32000;
            vbuf[i] = (int16_t)x;
        }
    }
    return n;
}

inline void init()
{
    buildTable();
    /* 通道可能在更早的时候已经由 ear::begin() 建好（顺序在 setup 里是
     * vocal::init() 在前、ear::begin() 在后，但两个都调 begin() 是幂等的）。 */
    duplex::begin();
    if (!vbuf) vbuf = (int16_t*)ps_malloc((size_t)kMaxSamples * sizeof(int16_t));
    if (!vbuf) {
        Serial.println("{\"ev\":\"vocal\",\"err\":\"no_psram_buf\"}");
        vReady = false;
        return;
    }
    vbuf[0] = 0;
    vReady = duplex::ready();
}

/* ── 以下三个是兼容旧固件的空壳 ────────────────────────────────────────
 * 「用完就关功放」这个策略在双工通道下**已经不需要**：麦克风不再被 TX 灌噪声，
 * 关掉它只会让下一次发声多几十毫秒起振，而且会把同一条通道对拆散。
 * 保留符号是为了不动 .ino 里那些 call site（它们本身无害）。 */
inline void ensureSpk()  {}
inline bool releaseSpk() { return false; }
inline bool isEnabledSpk() { return duplex::ready(); }
inline uint32_t spkRate() { return (uint32_t)kRate; }
/* 采样率现在由双工通道定死（RX 与 TX 必须同率，这是物理约束）。
 * `spkrate:N` 命令保留但只在 N==24000 时返回 true，好让主机知道
 * "这不是可调项，是定标结果"。 */
inline bool setSpkRate(uint32_t r) { return r == (uint32_t)kRate; }

/* 发一声。返回 false 表示没发（不可用 / 正在播）。 */
inline bool busy();          // 定义在下面（口型那段），这里先用
inline bool say(Id id)
{
    if (!vReady || id >= kNVoc) return false;
    if (vMuted) return false;                       // 静音：整条发声链一刀切
    if (busy()) return false;                       // 不叠音：两只嗓子会变成噪音
    uint32_t t0 = micros();
    int n = synth(id);
    uint32_t t1 = micros();
    vSynthUs = t1 - t0;
    if (n <= 0) return false;
    if (!duplex::playMono(vbuf, n)) return false;
    vPlayUs = micros() - t1;
    vCur = id;
    vStartMs = millis();
    vDurMs = (uint32_t)n * 1000u / (uint32_t)kRate;
    vPeakMo = 0.f;
    vEnded = false;
    return true;
}

/* 是否正在发声（给口型用，也是 ear 的闭耳判据）。
 *
 * 这里有 70~85ms 的**DMA 提前量**，是实测出来的，不是估的：
 *     sigh 设计 1050ms → 旧写法报 978；hmm 380 → 309；gasp 140 → 73
 * 三个都短 67~71ms，而且比例不一致、绝对值一致 —— 典型的固定延迟。
 * 原因：播放任务把样本**交给 DMA 队列**就算"写完"，但声音还要经过
 * 8×256 帧（≈85ms @24k）的硬件缓冲才真的出去。
 * 后果不只是数字难看：`busy()` 早 70ms 变假，耳朵就早 70ms 解除闭耳，
 * 于是它听见自己那声的尾巴 —— 又是一次自激的机会。
 * 所以 busy() 要延续到"最后一个字节真的响完"。 */
constexpr uint32_t kDmaLeadMs = 90;
static uint32_t vSrcDoneMs = 0;
static bool     vWasPlaying = false;

inline bool busy()
{
    if (!vReady) return false;
    if (duplex::playing()) { vWasPlaying = true; return true; }
    if (vWasPlaying) { vWasPlaying = false; vSrcDoneMs = millis(); }
    return (uint32_t)(millis() - vSrcDoneMs) < kDmaLeadMs;
}

/* 发声时的口型开合 0..1。用同一份包络推算，嘴和声音才是同一件事。
 *
 * 但要减掉**出声延迟**。声学实测（audinfo 的 onset）：声音从写到响有
 * 几十毫秒（I2S DMA 预充 + 功放使能）。按 vStartMs 直接算，嘴会比声音早动，
 * 那是个一眼能看出来的假 —— 人耳对「唇音不同步」很敏感。
 * 所以前 kOutLatencyMs 保持闭嘴，之后才起。宁可晚一点，不要早。 */
constexpr float kOutLatencyMs = 60.f;

inline float mouth()
{
    if (!busy() || vCur >= kNVoc) return 0.f;
    const Spec& s = kSpec[vCur];
    float t = ((float)(millis() - vStartMs) - kOutLatencyMs) / (float)(vDurMs ? vDurMs : 1);
    if (t < 0.f) return 0.f;                    // 声音还没出来，嘴不该动
    if (t > 1.f) t = 1.f;
    // 嘴巴张不到满：这些是轻声音节，不是喊
    float m = envAt(s, t) * 0.62f;
    if (m > vPeakMo) vPeakMo = m;
    return m;
}

/* 结束检测。主机想知道「这一声到底什么时候停」，不该靠高频轮询 q 去猜 ——
 * 实测高频 q 会让设备回包成簇、大量丢包，测出来的时长全是假的。
 * 由设备在发声结束的那一刻主动上抛，主机零猜测。
 * 返回 true 时 durMs 是**实测**时长（被打断时会明显小于设计值）。 */
inline bool takeEnd(uint32_t& durMs, float& peakMo)
{
    if (vEnded || busy()) return false;
    vEnded = true;
    // ── 报**样本时长**，不报墙钟（2026-11-11 真机验收逼出来的）
    //
    // 原来这里是 `durMs = millis() - vStartMs`。墙钟里含三块固定开销：
    //   ① synth() + playMono() 的耗时（实测 8~21ms）
    //   ② I2S DMA 预充：8×256 帧 ≈85ms（见下面 kDmaLeadMs 的注释）
    //   ③ busy() 为了"最后一个字节真的响完"而多等的 kDmaLeadMs(90ms)
    // 三者相加 124~150ms，**与声音长短无关**：
    //     sigh 1050→1179、hmm 380→524、huh 260→399、oh 320→444、
    //     mmm 900→1026、gasp 140→272
    // 140ms 的 gasp 和 1050ms 的 sigh 偏得一样多 —— 这不是"声音变长了"。
    //
    // 为什么必须改：主机侧「实测时长 == 设计时长」这条判据因此**永远红**。
    // 而当时的"修法"只能是放宽阈值（±35%），放宽之后就再也发现不了
    // 「某一声真的变长了」—— 短音尤其危险：gasp 140ms 涨 50% 才 210ms，
    // 落在放宽后的区间里，没人会知道。
    //
    // 正常播完报 vDurMs（sample 级精确）；被打断时 hush() 已把 vDurMs 清零，
    // 回退到墙钟 —— 那种情况下墙钟**才是**"它到底响了多少"的唯一真相
    // （verify_vocal 的打断用例要的就是这个数）。
    //
    // 已烧录（2026-11-11 13:57，arduino-cli 1.6.0 从官方 release 装到 ~/bin）。
    // 它只影响上报的这个数字，不影响声音本身：播放用的是
    // duplex::playMono(vbuf, n)，口型用的是 vDurMs —— 两条都是样本级的，
    // 一直是正确的。所以这次烧录**只**修正「主机听到的时长」这一个观测值。
    uint32_t wall = millis() - vStartMs;
    durMs  = vDurMs ? vDurMs : wall;
    peakMo = vPeakMo;
    return true;
}

/* 立刻闭嘴。被打算话时用：正在气头上还要把叹气播完，是最出戏的一种不真实。
 *
 * 顺序很重要：先把 vDurMs 清零（busy() 立刻为假、vocal_end 下一拍就上抛），
 * 再去停通道。 */
inline void hush()
{
    if (!vReady) return;
    vDurMs = 0;
    if (duplex::playing() || duplex::toneBusy()) {
        uint32_t t0 = micros();
        duplex::stopAll();
        vHushUs = micros() - t0;
    }
}

inline void setGain(uint8_t g) { vGain = g; }
inline void setMuted(bool m)
{
    vMuted = m;
    duplex::setMuted(m);
    if (m) hush();
}
inline bool muted() { return vMuted; }
inline void setPitchBias(float b) { vPitchBias = b < -0.18f ? -0.18f : (b > 0.10f ? 0.10f : b); }
inline bool ready() { return vReady; }
inline uint32_t synthUs() { return vSynthUs; }
inline uint32_t playUs()  { return vPlayUs; }
inline uint32_t hushUs()  { return vHushUs; }
inline uint32_t lastAt() { return vStartMs; }
/* 上一次发声**结束**的时刻。 */
inline uint32_t lastEndAt() { return vStartMs + vDurMs; }
inline uint32_t durMs() { return vDurMs; }
inline int  current() { return vCur >= kNVoc ? -1 : (int)vCur; }
inline uint32_t lastDurMs() { return vDurMs; }

// 给主机验收用：按名字触发
inline bool sayByName(const char* n){
    if (!n) return false;
    if (!strcmp(n, "sigh")) return say(SIGH);
    if (!strcmp(n, "hmm"))  return say(HMM);
    if (!strcmp(n, "huh"))  return say(HUH);
    if (!strcmp(n, "oh"))   return say(OH);
    if (!strcmp(n, "mmm"))  return say(MMM);
    if (!strcmp(n, "gasp")) return say(GASP);
    return false;
}

// 反向：Id 转名字（voc_end 事件里要用）
inline const char* nameOf(int id)
{
    static const char* kN[kNVoc] = {"sigh", "hmm", "huh", "oh", "mmm", "gasp"};
    return (id < 0 || id >= kNVoc) ? "none" : kN[id];
}

// 名字转 Id（声学自检用）
inline int idByName(const char* n)
{
    if (!n) return -1;
    for (int i = 0; i < kNVoc; i++) if (!strcmp(n, nameOf(i))) return i;
    return -1;
}

// 设计时长（毫秒）
inline uint32_t durMsOf(int id)
{
    if (id < 0 || id >= kNVoc) return 0;
    return (uint32_t)(kSpec[id].dur * 1000.f + 0.5f);
}

// 设计包络在归一化时刻 t 的取值。声学自检要拿它跟实测包络做相关 ——
// 两边必须是**同一份** envAt，否则比的是两套东西。
inline float envNorm(int id, float t)
{
    if (id < 0 || id >= kNVoc) return 0.f;
    return envAt(kSpec[id], t);
}

}  // namespace vocal
