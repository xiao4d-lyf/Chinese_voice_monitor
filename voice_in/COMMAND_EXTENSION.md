# 语音操作助手 - 命令扩展接口

## 概述

本程序提供了一个可扩展的语音命令接口系统，允许用户通过简单的方式添加自定义命令。

## 命令注册机制

### CommandRegistry 类

`CommandRegistry` 是命令注册中心，提供以下方法：

| 方法 | 说明 | 参数 |
|------|------|------|
| `register_command(keyword, handler, description)` | 注册新命令 | `keyword`: 命令关键词；`handler`: 处理函数；`description`: 命令描述 |
| `execute(text)` | 执行命令 | `text`: 用户输入的文本 |
| `get_command_list()` | 获取所有已注册命令列表 | 无 |

## 添加新命令

### 步骤一：定义命令处理函数

处理函数接收一个参数（命令关键词后的参数文本），返回执行结果字符串。

```python
def custom_command_handler(args):
    """
    args: 命令关键词后的文本内容
    return: 执行结果字符串
    """
    # 执行命令逻辑
    return "命令执行结果"
```

### 步骤二：注册命令

```python
command_registry.register_command(
    "命令关键词", 
    custom_command_handler, 
    "命令描述（用于帮助文档）"
)
```

## 示例：添加自定义命令

### 示例 1：添加"关闭程序"命令

```python
def close_program(args):
    import os
    if args == "浏览器":
        os.system("taskkill /f /im msedge.exe")
        return "已关闭浏览器"
    elif args == "记事本":
        os.system("taskkill /f /im notepad.exe")
        return "已关闭记事本"
    else:
        return f"暂不支持关闭: {args}"

command_registry.register_command("关闭", close_program, "关闭指定程序，如：关闭浏览器")
```

### 示例 2：添加"打开网站"命令

```python
def open_website(args):
    url_map = {
        "百度": "https://www.baidu.com",
        "谷歌": "https://www.google.com",
        "B站": "https://www.bilibili.com",
        "知乎": "https://www.zhihu.com",
    }
    if args in url_map:
        subprocess.Popen(["start", url_map[args]], shell=True)
        return f"已打开 {args}"
    else:
        return f"未找到网站: {args}"

command_registry.register_command("打开网站", open_website, "打开指定网站，如：打开网站百度")
```

### 示例 3：添加"系统操作"命令

```python
def system_action(args):
    if args == "关机":
        os.system("shutdown /s /t 30")
        return "系统将在30秒后关机"
    elif args == "重启":
        os.system("shutdown /r /t 30")
        return "系统将在30秒后重启"
    elif args == "取消关机":
        os.system("shutdown /a")
        return "已取消关机计划"
    else:
        return f"未知操作: {args}"

command_registry.register_command("系统", system_action, "系统操作，如：系统关机")
```

## 内置命令列表

### 打开程序命令

| 语音命令 | 执行操作 | 示例 |
|---------|---------|------|
| 打开浏览器 | 打开 Microsoft Edge | 打开浏览器 |
| 打开谷歌浏览器 | 打开 Google Chrome | 打开谷歌浏览器 |
| 打开记事本 | 打开记事本 | 打开记事本 |
| 打开计算器 | 打开计算器 | 打开计算器 |
| 打开文件资源管理器 | 打开文件资源管理器 | 打开文件资源管理器 |
| 打开命令提示符 | 打开命令提示符 | 打开命令提示符 |
| 打开终端 | 打开 PowerShell | 打开终端 |
| 打开画图 | 打开画图程序 | 打开画图 |
| 打开写字板 | 打开写字板 | 打开写字板 |
| 打开截图工具 | 打开截图工具 | 打开截图工具 |
| 打开相机 | 打开相机应用 | 打开相机 |
| 打开设置 | 打开系统设置 | 打开设置 |
| 打开控制面板 | 打开控制面板 | 打开控制面板 |

## 扩展建议

### 添加新命令的位置

在 `voice_monitor_gui.py` 文件中，`command_registry.register_command("打开", open_program, "...")` 语句之后添加新的命令注册。

### 命令关键词设计原则

1. **简洁性**：关键词应简短易记
2. **唯一性**：避免与已有命令冲突
3. **语义明确**：关键词应清晰表达命令意图

### 处理函数编写建议

1. 使用 try-except 包裹可能出错的代码
2. 返回清晰的执行结果信息
3. 支持简体/繁体中文输入（使用 `to_simplified()` 转换）

## 完整示例

```python
# 在 voice_monitor_gui.py 文件末尾、VoiceMonitor 类之前添加

def search_file(args):
    """搜索文件命令"""
    import os
    search_path = "C:\\"
    for root, dirs, files in os.walk(search_path):
        if args in files:
            file_path = os.path.join(root, args)
            subprocess.Popen(["start", file_path], shell=True)
            return f"已找到并打开: {file_path}"
    return f"未找到文件: {args}"

command_registry.register_command("搜索", search_file, "搜索并打开文件，如：搜索文档.txt")
```

## 注意事项

1. 命令关键词区分中英文，但不区分大小写
2. 所有输入会自动转换为简体中文进行匹配
3. 建议在安静环境下使用以提高识别准确率
4. 系统级命令（如关机、重启）请谨慎使用
