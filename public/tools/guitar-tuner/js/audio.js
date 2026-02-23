/**
 * 音频采集模块
 * 使用 Web Audio API 获取麦克风输入并进行音频分析
 */

const AudioProcessor = (function() {
    let audioContext = null;
    let analyser = null;
    let mediaStream = null;
    let isRunning = false;
    let animationId = null;
    let onPitchDetected = null;

    // 配置参数
    const CONFIG = {
        fftSize: 2048,           // FFT 大小
        smoothingTimeConstant: 0.85,  // 平滑系数
        minDecibels: -100,       // 最小分贝
        maxDecibels: -10         // 最大分贝
    };

    /**
     * 初始化音频上下文
     */
    function initAudioContext() {
        if (!audioContext) {
            const AudioContextClass = window.AudioContext || window.webkitAudioContext;
            audioContext = new AudioContextClass();
        }

        // 恢复音频上下文（处理浏览器的自动播放策略）
        if (audioContext.state === 'suspended') {
            audioContext.resume();
        }

        return audioContext;
    }

    /**
     * 创建分析器节点
     */
    function createAnalyser() {
        if (!analyser) {
            analyser = audioContext.createAnalyser();
            analyser.fftSize = CONFIG.fftSize;
            analyser.smoothingTimeConstant = CONFIG.smoothingTimeConstant;
            analyser.minDecibels = CONFIG.minDecibels;
            analyser.maxDecibels = CONFIG.maxDecibels;
        }
        return analyser;
    }

    /**
     * 获取麦克风输入
     */
    async function getMicrophoneAccess() {
        // 检查浏览器支持
        if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
            throw new Error('您的浏览器不支持音频输入功能。请使用 Chrome、Firefox、Edge 或 Safari 浏览器。');
        }

        try {
            // 请求麦克风权限
            mediaStream = await navigator.mediaDevices.getUserMedia({
                audio: {
                    echoCancellation: false,
                    noiseSuppression: false,
                    autoGainControl: false
                }
            });
            return mediaStream;
        } catch (error) {
            if (error.name === 'NotAllowedError' || error.name === 'PermissionDeniedError') {
                throw new Error('需要麦克风权限才能使用调音器。请在浏览器设置中允许麦克风访问。');
            } else if (error.name === 'NotFoundError' || error.name === 'DevicesNotFoundError') {
                throw new Error('未检测到麦克风设备。请连接麦克风后重试。');
            } else {
                throw new Error(`无法访问麦克风: ${error.message}`);
            }
        }
    }

    /**
     * 开始音频处理
     * @param {Function} pitchCallback - 音高检测回调函数
     */
    async function start(pitchCallback) {
        if (isRunning) {
            console.warn('音频处理器已经在运行中');
            return;
        }

        onPitchDetected = pitchCallback;

        try {
            // 初始化音频上下文
            initAudioContext();

            // 获取麦克风访问
            const stream = await getMicrophoneAccess();

            // 创建分析器
            createAnalyser();

            // 创建音频源节点
            const source = audioContext.createMediaStreamSource(stream);

            // 连接音频节点链
            source.connect(analyser);

            // 开始处理音频
            isRunning = true;
            processAudio();

            return true;
        } catch (error) {
            console.error('启动音频处理器失败:', error);
            throw error;
        }
    }

    /**
     * 处理音频数据
     */
    function processAudio() {
        if (!isRunning) return;

        // 获取时域数据
        const bufferLength = analyser.fftSize;
        const buffer = new Float32Array(bufferLength);
        analyser.getFloatTimeDomainData(buffer);

        // 使用自相关算法检测音高
        const frequency = PitchDetector.autoCorrelate(buffer, audioContext.sampleRate);

        // 调用回调函数
        if (onPitchDetected) {
            onPitchDetected(frequency);
        }

        // 继续处理下一帧
        animationId = requestAnimationFrame(processAudio);
    }

    /**
     * 停止音频处理
     */
    function stop() {
        if (!isRunning) {
            return;
        }

        isRunning = false;

        // 取消动画帧
        if (animationId) {
            cancelAnimationFrame(animationId);
            animationId = null;
        }

        // 停止媒体流
        if (mediaStream) {
            mediaStream.getTracks().forEach(track => track.stop());
            mediaStream = null;
        }

        // 断开音频节点连接
        if (analyser) {
            analyser.disconnect();
            analyser = null;
        }

        // 关闭音频上下文（可选，保留以便下次使用）
        // if (audioContext) {
        //     audioContext.close();
        //     audioContext = null;
        // }
    }

    /**
     * 检查是否正在运行
     */
    function running() {
        return isRunning;
    }

    /**
     * 获取音频上下文状态
     */
    function getContextState() {
        return audioContext ? audioContext.state : null;
    }

    return {
        start,
        stop,
        running,
        getContextState
    };
})();
