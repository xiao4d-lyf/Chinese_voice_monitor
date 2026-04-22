import sounddevice as sd
import numpy as np
import whisper
import win32api
import win32con
import time
import threading
import queue
import sys
import os
import subprocess
import winsound
import tkinter as tk
from tkinter import ttk, messagebox
from zhconv import convert

VERSION = "2.0.0"  # 版本号
SUPPORTED_MODELS = ['small.pt', 'base.pt', 'medium.pt', 'large.pt', 'large-v2.pt', 'large-v3.pt']  # 支持的Whisper模型列表

def find_model_file():
    for model_name in SUPPORTED_MODELS:
        if os.path.exists(model_name):
            return model_name
    return None

def load_model(model_path=None):
    if model_path and os.path.exists(model_path):
        return whisper.load_model(model_path)
    auto_model = find_model_file()
    if auto_model:
        return whisper.load_model(auto_model)
    return None

def to_simplified(text):
    return convert(text, 'zh-cn')

def to_traditional(text):
    return convert(text, 'zh-tw')

def contains_word(text, keyword):
    text_simple = to_simplified(text)
    keyword_simple = to_simplified(keyword)
    return keyword_simple in text_simple

def play_sound_effect(file_path):
    if os.path.exists(file_path):
        try:
            winsound.PlaySound(file_path, winsound.SND_FILENAME | winsound.SND_ASYNC)
        except Exception as e:
            print(f"播放音效失败: {str(e)}")

WAKE_SOUND = "sound/ting.wav"       # 唤醒音效
STOP_SOUND = "sound/pop.wav"        # 停止/暂停音效  
START_SOUND = "sound/begin.wav"     # 启动服务音效

class CommandRegistry:
    def __init__(self):
        self.commands = {}
    
    def register_command(self, keyword, handler, description=""):
        self.commands[keyword] = {
            'handler': handler,
            'description': description
        }
    
    def execute(self, text):
        text_simple = to_simplified(text)
        for keyword, info in self.commands.items():
            if text_simple.startswith(keyword):
                try:
                    args = text_simple[len(keyword):].strip()
                    return info['handler'](args)
                except Exception as e:
                    return f"命令执行失败: {str(e)}"
        return None
    
    def get_command_list(self):
        return [(kw, info['description']) for kw, info in self.commands.items()]

command_registry = CommandRegistry()

def open_program(args):
    program_map = {
        "浏览器": ["start", "msedge.exe"],
        "谷歌浏览器": ["start", "chrome.exe"],
        "记事本": ["notepad.exe"],
        "计算器": ["calc.exe"],
        "文件资源管理器": ["explorer.exe"],
        "命令提示符": ["cmd.exe"],
        "终端": ["powershell.exe"],
        "画图": ["mspaint.exe"],
        "写字板": ["write.exe"],
        "截图工具": ["snippingtool.exe"],
        "相机": ["start", "microsoft.windows.camera:"],
        "设置": ["start", "ms-settings:"],
        "控制面板": ["control.exe"],
    }
    if args in program_map:
        subprocess.Popen(program_map[args], shell=True, creationflags=subprocess.CREATE_NO_WINDOW)
        return f"已打开 {args}"
    else:
        return f"未找到程序: {args}"

def execute_command(text):
    return command_registry.execute(text)

command_registry.register_command("打开", open_program, "打开指定程序，如：打开浏览器")

class VoiceMonitor:
    def __init__(self, model_path=None):
        self.model = load_model(model_path)
        self.audio_queue = queue.Queue()
        self.is_recording = False
        self.is_processing = False
        self.is_active = False
        self.is_paused = False
        self.audio_buffer = []
        self.silence_threshold = 0.02  # 静音检测阈值（音量低于此值视为静音，范围0.0-1.0）
        self.silence_duration = 1.0  # 静音持续时间（秒），超过此时间停止录制
        self.min_voice_duration = 0.5  # 最小语音时长（秒），短于此值的语音被忽略
        self.last_voice_time = 0  # 最后检测到声音的时间
        self.sample_rate = 16000  # 采样率（Hz），Whisper要求16000
        self.channels = 1  # 音频通道数，1为单声道
        self.wake_word = "你好小娜"  # 默认唤醒词
        self.stop_word = "再见小娜"  # 默认停止词
        self.output_mode = "simplified"  # 默认输出模式：simplified（简体）或 traditional（繁体）
        self.stop_event = threading.Event()
        self.log_callback = None
        self.status_callback = None
        self.text_callback = None
        self.sound_callback = None
        self.process_thread = threading.Thread(target=self.process_audio, daemon=True)
        self.process_thread.start()
    
    def set_callbacks(self, status_callback, text_callback, log_callback=None, sound_callback=None):
        self.status_callback = status_callback
        self.text_callback = text_callback
        self.log_callback = log_callback
        self.sound_callback = sound_callback
    
    def set_wake_word(self, word):
        self.wake_word = word
        self._log(f"唤醒词已设置: {word}")
    
    def set_stop_word(self, word):
        self.stop_word = word
        self._log(f"停止词已设置: {word}")
    
    def set_output_mode(self, mode):
        self.output_mode = mode
        mode_text = "简体" if mode == "simplified" else "繁体"
        self._log(f"输出模式已设置为: {mode_text}")
    
    def _log(self, message):
        if self.log_callback:
            self.log_callback(message)
    
    def audio_callback(self, indata, frames, time_info, status):
        if self.stop_event.is_set() or self.is_paused:
            return
        audio_data = np.mean(indata, axis=1) if self.channels > 1 else indata[:, 0]
        amplitude = np.max(np.abs(audio_data))
        current_time = time.time()
        if amplitude > self.silence_threshold:
            self.last_voice_time = current_time
            if not self.is_recording:
                self.is_recording = True
                self._log("开始录制...")
        if self.is_recording:
            self.audio_buffer.extend(audio_data)
            if current_time - self.last_voice_time > self.silence_duration:
                self.stop_recording()
    
    def stop_recording(self):
        if len(self.audio_buffer) > self.sample_rate * self.min_voice_duration:
            audio_array = np.array(self.audio_buffer)
            audio_array = audio_array / np.max(np.abs(audio_array))
            self.audio_queue.put(audio_array)
            self._log(f"录制完成，长度: {len(audio_array)}")
        self.audio_buffer = []
        self.is_recording = False
    
    def is_valid_chinese_text(self, text):
        if len(text) < 2:
            return False
        chinese_count = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
        if chinese_count == 0:
            return False
        return True
    
    def process_audio(self):
        self._log("音频处理线程已启动")
        while not self.stop_event.is_set():
            try:
                audio_data = self.audio_queue.get(timeout=1)
                audio_energy = np.mean(np.abs(audio_data))
                if audio_energy < 0.05:
                    self._log("音频能量过低，跳过")
                    continue
                self.is_processing = True
                self._log("正在识别...")
                result = self.model.transcribe(
                    audio_data, 
                    language='zh', 
                    fp16=False,
                    verbose=False,
                    task='transcribe'
                )
                text = result['text'].strip()
                self._log(f"识别结果: {text}")
                if text and self.is_valid_chinese_text(text):
                    if contains_word(text, self.stop_word):
                        self.is_active = False
                        self._log(f"检测到停止词: {self.stop_word}")
                        if self.status_callback:
                            self.status_callback("已暂停 - 等待唤醒")
                        if self.sound_callback:
                            self.sound_callback("stop")
                        continue
                    if contains_word(text, self.wake_word):
                        self.is_active = True
                        self._log(f"检测到唤醒词: {self.wake_word}")
                        if self.status_callback:
                            self.status_callback("已唤醒 - 正在监听")
                        if self.sound_callback:
                            self.sound_callback("wake")
                        continue
                    if self.is_active and not self.is_paused:
                        command_result = execute_command(text)
                        if command_result:
                            self._log(command_result)
                        else:
                            if self.output_mode == "traditional":
                                output_text = to_traditional(text)
                            else:
                                output_text = to_simplified(text)
                            if self.text_callback:
                                self.text_callback(output_text)
                            self._log(f"已输出文本: {output_text}")
                    else:
                        self._log("服务未激活或已暂停，跳过输出")
                self.is_processing = False
            except queue.Empty:
                continue
            except Exception as e:
                self._log(f"处理错误: {str(e)}")
                self.is_processing = False
        self._log("音频处理线程已停止")
    
    def type_text(self, text):
        time.sleep(0.1)
        self.copy_to_clipboard(text)
        time.sleep(0.1)
        self.paste_from_clipboard()
    
    def copy_to_clipboard(self, text):
        try:
            import win32clipboard
            win32clipboard.OpenClipboard()
            win32clipboard.EmptyClipboard()
            win32clipboard.SetClipboardText(text, win32clipboard.CF_UNICODETEXT)
            win32clipboard.CloseClipboard()
        except Exception as e:
            self._log(f"剪贴板复制失败: {str(e)}")
    
    def paste_from_clipboard(self):
        try:
            win32api.keybd_event(win32con.VK_CONTROL, 0, 0, 0)
            win32api.keybd_event(ord('V'), 0, 0, 0)
            win32api.keybd_event(ord('V'), 0, win32con.KEYEVENTF_KEYUP, 0)
            win32api.keybd_event(win32con.VK_CONTROL, 0, win32con.KEYEVENTF_KEYUP, 0)
        except Exception as e:
            self._log(f"粘贴失败: {str(e)}")
    
    def start(self):
        self._log("开始监听麦克风")
        with sd.InputStream(
            samplerate=self.sample_rate,
            channels=self.channels,
            callback=self.audio_callback
        ):
            while not self.stop_event.is_set():
                try:
                    time.sleep(0.1)
                except KeyboardInterrupt:
                    break
        self._log("麦克风监听已停止")
    
    def stop(self):
        self.stop_event.set()
        self._log("正在停止服务...")
    
    def toggle_pause(self):
        self.is_paused = not self.is_paused
        if self.is_paused:
            self._log("已暂停输出")
            if self.status_callback:
                self.status_callback("已暂停 - 手动暂停")
        else:
            self._log("已恢复输出")
            if self.status_callback:
                self.status_callback("已恢复 - 正在监听")
        return self.is_paused
    
    def activate(self):
        self.is_active = True
        self._log("手动唤醒")
        if self.status_callback:
            self.status_callback("已唤醒 - 正在监听")
    
    def deactivate(self):
        self.is_active = False
        self._log("手动暂停")
        if self.status_callback:
            self.status_callback("已暂停 - 等待唤醒")

class VoiceMonitorGUI:
    def __init__(self, master):
        self.master = master
        self.master.title(f"语音操作助手 v{VERSION}")
        self.master.geometry("550x650")
        self.master.resizable(True, True)
        self.monitor = None
        self.monitor_thread = None
        self.is_running = False
        self.output_mode = "simplified"
        self.create_widgets()
    
    def create_widgets(self):
        main_frame = ttk.Frame(self.master, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        title_label = ttk.Label(main_frame, text="🎤 语音操作助手", font=('微软雅黑', 14, 'bold'))
        title_label.pack(pady=(0, 15))
        
        config_frame = ttk.LabelFrame(main_frame, text="关键词设置", padding="12")
        config_frame.pack(fill=tk.X, pady=5)
        
        wake_frame = ttk.Frame(config_frame)
        wake_frame.pack(fill=tk.X, pady=5)
        ttk.Label(wake_frame, text="唤醒词:", width=8).pack(side=tk.LEFT)
        self.wake_entry = ttk.Entry(wake_frame, width=25)
        self.wake_entry.insert(0, "你好小娜")
        self.wake_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        
        stop_frame = ttk.Frame(config_frame)
        stop_frame.pack(fill=tk.X, pady=5)
        ttk.Label(stop_frame, text="停止词:", width=8).pack(side=tk.LEFT)
        self.stop_entry = ttk.Entry(stop_frame, width=25)
        self.stop_entry.insert(0, "再见小娜")
        self.stop_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        
        self.confirm_btn = ttk.Button(config_frame, text="确认修改关键词", command=self.confirm_keywords)
        self.confirm_btn.pack(pady=8)
        
        output_frame = ttk.LabelFrame(main_frame, text="输出设置", padding="12")
        output_frame.pack(fill=tk.X, pady=5)
        
        output_mode_frame = ttk.Frame(output_frame)
        output_mode_frame.pack(fill=tk.X, pady=5)
        ttk.Label(output_mode_frame, text="输出语言:", width=10).pack(side=tk.LEFT)
        
        self.simplified_btn = ttk.Button(output_mode_frame, text="简体中文", command=lambda: self.set_output_mode("simplified"), width=12)
        self.simplified_btn.pack(side=tk.LEFT, padx=5)
        
        self.traditional_btn = ttk.Button(output_mode_frame, text="繁体中文", command=lambda: self.set_output_mode("traditional"), width=12)
        self.traditional_btn.pack(side=tk.LEFT, padx=5)
        
        self.output_mode_label = ttk.Label(output_mode_frame, text="当前: 简体", foreground='#27ae60')
        self.output_mode_label.pack(side=tk.LEFT, padx=10)
        
        status_frame = ttk.LabelFrame(main_frame, text="服务状态", padding="12")
        status_frame.pack(fill=tk.X, pady=5)
        
        self.status_label = ttk.Label(status_frame, text="未启动", font=('微软雅黑', 11), foreground='#666')
        self.status_label.pack(pady=5)
        
        self.status_bar = ttk.Progressbar(status_frame, mode='indeterminate', length=400)
        self.status_bar.pack(pady=5)
        
        control_frame = ttk.LabelFrame(main_frame, text="控制按钮", padding="12")
        control_frame.pack(fill=tk.X, pady=5)
        
        button_frame = ttk.Frame(control_frame)
        button_frame.pack(pady=5)
        
        self.start_btn = ttk.Button(button_frame, text="启动服务", command=self.start_service, width=12)
        self.start_btn.grid(row=0, column=0, padx=8, pady=3)
        
        self.stop_btn = ttk.Button(button_frame, text="停止服务", command=self.stop_service, width=12, state='disabled')
        self.stop_btn.grid(row=0, column=1, padx=8, pady=3)
        
        self.restart_btn = ttk.Button(button_frame, text="重启服务", command=self.restart_service, width=12, state='disabled')
        self.restart_btn.grid(row=0, column=2, padx=8, pady=3)
        
        self.activate_btn = ttk.Button(button_frame, text="唤醒", command=self.activate_monitor, width=12, state='disabled')
        self.activate_btn.grid(row=1, column=0, padx=8, pady=3)
        
        self.pause_btn = ttk.Button(button_frame, text="暂停输出", command=self.toggle_pause, width=12, state='disabled')
        self.pause_btn.grid(row=1, column=1, padx=8, pady=3)
        
        self.clear_log_btn = ttk.Button(button_frame, text="清空日志", command=self.clear_log, width=12, state='disabled')
        self.clear_log_btn.grid(row=1, column=2, padx=8, pady=3)
        
        history_frame = ttk.LabelFrame(main_frame, text="识别历史", padding="12")
        history_frame.pack(fill=tk.X, pady=5)
        
        self.history_text = tk.Text(history_frame, height=4, font=('微软雅黑', 9), wrap=tk.WORD, state=tk.DISABLED, bg='#f8f9fa')
        self.history_text.pack(fill=tk.X)
        
        log_frame = ttk.LabelFrame(main_frame, text="调试日志", padding="12")
        log_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.log_text = tk.Text(log_frame, height=8, font=('Consolas', 9), wrap=tk.WORD, state=tk.DISABLED, bg='#1e1e1e', fg='#d4d4d4')
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        self.master.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def add_log(self, message):
        current_time = time.strftime("%H:%M:%S")
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, f"[{current_time}] {message}\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)
    
    def clear_log(self):
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state=tk.DISABLED)
    
    def confirm_keywords(self):
        wake_word = self.wake_entry.get().strip()
        stop_word = self.stop_entry.get().strip()
        
        if not wake_word:
            messagebox.showwarning("提示", "唤醒词不能为空！")
            return
        
        if not stop_word:
            messagebox.showwarning("提示", "停止词不能为空！")
            return
        
        if wake_word == stop_word:
            messagebox.showwarning("提示", "唤醒词和停止词不能相同！")
            return
        
        if self.monitor and self.is_running:
            self.monitor.set_wake_word(wake_word)
            self.monitor.set_stop_word(stop_word)
            messagebox.showinfo("成功", "关键词已更新！")
        else:
            messagebox.showinfo("提示", "关键词已保存，启动服务后生效")
        
        self.add_log(f"关键词已设置 - 唤醒词: {wake_word}, 停止词: {stop_word}")
    
    def set_output_mode(self, mode):
        self.output_mode = mode
        mode_text = "简体" if mode == "simplified" else "繁体"
        self.output_mode_label.config(text=f"当前: {mode_text}")
        
        if self.monitor and self.is_running:
            self.monitor.set_output_mode(mode)
            messagebox.showinfo("成功", f"输出语言已设置为{mode_text}中文！")
        else:
            messagebox.showinfo("提示", f"输出语言已保存为{mode_text}中文，启动服务后生效")
        
        self.add_log(f"输出模式已设置为: {mode_text}中文")
    
    def start_service(self):
        model = find_model_file()
        if not model:
            messagebox.showerror("错误", "未找到模型文件！请将 Whisper 模型文件放入当前目录。")
            return
        
        self.add_log(f"找到模型文件: {model}")
        
        self.monitor = VoiceMonitor()
        self.monitor.set_callbacks(self.update_status, self.on_text_recognized, self.add_log, self.on_sound_event)
        
        wake_word = self.wake_entry.get().strip()
        stop_word = self.stop_entry.get().strip()
        self.monitor.set_wake_word(wake_word)
        self.monitor.set_stop_word(stop_word)
        self.monitor.set_output_mode(self.output_mode)
        
        self.monitor.stop_event.clear()
        self.monitor.is_active = False
        self.monitor.is_paused = False
        
        self.monitor_thread = threading.Thread(target=self.monitor.start, daemon=True)
        self.monitor_thread.start()
        
        self.is_running = True
        self.update_status("运行中 - 等待唤醒")
        self.status_bar.start()
        
        self.start_btn.config(state='disabled')
        self.stop_btn.config(state='normal')
        self.restart_btn.config(state='normal')
        self.activate_btn.config(state='normal')
        self.pause_btn.config(state='normal')
        self.clear_log_btn.config(state='normal')
        self.wake_entry.config(state='disabled')
        self.stop_entry.config(state='disabled')
        self.confirm_btn.config(state='disabled')
        self.simplified_btn.config(state='disabled')
        self.traditional_btn.config(state='disabled')
        
        self.history_text.config(state=tk.NORMAL)
        self.history_text.delete(1.0, tk.END)
        self.history_text.config(state=tk.DISABLED)
        
        self.add_log("服务已启动")
        play_sound_effect(START_SOUND)
    
    def stop_service(self):
        if self.monitor:
            self.monitor.stop()
            time.sleep(0.5)
        
        self.monitor = None
        self.monitor_thread = None
        self.is_running = False
        self.update_status("已停止")
        self.status_bar.stop()
        
        self.start_btn.config(state='normal')
        self.stop_btn.config(state='disabled')
        self.restart_btn.config(state='disabled')
        self.activate_btn.config(state='disabled')
        self.pause_btn.config(state='disabled')
        self.clear_log_btn.config(state='disabled')
        self.wake_entry.config(state='normal')
        self.stop_entry.config(state='normal')
        self.confirm_btn.config(state='normal')
        self.simplified_btn.config(state='normal')
        self.traditional_btn.config(state='normal')
        self.pause_btn.config(text="暂停输出")
        
        self.add_log("服务已停止")
        play_sound_effect(STOP_SOUND)
    
    def restart_service(self):
        self.add_log("正在重启服务...")
        self.stop_service()
        time.sleep(1)
        self.start_service()
    
    def activate_monitor(self):
        if self.monitor:
            self.monitor.activate()
            play_sound_effect(WAKE_SOUND)
    
    def toggle_pause(self):
        if self.monitor:
            is_paused = self.monitor.toggle_pause()
            self.pause_btn.config(text="恢复输出" if is_paused else "暂停输出")
    
    def update_status(self, status):
        self.status_label.config(text=status)
        if "唤醒" in status and "监听" in status:
            self.status_label.config(foreground='#27ae60')
        elif "暂停" in status:
            self.status_label.config(foreground='#f39c12')
        elif "已停止" in status:
            self.status_label.config(foreground='#666')
        else:
            self.status_label.config(foreground='#3498db')
    
    def on_text_recognized(self, text):
        self.monitor.type_text(text)
        
        self.history_text.config(state=tk.NORMAL)
        current_time = time.strftime("%H:%M:%S")
        self.history_text.insert(tk.END, f"[{current_time}] {text}\n")
        self.history_text.see(tk.END)
        self.history_text.config(state=tk.DISABLED)
    
    def on_sound_event(self, event_type):
        if event_type == "wake":
            play_sound_effect(WAKE_SOUND)
        elif event_type == "stop":
            play_sound_effect(STOP_SOUND)
    
    def on_closing(self):
        if self.is_running:
            self.stop_service()
        self.master.destroy()

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding='utf-8')
    root = tk.Tk()
    app = VoiceMonitorGUI(root)
    root.mainloop()