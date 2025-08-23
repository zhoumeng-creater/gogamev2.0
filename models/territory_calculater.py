"""
领地计算器 - 高级的围棋领地和死活判断算法
"""
from typing import Set, Tuple, Dict, List, Optional
from enum import Enum
from models.board import Board
from models.stone import StoneColor
import logging

logger = logging.getLogger(__name__)

class TerritoryStatus(Enum):
    """领地状态枚举"""
    BLACK = "black"
    WHITE = "white"
    NEUTRAL = "neutral"
    DAME = "dame"  # 单官

class GroupStatus(Enum):
    """棋组状态枚举"""
    ALIVE = "alive"
    DEAD = "dead"
    UNSETTLED = "unsettled"  # 未确定

class TerritoryCalculator:
    """领地计算器"""
    
    def __init__(self, board: Board):
        """
        初始化领地计算器
        
        Args:
            board: 棋盘对象
        """
        self.board = board
        self.territory_map: Dict[Tuple[int, int], TerritoryStatus] = {}
        self.group_status: Dict[Tuple[int, int], GroupStatus] = {}
        self.dead_stones: Set[Tuple[int, int]] = set()
    
    def calculate_territory(self, mark_dead_stones: Optional[Set[Tuple[int, int]]] = None) -> Tuple[int, int]:
        """
        计算双方领地
        
        Args:
            mark_dead_stones: 手动标记的死子集合
            
        Returns:
            (黑方领地, 白方领地)
        """
        # 如果提供了死子，使用它们
        if mark_dead_stones:
            self.dead_stones = mark_dead_stones
        else:
            # 自动判断死活
            self._analyze_life_and_death()
        
        # 计算领地
        self._calculate_territory_map()
        
        # 统计分数
        black_score = 0
        white_score = 0
        
        # 计算活子
        for y in range(self.board.size):
            for x in range(self.board.size):
                pos = (x, y)
                stone = self.board.get_stone(x, y)
                
                if stone == StoneColor.BLACK and pos not in self.dead_stones:
                    black_score += 1
                elif stone == StoneColor.WHITE and pos not in self.dead_stones:
                    white_score += 1
        
        # 计算空点领地
        for pos, status in self.territory_map.items():
            if status == TerritoryStatus.BLACK:
                black_score += 1
            elif status == TerritoryStatus.WHITE:
                white_score += 1
        
        # 加上吃掉的死子
        for x, y in self.dead_stones:
            stone = self.board.get_stone(x, y)
            if stone == StoneColor.BLACK:
                white_score += 2  # 死子算对方2目（本身1目+占的位置1目）
            elif stone == StoneColor.WHITE:
                black_score += 2
        
        return black_score, white_score
    
    def _analyze_life_and_death(self):
        """
        分析棋组的死活状态
        使用简化的Benson算法
        """
        # 获取所有棋组
        analyzed_groups = set()
        
        for y in range(self.board.size):
            for x in range(self.board.size):
                if (x, y) in analyzed_groups:
                    continue
                
                stone = self.board.get_stone(x, y)
                if stone != StoneColor.EMPTY:
                    group = self.board.get_group(x, y)
                    if group:
                        analyzed_groups.update(group)
                        
                        # 判断棋组状态
                        status = self._evaluate_group_status(group, stone)
                        
                        # 标记死子
                        if status == GroupStatus.DEAD:
                            self.dead_stones.update(group)
                        
                        # 记录状态
                        for pos in group:
                            self.group_status[pos] = status
    
    def _evaluate_group_status(self, group: Set[Tuple[int, int]], color: StoneColor) -> GroupStatus:
        """
        评估棋组的死活状态
        
        Args:
            group: 棋组坐标集合
            color: 棋组颜色
            
        Returns:
            棋组状态
        """
        # 获取棋组的所有气
        liberties = set()
        for x, y in group:
            for nx, ny in self.board.get_neighbors(x, y):
                if self.board.is_empty(nx, ny):
                    liberties.add((nx, ny))
        
        # 基本判断
        liberty_count = len(liberties)
        
        if liberty_count == 0:
            return GroupStatus.DEAD
        elif liberty_count == 1:
            # 一口气，需要进一步判断
            return self._check_one_liberty_group(group, liberties.pop(), color)
        elif liberty_count >= 2:
            # 检查是否能形成两个真眼
            eye_count = self._count_potential_eyes(group, liberties, color)
            if eye_count >= 2:
                return GroupStatus.ALIVE
            elif eye_count == 1:
                return GroupStatus.UNSETTLED
            else:
                # 没有眼位，但有多口气
                return GroupStatus.UNSETTLED
        
        return GroupStatus.UNSETTLED
    
    def _check_one_liberty_group(self, group: Set[Tuple[int, int]], 
                                 liberty: Tuple[int, int], 
                                 color: StoneColor) -> GroupStatus:
        """
        检查只有一口气的棋组
        
        Args:
            group: 棋组
            liberty: 唯一的气
            color: 棋组颜色
            
        Returns:
            棋组状态
        """
        # 检查这个气是否能形成真眼
        if self._is_true_eye(liberty[0], liberty[1], color):
            # 如果是真眼，还需要另一个眼才能活
            # 这里简化处理，认为是未确定状态
            return GroupStatus.UNSETTLED
        else:
            # 假眼或非眼位，可能死棋
            return GroupStatus.DEAD
    
    def _count_potential_eyes(self, group: Set[Tuple[int, int]], 
                              liberties: Set[Tuple[int, int]], 
                              color: StoneColor) -> int:
        """
        计算潜在的眼位数量
        
        Args:
            group: 棋组
            liberties: 气的集合
            color: 棋组颜色
            
        Returns:
            潜在眼位数量
        """
        eye_count = 0
        
        for lx, ly in liberties:
            if self._is_potential_eye(lx, ly, color, group):
                eye_count += 1
        
        return eye_count
    
    def _is_true_eye(self, x: int, y: int, color: StoneColor) -> bool:
        """
        判断是否为真眼
        
        Args:
            x, y: 坐标
            color: 期望的颜色
            
        Returns:
            是否为真眼
        """
        if not self.board.is_empty(x, y):
            return False
        
        # 检查四个方向
        for nx, ny in self.board.get_neighbors(x, y):
            neighbor_stone = self.board.get_stone(nx, ny)
            if neighbor_stone != color:
                return False
        
        # 检查对角（至少3个角是己方或边界）
        diagonal_count = 0
        diagonal_friendly = 0
        
        for dx, dy in [(-1, -1), (-1, 1), (1, -1), (1, 1)]:
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.board.size and 0 <= ny < self.board.size:
                diagonal_count += 1
                if self.board.get_stone(nx, ny) == color:
                    diagonal_friendly += 1
            else:
                # 边界算作友好
                diagonal_friendly += 1
                diagonal_count += 1
        
        # 在角上需要所有对角都是己方，在边上需要至少3/4
        if diagonal_count == 4:
            return diagonal_friendly >= 3
        else:
            return diagonal_friendly == diagonal_count
    
    def _is_potential_eye(self, x: int, y: int, color: StoneColor, 
                         group: Set[Tuple[int, int]]) -> bool:
        """
        判断是否为潜在眼位
        
        Args:
            x, y: 坐标
            color: 棋组颜色
            group: 棋组
            
        Returns:
            是否为潜在眼位
        """
        if not self.board.is_empty(x, y):
            return False
        
        # 检查周围是否大部分是己方棋子
        friendly_neighbors = 0
        total_neighbors = 0
        
        for nx, ny in self.board.get_neighbors(x, y):
            total_neighbors += 1
            if (nx, ny) in group or self.board.get_stone(nx, ny) == color:
                friendly_neighbors += 1
        
        # 至少3/4的邻居是己方
        return friendly_neighbors >= (total_neighbors * 3 // 4)
    
    def _calculate_territory_map(self):
        """计算领地归属图"""
        self.territory_map.clear()
        
        # 对每个空点进行归属判断
        for y in range(self.board.size):
            for x in range(self.board.size):
                if self.board.is_empty(x, y):
                    owner = self._determine_territory_owner(x, y)
                    if owner != TerritoryStatus.NEUTRAL:
                        self.territory_map[(x, y)] = owner
    
    def _determine_territory_owner(self, x: int, y: int) -> TerritoryStatus:
        """
        判断空点的领地归属
        
        Args:
            x, y: 坐标
            
        Returns:
            领地归属
        """
        # 使用洪水填充找到相连的空点区域
        visited = set()
        to_visit = [(x, y)]
        area = set()
        adjacent_colors = set()
        
        while to_visit:
            cx, cy = to_visit.pop()
            if (cx, cy) in visited:
                continue
            
            visited.add((cx, cy))
            
            if self.board.is_empty(cx, cy):
                area.add((cx, cy))
                # 继续搜索相邻空点
                for nx, ny in self.board.get_neighbors(cx, cy):
                    if (nx, ny) not in visited:
                        to_visit.append((nx, ny))
            else:
                # 记录接触到的棋子颜色（排除死子）
                if (cx, cy) not in self.dead_stones:
                    adjacent_colors.add(self.board.get_stone(cx, cy))
        
        # 根据接触的颜色判断归属
        if len(adjacent_colors) == 1:
            color = adjacent_colors.pop()
            if color == StoneColor.BLACK:
                return TerritoryStatus.BLACK
            elif color == StoneColor.WHITE:
                return TerritoryStatus.WHITE
        elif len(adjacent_colors) == 0:
            # 没有接触任何活子
            return TerritoryStatus.NEUTRAL
        else:
            # 接触多种颜色，是单官
            return TerritoryStatus.DAME
        
        return TerritoryStatus.NEUTRAL
    
    def get_territory_map(self) -> Dict[Tuple[int, int], TerritoryStatus]:
        """
        获取领地图
        
        Returns:
            领地归属字典
        """
        return self.territory_map.copy()
    
    def get_dead_stones(self) -> Set[Tuple[int, int]]:
        """
        获取死子集合
        
        Returns:
            死子坐标集合
        """
        return self.dead_stones.copy()
    
    def mark_group_dead(self, x: int, y: int):
        """
        手动标记棋组为死子
        
        Args:
            x, y: 棋组中任意一子的坐标
        """
        group = self.board.get_group(x, y)
        if group:
            self.dead_stones.update(group)
            for pos in group:
                self.group_status[pos] = GroupStatus.DEAD
    
    def mark_group_alive(self, x: int, y: int):
        """
        手动标记棋组为活子
        
        Args:
            x, y: 棋组中任意一子的坐标
        """
        group = self.board.get_group(x, y)
        if group:
            self.dead_stones.difference_update(group)
            for pos in group:
                self.group_status[pos] = GroupStatus.ALIVE
    
    def toggle_group_status(self, x: int, y: int):
        """
        切换棋组的死活状态
        
        Args:
            x, y: 棋组中任意一子的坐标
        """
        if (x, y) in self.dead_stones:
            self.mark_group_alive(x, y)
        else:
            self.mark_group_dead(x, y)