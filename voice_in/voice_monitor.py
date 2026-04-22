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
import argparse

VERSION = "1.3.0"
SUPPORTED_MODELS = ['small.pt', 'base.pt', 'medium.pt', 'large.pt', 'large-v2.pt', 'large-v3.pt']

WAKE_WORD = "你好小娜"
STOP_WORD = "再见小娜"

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
    
    print("Error: No model file found!")
    print("Please place one of the following model files in the current directory:")
    for model in SUPPORTED_MODELS:
        print(f"  - {model}")
    print("Or specify model path with: python voice_monitor.py --model model_name.pt")
    sys.exit(1)

class VoiceMonitor:
    def __init__(self, model_path=None):
        self.model = load_model(model_path)
        self.audio_queue = queue.Queue()
        self.is_recording = False
        self.is_processing = False
        self.is_active = False
        self.audio_buffer = []
        self.silence_threshold = 0.02
        self.silence_duration = 1.0
        self.min_voice_duration = 0.5
        self.last_voice_time = 0
        self.sample_rate = 16000
        self.channels = 1
        
        self.stop_event = threading.Event()
        self.process_thread = threading.Thread(target=self.process_audio, daemon=True)
        self.process_thread.start()
    
    def audio_callback(self, indata, frames, time_info, status):
        if self.stop_event.is_set():
            return
        
        audio_data = np.mean(indata, axis=1) if self.channels > 1 else indata[:, 0]
        
        amplitude = np.max(np.abs(audio_data))
        
        current_time = time.time()
        
        if amplitude > self.silence_threshold:
            self.last_voice_time = current_time
            if not self.is_recording:
                self.is_recording = True
        
        if self.is_recording:
            self.audio_buffer.extend(audio_data)
            
            if current_time - self.last_voice_time > self.silence_duration:
                self.stop_recording()
    
    def stop_recording(self):
        if len(self.audio_buffer) > self.sample_rate * self.min_voice_duration:
            audio_array = np.array(self.audio_buffer)
            audio_array = audio_array / np.max(np.abs(audio_array))
            self.audio_queue.put(audio_array)
        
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
        while not self.stop_event.is_set():
            try:
                audio_data = self.audio_queue.get(timeout=1)
                
                audio_energy = np.mean(np.abs(audio_data))
                if audio_energy < 0.05:
                    continue
                
                self.is_processing = True
                
                result = self.model.transcribe(
                    audio_data, 
                    language='zh', 
                    fp16=False,
                    verbose=False,
                    task='transcribe'
                )
                text = result['text'].strip()
                
                if text and self.is_valid_chinese_text(text):
                    if STOP_WORD in text:
                        print("\n检测到停止词，正在退出...")
                        self.stop_event.set()
                        break
                    
                    if WAKE_WORD in text:
                        self.is_active = True
                        print("========== 已唤醒 ==========")
                        continue
                    
                    if self.is_active:
                        print(f"识别: {text}")
                        self.type_text(text)
                
                self.is_processing = False
            except queue.Empty:
                continue
            except Exception as e:
                self.is_processing = False
    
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
            pass
    
    def paste_from_clipboard(self):
        try:
            win32api.keybd_event(win32con.VK_CONTROL, 0, 0, 0)
            win32api.keybd_event(ord('V'), 0, 0, 0)
            win32api.keybd_event(ord('V'), 0, win32con.KEYEVENTF_KEYUP, 0)
            win32api.keybd_event(win32con.VK_CONTROL, 0, win32con.KEYEVENTF_KEYUP, 0)
        except Exception as e:
            pass
    
    def start(self):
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
    
    def stop(self):
        self.stop_event.set()

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding='utf-8')
    
    parser = argparse.ArgumentParser(description='Voice to Text Monitor Service')
    parser.add_argument('--model', '-m', type=str, default=None, 
                        help='Specify the Whisper model file (e.g., small.pt, medium.pt)')
    args = parser.parse_args()
    
    monitor = VoiceMonitor(model_path=args.model)
    try:
        monitor.start()
    except Exception as e:
        print(f"Failed to start service: {e}")