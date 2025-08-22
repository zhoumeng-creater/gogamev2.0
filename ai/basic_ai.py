"""
基础AI - 基于简单策略选择移动
"""
from typing import Tuple, Optional, List
from ai.ai_interface import AIInterface
from models.board import Board
from models.stone import StoneColor
import random

class BasicAI(AIInterface):
    """基础AI实现"""
    
    def get_move(self, board: Board, valid_moves: list) -> Optional[Tuple[int, int]]:
        """基于气的数量选择移动"""
        if not valid_moves:
            return None
        
        # 评估每个可能的移动
        move_scores = []
        
        for x, y in valid_moves:
            score = self._evaluate_move(board, x, y)
            move_scores.append((score, x, y))
        
        # 按分数排序
        move_scores.sort(reverse=True)
        
        # 选择最高分的移动（如果有多个相同分数，随机选择）
        best_score = move_scores[0][0]
        best_moves = [(x, y) for score, x, y in move_scores if score == best_score]
        
        return random.choice(best_moves)
    
    def _evaluate_move(self, board: Board, x: int, y: int) -> float:
        """评估一个移动的分数"""
        score = 0.0
        
        # 创建临时棋盘
        temp_board = board.copy()
        temp_board.place_stone(x, y, self.color)
        
        # 1. 计算这步棋后的气数
        liberties = len(temp_board.get_liberties(x, y))
        score += liberties * 10
        
        # 2. 检查是否能吃子
        opponent = self.color.opponent
        for nx, ny in temp_board.get_neighbors(x, y):
            if temp_board.get_stone(nx, ny) == opponent:
                if not temp_board.has_liberties(nx, ny):
                    # 可以吃子，增加分数
                    captured_group = temp_board.get_group(nx, ny)
                    score += len(captured_group) * 20
        
        # 3. 检查是否能连接友军
        friendly_neighbors = 0
        for nx, ny in temp_board.get_neighbors(x, y):
            if temp_board.get_stone(nx, ny) == self.color:
                friendly_neighbors += 1
        score += friendly_neighbors * 5
        
        # 4. 边角策略（开局时优先占角和边）
        total_stones = board.count_stones(StoneColor.BLACK) + board.count_stones(StoneColor.WHITE)
        if total_stones < 20:  # 开局阶段
            # 角点加分
            if (x, y) in [(3, 3), (3, board.size-4), (board.size-4, 3), (board.size-4, board.size-4)]:
                score += 15
            # 边线加分
            elif x == 3 or x == board.size-4 or y == 3 or y == board.size-4:
                score += 8
        
        return score
    
    def get_name(self) -> str:
        """获取AI名称"""
        return "Basic AI"