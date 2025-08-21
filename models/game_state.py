# models/game_state.py
"""
游戏状态管理 - 管理游戏历史记录和状态
"""
from typing import List, Tuple, Optional
from models.board import Board
from models.stone import Stone, StoneColor
from models.game_engine import GameEngine
import copy

class Move:
    """棋步记录"""
    def __init__(self, x: int, y: int, color: StoneColor, captured: List[Stone] = None):
        self.x = x
        self.y = y
        self.color = color
        self.captured = captured or []
        
    def __repr__(self):
        return f"Move({self.x}, {self.y}, {self.color.value})"

class GameState:
    """游戏状态管理器"""
    
    def __init__(self, board_size: int = 19):
        self.engine = GameEngine(board_size)
        self.history: List[Move] = []
        self.board_history: List[Board] = []
        self.current_move_index = -1
        
        # 保存初始状态
        self._save_state()
    
    def make_move(self, x: int, y: int) -> Tuple[bool, List[Stone]]:
        """执行一步棋"""
        # 如果不在最新状态，删除后续历史
        if self.current_move_index < len(self.history) - 1:
            self.history = self.history[:self.current_move_index + 1]
            self.board_history = self.board_history[:self.current_move_index + 2]
        
        # 执行移动
        success, captured = self.engine.make_move(x, y)
        
        if success:
            # 记录移动
            move = Move(x, y, self.engine.current_player.opponent, captured)
            self.history.append(move)
            
            # 保存棋盘状态
            self._save_state()
            self.current_move_index += 1
        
        return success, captured
    
    def undo(self) -> bool:
        """悔棋"""
        if self.current_move_index < 0:
            return False
        
        # 恢复到上一个状态
        self.current_move_index -= 1
        self._restore_state(self.current_move_index + 1)
        
        return True
    
    def redo(self) -> bool:
        """重做"""
        if self.current_move_index >= len(self.history) - 1:
            return False
        
        # 前进到下一个状态
        self.current_move_index += 1
        move = self.history[self.current_move_index]
        
        # 重新执行移动
        self.engine.current_player = move.color
        self.engine.make_move(move.x, move.y)
        
        return True
    
    def can_undo(self) -> bool:
        """是否可以悔棋"""
        return self.current_move_index >= 0
    
    def can_redo(self) -> bool:
        """是否可以重做"""
        return self.current_move_index < len(self.history) - 1
    
    def get_current_board(self) -> Board:
        """获取当前棋盘"""
        return self.engine.board
    
    def get_current_player(self) -> StoneColor:
        """获取当前玩家"""
        return self.engine.current_player
    
    def get_move_history(self) -> List[Move]:
        """获取移动历史"""
        return self.history[:self.current_move_index + 1]
    
    def get_captured_count(self) -> dict:
        """获取双方吃子数"""
        return self.engine.captured_stones.copy()
    
    def is_valid_move(self, x: int, y: int) -> bool:
        """检查移动是否合法"""
        return self.engine.is_valid_move(x, y)
    
    def calculate_score(self) -> Tuple[int, int]:
        """计算双方得分"""
        return self.engine.calculate_territory()
    
    def is_game_over(self) -> bool:
        """检查游戏是否结束"""
        return self.engine.is_game_over()
    
    def reset(self):
        """重置游戏"""
        self.engine.reset()
        self.history.clear()
        self.board_history.clear()
        self.current_move_index = -1
        self._save_state()
    
    def load_from_moves(self, moves: List[Tuple[int, int, str]]):
        """从棋步列表加载游戏"""
        self.reset()
        
        for x, y, color_str in moves:
            color = StoneColor.BLACK if color_str == 'black' else StoneColor.WHITE
            self.engine.current_player = color
            self.make_move(x, y)
    
    def export_moves(self) -> List[Tuple[int, int, str]]:
        """导出棋步列表"""
        moves = []
        for move in self.get_move_history():
            moves.append((move.x, move.y, move.color.value))
        return moves
    
    def _save_state(self):
        """保存当前棋盘状态"""
        self.board_history.append(self.engine.board.copy())
    
    def _restore_state(self, index: int):
        """恢复到指定索引的状态"""
        if 0 <= index < len(self.board_history):
            self.engine.board = self.board_history[index].copy()
            
            # 重新计算当前玩家
            if index == 0:
                self.engine.current_player = StoneColor.BLACK
            else:
                # 根据历史记录确定当前玩家
                last_move = self.history[index - 1]
                self.engine.current_player = last_move.color.opponent