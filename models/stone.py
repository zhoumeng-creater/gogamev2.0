"""
棋子模型 - 表示围棋中的一个棋子
"""
from enum import Enum
from typing import Tuple

class StoneColor(Enum):
    """棋子颜色枚举"""
    BLACK = 'black'
    WHITE = 'white'
    EMPTY = ''
    
    @property
    def opponent(self):
        """获取对手颜色"""
        if self == StoneColor.BLACK:
            return StoneColor.WHITE
        elif self == StoneColor.WHITE:
            return StoneColor.BLACK
        return StoneColor.EMPTY

class Stone:
    """棋子类"""
    def __init__(self, x: int, y: int, color: StoneColor):
        self.x = x
        self.y = y
        self.color = color
        
    @property
    def position(self) -> Tuple[int, int]:
        """获取棋子位置"""
        return (self.x, self.y)
    
    def __repr__(self):
        return f"Stone({self.x}, {self.y}, {self.color.value})"
    
    def __eq__(self, other):
        if not isinstance(other, Stone):
            return False
        return self.x == other.x and self.y == other.y and self.color == other.color
    
    def __hash__(self):
        return hash((self.x, self.y, self.color))