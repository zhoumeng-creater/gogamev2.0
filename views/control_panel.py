"""
控制面板 - 游戏控制按钮和状态显示
"""
import tkinter as tk
from tkinter import ttk
from typing import Optional, Callable
from utils.i18n import i18n
import config

class ControlPanel:
    """控制面板组件"""
    
    def __init__(self, parent, controller):
        self.parent = parent
        self.controller = controller
        self.callbacks = {}
        
        # 创建主框架
        self.frame = tk.Frame(parent, bg=config.COLORS['board_bg'])
        
        # 创建各个部分
        self._create_status_bar()
        self._create_control_buttons()
        self._create_ai_controls()
    
    def _create_status_bar(self):
        """创建状态栏"""
        self.status_frame = tk.Frame(self.frame, bg=config.COLORS['board_bg'])
        self.status_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # 语言切换按钮
        self.language_button = tk.Button(
            self.status_frame,
            text="EN" if i18n.get_current_language() == 'en_US' else "CN",
            command=self._on_language_toggle,
            width=3,
            height=1
        )
        self.language_button.pack(side=tk.LEFT, padx=5)
        
        # 当前玩家标签
        self.current_player_label = tk.Label(
            self.status_frame,
            text=i18n.get('game_status.current_black'),
            font=("Arial", 12),
            bg=config.COLORS['board_bg']
        )
        self.current_player_label.pack(side=tk.LEFT, padx=20)
        
        # 棋子计数标签
        self.stone_count_label = tk.Label(
            self.status_frame,
            text=f"{i18n.get('black_stones')}: 0  {i18n.get('white_stones')}: 0",
            font=("Arial", 12),
            bg=config.COLORS['board_bg']
        )
        self.stone_count_label.pack(side=tk.LEFT, padx=20)
        
        # 得分标签
        self.score_label = tk.Label(
            self.status_frame,
            text="",
            font=("Arial", 12),
            bg=config.COLORS['board_bg']
        )
        self.score_label.pack(side=tk.LEFT, padx=20)
    
    def _create_control_buttons(self):
        """创建控制按钮"""
        self.button_frame = tk.Frame(self.frame, bg=config.COLORS['board_bg'])
        self.button_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # 按钮配置
        button_configs = [
            ('new_game', i18n.get('buttons.new_game')),
            ('reset_game', i18n.get('buttons.reset_game')),
            ('save_game', i18n.get('buttons.save_game')),
            ('load_game', i18n.get('buttons.load_game')),
            ('undo_move', i18n.get('buttons.undo_move')),
            ('redo_move', i18n.get('buttons.redo_move')),
            ('adjust_size', i18n.get('buttons.adjust_size'))
        ]
        
        self.buttons = {}
        for key, text in button_configs:
            btn = tk.Button(
                self.button_frame,
                text=text,
                command=lambda k=key: self._on_button_click(k),
                width=10,
                height=2
            )
            btn.pack(side=tk.LEFT, padx=3)
            self.buttons[key] = btn
    
    def _create_ai_controls(self):
        """创建AI控制部分"""
        self.ai_frame = tk.Frame(self.frame, bg=config.COLORS['board_bg'])
        self.ai_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # AI难度选择
        tk.Label(
            self.ai_frame,
            text=i18n.get('ai.level'),
            bg=config.COLORS['board_bg']
        ).pack(side=tk.LEFT, padx=5)
        
        self.ai_level_var = tk.StringVar(value='random')
        self.ai_level_menu = ttk.Combobox(
            self.ai_frame,
            textvariable=self.ai_level_var,
            values=['random', 'basic', 'advanced'],
            state='readonly',
            width=10
        )
        self.ai_level_menu.pack(side=tk.LEFT, padx=5)
        self.ai_level_menu.bind('<<ComboboxSelected>>', self._on_ai_level_change)
        
        # AI开关按钮
        self.ai_toggle_button = tk.Button(
            self.ai_frame,
            text=i18n.get('buttons.toggle_ai'),
            command=self._on_ai_toggle,
            width=10,
            height=2
        )
        self.ai_toggle_button.pack(side=tk.LEFT, padx=10)
        
        # AI状态标签
        self.ai_status_label = tk.Label(
            self.ai_frame,
            text=f"{i18n.get('ai.disabled_black')} | {i18n.get('ai.disabled_white')}",
            bg=config.COLORS['board_bg']
        )
        self.ai_status_label.pack(side=tk.LEFT, padx=10)
    
    def set_callback(self, event: str, callback: Callable):
        """设置回调函数"""
        self.callbacks[event] = callback
    
    def update_current_player(self, player: str):
        """更新当前玩家显示"""
        if player == 'black':
            text = i18n.get('game_status.current_black')
        else:
            text = i18n.get('game_status.current_white')
        self.current_player_label.config(text=text)
    
    def update_stone_count(self, black_count: int, white_count: int):
        """更新棋子计数"""
        text = f"{i18n.get('black_stones')}: {black_count}  {i18n.get('white_stones')}: {white_count}"
        self.stone_count_label.config(text=text)
    
    def update_score(self, black_score: int, white_score: int):
        """更新得分显示"""
        text = f"{i18n.get('score.black_territory')}: {black_score}  {i18n.get('score.white_territory')}: {white_score}"
        self.score_label.config(text=text)
    
    def update_ai_status(self, black_ai: bool, white_ai: bool):
        """更新AI状态显示"""
        black_status = i18n.get('ai.enabled_black') if black_ai else i18n.get('ai.disabled_black')
        white_status = i18n.get('ai.enabled_white') if white_ai else i18n.get('ai.disabled_white')
        self.ai_status_label.config(text=f"{black_status} | {white_status}")
    
    def set_button_state(self, button_key: str, state: str):
        """设置按钮状态"""
        if button_key in self.buttons:
            self.buttons[button_key].config(state=state)
    
    def update_language(self):
        """更新界面语言"""
        # 更新语言按钮
        self.language_button.config(
            text="EN" if i18n.get_current_language() == 'en_US' else "CN"
        )
        
        # 更新按钮文本
        button_texts = {
            'new_game': i18n.get('buttons.new_game'),
            'reset_game': i18n.get('buttons.reset_game'),
            'save_game': i18n.get('buttons.save_game'),
            'load_game': i18n.get('buttons.load_game'),
            'undo_move': i18n.get('buttons.undo_move'),
            'redo_move': i18n.get('buttons.redo_move'),
            'adjust_size': i18n.get('buttons.adjust_size')
        }
        
        for key, btn in self.buttons.items():
            if key in button_texts:
                btn.config(text=button_texts[key])
        
        # 更新AI相关文本
        self.ai_toggle_button.config(text=i18n.get('buttons.toggle_ai'))
        
        # 重新更新显示
        self.update_current_player('black')  # 假设当前是黑棋
        self.update_stone_count(0, 0)
    
    def _on_button_click(self, button_key: str):
        """处理按钮点击"""
        if button_key in self.callbacks:
            self.callbacks[button_key]()
    
    def _on_language_toggle(self):
        """切换语言"""
        current_lang = i18n.get_current_language()
        new_lang = 'en_US' if current_lang == 'zh_CN' else 'zh_CN'
        i18n.set_language(new_lang)
        self.update_language()
        
        if 'language_changed' in self.callbacks:
            self.callbacks['language_changed'](new_lang)
    
    def _on_ai_toggle(self):
        """切换AI"""
        if 'ai_toggle' in self.callbacks:
            self.callbacks['ai_toggle']()
    
    def _on_ai_level_change(self, event):
        """AI难度改变"""
        level = self.ai_level_var.get()
        if 'ai_level_changed' in self.callbacks:
            self.callbacks['ai_level_changed'](level)
    
    def get_ai_level(self) -> str:
        """获取当前AI难度"""
        return self.ai_level_var.get()
    
    def pack(self, **kwargs):
        """打包框架"""
        self.frame.pack(**kwargs)
    
    def grid(self, **kwargs):
        """网格布局"""
        self.frame.grid(**kwargs)