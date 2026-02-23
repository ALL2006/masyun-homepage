# 🎸 吉他调音器

一个基于 Web Audio API 的在线吉他调音器，支持标准调音（EADGBE）。

## ✨ 特性

- **实时音高检测** - 使用 Web Audio API 实时检测麦克风输入的音高
- **标准调音支持** - 支持标准吉他调音 EADGBE（6弦-1弦）
- **音分偏差显示** - 显示与目标音高的音分偏差，精确调音
- **音准状态指示** - 清晰的视觉反馈（偏低/音准/偏高）
- **PWA 支持** - 可安装为桌面应用或移动应用
- **响应式设计** - 支持桌面和移动设备

## 📋 标准调音参考

| 弦号 | 音符 | 频率 (Hz) |
|:----:|:----:|:---------:|
| 6    | E    | 82.4      |
| 5    | A    | 110.0     |
| 4    | D    | 146.8     |
| 3    | G    | 196.0     |
| 2    | B    | 246.9     |
| 1    | E    | 329.6     |

## 🚀 使用方法

### 在线使用

直接访问部署好的网站即可使用。

### 本地运行

1. 克隆本仓库：
   ```bash
   git clone https://gitee.com/haobinjun/guitar-tuner.git
   cd guitar-tuner
   ```

2. 使用任意 HTTP 服务器打开项目，例如：
   ```bash
   # 使用 Python
   python -m http.server 8000

   # 或使用 Node.js
   npx serve
   ```

3. 在浏览器中打开 `http://localhost:8000`

### 使用说明

1. 点击「开始调音」按钮
2. 允许浏览器访问麦克风
3. 拨动吉他弦，应用会显示：
   - 当前检测到的音符
   - 对应的弦号
   - 实时频率
   - 音分偏差（偏高/偏低）
   - 音准状态

## 🛠️ 技术栈

- **HTML5** - 页面结构
- **CSS3** - 样式设计
- **JavaScript (ES6+)** - 核心逻辑
- **Web Audio API** - 音频处理
- **PWA** - 渐进式 Web 应用

## 📁 项目结构

```
guitar-tuner/
├── index.html          # 主页面
├── manifest.json       # PWA 清单文件
├── css/
│   └── style.css      # 样式文件
└── js/
    ├── tuner.js       # 调音器核心逻辑
    ├── audio.js       # 音频处理
    ├── pitch-detect.js # 音高检测算法
    └── ui.js          # 用户界面控制
```

## 📱 浏览器支持

本应用需要支持以下 Web API 的浏览器：

- Web Audio API
- MediaDevices API (getUserMedia)

推荐使用最新版本的 Chrome、Firefox、Safari 或 Edge。

## ⚠️ 注意事项

- 需要允许麦克风权限才能使用
- 建议在安静环境下使用以获得更好的调音效果
- 麦克风质量会影响音高检测的准确性

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！
