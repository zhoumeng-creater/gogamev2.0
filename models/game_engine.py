# models/game_engine.py
"""
游戏规则引擎 - 实现围棋的核心规则
"""
from typing import List, Set, Tuple, Optional
from models.board import Board
from models.stone import Stone, StoneColor
import config

class GameEngine:
    """游戏规则引擎"""
    
    def __init__(self, board_size: int = 19):
        self.board = Board(board_size)
        self.current_player = StoneColor.BLACK
        self.ko_point = None  # 打劫点
        self.captured_stones = {StoneColor.BLACK: 0, StoneColor.WHITE: 0}
        
    def is_valid_move(self, x: int, y: int, color: Optional[StoneColor] = None) -> bool:
        """检查移动是否合法"""
        if color is None:
            color = self.current_player
            
        # 检查位置是否为空
        if not self.board.is_empty(x, y):
            return False
        
        # 检查是否为打劫点
        if config.ENABLE_KO_RULE and self.ko_point == (x, y):
            return False
        
        # 临时放置棋子
        temp_board = self.board.copy()
        temp_board.place_stone(x, y, color)
        
        # 检查是否会吃掉对方的棋子
        captures = self._get_captures(temp_board, x, y, color)
        
        # 如果能吃子，则合法
        if captures:
            return True
        
        # 检查自杀规则
        if config.ENABLE_SUICIDE_RULE:
            # 检查放置后是否有气
            if not temp_board.has_liberties(x, y):
                return False
        
        return True
    
    def make_move(self, x: int, y: int) -> Tuple[bool, List[Stone]]:
        """执行一步棋，返回是否成功和被吃掉的棋子"""
        if not self.is_valid_move(x, y):
            return False, []
        
        # 放置棋子
        self.board.place_stone(x, y, self.current_player)
        
        # 捕获对方棋子
        captured = self._capture_stones(x, y)
        
        # 更新打劫点
        self._update_ko_point(x, y, captured)
        
        # 切换玩家
        self.switch_player()
        
        return True, captured
    
    def _get_captures(self, board: Board, x: int, y: int, color: StoneColor) -> List[Tuple[int, int]]:
        """获取会被吃掉的棋子坐标"""
        captures = []
        opponent = color.opponent
        
        for nx, ny in board.get_neighbors(x, y):
            if board.get_stone(nx, ny) == opponent:
                if not board.has_liberties(nx, ny):
                    group = board.get_group(nx, ny)
                    captures.extend(group)
        
        return captures
    
    def _capture_stones(self, x: int, y: int) -> List[Stone]:
        """捕获棋子并从棋盘上移除"""
        captured = []
        opponent = self.current_player.opponent
        
        for nx, ny in self.board.get_neighbors(x, y):
            if self.board.get_stone(nx, ny) == opponent:
                if not self.board.has_liberties(nx, ny):
                    group = self.board.get_group(nx, ny)
                    for gx, gy in group:
                        captured.append(Stone(gx, gy, opponent))
                        self.board.remove_stone(gx, gy)
                    self.captured_stones[self.current_player] += len(group)
        
        return captured
    
    def _update_ko_point(self, x: int, y: int, captured: List[Stone]):
        """更新打劫点"""
        self.ko_point = None
        
        # 如果只吃了一个子，且自己的棋组只有一个子，可能形成打劫
        if len(captured) == 1 and len(self.board.get_group(x, y)) == 1:
            captured_stone = captured[0]
            # 检查是否会形成打劫局面
            temp_board = self.board.copy()
            temp_board.place_stone(captured_stone.x, captured_stone.y, captured_stone.color)
            
            # 如果对方立即回吃也只能吃一个子，则形成打劫
            potential_captures = self._get_captures(temp_board, captured_stone.x, captured_stone.y, captured_stone.color)
            if len(potential_captures) == 1 and potential_captures[0] == (x, y):
                self.ko_point = (captured_stone.x, captured_stone.y)
    
    def switch_player(self):
        """切换当前玩家"""
        self.current_player = self.current_player.opponent
    
    def calculate_territory(self) -> Tuple[int, int]:
        """计算双方领地（简单版本）"""
        black_territory = self.board.count_stones(StoneColor.BLACK)
        white_territory = self.board.count_stones(StoneColor.WHITE)
        
        # 计算空点的归属
        for y in range(self.board.size):
            for x in range(self.board.size):
                if self.board.is_empty(x, y):
                    owner = self._get_territory_owner(x, y)
                    if owner == StoneColor.BLACK:
                        black_territory += 1
                    elif owner == StoneColor.WHITE:
                        white_territory += 1
        
        return black_territory, white_territory
    
    def _get_territory_owner(self, x: int, y: int) -> Optional[StoneColor]:
        """判断空点的归属"""
        visited = set()
        adjacent_colors = set()
        
        def explore(cx: int, cy: int):
            if (cx, cy) in visited:
                return
            visited.add((cx, cy))
            
            for nx, ny in self.board.get_neighbors(cx, cy):
                stone = self.board.get_stone(nx, ny)
                if stone == StoneColor.EMPTY:
                    explore(nx, ny)
                else:
                    adjacent_colors.add(stone)
        
        explore(x, y)
        
        # 如果只接触一种颜色的棋子，则属于该颜色
        if len(adjacent_colors) == 1:
            return adjacent_colors.pop()
        return None
    
    def is_game_over(self) -> bool:
        """检查游戏是否结束（棋盘填满）"""
        for y in range(self.board.size):
            for x in range(self.board.size):
                if self.board.is_empty(x, y) and self.is_valid_move(x, y):
                    return False
        return True
    
    def reset(self):
        """重置游戏"""
        self.board.clear()
        self.current_player = StoneColor.BLACK
        self.ko_point = None
        self.captured_stones = {StoneColor.BLACK: 0, StoneColor.WHITE: 0}