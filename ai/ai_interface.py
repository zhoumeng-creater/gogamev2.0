"""
AI接口定义 - 所有AI实现的基类
"""
from abc import ABC, abstractmethod
from typing import Tuple, Optional
from models.board import Board
from models.stone import StoneColor

class AIInterface(ABC):
    """AI玩家抽象基类"""
    
    def __init__(self, color: StoneColor, level: str = "basic"):
        self.color = color
        self.level = level
    
    @abstractmethod
    def get_move(self, board: Board, valid_moves: list) -> Optional[Tuple[int, int]]:
        """
        获取AI的下一步移动
        
        Args:
            board: 当前棋盘状态
            valid_moves: 所有合法移动的列表
            
        Returns:
            返回选择的移动坐标(x, y)，如果没有合法移动则返回None
        """
        pass
    
    @abstractmethod
    def get_name(self) -> str:
        """获取AI的名称"""
        pass
    
    def evaluate_board(self, board: Board) -> float:
        """
        评估棋盘局势
        
        Returns:
            返回评分，正数对黑棋有利，负数对白棋有利
        """
        black_stones = board.count_stones(StoneColor.BLACK)
        white_stones = board.count_stones(StoneColor.WHITE)
        
        if self.color == StoneColor.BLACK:
            return black_stones - white_stones
        else:
            return white_stones - black_stones