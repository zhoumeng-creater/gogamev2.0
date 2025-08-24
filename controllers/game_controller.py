"""
游戏控制器（重构版） - 主控制器，协调各个子控制器
"""
import tkinter as tk
from tkinter import messagebox
import logging
from models import GameState, StoneColor
from views import MainWindow, SettingsDialog, AboutDialog
from controllers.move_controller import MoveController
from controllers.ai_controller import AIController
from controllers.ui_controller import UIController
from utils import FileHandler, sound_manager, i18n
from utils.event_bus import event_bus, GameEvent, ScoreEventData
from utils.sgf_handler import SGFHandler
from config import DEFAULT_BOARD_SIZE

logger = logging.getLogger(__name__)

class GameController:
    """游戏主控制器类"""
    
    def __init__(self, root):
        """初始化游戏控制器"""
        self.root = root
        
        # 初始化游戏状态
        self.board_size = DEFAULT_BOARD_SIZE
        self.game_state = GameState(self.board_size)
        
        # 初始化子控制器
        self.move_controller = MoveController(self.game_state)
        self.ai_controller = AIController(self.game_state, self.move_controller)
        
        # 初始化视图
        self.main_window = MainWindow(root, self)
        self.ui_controller = UIController(self.main_window)
        
        # 初始化工具
        self.file_handler = FileHandler()
        
        # 初始化SGF处理器
        self.sgf_handler = SGFHandler()

        self.analysis_mode = False

        # 注册事件监听
        self._register_events()
        
        # 设置回调
        self._setup_callbacks()
        
        # 初始化显示
        self.update_display()
        
        logger.info("Game controller initialized")
    
    def _register_events(self):
        """注册事件监听器"""
        # 游戏事件
        event_bus.on(GameEvent.MOVE_MADE, self._on_move_made, self)
        event_bus.on(GameEvent.PLAYER_CHANGED, self._on_player_changed, self)
        event_bus.on(GameEvent.GAME_ENDED, self._on_game_ended, self)
        event_bus.on(GameEvent.INVALID_MOVE, self._on_invalid_move, self)
        
        # AI事件
        event_bus.on(GameEvent.AI_THINKING_START, self._on_ai_thinking_start, self)
        event_bus.on(GameEvent.AI_THINKING_END, self._on_ai_thinking_end, self)
    
    def _setup_callbacks(self):
        """设置UI回调"""
        # 棋盘点击
        self.main_window.board_canvas.on_click = self.handle_board_click
        
        # 控制面板回调
        panel = self.main_window.control_panel
        panel.set_callback('new_game', self.new_game)
        panel.set_callback('reset_game', self.reset_game)
        panel.set_callback('save_game', self.save_game)
        panel.set_callback('load_game', self.load_game)
        panel.set_callback('undo_move', self.undo_move)
        panel.set_callback('redo_move', self.redo_move)
        panel.set_callback('adjust_size', self.show_board_size_dialog)
        panel.set_callback('ai_toggle', self.toggle_ai)
        panel.set_callback('ai_level_changed', self.on_ai_level_changed)
        panel.set_callback('language_changed', self.on_language_changed)
    
    # ============ 事件处理器 ============
    
    def _on_move_made(self, data):
        """处理落子完成事件"""
        # 更新棋盘显示
        if data.x >= 0 and data.y >= 0:  # 非虚手
            self.main_window.board_canvas.draw_stone(data.x, data.y, data.color)
            
            # 移除被吃的棋子
            for stone in data.captured:
                self.main_window.board_canvas.remove_stone(stone.x, stone.y)
            
            # 显示最后一手标记
            self.ui_controller.show_last_move_marker(data.x, data.y)
        
        # 更新显示
        self.update_display()
        
        # 检查游戏是否结束
        if self.move_controller.is_game_over():
            self.handle_game_over()
    
    def _on_player_changed(self, data):
        """处理玩家切换事件"""
        self.main_window.control_panel.update_current_player(data['player'])
    
    def _on_game_ended(self, data):
        """处理游戏结束事件"""
        self.handle_game_over()
    
    def _on_invalid_move(self, data):
        """处理非法移动事件"""
        self.show_message(data['message'], "warning")
        sound_manager.play('illegal')
    
    def _on_ai_thinking_start(self, data):
        """处理AI开始思考事件"""
        self.main_window.show_thinking_indicator(True)
    
    def _on_ai_thinking_end(self, data):
        """处理AI思考结束事件"""
        self.main_window.show_thinking_indicator(False)
    
    # ============ 用户交互处理 ============
    
    def handle_board_click(self, x: int, y: int):
        """处理棋盘点击"""
        # 如果AI正在思考，忽略点击
        if self.ai_controller.ai_thinking:
            return
        
        # 尝试落子
        success, captured = self.move_controller.make_move(x, y)
        
        # AI会通过事件自动响应
    
    def new_game(self):
        """新建游戏"""
        if len(self.game_state.history) > 0:
            if not messagebox.askyesno(
                i18n.get('confirm'),
                i18n.get('messages.confirm_new')
            ):
                return
        
        # 重置游戏状态
        self.game_state.reset()
        
        # 清空棋盘
        self.main_window.board_canvas.clear_board()
        
        # 触发游戏开始事件
        event_bus.emit(GameEvent.GAME_STARTED, {
            "board_size": self.board_size
        })
        
        # 更新显示
        self.update_display()
        
        # 播放音效
        sound_manager.play('game_start')
        
        # 检查AI先手
        self.ai_controller.check_ai_move()
        
        logger.info("New game started")
    
    def reset_game(self):
        """重置当前游戏"""
        if messagebox.askyesno(
            i18n.get('confirm'),
            i18n.get('messages.confirm_reset')
        ):
            self.new_game()
    
    def undo_move(self):
        """悔棋"""
        if self.move_controller.undo_move():
            self.redraw_board()
            self.update_display()
        else:
            self.show_message(i18n.get('messages.no_undo'), "info")
    
    def redo_move(self):
        """重做"""
        if self.move_controller.redo_move():
            self.redraw_board()
            self.update_display()
        else:
            self.show_message(i18n.get('messages.no_redo'), "info")
    
    def pass_move(self):
        """虚手"""
        self.move_controller.pass_move()
        
        # 检查是否游戏结束（连续虚手）
        if self.move_controller.check_consecutive_passes():
            self.handle_game_over()
    
    def resign(self):
        """认输"""
        current = self.game_state.get_current_player()
        current_name = i18n.get('black') if current == StoneColor.BLACK else i18n.get('white')
        
        if messagebox.askyesno(
            i18n.get('confirm'),
            i18n.format('messages.confirm_resign', player=current_name)
        ):
            winner = StoneColor.WHITE if current == StoneColor.BLACK else StoneColor.BLACK
            self.end_game(winner)
    
    # ============ AI控制 ============
    
    def toggle_ai(self):
        """切换AI开关"""
        # 简单的切换逻辑：黑白轮流启用AI
        black_ai = self.ai_controller.is_ai_enabled(StoneColor.BLACK)
        white_ai = self.ai_controller.is_ai_enabled(StoneColor.WHITE)
        
        if not black_ai and not white_ai:
            # 都未启用，启用白棋AI
            self.ai_controller.set_ai_enabled(StoneColor.WHITE, True)
        elif not black_ai and white_ai:
            # 白棋启用，同时启用黑棋
            self.ai_controller.set_ai_enabled(StoneColor.BLACK, True)
        else:
            # 都启用或黑棋启用，全部关闭
            self.ai_controller.set_ai_enabled(StoneColor.BLACK, False)
            self.ai_controller.set_ai_enabled(StoneColor.WHITE, False)
        
        # 更新显示
        self.main_window.control_panel.update_ai_status(
            self.ai_controller.is_ai_enabled(StoneColor.BLACK),
            self.ai_controller.is_ai_enabled(StoneColor.WHITE)
        )
    
    def on_ai_level_changed(self, level: str):
        """AI难度改变"""
        self.ai_controller.set_ai_level(level)
    
    def get_ai_hint(self):
        """获取AI提示"""
        hint = self.ai_controller.get_ai_hint()
        if hint:
            x, y = hint
            self.main_window.board_canvas.show_hover_stone(x, y)
            self.show_message(
                i18n.format('messages.ai_hint', x=x, y=y),
                "info"
            )
    
    def analyze_position(self):
        """分析局面"""
        analysis = self.ai_controller.analyze_position()
        
        # 显示分析结果
        message = i18n.get('analysis.title') + "\n"
        message += f"{i18n.get('black')}: {analysis['black_score']}\n"
        message += f"{i18n.get('white')}: {analysis['white_score']}\n"
        message += f"{i18n.get('analysis.advantage')}: {i18n.get(analysis['advantage'])}\n"
        
        if analysis['best_moves']:
            best = analysis['best_moves'][0]
            message += f"{i18n.get('analysis.best_move')}: ({best['x']}, {best['y']})"
        
        self.show_message(message, "info")
    
    # ============ 文件操作 ============
    
    def save_game(self):
        """保存游戏"""
        from tkinter import filedialog
        
        filename = filedialog.asksaveasfilename(
            title=i18n.get('file.save_dialog_title'),
            defaultextension=".json",
            filetypes=[
                (i18n.get('file.file_types'), "*.json"),
                (i18n.get('file.all_files'), "*.*")
            ]
        )
        
        if filename:
            moves = self.game_state.export_moves()
            if self.file_handler.save_game(filename, moves, self.board_size):
                self.show_message(i18n.get('messages.save_success'), "info")
            else:
                self.show_message(i18n.get('messages.save_failed'), "error")
    
    def load_game(self):
        """加载游戏"""
        from tkinter import filedialog
        
        filename = filedialog.askopenfilename(
            title=i18n.get('file.load_dialog_title'),
            filetypes=[
                (i18n.get('file.file_types'), "*.json"),
                (i18n.get('file.all_files'), "*.*")
            ]
        )
        
        if filename:
            game_data = self.file_handler.load_game(filename)
            if game_data:
                self.board_size = game_data.get('board_size', 19)
                moves = game_data.get('moves', [])
                
                # 重新创建游戏状态
                self.game_state = GameState(self.board_size)
                self.game_state.load_from_moves(moves)
                
                # 更新控制器
                self.move_controller.game_state = self.game_state
                self.ai_controller.game_state = self.game_state
                
                # 更新棋盘
                self.main_window.board_canvas.set_board_size(self.board_size)
                self.redraw_board()
                self.update_display()
                
                self.show_message(i18n.get('messages.load_success'), "info")
            else:
                self.show_message(i18n.get('messages.load_failed'), "error")
    
    # ============ 辅助方法 ============
    
    def update_display(self):
        """更新所有显示元素"""
        # 更新棋子计数
        black_count = self.game_state.engine.board.count_stones(StoneColor.BLACK)
        white_count = self.game_state.engine.board.count_stones(StoneColor.WHITE)
        self.main_window.control_panel.update_stone_count(black_count, white_count)
        
        # 更新得分
        black_score, white_score = self.game_state.calculate_score()
        self.main_window.control_panel.update_score(black_score, white_score)
        
        # 更新步数
        self.main_window.update_move_count(len(self.game_state.history))
        
        # 更新提子数
        captured = self.game_state.get_captured_count()
        self.main_window.update_captured_stones(
            captured[StoneColor.BLACK],
            captured[StoneColor.WHITE]
        )
    
    def redraw_board(self):
        """重绘整个棋盘"""
        self.main_window.board_canvas.clear_board()
        
        for stone in self.game_state.get_current_board().get_all_stones():
            color = 'black' if stone.color == StoneColor.BLACK else 'white'
            self.main_window.board_canvas.draw_stone(stone.x, stone.y, color)
    
    def handle_game_over(self):
        """处理游戏结束"""
        # 计算最终得分
        black_score, white_score = self.game_state.calculate_score()
        
        # 触发游戏结束事件
        event_bus.emit(GameEvent.GAME_ENDED, ScoreEventData(
            black_score, white_score,
            black_score, white_score
        ))
        
        # 确定胜者
        if black_score > white_score:
            winner = i18n.get('black')
        elif white_score > black_score:
            winner = i18n.get('white')
        else:
            winner = i18n.get('draw')
        
        # 显示结果
        message = i18n.get('game_status.game_over') + "\n"
        message += f"{i18n.get('black')}: {black_score}\n"
        message += f"{i18n.get('white')}: {white_score}\n"
        
        if winner != i18n.get('draw'):
            message += i18n.format('game_status.winner', winner=winner)
        
        self.show_message(message, "info")
        sound_manager.play('game_over')
    
    def end_game(self, winner: StoneColor):
        """结束游戏并宣布获胜者"""
        winner_name = i18n.get('black') if winner == StoneColor.BLACK else i18n.get('white')
        self.show_message(
            i18n.format('game_status.winner', winner=winner_name),
            "info"
        )
        sound_manager.play('game_over')
    
    def show_message(self, message: str, msg_type: str = "info"):
        """显示消息"""
        if msg_type == "info":
            messagebox.showinfo(i18n.get('info'), message)
        elif msg_type == "warning":
            messagebox.showwarning(i18n.get('warning'), message)
        elif msg_type == "error":
            messagebox.showerror(i18n.get('error'), message)
    
    def show_board_size_dialog(self):
        """显示棋盘大小选择对话框"""
        # TODO: 实现棋盘大小选择对话框
        pass
    
    def on_language_changed(self, language: str):
        """语言改变处理"""
        # TODO: 更新所有UI文本
        pass
    
    def show_settings(self):
        """显示设置对话框"""
        SettingsDialog(self.root, self)
    
    def show_about(self):
        """显示关于对话框"""
        AboutDialog(self.root)
    
    def show_rules(self):
        """显示游戏规则"""
        rules = i18n.get('rules.content')
        messagebox.showinfo(i18n.get('rules.title'), rules)
    
    def on_closing(self):
        """窗口关闭事件"""
        if len(self.game_state.history) > 0:
            if not messagebox.askyesno(
                i18n.get('confirm'),
                i18n.get('messages.confirm_exit')
            ):
                return
        
        # 停止AI思考
        self.ai_controller.stop_ai_thinking()
        
        # 清理资源
        sound_manager.cleanup()
        event_bus.clear()
        
        self.root.quit()
    
    # ============ 属性访问器 ============
    
    def get_board_size(self) -> int:
        """获取棋盘大小"""
        return self.board_size
    
    def set_board_size(self, size: int):
        """设置棋盘大小"""
        if size in [9, 13, 19]:
            self.board_size = size
            self.new_game()
    
    def get_language(self) -> str:
        """获取当前语言"""
        return i18n.get_current_language()
    
    def set_language(self, language: str):
        """设置语言"""
        i18n.set_language(language)
        event_bus.emit(GameEvent.LANGUAGE_CHANGED, {"language": language})
    
    def is_sound_enabled(self) -> bool:
        """音效是否启用"""
        return sound_manager.is_enabled()
    
    def set_sound_enabled(self, enabled: bool):
        """设置音效状态"""
        if enabled:
            sound_manager.initialize()
        else:
            sound_manager.enabled = False

    def export_sgf(self):
        """导出SGF格式"""
        from tkinter import filedialog
        
        filename = filedialog.asksaveasfilename(
            title="导出SGF",
            defaultextension=".sgf",
            filetypes=[
                ("SGF文件", "*.sgf"),
                ("所有文件", "*.*")
            ]
        )
        
        if filename:
            moves = self.game_state.export_moves()
            metadata = {
                'black_player': 'Player 1',
                'white_player': 'Player 2',
                'komi': 6.5,
                'result': 'Unfinished'
            }
            
            if self.sgf_handler.save_to_file(filename, moves, self.board_size, metadata):
                self.show_message("SGF导出成功", "info")
            else:
                self.show_message("SGF导出失败", "error")

    def import_sgf(self):
        """导入SGF格式"""
        from tkinter import filedialog
        
        filename = filedialog.askopenfilename(
            title="导入SGF",
            filetypes=[
                ("SGF文件", "*.sgf"),
                ("所有文件", "*.*")
            ]
        )
        
        if filename:
            game_data = self.sgf_handler.load_from_file(filename)
            if game_data:
                self.board_size = game_data.get('board_size', 19)
                moves = game_data.get('moves', [])
                
                # 重新创建游戏状态
                self.game_state = GameState(self.board_size)
                self.game_state.load_from_moves(moves)
                
                # 更新控制器
                self.move_controller.game_state = self.game_state
                self.ai_controller.game_state = self.game_state
                
                # 更新棋盘
                self.main_window.board_canvas.set_board_size(self.board_size)
                self.redraw_board()
                self.update_display()
                
                self.show_message("SGF导入成功", "info")
            else:
                self.show_message("SGF导入失败", "error")

    def toggle_analysis_mode(self):
        """切换分析模式，并通知视图/棋盘刷新。"""
        self.analysis_mode = not self.analysis_mode

        # 如果 MainWindow 提供了钩子，就同步状态
        if hasattr(self, "main_window") and hasattr(self.main_window, "set_analysis_mode"):
            try:
                self.main_window.set_analysis_mode(self.analysis_mode)
            except Exception:
                pass

        # 尝试通知棋盘视图刷新（根据你项目里对象的实际名字做兼容）
        for attr in ("board_view", "board_canvas", "board"):
            obj = getattr(self, attr, None)
            if obj is None:
                continue
            if hasattr(obj, "set_analysis_mode"):
                try:
                    obj.set_analysis_mode(self.analysis_mode)
                except Exception:
                    pass
            if hasattr(obj, "redraw"):
                try:
                    obj.redraw()
                except Exception:
                    pass

        # 也可在此处打印到状态栏或日志
        print(f"[INFO] Analysis mode: {'ON' if self.analysis_mode else 'OFF'}")