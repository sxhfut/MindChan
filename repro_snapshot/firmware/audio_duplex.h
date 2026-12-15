/* ────────────────────────────────────────── 真双工音频（audio_duplex）
 *
 * 这个文件存在的唯一理由：**M5Unified 在结构上做不了全双工。**
 *
 * 证据（读库源码，不是猜）：
 *   Speaker_Class.inl:  _spk_i2s_driver_uninstall(port);  i2s_new_channel(&cfg, &tx, nullptr);
 *   Mic_Class.inl   :  _mic_i2s_driver_uninstall(port);   i2s_new_channel(&cfg, nullptr, &rx);
 * 两边指向同一组引脚（CoreS3: BCLK34 / WS33 / DIN14 / DOUT13），第二个 begin()
 * 必然把第一个的通道掀掉；就算侥幸共存，ESP32-S3 一个 I2S 端口只有一组时钟
 * 分频器，48k 的 TX 与 16k 的 RX 不可能同时正确。
 *
 * 之前「底噪 9500、听不见人说话、自己抽气把自己吓到」的根因全在这里。
 * 同一颗麦克风、同一个房间，实测对照：
 *     M5Unified 路径：静场 rms 9500~10292，zcr 0.39（白噪声特征）
 *     本文件路径    ：静场 rms 50~80，     zcr 0.15
 *     相差约 130 倍。
 *
 * 做法照抄 xiaozhi-esp32（官方文档点名的「小智」，
 * main/boards/m5stack/core-s3/cores3_audio_codec.cc）：一次 i2s_new_channel
 * 同时拿 tx + rx，一个通道对共享一组时钟。它那里还有一行
 * `assert(input_sample_rate_ == output_sample_rate_)` —— 这不是洁癖，是物理约束。
 *
 * 采样率 24000 是**定标**出来的，不是选的：往 tx 写 760Hz 纯音，rx 读到
 * zcr = 0.063；而 2×760/24000 = 0.0633。按 16k 解读理论值该是 0.095，实测不支持。
 *
 * ⚠ 2026-11-14 更正：下面这段原先写的是「两颗 codec 都不需要 I2C 配置，
 *   上电默认就在工作」—— **错的**。真相是 ES7210 必须经 I2C 写寄存器才出数，
 *   M5Unified 把那张表挂在 `if (cfg.internal_mic)` 分支里，而本工程 setup
 *   为了独占 I2S 明确设了 internal_mic=false，于是它一次都没被写过。
 *   热重启时芯片没掉电、还留着旧配置，看起来「上电就能用」；用户真关机一次
 *   把 ES7210 断电复位后，I2S RX 照常按 24k 供数，但每个样本都精确为 0。
 *   现在由 es7210.h 在本文件 begin() 里显式配置，并读回 0x43 校验。
 *   AW88298 功放才是真的不用配置（写完 TX 就响）。详见 es7210.h 文件头。
 *
 * ── 输出侧的两条通路 ────────────────────────────────────────────────
 * 长音源（vocal 合成的叹气/应答，最长 1.1s）：只给指针，播放任务边读边写，
 *   不拷贝 —— 50KB 的 memcpy 在单核上也是几十毫秒的卡顿。
 * 短提示音（cue 的双音「叮咚」、26~190ms）：直接合成进一个 256ms 的环形缓冲。
 *   为什么要环而不是"排一条队"：cue 的两个音常常只隔 30~56ms 就叠上了，
 *   排队会被"忙就拒绝"吃掉第二个音，环可以直接和正在播的声音混在一起。
 * 两者在播放任务里相加，再写进 tx。这就是「一点都不用改 call site」的做法。
 */
#pragma once
#include <Arduino.h>
#include <driver/i2s_std.h>
#include <math.h>
#include "es7210.h"

namespace duplex {

constexpr int kRate = 24000;         // 实测定标，见文件头
constexpr int kPinMclk = 0;
constexpr int kPinBclk = 34;
constexpr int kPinWs   = 33;
constexpr int kPinDout = 13;
constexpr int kPinDin  = 14;

static i2s_chan_handle_t s_tx = nullptr;
static i2s_chan_handle_t s_rx = nullptr;
static bool     s_ok    = false;
static volatile bool    s_muted = false;

/* 播放音量（百分比，100 = 不衰减）。
 * 为什么需要它：实测喇叭→麦克风的声学传递是 **+22.5dB**（ref peak ≤2600 的
 * 线性区里稳定成立），也就是说喇叭出来的声音到麦克风时被放大约 13 倍。
 * TTS 输出 peak 到 26000 时，麦克风必然削顶 30~44% —— 而削顶是非线性，
 * 线性 FIR 在数学上消不掉它，AEC 就无从下手。
 * ES7210 的 MIC 增益最低就是 0dB（寄存器 0x43~0x46，无负增益），降不了；
 * 所以唯一的旋钮是**播放这一侧**。要让回声不削顶，ref peak 得 ≤ 2000，
 * 即约 -22dB。见 docs 里 AEC 那一节的实测表。 */
static volatile int     s_vol   = 100;

/* ── 可渐变增益：打断用（barge）─────────────────────────────────────
 * 为什么不能直接改 s_vol：打断要求"200ms 内线性落下"，而 s_vol 是一步到位的
 * 整数。硬切会在波形上留下一个阶跃 → 喇叭"啪"一声，比打断本身更刺耳。
 * 所以另开一个 0..1 的乘性增益，在 playTask 里逐样本斜坡。
 * 关键：写进参考环的是**乘完之后**的值（见 playTask），否则参考电平和
 * 实际出去的声音不是一回事，"预测回声"就永远对不上。
 *
 * 实测依据（docs/stackchan-full-duplex-survey.md §10）：
 *   vol=100 时回声比人声高 16.7dB 且削顶 9.7% → 全时消回声物理不成立；
 *   vol=0 时麦克风底噪只有 rms 122（比人声低 29dB）→ 只要停下来，麦就是干净的。
 * 所以打断的动作是"淡到 0"，不是"压小继续放"。 */
static volatile float s_gain     = 1.0f;    // 当前生效增益
static volatile float s_gainTgt  = 1.0f;
static volatile float s_gainStep = 0.0f;    // 每个样本的增量
static volatile int   s_gainLeft = 0;       // 还剩多少样本走完这次斜坡

/* 长音源（vocal） */
static volatile bool     s_busy = false;
static volatile const int16_t* s_src = nullptr;
static volatile int      s_srcN = 0;
static volatile int      s_pos  = 0;

inline bool ready()   { return s_ok; }
inline bool codecReady() { return es7210::ready(); }
inline bool playing() { return s_busy; }
inline bool muted()   { return s_muted; }
inline void setMuted(bool m) { s_muted = m; }
inline int  volume()  { return s_vol; }
inline void setVolume(int pct)
{
    if (pct < 0)   pct = 0;
    if (pct > 100) pct = 100;
    s_vol = pct;
}
inline uint32_t rate() { return (uint32_t)kRate; }

/* 增益斜坡：target 0..1，ms 内线性走完。
 * barge 用它做两件事：淡出到 0（打断）、淡回 1（假警报）。
 * 注意它和 setVolume 正交：volume 是"用户觉得多大声"，gain 是"这一刻要不要出声"。
 * 混在一起会把用户设的音量改坏 —— 打断一次之后音量就回不去了，那是很脏的 bug。 */
inline void duckSet(float target, int ms)
{
    if (target < 0.f) target = 0.f;
    if (target > 1.f) target = 1.f;
    int n = (int)((int64_t)kRate * (int64_t)ms / 1000);
    if (n < 1) n = 1;
    s_gainTgt  = target;
    s_gainStep = (target - s_gain) / (float)n;
    s_gainLeft = n;
}
inline float duckGain()   { return s_gain; }
inline bool  ducking()    { return s_gainLeft > 0; }

/* 短音环（cue）。放 PSRAM：24k×256ms = 12KB，内部堆现在很紧
 * （开机只剩 8KB，WiFi 会因此掉线）。播放任务每次都先拷进内部 RAM 的
 * 小缓冲再交给 I2S，所以这块内存在哪都不影响 DMA 的硬性要求。 */
constexpr int kRingN = 6144;         // 256ms @24k，够放最长的一条 cue（190ms）
static int16_t* s_ring = nullptr;
static volatile int s_rHead = 0;
static volatile int s_rTail = 0;

inline int ringAvail()
{
    return (s_rHead + kRingN - s_rTail) % kRingN;
}
inline bool toneBusy() { return ringAvail() > 0; }

/* ── 下行流（TTS）────────────────────────────────────────────────────
 * 和"短音环"是两种东西，所以另开一条：
 *   cue 环  ：一次性合成完的短提示音，256ms，满了就丢 —— 丢了只是少一声"叮咚"。
 *   stream 环：Mac 一边合成一边推过来的语音，1 秒，**空了就断** ——
 *              断了就是一句话被打断，不能丢。
 * 分开的另一个理由：stream 是"外部世界在说话"，它必须能参与回声消除的参考，
 * 而 cue 是装饰音，本来就不该进 AEC 参考（会污染）
 * …其实两者都要进参考 —— 只要它从喇叭里出去了，麦克风就会听见。
 * 所以 playTask 里两者相加入 tx 之后，用同一个结果喂参考环（见 audio_aec.h）。
 */
constexpr int kStreamN = 24000;              // 1s @24k，PSRAM 48KB
static int16_t* s_stream = nullptr;
static volatile int s_sHead = 0, s_sTail = 0;
static volatile bool s_sOpen = false;
static volatile uint32_t s_sUnder = 0;       // 欠载次数（Mac 供不上 = 网络或合成慢）
static volatile float s_sLevel = 0.f;        // 下行流电平 0..1（驱动嘴形）
static volatile bool s_sTalking = false;     // 流里还有话说（含尾部未播完）

inline int streamAvail()
{
    return (s_sHead + kStreamN - s_sTail) % kStreamN;
}
inline bool streamOpen()  { return s_sOpen; }
inline uint32_t streamUnderruns() { return s_sUnder; }
/* 下行流的瞬时电平（0..1）。用途只有一个：**让嘴跟着真实语音动**。
 * 早先是主机按 25Hz 推 v:<0..100> 包络过来，多一条链路就多一处会断的地方；
 * 现在音频本来就在我们手里，电平自然是免费的。
 * 归一化取 6000：实测正常语速的 TTS 峰值在 6000~12000，取 6000 让大多数音节顶到 1.0，
 * 张嘴才不会"半开半合像在念经"。 */
inline float streamLevel() { return s_sLevel; }
inline void streamBegin() { s_sOpen = true; }
inline void streamEnd()
{
    s_sOpen = false;
    /* 不立刻清尾巴：让它把已经收到的播完再静音，否则最后一个字会被切掉。
     * 清空只发生在下一次 begin 时。 */
}
inline void streamReset() { s_sTail = s_sHead; s_sOpen = false; }

/* Mac 推来的样本。满了返回 false —— 调用方据此把包丢掉即可，
 * 反过来（阻塞等空位）会把 WiFi 收包任务堵死。 */
inline bool streamPut(const int16_t* p, int n)
{
    if (!p || n <= 0) return false;
    if (n >= kStreamN - 1) return false;
    if (streamAvail() + n >= kStreamN - 1) return false;
    for (int i = 0; i < n; i++) {
        s_stream[s_sHead] = p[i];
        s_sHead = (s_sHead + 1) % kStreamN;
    }
    return true;
}


/* ── 参考环：我们自己写进 tx 的每一个样本 ────────────────────────────
 * 这是回声消除的「已知量」。xiaozhi 的参考靠硬件回采（CoreS3 没有那一路，
 * 见 docs/stackchan-full-duplex-survey.md §3），我们的参考直接从混音结果拿 ——
 * 量化前、无电气噪声、逐样本精确。代价是拿不到功放非线性与腔体谐振，
 * 但线性部分（功放增益、声学直达+一次反射）占了回声能量的绝大部分。
 *
 * 341ms 的深度是为了 AEC 能在一个环里同时装下「延迟估计的不确定区」
 * （±128ms）和「滤波器长度」（21ms）。绝对计数 s_refTotal 让两边对齐：
 * playTask 写一个样本 +1，采集侧读一个样本 +1，两者的差就是延迟本身。 */
constexpr int kRefN = 8192;
static int16_t* s_ref = nullptr;
static volatile uint32_t s_refTotal = 0;

/* ── 参考电平历史（打断检测用）──────────────────────────────────────
 * 每个 256 样本块算一次 rms 存进 32 深的环 = 341ms 的历史。
 * 为什么不直接读 s_ref 现算：延迟 D 未知（DMA + 声学往返 40~130ms），
 * 而"我播了多大"这件事**不需要精确对齐**——取最近 128ms 的最大值当预测，
 * 天然覆盖了 D 的不确定区。一个 max 就免掉整套延迟估计，
 * 这是路线 D 比 AEC 便宜的根本原因：能量判决不要求波形对齐。
 */
constexpr int kRefLvlN = 32;                  // 32 × 256 样本 = 341ms
static float s_refLvl[kRefLvlN] = {0};
static volatile int s_refLvlHead = 0;

/* 最近 n 块（每块 256 样本 ≈ 10.7ms）里最大的那块电平。
 * 只给"还在出声吗"这类粗判断用；**打断判决不要用它**，理由见 refRmsSpan。 */
inline float refLvlMax(int n)
{
    int h = s_refLvlHead;
    float m = 0.f;
    if (n > kRefLvlN) n = kRefLvlN;
    for (int i = 1; i <= n; i++) {
        float v = s_refLvl[(h + kRefLvlN - i) % kRefLvlN];
        if (v > m) m = v;
    }
    return m;
}

/* 取参考环里 [end-n, end) 这 n 个**样本**的 rms。
 *
 * 为什么必须按样本序号、不能按"第几块"：
 * 播放任务是被 I2S 的写阻塞定速的，CPU 一抢占它就落后，恢复后又连着写两块追赶。
 * 用块序号定位时，"第 12 块"到底是已经播出去的第 12 块，还是刚写进去、
 * 85ms 后才播的第 12 块，是说不清的 —— 而打断判决恰恰要在电平快速变化
 * 的那几百毫秒里做判断，差一块就是 3 倍的比值误差。
 * s_refTotal（写进 tx 的样本总数）是单调的、和墙钟同步的，用它定位就没有这个歧义。
 *
 * 参数 end 由调用方给（通常是"麦克风此刻的样本序号 - DMA 深度"），
 * 这样两边说的是同一段音频。 */
inline float refRmsSpan(uint32_t end, int n)
{
    if (!s_ref || n <= 0) return 0.f;
    uint32_t total = s_refTotal;
    if (end > total) end = total;              // 播放任务落后：只算已经写进去的
    if ((uint32_t)n > end) n = (int)end;
    if (n <= 0) return 0.f;
    uint32_t beg = end - (uint32_t)n;
    double acc = 0;
    for (int i = 0; i < n; i++) {
        int16_t v = s_ref[(beg + (uint32_t)i) % kRefN];
        acc += (double)v * v;
    }
    return (float)sqrt(acc / (double)n);
}

inline bool refReady() { return s_ref != nullptr; }
inline uint32_t refTotal() { return s_refTotal; }

/* 播放任务：把长音源、短音环、下行流三者相加后写进 tx。
 * 为什么必须另起任务：i2s_channel_write 是阻塞的（等 DMA 空位），
 * 1.1 秒的叹气要写 1.1 秒 —— 放在主循环里，表情、舵机、触摸全停。
 *
 * ── 为什么"没东西可放"也要照写零 ────────────────────────────────
 * 早先的做法是空闲就 vTaskDelay(4) 不写，靠 auto_clear 补零。听起来等价，
 * 实则把两个时钟拆开了：DMA 一直在走，而参考环的绝对计数停着不动。
 * 那样 AEC 就永远对不准延迟。改成"一直写"，写零也是写 ——
 * 24000 样本/秒 × 2 字节，DMA 本来就按这个速率在跑，不增加任何带宽，
 * 只多了一次 1KB 的 memcpy（约 8µs）。换来的是**参考与麦克风严格同刻**。
 */
static void playTask(void*)
{
    static int16_t out[256 * 2];
    while (true) {
        const int16_t* p = (const int16_t*)s_src;
        int n   = s_srcN;
        int pos = s_pos;
        bool srcLive = (p != nullptr) && (pos < n);
        int avail = ringAvail();
        int sAvail = streamAvail();
        int starved = 0;
        double sAcc = 0;
        int    sCnt = 0;
        double oAcc = 0;                 // 实出去的能量（打断检测的分子）
        for (int i = 0; i < 256; i++) {
            int32_t mix = 0;
            if (srcLive) {
                if (pos < n) { mix += p[pos]; pos++; }
                else         { srcLive = false; }
            }
            if (avail > 0) {
                mix += s_ring[s_rTail];
                s_rTail = (s_rTail + 1) % kRingN;
                avail--;
            }
            if (sAvail > 0) {
                int16_t sv = s_stream[s_sTail];
                mix += sv;
                s_sTail = (s_sTail + 1) % kStreamN;
                sAvail--;
                sAcc += (double)sv * (double)sv;
                sCnt++;
            } else if (s_sOpen) {
                starved++;                  // 欠载：Mac 供不上，块结束记一次
            }
            if (mix >  32767) mix =  32767;
            if (mix < -32768) mix = -32768;
            /* 音量在这一步生效，而且写进 ref 的是**衰减之后**的值 ——
             * AEC 要的是"实际从喇叭出去的东西"，不是"原本打算放的东西"。
             * 这两者差一个 volume，弄错了 AEC 会一直收敛到错的地方。 */
            /* 增益斜坡：逐样本推进。走完就锁死在目标值 ——
             * 不锁的话浮点累加的残差会让它一直微动，虽然听不出，
             * 但"真的静音了吗"这件事就没法用 ==0 判定了。 */
            if (s_gainLeft > 0) {
                s_gain += s_gainStep;
                if (--s_gainLeft == 0) s_gain = s_gainTgt;
            }
            int16_t v;
            if (s_muted) {
                v = 0;
            } else {
                float t = (float)mix * ((float)s_vol * 0.01f) * s_gain;
                int32_t iv = (int32_t)t;
                if (iv >  32767) iv =  32767;
                if (iv < -32768) iv = -32768;
                v = (int16_t)iv;
            }
            out[i * 2]     = v;
            out[i * 2 + 1] = v;      // 两路同相：单喇叭也能听
            oAcc += (double)v * (double)v;
            if (s_ref) {
                s_ref[s_refTotal % kRefN] = v;
                s_refTotal++;
            }
        }
        /* 这一块实际出去的声音有多大 —— 打断检测的"预测回声"就取它最近的峰值。 */
        s_refLvl[s_refLvlHead] = (float)sqrt(oAcc / 256.0);
        s_refLvlHead = (s_refLvlHead + 1) % kRefLvlN;
        s_pos = pos;
        if (starved) s_sUnder++;            // 一块算一次，不是一样本算一次
        /* 电平：快起慢落。起音要跟得上（开口那一下），回落要慢（话音之间的
         * 空隙不该让嘴立刻合上，否则看起来像在打字）。 */
        {
            float r = sCnt > 0 ? (float)sqrt(sAcc / sCnt) : 0.f;
            float lv = r / 6000.f;
            if (lv > 1.f) lv = 1.f;
            float cur = s_sLevel;
            s_sLevel = (lv > cur) ? (cur + (lv - cur) * 0.75f)
                                  : (cur + (lv - cur) * 0.18f);
        }
        size_t w = 0;
        i2s_channel_write(s_tx, out, (size_t)256 * 4, &w, pdMS_TO_TICKS(120));
        if (s_busy && s_src && s_pos >= s_srcN) { s_busy = false; s_src = nullptr; }
    }
}

inline bool begin()
{
    if (s_ok) return true;

    if (!s_ring) {
        s_ring = (int16_t*)ps_malloc((size_t)kRingN * sizeof(int16_t));
        if (!s_ring) {
            Serial.println("{\"ev\":\"duplex\",\"err\":\"no_psram_ring\"}");
            return false;
        }
    }
    /* 参考环 16KB + 下行流环 48KB，都放 PSRAM：内部 RAM 开机只剩 8KB 量级，
     * 任何一块搬进内部都会让 WiFi 掉线（这正是之前 host_lost 的成因）。
     * 两块都只被 memcpy 访问，不进 DMA，放外部内存对实时性零影响。 */
    if (!s_ref) {
        s_ref = (int16_t*)ps_malloc((size_t)kRefN * sizeof(int16_t));
        if (!s_ref) {
            Serial.println("{\"ev\":\"duplex\",\"err\":\"no_psram_ref\"}");
            return false;
        }
        memset(s_ref, 0, (size_t)kRefN * sizeof(int16_t));
    }
    if (!s_stream) {
        s_stream = (int16_t*)ps_malloc((size_t)kStreamN * sizeof(int16_t));
        if (!s_stream) {
            Serial.println("{\"ev\":\"duplex\",\"err\":\"no_psram_stream\"}");
            return false;
        }
        memset(s_stream, 0, (size_t)kStreamN * sizeof(int16_t));
    }

    i2s_chan_config_t cc = I2S_CHANNEL_DEFAULT_CONFIG(I2S_NUM_0, I2S_ROLE_MASTER);
    cc.dma_desc_num  = 8;
    cc.dma_frame_num = 256;
    cc.auto_clear_after_cb = true;      // 没数据时 TX 自动补零 = 静音
    esp_err_t err = i2s_new_channel(&cc, &s_tx, &s_rx);
    if (err != ESP_OK) {
        Serial.printf("{\"ev\":\"duplex\",\"err\":%d,\"why\":\"new_channel\"}\n", (int)err);
        return false;
    }

    i2s_std_config_t sc = {};
    sc.clk_cfg  = I2S_STD_CLK_DEFAULT_CONFIG(kRate);
    sc.clk_cfg.mclk_multiple = I2S_MCLK_MULTIPLE_256;
    sc.slot_cfg = I2S_STD_PHILIPS_SLOT_DEFAULT_CONFIG(I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_STEREO);
    sc.gpio_cfg.mclk = (gpio_num_t)kPinMclk;
    sc.gpio_cfg.bclk = (gpio_num_t)kPinBclk;
    sc.gpio_cfg.ws   = (gpio_num_t)kPinWs;
    sc.gpio_cfg.dout = (gpio_num_t)kPinDout;
    sc.gpio_cfg.din  = (gpio_num_t)kPinDin;

    if (i2s_channel_init_std_mode(s_tx, &sc) != ESP_OK) return false;
    if (i2s_channel_init_std_mode(s_rx, &sc) != ESP_OK) return false;
    if (i2s_channel_enable(s_tx) != ESP_OK) return false;
    if (i2s_channel_enable(s_rx) != ESP_OK) return false;

    /* ES7210 是 I2S slave：必须等 GPIO0 上的 MCLK 起来（上面两个 enable 之后）
     * 再写寄存器，否则配完也不起振。只走 M5.In_I2C，**绝不碰 I2S 通道** ——
     * 任何 M5.Mic.begin() 都会 uninstall I2S_NUM_0 把这条双工掀掉。
     * 失败也照样开机，但事件里必须报 ok=0，让「听不见」有据可查。 */
    bool codecOk = es7210::init();
    Serial.printf("{\"ev\":\"es7210\",\"ok\":%d,\"gain\":%u,\"clk\":%u}\n",
                  codecOk ? 1 : 0, (unsigned)es7210::gainReg(),
                  (unsigned)es7210::clkReg());

    xTaskCreatePinnedToCore(playTask, "dplay", 4096, nullptr, 5, nullptr, 0);
    s_ok = true;
    return true;
}

/* 读 nFrames 帧，取**左声道**写进 dst（单声道）。
 * 为什么取左不取平均：双麦一左一右，相位不同，相加可能互相抵消；
 * 取一路是保守选择，实测左右能量相当（L 略高）。将来做 DOA 时再读立体声。
 * 返回实际读到的帧数 —— 不足就是超时，调用方必须据此判"这一块不完整"。 */
inline int readMono(int16_t* dst, int nFrames, uint32_t timeoutMs = 200)
{
    static int16_t tmp[256 * 2];
    int done = 0;
    while (done < nFrames) {
        int k = (nFrames - done) < 256 ? (nFrames - done) : 256;
        size_t got = 0;
        if (i2s_channel_read(s_rx, tmp, (size_t)k * 4, &got, pdMS_TO_TICKS(timeoutMs)) != ESP_OK || got == 0) break;
        int nf = (int)(got / 4);
        for (int i = 0; i < nf; i++) dst[done + i] = tmp[i * 2];
        done += nf;
    }
    return done;
}

/* 读立体声双通道（DOA / 双麦差分 / micdiag 取证）。
 * 原实现给 bytes_read 传 nullptr，并且假定「成功就等于读满 nFrames」——
 * 两个都不成立：ESP-IDF 要的是可写指针，短读也是常态。诊断拿到半块旧数据
 * 会把「全零」误判成「有声音」，所以这里必须返回**实际帧数**。 */
inline int readStereo(int16_t* dstLR, int nFrames, uint32_t timeoutMs = 200)
{
    size_t got = 0;
    if (i2s_channel_read(s_rx, dstLR, (size_t)nFrames * 4, &got,
                         pdMS_TO_TICKS(timeoutMs)) != ESP_OK) return 0;
    return (int)(got / 4);
}

/* 播一段单声道 24k 样本。返回 false 说明正在播别的（不叠音）。 */
inline bool playMono(const int16_t* p, int n)
{
    if (!s_ok || s_busy || !p || n <= 0) return false;
    s_src  = p;
    s_srcN = n;
    s_pos  = 0;
    s_busy = true;
    return true;
}

/* 短提示音：正弦 + 3ms 起 / 8ms 落（不加包络的两个音会「啪」一声，
 * 那是直流阶跃，不是音色）。amp 是满量程比例。
 * 环里放不下就**丢掉**这一次，绝不阻塞 —— cue 是装饰，不能拖住主循环。 */
inline bool tone(float hz, uint32_t ms, float amp = 0.30f)
{
    if (!s_ok || s_muted) return false;
    int n = (int)((int64_t)kRate * (int64_t)ms / 1000);
    if (n <= 1) return false;
    if (ringAvail() + n >= kRingN - 1) return false;
    const int att = kRate * 3 / 1000;
    const int rel = kRate * 8 / 1000;
    float ph = 0.f, inc = hz / (float)kRate;
    for (int i = 0; i < n; i++) {
        float e = 1.f;
        if (i < att) e = (float)i / (float)att;
        int left = n - 1 - i;
        if (left < rel) { float r = (float)left / (float)rel; if (r < e) e = r; }
        s_ring[s_rHead] = (int16_t)(sinf(6.2831853f * ph) * amp * e * 32760.f);
        s_rHead = (s_rHead + 1) % kRingN;
        ph += inc; if (ph >= 1.f) ph -= 1.f;
    }
    return true;
}

/* 立刻收声（打断 / barge-in）：长音源与短音环一起清。 */
inline void stopAll()
{
    s_rTail = s_rHead;                 // 环清空（只动读指针，写端不必知道）
    s_busy  = false;
    s_src   = nullptr;
    s_pos   = 0;
    if (s_tx) { i2s_channel_disable(s_tx); i2s_channel_enable(s_tx); }
}

/* 兼容旧名：只停长音源。 */
inline void stopPlay() { stopAll(); }

/* 重开 RX。正常情况下用不到 —— 双工通道一直开着，没有 re-arm。
 * 留给"真死掉"：I2S 描述符耗尽、供电瞬断、通道被别的驱动抢走。 */
inline void resetRx()
{
    if (!s_ok) return;
    i2s_channel_disable(s_rx);
    delayMicroseconds(300);
    i2s_channel_enable(s_rx);
}

}  // namespace duplex
