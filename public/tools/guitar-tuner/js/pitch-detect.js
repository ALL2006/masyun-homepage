/**
 * 音高检测模块
 * 使用自相关算法检测音频信号的基频
 */

const PitchDetector = (function() {
    // RMS 阈值，用于过滤噪音
    const RMS_THRESHOLD = 0.01;

    // 最小和最大频率范围 (吉他的音域)
    const MIN_FREQUENCY = 70;   // 略低于低 E 弦 (82.41 Hz)
    const MAX_FREQUENCY = 400;  // 略高于高 E 弦 (329.63 Hz)

    /**
     * 计算 RMS (Root Mean Square) 值
     * 用于判断是否有足够的音频信号
     */
    function calculateRMS(buffer) {
        let sum = 0;
        for (let i = 0; i < buffer.length; i++) {
            sum += buffer[i] * buffer[i];
        }
        return Math.sqrt(sum / buffer.length);
    }

    /**
     * 自相关算法
     * @param {Float32Array} buffer - 时域音频数据
     * @param {number} sampleRate - 采样率
     * @returns {number|null} 检测到的频率，如果检测失败则返回 null
     */
    function autoCorrelate(buffer, sampleRate) {
        // 1. 计算 RMS，判断是否有足够音量
        const rms = calculateRMS(buffer);
        if (rms < RMS_THRESHOLD) {
            return null; // 信号太弱，无法检测
        }

        // 2. 计算自相关
        const bufferSize = buffer.length;
        const correlations = new Float32Array(bufferSize);

        // 计算最小和最大偏移量（对应频率范围）
        const maxOffset = Math.floor(sampleRate / MIN_FREQUENCY);
        const minOffset = Math.floor(sampleRate / MAX_FREQUENCY);

        // 计算自相关值
        for (let offset = minOffset; offset < maxOffset; offset++) {
            let correlation = 0;
            for (let i = 0; i < bufferSize - offset; i++) {
                correlation += buffer[i] * buffer[i + offset];
            }
            correlations[offset] = correlation;
        }

        // 3. 找到最大相关性对应的偏移量
        let maxCorrelation = 0;
        let bestOffset = minOffset;

        for (let offset = minOffset; offset < maxOffset; offset++) {
            if (correlations[offset] > maxCorrelation) {
                maxCorrelation = correlations[offset];
                bestOffset = offset;
            }
        }

        // 检查相关性是否足够强
        if (maxCorrelation < 0.01) {
            return null; // 相关性太弱，可能是噪音
        }

        // 4. 抛物线插值提高精度
        // 使用最佳偏移量前后的点进行抛物线拟合
        let y1 = correlations[bestOffset - 1] || 0;
        let y2 = correlations[bestOffset];
        let y3 = correlations[bestOffset + 1] || 0;

        // 抛物线顶点公式
        let refinedOffset = bestOffset + (y3 - y1) / (2 * (2 * y2 - y1 - y3));

        // 5. 计算频率
        let frequency = sampleRate / refinedOffset;

        // 验证频率是否在合理范围内
        if (frequency < MIN_FREQUENCY || frequency > MAX_FREQUENCY) {
            return null;
        }

        return frequency;
    }

    /**
     * 频率平滑处理
     * 使用简单的移动平均来减少频率跳动
     */
    class FrequencySmoother {
        constructor(windowSize = 3) {
            this.windowSize = windowSize;
            this.history = [];
        }

        add(frequency) {
            if (frequency === null) {
                this.history = [];
                return null;
            }

            this.history.push(frequency);
            if (this.history.length > this.windowSize) {
                this.history.shift();
            }

            // 计算移动平均
            let sum = 0;
            let count = 0;
            for (let i = 0; i < this.history.length; i++) {
                // 忽略与最新值差异过大的历史值
                if (Math.abs(this.history[i] - frequency) < frequency * 0.05) {
                    sum += this.history[i];
                    count++;
                }
            }

            return count > 0 ? sum / count : frequency;
        }

        clear() {
            this.history = [];
        }
    }

    return {
        autoCorrelate,
        FrequencySmoother,
        MIN_FREQUENCY,
        MAX_FREQUENCY
    };
})();
