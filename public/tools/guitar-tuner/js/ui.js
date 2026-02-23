/**
 * UI 更新逻辑
 * 处理用户交互和界面更新
 */

(function() {
    // DOM 元素
    const elements = {
        startBtn: document.getElementById('startBtn'),
        stopBtn: document.getElementById('stopBtn'),
        statusMessage: document.getElementById('statusMessage'),
        noteName: document.getElementById('noteName'),
        stringNumber: document.getElementById('stringNumber'),
        frequency: document.getElementById('frequency'),
        pitchBar: document.getElementById('pitchBar'),
        centsDisplay: document.getElementById('centsDisplay'),
        tuneStatus: document.getElementById('tuneStatus'),
        stringRefs: document.querySelectorAll('.string-ref')
    };

    // 频率平滑器
    const frequencySmoother = new PitchDetector.FrequencySmoother(5);

    // 更新节流控制
    let lastUpdateTime = 0;
    const UPDATE_INTERVAL = 100; // 毫秒

    /**
     * 显示状态消息
     */
    function showMessage(message, type = 'info') {
        elements.statusMessage.textContent = message;
        elements.statusMessage.className = 'status-message';
        if (type === 'error') {
            elements.statusMessage.classList.add('error');
        } else if (type === 'success') {
            elements.statusMessage.classList.add('success');
        }
    }

    /**
     * 更新音符显示
     */
    function updateNoteDisplay(noteInfo) {
        if (noteInfo) {
            elements.noteName.textContent = noteInfo.note;
        } else {
            elements.noteName.textContent = '--';
        }
    }

    /**
     * 更新弦号显示
     */
    function updateStringDisplay(stringInfo) {
        if (stringInfo) {
            elements.stringNumber.textContent = `${stringInfo.string} 弦 (${stringInfo.note})`;
        } else {
            elements.stringNumber.textContent = '--';
        }

        // 高亮对应的参考弦
        elements.stringRefs.forEach(ref => {
            ref.classList.remove('active');
            if (stringInfo && ref.dataset.string == stringInfo.string) {
                ref.classList.add('active');
            }
        });
    }

    /**
     * 更新频率显示
     */
    function updateFrequencyDisplay(frequency) {
        if (frequency) {
            elements.frequency.textContent = `${frequency.toFixed(2)} Hz`;
        } else {
            elements.frequency.textContent = '-- Hz';
        }
    }

    /**
     * 更新音高偏差指示器
     */
    function updatePitchIndicator(cents, tuneStatus) {
        if (cents === null) {
            // 没有检测到音高
            elements.pitchBar.style.left = '50%';
            elements.pitchBar.className = 'pitch-bar';
            elements.centsDisplay.textContent = '0 音分';
            return;
        }

        // 限制音分范围在 -50 到 50 之间用于显示
        const clampedCents = Math.max(-50, Math.min(50, cents));

        // 计算位置 (0% = -50音分, 50% = 0音分, 100% = +50音分)
        const position = 50 + (clampedCents / 50) * 50;
        elements.pitchBar.style.left = `${position}%`;

        // 更新音分显示
        const sign = cents > 0 ? '+' : '';
        elements.centsDisplay.textContent = `${sign}${cents} 音分`;

        // 更新音高条样式
        elements.pitchBar.className = 'pitch-bar';
        if (tuneStatus.status === 'perfect') {
            elements.pitchBar.classList.add('perfect');
        } else if (cents < 0) {
            elements.pitchBar.classList.add('flat');
        } else {
            elements.pitchBar.classList.add('sharp');
        }
    }

    /**
     * 更新音准状态
     */
    function updateTuneStatus(tuneStatus) {
        const statusTexts = {
            'neutral': { icon: '○', text: '等待输入' },
            'flat': { icon: '◀', text: '偏低 - 请调紧弦' },
            'sharp': { icon: '▶', text: '偏高 - 请调松弦' },
            'perfect': { icon: '✓', text: '音准!' }
        };

        const status = statusTexts[tuneStatus.status] || statusTexts['neutral'];

        elements.tuneStatus.className = `tune-status ${tuneStatus.status}`;
        elements.tuneStatus.innerHTML = `
            <span class="status-icon">${status.icon}</span>
            <span class="status-text">${status.text}</span>
        `;
    }

    /**
     * 处理音高检测结果
     */
    function handlePitchDetected(frequency) {
        const now = Date.now();
        if (now - lastUpdateTime < UPDATE_INTERVAL) {
            return;
        }
        lastUpdateTime = now;

        // 平滑频率值
        const smoothedFrequency = frequencySmoother.add(frequency);

        if (!smoothedFrequency) {
            // 没有检测到音高
            updateNoteDisplay(null);
            updateStringDisplay(null);
            updateFrequencyDisplay(null);
            updatePitchIndicator(null, { status: 'neutral' });
            updateTuneStatus({ status: 'neutral' });
            return;
        }

        // 转换频率为音符
        const noteInfo = GuitarTuner.frequencyToNote(smoothedFrequency);

        // 找到最近的弦
        const closestString = GuitarTuner.findClosestString(smoothedFrequency);

        // 计算音分偏差
        let cents = 0;
        let tuneStatus = { status: 'neutral', message: '等待输入' };

        if (closestString) {
            cents = GuitarTuner.calculateCents(smoothedFrequency, closestString.frequency);
            tuneStatus = GuitarTuner.getTuneStatus(cents);
        }

        // 更新 UI
        updateNoteDisplay(noteInfo);
        updateStringDisplay(closestString);
        updateFrequencyDisplay(smoothedFrequency);
        updatePitchIndicator(cents, tuneStatus);
        updateTuneStatus(tuneStatus);
    }

    /**
     * 开始调音
     */
    async function startTuner() {
        try {
            elements.startBtn.disabled = true;
            elements.stopBtn.disabled = false;
            showMessage('正在启动...', 'info');

            await AudioProcessor.start(handlePitchDetected);

            showMessage('调音器已启动，请弹奏吉他弦...', 'success');
        } catch (error) {
            console.error('启动调音器失败:', error);
            showMessage(error.message, 'error');
            elements.startBtn.disabled = false;
            elements.stopBtn.disabled = true;
        }
    }

    /**
     * 停止调音
     */
    function stopTuner() {
        AudioProcessor.stop();
        frequencySmoother.clear();

        elements.startBtn.disabled = false;
        elements.stopBtn.disabled = true;
        showMessage('调音器已停止', 'info');

        // 重置显示
        updateNoteDisplay(null);
        updateStringDisplay(null);
        updateFrequencyDisplay(null);
        updatePitchIndicator(null, { status: 'neutral' });
        updateTuneStatus({ status: 'neutral' });

        // 清除高亮
        elements.stringRefs.forEach(ref => ref.classList.remove('active'));
    }

    /**
     * 初始化事件监听器
     */
    function init() {
        elements.startBtn.addEventListener('click', startTuner);
        elements.stopBtn.addEventListener('click', stopTuner);

        // 初始化标准调音参考表
        const standardTuning = GuitarTuner.getStandardTuning();
        elements.stringRefs.forEach((ref) => {
            const stringNum = parseInt(ref.dataset.string);
            const stringInfo = standardTuning.find(s => s.string === stringNum);
            if (stringInfo) {
                ref.querySelector('.string-name').textContent = `${stringInfo.string}${stringInfo.note}`;
                ref.querySelector('.string-freq').textContent = stringInfo.frequency.toFixed(1);
            }
        });

        // 检查浏览器支持
        if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
            showMessage('您的浏览器不支持麦克风访问，请使用 Chrome、Firefox、Edge 或 Safari 浏览器。', 'error');
            elements.startBtn.disabled = true;
        }
    }

    // 页面加载完成后初始化
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
