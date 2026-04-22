# 语音转文字服务

## 功能概述

后台实时监控麦克风，检测到中文语音后自动转换为文字，并通过剪贴板粘贴到当前活动的输入框中。

## 版本更新

### v2.0.0 (2026-04-22)
- ✅ 重构命令执行系统为可扩展接口
- ✅ 新增 CommandRegistry 命令注册中心
- ✅ 创建 COMMAND_EXTENSION.md 命令扩展说明文档
- ✅ 支持按需添加各种自定义命令形式

### v1.9.0 (2026-04-22)
- ✅ 程序更名为「语音操作助手」
- ✅ 新增语音命令功能：支持"打开{程序名}"操作
- ✅ 支持打开的程序：浏览器、谷歌浏览器、记事本、计算器、文件资源管理器、命令提示符、终端、画图、写字板、截图工具、相机、设置、控制面板

### v1.8.0 (2026-04-22)
- ✅ 新增 GUI 图形界面：语音转文字服务 v1.8.0
- ✅ 新增音效功能：启动/唤醒/停止均有音效提示
- ✅ 支持简体/繁体中文输出切换
- ✅ 新增音效文件夹 sound/，包含3个WAV音效文件
- ✅ 优化关键词设置界面

### v1.7.0 (2026-04-22)
- ✅ 优化参数配置，添加注释说明
- ✅ 代码结构优化

### v1.3.0 (2026-04-22)
- ✅ 新增唤醒词功能：说"你好小娜"唤醒服务
- ✅ 新增停止词功能：说"再见小娜"退出程序
- ✅ 静默启动模式：启动后无任何输出，不干扰工作
- ✅ 优化语音识别过滤机制

### v1.2.0 (2026-04-21)
- ✅ 支持多种模型自动识别（tiny, base, small, medium, large）
- ✅ 支持命令行参数指定模型（--model）
- ✅ 添加模型下载链接
- ✅ 优化噪音过滤和无效识别结果过滤

### v1.1.0 (2026-04-21)
- ✅ 使用剪贴板方式输出中文（解决模拟键盘问题）
- ✅ 添加音频能量检测过滤低音量噪音
- ✅ 添加中文文字验证过滤无效识别

### v1.0.0 (2026-04-21)
- ✅ 基础语音监控功能
- ✅ Whisper 模型集成
- ✅ 中文语音识别
- ✅ 自动粘贴到当前输入框

## 项目结构

```
d:\traeworkspace\voice_in\
├── voice_monitor_gui.py      # GUI 图形界面主程序
├── voice_monitor.py          # 语音监控模块
├── medium.pt                 # Whisper 模型文件（当前使用）
├── requirements.txt          # 依赖配置
├── README.md                 # 使用说明
├── COMMAND_EXTENSION.md      # 命令扩展接口说明文档
└── sound/                    # 音效文件夹
    ├── begin.wav             # 启动服务音效
    ├── ting.wav              # 唤醒音效
    └── pop.wav               # 停止音效
```

## 运行要求

- Python 3.10+
- 已安装依赖：sounddevice, numpy, torch, pywin32
- Whisper 模型文件（支持多种模型）

## 支持的模型

| 模型名称        | 大小      | 准确率 | 识别速度 |
| ----------- | ------- | --- | ---- |
| tiny.pt     | \~75MB  | 较低  | 最快   |
| base.pt     | \~142MB | 中等  | 较快   |
| small.pt    | \~466MB | 较高  | 中等   |
| medium.pt   | \~1.5GB | 高   | 较慢   |
| large.pt    | \~2.9GB | 最高  | 最慢   |
| large-v2.pt | \~3.0GB | 最高  | 较慢   |
| large-v3.pt | \~6.1GB | 最高  | 较慢   |

## 模型下载链接

以下是 Whisper 官方模型的下载链接：

| 模型名称 | 下载链接 |
|---------|---------|
| tiny.en | [`https://openaipublic.azureedge.net/main/whisper/models/d3dd57d32accea0b295c96e26691aa14d8822fac7d9d27d5dc00b4ca2826dd03/tiny.en.pt`](https://openaipublic.azureedge.net/main/whisper/models/d3dd57d32accea0b295c96e26691aa14d8822fac7d9d27d5dc00b4ca2826dd03/tiny.en.pt) |
| tiny | [`https://openaipublic.azureedge.net/main/whisper/models/65147644a518d12f04e32d6f3b26facc3f8dd46e5390956a9424a650c0ce22b9/tiny.pt`](https://openaipublic.azureedge.net/main/whisper/models/65147644a518d12f04e32d6f3b26facc3f8dd46e5390956a9424a650c0ce22b9/tiny.pt) |
| base.en | [`https://openaipublic.azureedge.net/main/whisper/models/25a8566e1d0c1e2231d1c762132cd20e0f96a85d16145c3a00adf5d1ac670ead/base.en.pt`](https://openaipublic.azureedge.net/main/whisper/models/25a8566e1d0c1e2231d1c762132cd20e0f96a85d16145c3a00adf5d1ac670ead/base.en.pt) |
| base | [`https://openaipublic.azureedge.net/main/whisper/models/ed3a0b6b1c0edf879ad9b11b1af5a0e6ab5db9205f891f668f8b0e6c6326e34e/base.pt`](https://openaipublic.azureedge.net/main/whisper/models/ed3a0b6b1c0edf879ad9b11b1af5a0e6ab5db9205f891f668f8b0e6c6326e34e/base.pt) |
| small.en | [`https://openaipublic.azureedge.net/main/whisper/models/f953ad0fd29cacd07d5a9eda5624af0f6bcf2258be67c92b79389873d91e0872/small.en.pt`](https://openaipublic.azureedge.net/main/whisper/models/f953ad0fd29cacd07d5a9eda5624af0f6bcf2258be67c92b79389873d91e0872/small.en.pt) |
| small | [`https://openaipublic.azureedge.net/main/whisper/models/9ecf779972d90ba49c06d968637d720dd632c55bbf19d441fb42bf17a411e794/small.pt`](https://openaipublic.azureedge.net/main/whisper/models/9ecf779972d90ba49c06d968637d720dd632c55bbf19d441fb42bf17a411e794/small.pt) |
| medium.en | [`https://openaipublic.azureedge.net/main/whisper/models/d7440d1dc186f76616474e0ff0b3b6b879abc9d1a4926b7adfa41db2d497ab4f/medium.en.pt`](https://openaipublic.azureedge.net/main/whisper/models/d7440d1dc186f76616474e0ff0b3b6b879abc9d1a4926b7adfa41db2d497ab4f/medium.en.pt) |
| medium | [`https://openaipublic.azureedge.net/main/whisper/models/345ae4da62f9b3d59415adc60127b97c714f32e89e936602e85993674d08dcb1/medium.pt`](https://openaipublic.azureedge.net/main/whisper/models/345ae4da62f9b3d59415adc60127b97c714f32e89e936602e85993674d08dcb1/medium.pt) |
| large-v1 | [`https://openaipublic.azureedge.net/main/whisper/models/e4b87e7e0bf463eb8e6956e646f1e277e901512310def2c24bf0e11bd3c28e9a/large-v1.pt`](https://openaipublic.azureedge.net/main/whisper/models/e4b87e7e0bf463eb8e6956e646f1e277e901512310def2c24bf0e11bd3c28e9a/large-v1.pt) |
| large-v2 | [`https://openaipublic.azureedge.net/main/whisper/models/81f7c96c852ee8fc832187b0132e569d6c3065a3252ed18e56effd0b6a73e524/large-v2.pt`](https://openaipublic.azureedge.net/main/whisper/models/81f7c96c852ee8fc832187b0132e569d6c3065a3252ed18e56effd0b6a73e524/large-v2.pt) |
| large-v3 | [`https://openaipublic.azureedge.net/main/whisper/models/e5b1a55b89c1367dacf97e3e19bfd829a01529dbfdeefa8caeb59b3f1b81dadb/large-v3.pt`](https://openaipublic.azureedge.net/main/whisper/models/e5b1a55b89c1367dacf97e3e19bfd829a01529dbfdeefa8caeb59b3f1b81dadb/large-v3.pt) |
| large | [`https://openaipublic.azureedge.net/main/whisper/models/e5b1a55b89c1367dacf97e3e19bfd829a01529dbfdeefa8caeb59b3f1b81dadb/large-v3.pt`](https://openaipublic.azureedge.net/main/whisper/models/e5b1a55b89c1367dacf97e3e19bfd829a01529dbfdeefa8caeb59b3f1b81dadb/large-v3.pt) |
| large-v3-turbo | [`https://openaipublic.azureedge.net/main/whisper/models/aff26ae408abcba5fbf8813c21e62b0941638c5f6eebfb145be0c9839262a19a/large-v3-turbo.pt`](https://openaipublic.azureedge.net/main/whisper/models/aff26ae408abcba5fbf8813c21e62b0941638c5f6eebfb145be0c9839262a19a/large-v3-turbo.pt) |
| turbo | [`https://openaipublic.azureedge.net/main/whisper/models/aff26ae408abcba5fbf8813c21e62b0941638c5f6eebfb145be0c9839262a19a/large-v3-turbo.pt`](https://openaipublic.azureedge.net/main/whisper/models/aff26ae408abcba5fbf8813c21e62b0941638c5f6eebfb145be0c9839262a19a/large-v3-turbo.pt) |

## 模型切换方案

### 方案一：自动识别（推荐）

只需将模型文件放置在项目目录中，程序会自动检测并加载：

```bash
# 将 small.pt 放入项目目录
python voice_monitor.py
# 输出: Auto-detected model: small.pt
```

支持自动识别的模型文件名：

- tiny.pt
- base.pt
- small.pt
- medium.pt
- large.pt
- large-v2.pt
- large-v3.pt

### 方案二：命令行参数指定

通过 `--model` 或 `-m` 参数指定模型：

```bash
# 使用 small.pt 模型
python voice_monitor.py --model small.pt

# 使用 base.pt 模型
python voice_monitor.py -m base.pt

# 指定模型文件路径
python voice_monitor.py --model /path/to/custom_model.pt
```

### 方案三：默认模型优先级

如果项目目录中存在多个模型文件，程序按以下优先级自动选择：

1. tiny.pt
2. base.pt
3. small.pt
4. medium.pt
5. large.pt
6. large-v2.pt
7. large-v3.pt

## 启动服务

```bash
cd d:\traeworkspace\voice_in

# 自动检测模型
python voice_monitor.py

# 或指定模型
python voice_monitor.py --model small.pt
```

## 使用步骤

1. **启动服务**：运行上述命令启动语音监控服务
2. **切换输入框**：点击任意输入框（记事本、浏览器、Word、聊天软件等）
3. **开始说话**：用中文说话，说完后停顿约1秒
4. **自动输入**：识别的中文文字会自动粘贴到当前输入框

## 服务状态说明

启动后终端会显示：

```
Auto-detected model: medium.pt
Starting voice monitor service...
Tip: Switch to any input field, speak and text will be auto-typed
Press Ctrl+C to stop
```

识别成功时会显示：

```
Recognized: 你好
```

无效识别（噪音等）会被自动过滤：

```
Invalid result skipped: by bwd6
```

## 唤醒词功能

程序支持语音唤醒和停止功能：

### 唤醒服务
说 **"你好小娜"** 唤醒语音转文字服务，唤醒后终端会显示：
```
========== 已唤醒 ==========
```

### 正常使用
唤醒后，你的语音会被自动转换为文字并粘贴到当前活动的输入框中。

### 停止服务
- **语音停止**：说 **"你好小娜"** 退出程序
- **快捷键停止**：按 `Ctrl+C` 组合键停止服务

## 使用示例

1. 启动程序（静默启动，无任何输出）
2. 切换到记事本或浏览器输入框
3. 说 **"你好小娜"** 唤醒服务
4. 说 **"今天天气很好"** → 文字自动粘贴到输入框
5. 说 **"再见小娜"** → 程序自动退出

## 技术原理

1. **麦克风监听**：使用 sounddevice 库实时监听麦克风输入
2. **语音检测**：通过音频能量阈值检测是否有语音
3. **自动录制**：检测到语音后开始录制，静音1秒后自动停止
4. **语音识别**：使用 Whisper 模型进行中文语音转文字
5. **结果过滤**：只输出包含中文字符的有效结果
6. **剪贴板粘贴**：将识别结果复制到剪贴板，使用 Ctrl+V 粘贴到当前输入框

## 注意事项

- 首次使用需要允许麦克风访问权限
- 建议在安静环境下使用以获得更好的识别效果
- 说话时请保持正常语速，说完后停顿约1秒
- 服务运行期间会占用麦克风，其他需要麦克风的程序可能受影响
- 模型文件较大，建议根据需求选择合适的模型（small.pt 是较好的平衡点）

