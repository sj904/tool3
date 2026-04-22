import tkinter as tk
from tkinter import ttk, messagebox
import time
import subprocess
import threading
from datetime import datetime


class TimerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Windows计时工具")
        self.root.geometry("500x450")
        self.root.resizable(False, False)
        
        self.running = False
        self.paused = False
        self.current_mode = "current"
        self.elapsed_seconds = 0
        self.total_seconds = 0
        self.timer_thread = None
        
        self.create_widgets()
        self.start_current_time_update()
    
    def create_widgets(self):
        mode_frame = ttk.LabelFrame(self.root, text="模式选择", padding=10)
        mode_frame.pack(fill=tk.X, padx=20, pady=10)
        
        self.mode_var = tk.StringVar(value="current")
        ttk.Radiobutton(mode_frame, text="当前时间", variable=self.mode_var, 
                       value="current", command=self.switch_mode).pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(mode_frame, text="倒计时", variable=self.mode_var, 
                       value="countdown", command=self.switch_mode).pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(mode_frame, text="正计时", variable=self.mode_var, 
                       value="stopwatch", command=self.switch_mode).pack(side=tk.LEFT, padx=10)
        
        self.time_input_frame = ttk.LabelFrame(self.root, text="时间设置（倒计时）", padding=10)
        self.time_input_frame.pack(fill=tk.X, padx=20, pady=5)
        
        ttk.Label(self.time_input_frame, text="时:").pack(side=tk.LEFT)
        self.hour_entry = ttk.Entry(self.time_input_frame, width=5, justify=tk.CENTER)
        self.hour_entry.pack(side=tk.LEFT, padx=5)
        self.hour_entry.insert(0, "0")
        
        ttk.Label(self.time_input_frame, text="分:").pack(side=tk.LEFT)
        self.minute_entry = ttk.Entry(self.time_input_frame, width=5, justify=tk.CENTER)
        self.minute_entry.pack(side=tk.LEFT, padx=5)
        self.minute_entry.insert(0, "0")
        
        ttk.Label(self.time_input_frame, text="秒:").pack(side=tk.LEFT)
        self.second_entry = ttk.Entry(self.time_input_frame, width=5, justify=tk.CENTER)
        self.second_entry.pack(side=tk.LEFT, padx=5)
        self.second_entry.insert(0, "0")
        
        preset_frame = ttk.Frame(self.time_input_frame)
        preset_frame.pack(side=tk.LEFT, padx=20)
        
        ttk.Button(preset_frame, text="5分钟", command=lambda: self.set_preset(0, 5, 0)).pack(side=tk.LEFT, padx=2)
        ttk.Button(preset_frame, text="10分钟", command=lambda: self.set_preset(0, 10, 0)).pack(side=tk.LEFT, padx=2)
        ttk.Button(preset_frame, text="30分钟", command=lambda: self.set_preset(0, 30, 0)).pack(side=tk.LEFT, padx=2)
        ttk.Button(preset_frame, text="1小时", command=lambda: self.set_preset(1, 0, 0)).pack(side=tk.LEFT, padx=2)
        
        display_frame = ttk.LabelFrame(self.root, text="时间显示", padding=10)
        display_frame.pack(fill=tk.X, padx=20, pady=10)
        
        self.time_label = ttk.Label(display_frame, text="00:00:00", 
                                    font=("Arial", 48, "bold"), foreground="#2c3e50")
        self.time_label.pack(pady=10)
        
        self.status_label = ttk.Label(display_frame, text="就绪", foreground="gray")
        self.status_label.pack()
        
        action_frame = ttk.LabelFrame(self.root, text="计时结束后操作", padding=10)
        action_frame.pack(fill=tk.X, padx=20, pady=5)
        
        self.action_var = tk.StringVar(value="none")
        ttk.Radiobutton(action_frame, text="无操作", variable=self.action_var, 
                       value="none").pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(action_frame, text="锁屏", variable=self.action_var, 
                       value="lock").pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(action_frame, text="关机", variable=self.action_var, 
                       value="shutdown").pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(action_frame, text="重启", variable=self.action_var, 
                       value="restart").pack(side=tk.LEFT, padx=10)
        
        control_frame = ttk.Frame(self.root)
        control_frame.pack(fill=tk.X, padx=20, pady=15)
        
        self.start_btn = ttk.Button(control_frame, text="开始", command=self.start_timer)
        self.start_btn.pack(side=tk.LEFT, padx=10, expand=True, fill=tk.X)
        
        self.pause_btn = ttk.Button(control_frame, text="暂停", command=self.pause_timer, state=tk.DISABLED)
        self.pause_btn.pack(side=tk.LEFT, padx=10, expand=True, fill=tk.X)
        
        self.reset_btn = ttk.Button(control_frame, text="重置", command=self.reset_timer)
        self.reset_btn.pack(side=tk.LEFT, padx=10, expand=True, fill=tk.X)
        
        self.switch_mode()
    
    def switch_mode(self):
        self.current_mode = self.mode_var.get()
        self.stop_timer()
        
        if self.current_mode == "current":
            self.time_input_frame.pack_forget()
            self.start_btn.config(state=tk.DISABLED)
            self.pause_btn.config(state=tk.DISABLED)
            self.reset_btn.config(state=tk.DISABLED)
            self.start_current_time_update()
            self.status_label.config(text="当前时间模式")
        elif self.current_mode == "countdown":
            self.time_input_frame.pack(fill=tk.X, padx=20, pady=5, before=self.root.nametowidget('.!labelframe3'))
            self.start_btn.config(state=tk.NORMAL)
            self.pause_btn.config(state=tk.DISABLED)
            self.reset_btn.config(state=tk.NORMAL)
            self.stop_current_time_update()
            self.update_countdown_display()
            self.status_label.config(text="倒计时模式 - 就绪")
        elif self.current_mode == "stopwatch":
            self.time_input_frame.pack_forget()
            self.start_btn.config(state=tk.NORMAL)
            self.pause_btn.config(state=tk.DISABLED)
            self.reset_btn.config(state=tk.NORMAL)
            self.stop_current_time_update()
            self.time_label.config(text="00:00:00")
            self.status_label.config(text="正计时模式 - 就绪")
    
    def set_preset(self, hours, minutes, seconds):
        self.hour_entry.delete(0, tk.END)
        self.hour_entry.insert(0, str(hours))
        self.minute_entry.delete(0, tk.END)
        self.minute_entry.insert(0, str(minutes))
        self.second_entry.delete(0, tk.END)
        self.second_entry.insert(0, str(seconds))
        self.update_countdown_display()
    
    def update_countdown_display(self):
        try:
            hours = int(self.hour_entry.get() or 0)
            minutes = int(self.minute_entry.get() or 0)
            seconds = int(self.second_entry.get() or 0)
            self.total_seconds = hours * 3600 + minutes * 60 + seconds
            self.elapsed_seconds = self.total_seconds
            self.time_label.config(text=self.format_time(self.total_seconds))
        except ValueError:
            messagebox.showerror("错误", "请输入有效的数字")
    
    def format_time(self, seconds):
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        secs = seconds % 60
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    
    def start_current_time_update(self):
        self.stop_current_time_update()
        self.current_time_running = True
        self.update_current_time()
    
    def stop_current_time_update(self):
        self.current_time_running = False
    
    def update_current_time(self):
        if self.current_time_running and self.current_mode == "current":
            now = datetime.now()
            self.time_label.config(text=now.strftime("%H:%M:%S"))
            self.status_label.config(text=now.strftime("%Y-%m-%d %A"))
            self.root.after(1000, self.update_current_time)
    
    def start_timer(self):
        if self.running:
            return
        
        if self.current_mode == "countdown":
            try:
                hours = int(self.hour_entry.get() or 0)
                minutes = int(self.minute_entry.get() or 0)
                seconds = int(self.second_entry.get() or 0)
                self.total_seconds = hours * 3600 + minutes * 60 + seconds
                if self.total_seconds <= 0:
                    messagebox.showwarning("警告", "请设置大于0的时间")
                    return
                if not self.paused:
                    self.elapsed_seconds = self.total_seconds
            except ValueError:
                messagebox.showerror("错误", "请输入有效的数字")
                return
        elif self.current_mode == "stopwatch":
            if not self.paused:
                self.elapsed_seconds = 0
        
        self.running = True
        self.paused = False
        self.start_btn.config(state=tk.DISABLED)
        self.pause_btn.config(state=tk.NORMAL)
        
        if self.current_mode == "countdown":
            self.status_label.config(text="倒计时运行中...")
        elif self.current_mode == "stopwatch":
            self.status_label.config(text="正计时运行中...")
        
        self.timer_thread = threading.Thread(target=self.run_timer, daemon=True)
        self.timer_thread.start()
    
    def run_timer(self):
        while self.running:
            time.sleep(1)
            if not self.running:
                break
            
            if self.current_mode == "countdown":
                self.elapsed_seconds -= 1
                if self.elapsed_seconds <= 0:
                    self.running = False
                    self.root.after(0, self.timer_finished)
                    break
            elif self.current_mode == "stopwatch":
                self.elapsed_seconds += 1
            
            self.root.after(0, self.update_display)
    
    def update_display(self):
        self.time_label.config(text=self.format_time(self.elapsed_seconds))
    
    def pause_timer(self):
        if not self.running:
            return
        
        self.running = False
        self.paused = True
        self.start_btn.config(state=tk.NORMAL, text="继续")
        self.pause_btn.config(state=tk.DISABLED)
        
        if self.current_mode == "countdown":
            self.status_label.config(text="倒计时已暂停")
        elif self.current_mode == "stopwatch":
            self.status_label.config(text="正计时已暂停")
    
    def reset_timer(self):
        self.stop_timer()
        
        if self.current_mode == "countdown":
            try:
                hours = int(self.hour_entry.get() or 0)
                minutes = int(self.minute_entry.get() or 0)
                seconds = int(self.second_entry.get() or 0)
                self.total_seconds = hours * 3600 + minutes * 60 + seconds
                self.elapsed_seconds = self.total_seconds
                self.time_label.config(text=self.format_time(self.total_seconds))
                self.status_label.config(text="倒计时模式 - 就绪")
            except ValueError:
                pass
        elif self.current_mode == "stopwatch":
            self.elapsed_seconds = 0
            self.time_label.config(text="00:00:00")
            self.status_label.config(text="正计时模式 - 就绪")
    
    def stop_timer(self):
        self.running = False
        self.paused = False
        self.start_btn.config(state=tk.NORMAL, text="开始")
        self.pause_btn.config(state=tk.DISABLED)
    
    def timer_finished(self):
        self.time_label.config(text="00:00:00")
        self.status_label.config(text="计时结束！")
        self.start_btn.config(state=tk.NORMAL, text="开始")
        self.pause_btn.config(state=tk.DISABLED)
        
        action = self.action_var.get()
        if action == "none":
            messagebox.showinfo("提示", "计时已结束！")
        else:
            self.execute_action(action)
    
    def execute_action(self, action):
        try:
            if action == "lock":
                messagebox.showinfo("提示", "即将执行锁屏操作...")
                subprocess.run(["rundll32.exe", "user32.dll,LockWorkStation"], check=True)
            elif action == "shutdown":
                result = messagebox.askyesno("确认", "确定要在10秒后关机吗？\n点击取消可以取消关机。")
                if result:
                    subprocess.run(["shutdown", "/s", "/t", "10"], check=True)
                    messagebox.showinfo("提示", "系统将在10秒后关机。\n如需取消，请在命令行运行: shutdown /a")
            elif action == "restart":
                result = messagebox.askyesno("确认", "确定要在10秒后重启吗？\n点击取消可以取消重启。")
                if result:
                    subprocess.run(["shutdown", "/r", "/t", "10"], check=True)
                    messagebox.showinfo("提示", "系统将在10秒后重启。\n如需取消，请在命令行运行: shutdown /a")
        except Exception as e:
            messagebox.showerror("错误", f"执行操作时发生错误: {str(e)}")


def main():
    root = tk.Tk()
    app = TimerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
