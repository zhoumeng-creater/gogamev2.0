"""
游戏控制器
"""
import tkinter as tk
from tkinter import messagebox
import threading
import time
from models import Board, GameEngine, GameState, StoneColor
from views import MainWindow, SettingsDialog, AboutDialog
from ai import RandomAI, BasicAI, AdvancedAI
from utils import FileHandler, SoundManager, I18n
from config import DEFAULT_BOARD_SIZE, DEFAULT_LANGUAGE
class GameController:
    """游戏控制器类"""
    def __init__(self, root):
        self.root = root
        
        # 初始化模型
        self.board_size = DEFAULT_BOARD_SIZE
        self.game_state = GameState(self.board_size)
        self.game_engine = self.game_state.engine 
        
        # 初始化工具
        self.sound_manager = SoundManager()
        self.i18n = I18n(DEFAULT_LANGUAGE)
        self.file_handler = FileHandler()
        
        # 初始化AI
        self.ai_black = None
        self.ai_white = None
        self.ai_level = 'basic'
        self.ai_thinking = False
        
        # 初始化视图
        self.main_window = MainWindow(root, self)
        
        # 更新初始状态
        self.update_display()

    def handle_move(self, x, y):
        """处理落子"""
        if self.ai_thinking:
            return
        
        # 检查移动是否合法
        valid, message = self.game_engine.is_valid_move(x, y)
        if not valid:
            self.show_message(message, "warning")
            self.sound_manager.play('illegal')
            return
        
        # 放置棋子
        success, message, captured = self.game_engine.place_stone(x, y)
        if not success:
            self.show_message(message, "warning")
            self.sound_manager.play('illegal')
            return
        
        # 播放音效
        if captured:
            self.sound_manager.play('capture')
        else:
            self.sound_manager.play('place_stone')
        
        # 更新游戏状态
        # board_copy = self.game_engine.board.copy()
        # self.game_state.add_move(x, y, self.game_engine.current_player, board_copy, captured)
        
        # 绘制棋子
        color = 'black' if self.game_engine.current_player == StoneColor.BLACK else 'white'
        self.main_window.board_canvas.draw_stone(x, y, color)
        
        # 移除被吃的棋子
        for cx, cy, _ in captured:
            self.main_window.board_canvas.remove_stone(cx, cy)
        
        # 切换玩家
        self.game_engine.switch_player()
        
        # 更新显示
        self.update_display()
        
        # 检查游戏是否结束
        if self.check_game_over():
            self.handle_game_over()
            return
        
        # AI移动
        self.check_ai_move()

    def check_ai_move(self):
        """检查是否需要AI移动"""
        current = self.game_engine.current_player
        
        if (current == StoneColor.BLACK and self.ai_black) or \
        (current == StoneColor.WHITE and self.ai_white):
            self.ai_thinking = True
            self.main_window.update_status("AI思考中...")
            
            # 在线程中执行AI移动
            thread = threading.Thread(target=self.make_ai_move)
            thread.daemon = True
            thread.start()

    def make_ai_move(self):
        """执行AI移动"""
        # 模拟思考时间
        time.sleep(0.5)
        
        # 获取当前AI
        current = self.game_engine.current_player
        ai = self.ai_black if current == StoneColor.BLACK else self.ai_white
        
        if ai:
            move = ai.get_move(self.game_engine.board, self.game_engine)
            if move:
                x, y = move
                # 在主线程中更新UI
                self.root.after(0, lambda: self.handle_move(x, y))
        
        self.ai_thinking = False

    def update_display(self):
        """更新显示"""
        # 更新当前玩家
        current = 'black' if self.game_engine.current_player == StoneColor.BLACK else 'white'
        self.main_window.control_panel.update_current_player(current)
        
        # 更新棋子计数
        black_count = self.game_engine.board.count_stones(StoneColor.BLACK)
        white_count = self.game_engine.board.count_stones(StoneColor.WHITE)
        self.main_window.control_panel.update_stone_count(black_count, white_count)
        
        # 更新AI状态
        self.main_window.control_panel.update_ai_status(
            self.ai_black is not None,
            self.ai_white is not None
        )
        
        # 更新步数
        self.main_window.update_move_count(len(self.game_state.history))

    def new_game(self):
        """新建游戏"""
        if self.game_state.history:
            if not messagebox.askyesno("确认", "开始新游戏？当前进度将丢失。"):
                return
        
        # 重置游戏
        self.game_engine = GameEngine(self.board_size)
        self.game_state.reset()
        
        # 清空棋盘
        self.main_window.board_canvas.clear_board()
        
        # 更新显示
        self.update_display()
        
        # 播放音效
        self.sound_manager.play('game_start')
        
        # 检查是否需要AI先手
        self.check_ai_move()

    def reset_game(self):
        """重新开始当前游戏"""
        self.new_game()

    def undo_move(self):
        """悔棋"""
        if not self.game_state.can_undo():
            self.show_message("没有可以悔棋的步骤", "info")
            return
        
        # 获取上一步信息
        move, board, captured = self.game_state.undo()
        
        if move and board:
            # 恢复棋盘状态
            self.game_engine.board = board.copy()
            
            # 重绘棋盘
            self.redraw_board()
            
            # 切换玩家
            self.game_engine.switch_player()
            
            # 更新显示
            self.update_display()

    def redo_move(self):
        """重做"""
        if not self.game_state.can_redo():
            self.show_message("没有可以重做的步骤", "info")
            return
        
        # 获取下一步信息
        move, board, captured = self.game_state.redo()
        
        if move and board:
            # 恢复棋盘状态
            self.game_engine.board = board.copy()
            
            # 重绘棋盘
            self.redraw_board()
            
            # 切换玩家
            self.game_engine.switch_player()
            
            # 更新显示
            self.update_display()

    def pass_move(self):
        """虚手"""
        # 切换玩家
        self.game_engine.switch_player()
        self.update_display()
        
        # 记录虚手
        # self.game_state.add_move(-1, -1, self.game_engine.current_player, 
        #                         self.game_engine.board.copy(), [])
        
        # 检查是否连续虚手（游戏结束）
        if len(self.game_state.history) >= 2:
            last_two = self.game_state.history[-2:]
            if all(move[0] == -1 for move in last_two):
                self.handle_game_over()
                return
        
        # AI移动
        self.check_ai_move()

    def resign(self):
        """认输"""
        current = '黑棋' if self.game_engine.current_player == StoneColor.BLACK else '白棋'
        if messagebox.askyesno("确认", f"{current}要认输吗？"):
            winner = '白棋' if current == '黑棋' else '黑棋'
            self.show_message(f"{winner}获胜！", "info")
            self.sound_manager.play('game_over')

    def save_game(self):
        """保存游戏"""
        success, filepath = self.file_handler.save_game(self.game_state)
        if success:
            self.show_message(f"游戏已保存到: {filepath}", "info")

    def load_game(self):
        """加载游戏"""
        result = self.file_handler.load_game(self.game_state)
        if result:
            moves, board_size = result
            
            # 重置游戏
            self.board_size = board_size
            self.game_engine = GameEngine(board_size)
            self.game_state.reset()
            
            # 更新棋盘大小
            self.main_window.board_canvas.update_size(board_size)
            
            # 重放棋谱
            for x, y, color in moves:
                if x >= 0 and y >= 0:  # 跳过虚手
                    stone_color = StoneColor.BLACK if color == 'black' else StoneColor.WHITE
                    self.game_engine.current_player = stone_color
                    self.game_engine.place_stone(x, y)
                    
                    # 记录到游戏状态
                    self.game_state.add_move(x, y, stone_color, 
                                        self.game_engine.board.copy(), [])
                    
                    self.game_engine.switch_player()
            
            # 重绘棋盘
            self.redraw_board()
            
            # 更新显示
            self.update_display()
            
            self.show_message("游戏加载成功", "info")

    def redraw_board(self):
        """重绘棋盘"""
        # 清空画布
        self.main_window.board_canvas.clear_board()
        
        # 重新绘制所有棋子
        for y in range(self.board_size):
            for x in range(self.board_size):
                stone = self.game_engine.board.get_stone(x, y)
                if stone != StoneColor.EMPTY:
                    color = 'black' if stone == StoneColor.BLACK else 'white'
                    self.main_window.board_canvas.draw_stone(x, y, color)

    def check_game_over(self):
        """检查游戏是否结束"""
        # 简单判断：棋盘是否已满
        for y in range(self.board_size):
            for x in range(self.board_size):
                if self.game_engine.board.is_empty(x, y):
                    return False
        return True

    def handle_game_over(self):
        """处理游戏结束"""
        # 计算得分
        black_score, white_score = self.game_engine.calculate_territory()
        
        # 确定胜者
        if black_score > white_score:
            winner = "黑棋"
        elif white_score > black_score:
            winner = "白棋"
        else:
            winner = "平局"
        
        # 显示结果
        message = f"游戏结束！\n黑棋: {black_score} 分\n白棋: {white_score} 分"
        if winner != "平局":
            message += f"\n{winner}获胜！"
        
        self.show_message(message, "info")
        self.sound_manager.play('game_over')

    def set_ai_enabled(self, black_ai, white_ai):
        """设置AI启用状态"""
        # 创建或销毁AI实例
        if black_ai:
            if not self.ai_black:
                self.ai_black = self.create_ai(StoneColor.BLACK)
        else:
            self.ai_black = None
        
        if white_ai:
            if not self.ai_white:
                self.ai_white = self.create_ai(StoneColor.WHITE)
        else:
            self.ai_white = None
        
        # 更新显示
        self.main_window.control_panel.update_ai_status(black_ai, white_ai)
        
        # 如果当前玩家是AI，立即移动
        self.check_ai_move()

    def set_ai_level(self, level):
        """设置AI难度"""
        self.ai_level = level
        
        # 重新创建AI实例
        if self.ai_black:
            self.ai_black = self.create_ai(StoneColor.BLACK)
        if self.ai_white:
            self.ai_white = self.create_ai(StoneColor.WHITE)

    def create_ai(self, color):
        """创建AI实例"""
        if self.ai_level == 'random':
            return RandomAI(color, self.board_size)
        elif self.ai_level == 'basic':
            return BasicAI(color, self.board_size)
        elif self.ai_level == 'advanced':
            return AdvancedAI(color, self.board_size)
        return None

    def toggle_language(self):
        """切换语言"""
        current = self.i18n.language
        new_lang = 'en_US' if current == 'zh_CN' else 'zh_CN'
        self.i18n.set_language(new_lang)
        
        # 更新UI文本
        self.update_ui_language()

    def update_ui_language(self):
        """更新UI语言"""
        # 这里应该更新所有UI元素的文本
        # 由于实现较复杂，这里只是示例
        self.main_window.control_panel.language_button.config(
            text="EN" if self.i18n.language == 'en_US' else "中文"
        )

    def show_settings(self):
        """显示设置对话框"""
        SettingsDialog(self.root, self)

    def show_about(self):
        """显示关于对话框"""
        AboutDialog(self.root)

    def show_rules(self):
        """显示游戏规则"""
        rules = """围棋规则：

                黑先白后，交替落子
                棋子下在交叉点上
                棋子的气为其上下左右的空点
                无气的棋子会被提取
                禁止自杀（除非能吃对方子）
                打劫规则：不能立即提回
                终局时，占地多者胜

                快捷键：
                Ctrl+N - 新游戏
                Ctrl+S - 保存
                Ctrl+O - 加载
                Ctrl+Z - 悔棋
                Ctrl+Y - 重做
                """
        messagebox.showinfo("游戏规则", rules)
    
    def show_message(self, message, msg_type="info"):
        """显示消息"""
        if msg_type == "info":
            messagebox.showinfo("提示", message)
        elif msg_type == "warning":
            messagebox.showwarning("警告", message)
        elif msg_type == "error":
            messagebox.showerror("错误", message)

    def on_closing(self):
        """窗口关闭事件"""
        if self.game_state.history:
            if not messagebox.askyesno("确认", "确定要退出吗？未保存的进度将丢失。"):
                return
        
        self.sound_manager.stop_all()
        self.root.quit()

    # 辅助方法
    def get_board_size(self):
        """获取棋盘大小"""
        return self.board_size

    def set_board_size(self, size):
        """设置棋盘大小"""
        self.board_size = size
        self.new_game()
        self.main_window.board_canvas.update_size(size)

    def get_language(self):
        """获取当前语言"""
        return self.i18n.language

    def set_language(self, language):
        """设置语言"""
        self.i18n.set_language(language)
        self.update_ui_language()

    def is_sound_enabled(self):
        """音效是否启用"""
        return self.sound_manager.enabled

    def set_sound_enabled(self, enabled):
        """设置音效启用状态"""
        self.sound_manager.set_enabled(enabled)

    def is_position_occupied(self, x, y):
        """检查位置是否被占用"""
        return not self.game_engine.board.is_empty(x, y)

    def get_current_player_color(self):
        """获取当前玩家颜色"""
        return 'black' if self.game_engine.current_player == StoneColor.BLACK else 'white'

    def export_sgf(self):
        """导出SGF格式"""
        self.save_game()  # 暂时使用普通保存
    
    def import_sgf(self):
        """导入SGF格式"""
        self.load_game()  # 暂时使用普通加载
    
    def toggle_analysis_mode(self):
        """切换分析模式"""
        # 暂时未实现
        self.show_message("分析模式尚未实现", "info")
    
    def show_ai_settings(self):
        """显示AI设置"""
        # 使用现有的设置对话框
        self.show_settings()
    
    def get_ai_hint(self):
        """获取AI提示"""
        if self.ai_thinking:
            return
        
        # 创建临时AI来获取建议
        temp_ai = self.create_ai(self.game_engine.current_player)
        if temp_ai:
            move = temp_ai.get_move(self.game_engine.board, self.game_engine)
            if move:
                x, y = move
                # 在棋盘上显示提示
                self.main_window.board_canvas.show_hover_stone(x, y)
                self.show_message(f"建议落子位置: ({x}, {y})", "info")
        else:
            self.show_message("请先设置AI难度", "info")
    
    def analyze_position(self):
        """分析当前局面"""
        black_score, white_score = self.game_engine.calculate_territory()
        message = f"当前局势分析：\n黑棋领地: {black_score}\n白棋领地: {white_score}"
        self.show_message(message, "info")