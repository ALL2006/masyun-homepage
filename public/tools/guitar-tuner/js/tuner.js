/**
 * 吉他调音器核心逻辑
 * 包含标准调音频率表、音符转换、音分偏差计算等功能
 */

const GuitarTuner = (function() {
    // 标准吉他调音频率表 (EADGBE)
    const STANDARD_TUNING = [
        { string: 6, note: 'E', octave: 2, frequency: 82.41 },
        { string: 5, note: 'A', octave: 2, frequency: 110.00 },
        { string: 4, note: 'D', octave: 3, frequency: 146.83 },
        { string: 3, note: 'G', octave: 3, frequency: 196.00 },
        { string: 2, note: 'B', octave: 3, frequency: 246.94 },
        { string: 1, note: 'E', octave: 4, frequency: 329.63 }
    ];

    // 所有音符 (用于频率转音符)
    const NOTES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'];

    /**
     * 将频率转换为音符和音分
     * @param {number} frequency - 检测到的频率
     * @returns {object} { note, octave, cents } 或 null
     */
    function frequencyToNote(frequency) {
        if (!frequency || frequency <= 0) return null;

        // A4 = 440Hz 为参考频率
        const A4 = 440;
        const A4_INDEX = 57; // A4 在音符数组中的索引 (C0 是索引 0)

        // 计算相对于 A4 的音分数
        // 音分 = 1200 * log2(f / 440)
        const centsFromA4 = 1200 * Math.log2(frequency / A4);

        // 计算音符索引
        const noteIndex = Math.round(centsFromA4 / 100) + A4_INDEX;
        const cents = centsFromA4 - Math.round(centsFromA4 / 100) * 100;

        // 获取音符和八度
        const note = NOTES[noteIndex % 12];
        const octave = Math.floor(noteIndex / 12);

        return {
            note,
            octave,
            cents: Math.round(cents)
        };
    }

    /**
     * 找到最近的吉他弦
     * @param {number} frequency - 检测到的频率
     * @returns {object|null} 匹配的弦信息或 null
     */
    function findClosestString(frequency) {
        if (!frequency) return null;

        let closestString = null;
        let minDifference = Infinity;

        for (const stringInfo of STANDARD_TUNING) {
            const difference = Math.abs(frequency - stringInfo.frequency);
            if (difference < minDifference) {
                minDifference = difference;
                closestString = stringInfo;
            }
        }

        // 如果频率与最近的弦差异太大（超过 3 个半音），返回 null
        if (minDifference > closestString.frequency * 0.18) {
            return null;
        }

        return closestString;
    }

    /**
     * 计算与目标频率的音分偏差
     * @param {number} detectedFrequency - 检测到的频率
     * @param {number} targetFrequency - 目标频率
     * @returns {number} 音分偏差（正数表示偏高，负数表示偏低）
     */
    function calculateCents(detectedFrequency, targetFrequency) {
        if (!detectedFrequency || !targetFrequency) return 0;
        return Math.round(1200 * Math.log2(detectedFrequency / targetFrequency));
    }

    /**
     * 获取调音状态
     * @param {number} cents - 音分偏差
     * @returns {object} { status, message }
     */
    function getTuneStatus(cents) {
        const tolerance = 5; // 音分容差范围

        if (Math.abs(cents) <= tolerance) {
            return {
                status: 'perfect',
                message: '音准'
            };
        } else if (cents < 0) {
            return {
                status: 'flat',
                message: '偏低'
            };
        } else {
            return {
                status: 'sharp',
                message: '偏高'
            };
        }
    }

    /**
     * 获取标准调音表
     * @returns {Array} 标准调音频率表
     */
    function getStandardTuning() {
        return STANDARD_TUNING;
    }

    /**
     * 根据弦号获取弦信息
     * @param {number} stringNumber - 弦号 (1-6)
     * @returns {object|null} 弦信息或 null
     */
    function getStringInfo(stringNumber) {
        return STANDARD_TUNING.find(s => s.string === stringNumber) || null;
    }

    return {
        frequencyToNote,
        findClosestString,
        calculateCents,
        getTuneStatus,
        getStandardTuning,
        getStringInfo
    };
})();
