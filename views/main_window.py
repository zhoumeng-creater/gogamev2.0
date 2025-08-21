import tkinter as tk
from tkinter import messagebox
from .board_canvas import BoardCanvas
from .control_panel import ControlPanel
from config import COLORS

class MainWindow:
    """主窗口类"""
    def __init__(self, root, controller):
        self.root = root
        self.controller = controller    # 设置窗口属性
        self.setup_window()    # 创建UI组件
        self.create_widgets()    # 初始化窗口位置和大小
        self.center_window()
    
    def setup_window(self):
        """设置窗口属性"""
        self.root.configure(bg=COLORS['board_bg'])
        self.root.minsize(600, 700)    # 设置窗口图标（如果有）
        try:
            # Windows
            if hasattr(self.root, 'iconbitmap'):
                # self.root.iconbitmap('assets/images/icon.ico')
                pass
        except:
            pass
    
    def create_widgets(self):
        """创建窗口部件"""
        # 创建菜单栏
        self.create_menu()    # 创建主容器
        main_container = tk.Frame(self.root, bg=COLORS['board_bg'])
        main_container.pack(fill=tk.BOTH, expand=True)    # 创建控制面板
        self.control_panel = ControlPanel(main_container, self.controller)
        self.control_panel.frame.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)    # 创建棋盘容器（用于居中棋盘）
        board_container = tk.Frame(main_container, bg=COLORS['board_bg'])
        board_container.pack(side=tk.TOP, fill=tk.BOTH, expand=True)    # 创建棋盘画布
        self.board_canvas = BoardCanvas(board_container, self.controller)
        self.board_canvas.canvas.pack(expand=True)    # 创建状态栏
        self.create_status_bar()
    
    def create_menu(self):
        """创建菜单栏"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)    # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(
            label="新建对局", 
            command=self.controller.new_game, 
            accelerator="Ctrl+N"
        )
        file_menu.add_command(
            label="保存棋谱", 
            command=self.controller.save_game, 
            accelerator="Ctrl+S"
        )
        file_menu.add_command(
            label="加载棋谱", 
            command=self.controller.load_game, 
            accelerator="Ctrl+O"
        )
        file_menu.add_separator()
        file_menu.add_command(
            label="导出SGF", 
            command=self.controller.export_sgf
        )
        file_menu.add_command(
            label="导入SGF", 
            command=self.controller.import_sgf
        )
        file_menu.add_separator()
        file_menu.add_command(
            label="退出", 
            command=self.controller.on_closing, 
            accelerator="Ctrl+Q"
        )    # 编辑菜单
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="编辑", menu=edit_menu)
        edit_menu.add_command(
            label="悔棋", 
            command=self.controller.undo_move, 
            accelerator="Ctrl+Z"
        )
        edit_menu.add_command(
            label="重做", 
            command=self.controller.redo_move, 
            accelerator="Ctrl+Y"
        )
        edit_menu.add_separator()
        edit_menu.add_command(
            label="虚手", 
            command=self.controller.pass_move,
            accelerator="P"
        )
        edit_menu.add_command(
            label="认输", 
            command=self.controller.resign,
            accelerator="R"
        )
        edit_menu.add_separator()
        edit_menu.add_command(
            label="设置", 
            command=self.controller.show_settings,
            accelerator="Ctrl+,"
        )    # 视图菜单
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="视图", menu=view_menu)
        view_menu.add_checkbutton(
            label="显示坐标",
            command=self.toggle_coordinates
        )
        view_menu.add_checkbutton(
            label="显示最后一手",
            command=self.toggle_last_move
        )
        view_menu.add_separator()
        view_menu.add_command(
            label="分析模式",
            command=self.controller.toggle_analysis_mode
        )    # AI菜单
        ai_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="AI", menu=ai_menu)
        ai_menu.add_command(
            label="AI设置",
            command=self.controller.show_ai_settings
        )
        ai_menu.add_separator()
        ai_menu.add_command(
            label="提示下一步",
            command=self.controller.get_ai_hint,
            accelerator="H"
        )
        ai_menu.add_command(
            label="AI分析",
            command=self.controller.analyze_position
        )    # 帮助菜单
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="帮助", menu=help_menu)
        help_menu.add_command(
            label="游戏规则", 
            command=self.controller.show_rules,
            accelerator="F1"
        )
        help_menu.add_command(
            label="快捷键", 
            command=self.show_shortcuts
        )
        help_menu.add_separator()
        help_menu.add_command(
            label="关于", 
            command=self.controller.show_about
        )    # 绑定快捷键
        self.bind_shortcuts()
    
    def bind_shortcuts(self):
        """绑定键盘快捷键"""
        shortcuts = {
            '<Control-n>': lambda e: self.controller.new_game(),
            '<Control-N>': lambda e: self.controller.new_game(),
            '<Control-s>': lambda e: self.controller.save_game(),
            '<Control-S>': lambda e: self.controller.save_game(),
            '<Control-o>': lambda e: self.controller.load_game(),
            '<Control-O>': lambda e: self.controller.load_game(),
            '<Control-q>': lambda e: self.controller.on_closing(),
            '<Control-Q>': lambda e: self.controller.on_closing(),
            '<Control-z>': lambda e: self.controller.undo_move(),
            '<Control-Z>': lambda e: self.controller.undo_move(),
            '<Control-y>': lambda e: self.controller.redo_move(),
            '<Control-Y>': lambda e: self.controller.redo_move(),
            '<Control-comma>': lambda e: self.controller.show_settings(),
            '<p>': lambda e: self.controller.pass_move(),
            '<P>': lambda e: self.controller.pass_move(),
            '<r>': lambda e: self.controller.resign(),
            '<R>': lambda e: self.controller.resign(),
            '<h>': lambda e: self.controller.get_ai_hint(),
            '<H>': lambda e: self.controller.get_ai_hint(),
            '<F1>': lambda e: self.controller.show_rules(),
            '<Escape>': lambda e: self.cancel_action(),
        }    
        
        for key, handler in shortcuts.items():
            self.root.bind(key, handler)
        
    def create_status_bar(self):
        """创建状态栏"""
        self.status_bar = tk.Frame(self.root, bg=COLORS['board_bg'], relief=tk.SUNKEN, bd=1)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)    # 左侧状态信息
        self.status_label = tk.Label(
            self.status_bar, 
            text="就绪", 
            bg=COLORS['board_bg'], 
            anchor=tk.W
        )
        self.status_label.pack(side=tk.LEFT, padx=5)    # 中间时间信息
        self.time_label = tk.Label(
            self.status_bar,
            text="",
            bg=COLORS['board_bg']
        )
        self.time_label.pack(side=tk.LEFT, padx=20)    # 右侧游戏信息
        info_frame = tk.Frame(self.status_bar, bg=COLORS['board_bg'])
        info_frame.pack(side=tk.RIGHT)    
        
        self.move_count_label = tk.Label(
            info_frame, 
            text="步数: 0", 
            bg=COLORS['board_bg']
        )
        self.move_count_label.pack(side=tk.LEFT, padx=5)    
        
        self.captured_label = tk.Label(
            info_frame,
            text="提子 黑:0 白:0",
            bg=COLORS['board_bg']
        )
        self.captured_label.pack(side=tk.LEFT, padx=5)
    
    def update_status(self, message):
        """更新状态栏消息"""
        self.status_label.config(text=message)
        # 3秒后清除消息
        self.root.after(3000, lambda: self.status_label.config(text="就绪"))
    
    def update_move_count(self, count):
        """更新步数显示"""
        self.move_count_label.config(text=f"步数: {count}")
    
    def update_captured_stones(self, black_captured, white_captured):
        """更新提子数"""
        self.captured_label.config(text=f"提子 黑:{black_captured} 白:{white_captured}")
    
    def update_time(self, black_time, white_time):
        """更新用时显示"""
        black_str = self.format_time(black_time)
        white_str = self.format_time(white_time)
        self.time_label.config(text=f"用时 黑:{black_str} 白:{white_str}")
    
    def format_time(self, seconds):
        """格式化时间显示"""
        if seconds < 60:
            return f"{seconds}秒"
        elif seconds < 3600:
            minutes = seconds // 60
            secs = seconds % 60
            return f"{minutes}分{secs}秒"
        else:
            hours = seconds // 3600
            minutes = (seconds % 3600) // 60
            return f"{hours}时{minutes}分"
    
    def toggle_coordinates(self):
        """切换坐标显示"""
        self.board_canvas.toggle_coordinates()
    
    def toggle_last_move(self):
        """切换最后一手显示"""
        self.board_canvas.toggle_last_move_marker()
    
    def show_shortcuts(self):
        """显示快捷键列表"""
        shortcuts_text = """
                            快捷键列表：文件操作：
                            Ctrl+N    新建对局
                            Ctrl+S    保存棋谱
                            Ctrl+O    加载棋谱
                            Ctrl+Q    退出游戏编辑操作：
                            Ctrl+Z    悔棋
                            Ctrl+Y    重做
                            P         虚手
                            R         认输AI功能：
                            H         AI提示其他：
                            F1        游戏规则
                            Ctrl+,    设置
                            Escape    取消当前操作
                            """
        messagebox.showinfo("快捷键", shortcuts_text)

    def cancel_action(self):
        """取消当前操作"""
        # 可以用于取消某些进行中的操作
        pass

    def center_window(self):
        """居中显示窗口"""
        self.root.update_idletasks()    # 获取屏幕尺寸
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()    # 获取窗口尺寸
        window_width = self.root.winfo_width()
        window_height = self.root.winfo_height()    # 计算居中位置
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2    # 设置窗口位置
        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")
    
    def show_thinking_indicator(self, show=True):
        """显示/隐藏AI思考指示器"""
        if show:
            self.update_status("AI思考中...")
            self.root.config(cursor="watch")
        else:
            self.update_status("就绪")
            self.root.config(cursor="")
        
    def refresh_display(self):
        """刷新整个显示"""
        self.board_canvas.draw_board()
        self.control_panel.refresh()