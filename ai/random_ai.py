"""
随机AI - 随机选择合法移动
"""
import random
from typing import Tuple, Optional
from ai.ai_interface import AIInterface
from models.board import Board

class RandomAI(AIInterface):
    """随机AI实现"""
    
    def get_move(self, board: Board, valid_moves: list) -> Optional[Tuple[int, int]]:
        """随机选择一个合法移动"""
        if not valid_moves:
            return None
        return random.choice(valid_moves)
    
    def get_name(self) -> str:
        """获取AI名称"""
        return "Random AI"