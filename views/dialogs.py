"""
对话框
"""
import tkinter as tk
from tkinter import ttk, messagebox
from config import BOARD_SIZES, AI_LEVELS
class SettingsDialog:
    """设置对话框"""
    def __init__(self, parent, controller):
        self.parent = parent
        self.controller = controller
        
        # 创建对话框窗口
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("游戏设置")
        self.dialog.geometry("400x300")
        self.dialog.resizable(False, False)
        
        # 设置为模态对话框
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # 创建设置界面
        self.create_widgets()
        
        # 居中显示
        self.center_window()

    def create_widgets(self):
        """创建设置控件"""
        # 棋盘大小
        size_frame = tk.LabelFrame(self.dialog, text="棋盘大小", padx=10, pady=10)
        size_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.size_var = tk.IntVar(value=self.controller.get_board_size())
        for text, size in [("9路", 9), ("13路", 13), ("19路", 19)]:
            tk.Radiobutton(
                size_frame,
                text=text,
                variable=self.size_var,
                value=size
            ).pack(side=tk.LEFT, padx=10)
        
        # 语言设置
        lang_frame = tk.LabelFrame(self.dialog, text="语言", padx=10, pady=10)
        lang_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.lang_var = tk.StringVar(value=self.controller.get_language())
        tk.Radiobutton(lang_frame, text="中文", variable=self.lang_var, value="zh_CN").pack(side=tk.LEFT, padx=10)
        tk.Radiobutton(lang_frame, text="English", variable=self.lang_var, value="en_US").pack(side=tk.LEFT, padx=10)
        
        # 音效设置
        sound_frame = tk.LabelFrame(self.dialog, text="音效", padx=10, pady=10)
        sound_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.sound_var = tk.BooleanVar(value=self.controller.is_sound_enabled())
        tk.Checkbutton(sound_frame, text="启用音效", variable=self.sound_var).pack(anchor=tk.W)
        
        # 按钮
        button_frame = tk.Frame(self.dialog)
        button_frame.pack(side=tk.BOTTOM, pady=10)
        
        tk.Button(button_frame, text="应用", command=self.apply_settings, width=10).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="取消", command=self.dialog.destroy, width=10).pack(side=tk.LEFT, padx=5)

    def apply_settings(self):
        """应用设置"""
        # 检查是否需要重新开始游戏（棋盘大小改变）
        if self.size_var.get() != self.controller.get_board_size():
            if messagebox.askyesno("确认", "改变棋盘大小将重新开始游戏，是否继续？"):
                self.controller.set_board_size(self.size_var.get())
        
        # 应用其他设置
        self.controller.set_language(self.lang_var.get())
        self.controller.set_sound_enabled(self.sound_var.get())
        
        # 关闭对话框
        self.dialog.destroy()

    def center_window(self):
        """居中显示窗口"""
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (self.dialog.winfo_width() // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (self.dialog.winfo_height() // 2)
        self.dialog.geometry(f"+{x}+{y}")
class AboutDialog:
    """关于对话框"""
    def __init__(self, parent):
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("关于")
        self.dialog.geometry("300x200")
        self.dialog.resizable(False, False)
        
        # 设置为模态对话框
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # 显示信息
        tk.Label(self.dialog, text="围棋游戏", font=('Arial', 16, 'bold')).pack(pady=10)
        tk.Label(self.dialog, text="版本 1.0.0").pack()
        tk.Label(self.dialog, text="一个经典的围棋游戏").pack(pady=5)
        tk.Label(self.dialog, text="支持人机对战和双人对战").pack()
        tk.Label(self.dialog, text="© 2024").pack(pady=10)
        
        tk.Button(self.dialog, text="确定", command=self.dialog.destroy, width=10).pack(pady=10)
        
        # 居中显示
        self.center_window()

    def center_window(self):
        """居中显示窗口"""
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (self.dialog.winfo_width() // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (self.dialog.winfo_height() // 2)
        self.dialog.geometry(f"+{x}+{y}")