"""
高级AI - 使用更复杂的策略和评估
"""
from typing import Tuple, Optional, Set
from .ai_interface import AIInterface
from models.board import Board
from models.stone import StoneColor
import random

class AdvancedAI(AIInterface):
    """高级AI实现"""
    
    def get_move(self, board: Board, valid_moves: list) -> Optional[Tuple[int, int]]:
        """使用高级策略选择移动"""
        if not valid_moves:
            return None
        
        # 评估每个可能的移动
        move_evaluations = []
        
        for x, y in valid_moves:
            evaluation = self._comprehensive_evaluate(board, x, y)
            move_evaluations.append((evaluation, x, y))
        
        # 按评估分数排序
        move_evaluations.sort(reverse=True)
        
        # 选择最佳移动（考虑一些随机性避免过于可预测）
        if len(move_evaluations) > 1 and random.random() < 0.1:
            # 10%概率选择次优解
            return move_evaluations[1][1], move_evaluations[1][2]
        
        return move_evaluations[0][1], move_evaluations[0][2]
    
    def _comprehensive_evaluate(self, board: Board, x: int, y: int) -> float:
        """综合评估一个移动"""
        score = 0.0
        
        # 创建临时棋盘
        temp_board = board.copy()
        temp_board.place_stone(x, y, self.color)
        
        # 1. 基础评估
        score += self._basic_evaluation(temp_board, x, y)
        
        # 2. 战略位置评估
        score += self._strategic_evaluation(board, x, y)
        
        # 3. 局势评估
        score += self._positional_evaluation(temp_board, x, y)
        
        # 4. 威胁和防守评估
        score += self._threat_evaluation(board, x, y)
        
        return score
    
    def _basic_evaluation(self, board: Board, x: int, y: int) -> float:
        """基础评估：气、吃子、连接"""
        score = 0.0
        
        # 气的数量
        liberties = len(board.get_liberties(x, y))
        score += liberties * 8
        
        # 检查吃子
        opponent = self.color.opponent
        for nx, ny in board.get_neighbors(x, y):
            if board.get_stone(nx, ny) == opponent:
                if not board.has_liberties(nx, ny):
                    captured_group = board.get_group(nx, ny)
                    score += len(captured_group) * 25
        
        # 连接友军
        friendly_groups = set()
        for nx, ny in board.get_neighbors(x, y):
            if board.get_stone(nx, ny) == self.color:
                friendly_groups.add(frozenset(board.get_group(nx, ny)))
        
        if len(friendly_groups) > 1:
            # 连接多个棋组，非常有价值
            score += len(friendly_groups) * 15
        elif len(friendly_groups) == 1:
            score += 8
        
        return score
    
    def _strategic_evaluation(self, board: Board, x: int, y: int) -> float:
        """战略位置评估"""
        score = 0.0
        board_size = board.size
        
        # 游戏阶段判断
        total_stones = board.count_stones(StoneColor.BLACK) + board.count_stones(StoneColor.WHITE)
        game_phase = "opening" if total_stones < 30 else "middle" if total_stones < 100 else "endgame"
        
        if game_phase == "opening":
            # 开局阶段：重视角和边
            corner_points = [(3, 3), (3, board_size-4), (board_size-4, 3), (board_size-4, board_size-4)]
            star_points = self._get_star_points(board_size)
            
            if (x, y) in corner_points:
                score += 20
            elif (x, y) in star_points:
                score += 15
            elif 2 <= x <= 4 or board_size-5 <= x <= board_size-3:
                if 2 <= y <= 4 or board_size-5 <= y <= board_size-3:
                    score += 12
        
        elif game_phase == "middle":
            # 中盘阶段：重视中央控制和领地扩张
            center = board_size // 2
            distance_to_center = abs(x - center) + abs(y - center)
            score += (board_size - distance_to_center) * 0.5
        
        else:  # endgame
            # 终局阶段：重视实地和收官
            score += self._evaluate_territory_potential(board, x, y)
        
        return score
    
    def _positional_evaluation(self, board: Board, x: int, y: int) -> float:
        """局势评估：评估对整体局势的影响"""
        score = 0.0
        
        # 评估对领地的影响
        influence_score = self._calculate_influence(board, x, y)
        score += influence_score * 3
        
        # 评估眼位潜力
        eye_potential = self._evaluate_eye_potential(board, x, y)
        score += eye_potential * 10
        
        return score
    
    def _threat_evaluation(self, board: Board, x: int, y: int) -> float:
        """威胁和防守评估"""
        score = 0.0
        opponent = self.color.opponent
        
        # 检查是否需要防守（对方棋组只有一口气）
        for nx, ny in board.get_neighbors(x, y):
            if board.get_stone(nx, ny) == opponent:
                opponent_liberties = len(board.get_liberties(nx, ny))
                if opponent_liberties == 1:
                    # 对方危险，这步可能是关键防守
                    opponent_group_size = len(board.get_group(nx, ny))
                    score += opponent_group_size * 15
        
        # 检查是否可以创造威胁
        temp_board = board.copy()
        temp_board.place_stone(x, y, self.color)
        
        for nx, ny in temp_board.get_neighbors(x, y):
            if temp_board.get_stone(nx, ny) == opponent:
                liberties_after = len(temp_board.get_liberties(nx, ny))
                if liberties_after == 1:
                    # 使对方棋组只剩一口气
                    threat_group_size = len(temp_board.get_group(nx, ny))
                    score += threat_group_size * 10
        
        return score
    
    def _calculate_influence(self, board: Board, x: int, y: int) -> float:
        """计算一个点的势力值"""
        influence = 0.0
        search_radius = 4
        
        for dy in range(-search_radius, search_radius + 1):
            for dx in range(-search_radius, search_radius + 1):
                nx, ny = x + dx, y + dy
                if 0 <= nx < board.size and 0 <= ny < board.size:
                    distance = max(abs(dx), abs(dy))
                    if distance > 0:
                        stone = board.get_stone(nx, ny)
                        if stone == self.color:
                            influence += 1.0 / distance
                        elif stone == self.color.opponent:
                            influence -= 1.0 / distance
        
        return influence
    
    def _evaluate_eye_potential(self, board: Board, x: int, y: int) -> float:
        """评估眼位潜力"""
        if not board.is_empty(x, y):
            return 0.0
        
        # 检查周围是否都是友方棋子
        friendly_neighbors = 0
        for nx, ny in board.get_neighbors(x, y):
            if board.get_stone(nx, ny) == self.color:
                friendly_neighbors += 1
        
        # 如果被友方棋子包围，可能形成眼
        if friendly_neighbors >= 3:
            return friendly_neighbors * 2
        
        return 0.0
    
    def _evaluate_territory_potential(self, board: Board, x: int, y: int) -> float:
        """评估领地潜力"""
        # 简化的领地评估
        empty_neighbors = 0
        for nx, ny in board.get_neighbors(x, y):
            if board.is_empty(nx, ny):
                empty_neighbors += 1
        
        return empty_neighbors * 2
    
    def _get_star_points(self, board_size: int) -> Set[Tuple[int, int]]:
        """获取星位点"""
        if board_size == 19:
            return {(3, 3), (3, 9), (3, 15), (9, 3), (9, 9), (9, 15), (15, 3), (15, 9), (15, 15)}
        elif board_size == 13:
            return {(3, 3), (3, 9), (9, 3), (9, 9), (6, 6)}
        elif board_size == 9:
            return {(2, 2), (2, 6), (6, 2), (6, 6), (4, 4)}
        return set()
    
    def get_name(self) -> str:
        """获取AI名称"""
        return "Advanced AI"