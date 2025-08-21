# models/board.py
"""
棋盘数据模型 - 管理棋盘状态
"""
from typing import List, Set, Tuple, Optional
from models.stone import Stone, StoneColor
import copy

class Board:
    """棋盘类"""
    def __init__(self, size: int = 19):
        self.size = size
        self._grid = [[StoneColor.EMPTY for _ in range(size)] for _ in range(size)]
        
    def get_stone(self, x: int, y: int) -> StoneColor:
        """获取指定位置的棋子颜色"""
        if self._is_valid_position(x, y):
            return self._grid[y][x]
        return StoneColor.EMPTY
    
    def place_stone(self, x: int, y: int, color: StoneColor) -> bool:
        """在指定位置放置棋子"""
        if not self._is_valid_position(x, y):
            return False
        if self._grid[y][x] != StoneColor.EMPTY:
            return False
        self._grid[y][x] = color
        return True
    
    def remove_stone(self, x: int, y: int):
        """移除指定位置的棋子"""
        if self._is_valid_position(x, y):
            self._grid[y][x] = StoneColor.EMPTY
    
    def is_empty(self, x: int, y: int) -> bool:
        """检查指定位置是否为空"""
        return self.get_stone(x, y) == StoneColor.EMPTY
    
    def get_neighbors(self, x: int, y: int) -> List[Tuple[int, int]]:
        """获取指定位置的邻居坐标"""
        neighbors = []
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx, ny = x + dx, y + dy
            if self._is_valid_position(nx, ny):
                neighbors.append((nx, ny))
        return neighbors
    
    def get_group(self, x: int, y: int) -> Set[Tuple[int, int]]:
        """获取指定位置棋子所属的整个棋组"""
        color = self.get_stone(x, y)
        if color == StoneColor.EMPTY:
            return set()
        
        group = set()
        stack = [(x, y)]
        
        while stack:
            cx, cy = stack.pop()
            if (cx, cy) in group:
                continue
            if self.get_stone(cx, cy) == color:
                group.add((cx, cy))
                for nx, ny in self.get_neighbors(cx, cy):
                    if (nx, ny) not in group and self.get_stone(nx, ny) == color:
                        stack.append((nx, ny))
        
        return group
    
    def get_liberties(self, x: int, y: int) -> Set[Tuple[int, int]]:
        """获取指定位置棋组的气"""
        group = self.get_group(x, y)
        liberties = set()
        
        for gx, gy in group:
            for nx, ny in self.get_neighbors(gx, gy):
                if self.is_empty(nx, ny):
                    liberties.add((nx, ny))
        
        return liberties
    
    def has_liberties(self, x: int, y: int) -> bool:
        """检查指定位置的棋组是否有气"""
        return len(self.get_liberties(x, y)) > 0
    
    def copy(self):
        """创建棋盘的深拷贝"""
        new_board = Board(self.size)
        new_board._grid = copy.deepcopy(self._grid)
        return new_board
    
    def clear(self):
        """清空棋盘"""
        self._grid = [[StoneColor.EMPTY for _ in range(self.size)] for _ in range(self.size)]
    
    def get_all_stones(self) -> List[Stone]:
        """获取棋盘上所有的棋子"""
        stones = []
        for y in range(self.size):
            for x in range(self.size):
                if self._grid[y][x] != StoneColor.EMPTY:
                    stones.append(Stone(x, y, self._grid[y][x]))
        return stones
    
    def count_stones(self, color: StoneColor) -> int:
        """统计指定颜色的棋子数量"""
        count = 0
        for row in self._grid:
            count += row.count(color)
        return count
    
    def _is_valid_position(self, x: int, y: int) -> bool:
        """检查坐标是否在棋盘范围内"""
        return 0 <= x < self.size and 0 <= y < self.size
    
    def __eq__(self, other):
        """比较两个棋盘是否相同"""
        if not isinstance(other, Board):
            return False
        return self._grid == other._grid
    
    def __repr__(self):
        """字符串表示"""
        return f"Board(size={self.size}, stones={self.count_stones(StoneColor.BLACK) + self.count_stones(StoneColor.WHITE)})"