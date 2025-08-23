"""
移动控制器 - 处理所有落子相关的逻辑
"""
import logging
from typing import Optional, Tuple, List
from models import GameState, StoneColor
from utils.event_bus import event_bus, GameEvent, MoveEventData
from utils.sound_manager import sound_manager
from utils.i18n import i18n

logger = logging.getLogger(__name__)

class MoveController:
    """移动控制器类"""
    
    def __init__(self, game_state: GameState):
        """
        初始化移动控制器
        
        Args:
            game_state: 游戏状态对象
        """
        self.game_state = game_state
        self.last_move = None
        self.move_history = []
        
    def validate_move(self, x: int, y: int) -> Tuple[bool, Optional[str]]:
        """
        验证移动是否合法
        
        Args:
            x: 横坐标
            y: 纵坐标
            
        Returns:
            (是否合法, 错误消息)
        """
        # 检查坐标是否在棋盘范围内
        if not (0 <= x < self.game_state.engine.board.size and 
                0 <= y < self.game_state.engine.board.size):
            return False, i18n.get('messages.invalid_position')
        
        # 使用游戏引擎验证
        if not self.game_state.is_valid_move(x, y):
            # 检查具体的非法原因
            if not self.game_state.engine.board.is_empty(x, y):
                return False, i18n.get('messages.position_occupied')
            elif self.game_state.engine.ko_point == (x, y):
                return False, i18n.get('messages.ko_rule')
            else:
                return False, i18n.get('messages.suicide')
        
        return True, None
    
    def make_move(self, x: int, y: int) -> Tuple[bool, List]:
        """
        执行一步棋
        
        Args:
            x: 横坐标
            y: 纵坐标
            
        Returns:
            (是否成功, 被吃掉的棋子列表)
        """
        # 验证移动
        valid, error_msg = self.validate_move(x, y)
        if not valid:
            logger.warning(f"Invalid move at ({x}, {y}): {error_msg}")
            event_bus.emit(GameEvent.INVALID_MOVE, {"x": x, "y": y, "message": error_msg})
            return False, []
        
        # 获取当前玩家颜色
        current_color = self.game_state.get_current_player()
        color_str = 'black' if current_color == StoneColor.BLACK else 'white'
        
        # 执行移动
        success, captured = self.game_state.make_move(x, y)
        
        if success:
            # 记录最后一步
            self.last_move = (x, y, color_str)
            
            # 创建移动事件数据
            move_data = MoveEventData(x, y, color_str, captured)
            
            # 触发事件
            event_bus.emit(GameEvent.MOVE_MADE, move_data)
            event_bus.emit(GameEvent.STONE_PLACED, {"x": x, "y": y, "color": color_str})
            
            # 如果有吃子，触发吃子事件
            if captured:
                for stone in captured:
                    event_bus.emit(GameEvent.STONE_CAPTURED, {
                        "x": stone.x, 
                        "y": stone.y, 
                        "color": stone.color.value
                    })
                sound_manager.play('capture')
            else:
                sound_manager.play('place_stone')
            
            # 触发玩家切换事件
            new_player = self.game_state.get_current_player()
            event_bus.emit(GameEvent.PLAYER_CHANGED, {
                "player": 'black' if new_player == StoneColor.BLACK else 'white'
            })
            
            logger.info(f"Move made at ({x}, {y}) by {color_str}")
            
        return success, captured
    
    def undo_move(self) -> bool:
        """
        悔棋
        
        Returns:
            是否成功
        """
        if not self.game_state.can_undo():
            logger.info("Cannot undo: no moves to undo")
            return False
        
        # 执行悔棋
        success = self.game_state.undo()
        
        if success:
            # 触发悔棋事件
            event_bus.emit(GameEvent.MOVE_UNDONE, None)
            
            # 触发玩家切换事件
            current_player = self.game_state.get_current_player()
            event_bus.emit(GameEvent.PLAYER_CHANGED, {
                "player": 'black' if current_player == StoneColor.BLACK else 'white'
            })
            
            # 播放音效
            sound_manager.play('undo')
            
            logger.info("Move undone successfully")
        
        return success
    
    def redo_move(self) -> bool:
        """
        重做
        
        Returns:
            是否成功
        """
        if not self.game_state.can_redo():
            logger.info("Cannot redo: no moves to redo")
            return False
        
        # 执行重做
        success = self.game_state.redo()
        
        if success:
            # 触发重做事件
            event_bus.emit(GameEvent.MOVE_REDONE, None)
            
            # 触发玩家切换事件
            current_player = self.game_state.get_current_player()
            event_bus.emit(GameEvent.PLAYER_CHANGED, {
                "player": 'black' if current_player == StoneColor.BLACK else 'white'
            })
            
            # 播放音效
            sound_manager.play('redo')
            
            logger.info("Move redone successfully")
        
        return success
    
    def pass_move(self) -> None:
        """虚手（跳过）"""
        # 记录虚手
        current_color = self.game_state.get_current_player()
        color_str = 'black' if current_color == StoneColor.BLACK else 'white'
        
        # 添加到历史记录（虚手用坐标-1, -1表示）
        self.game_state.history.append((-1, -1, color_str))
        
        # 切换玩家
        self.game_state.engine.switch_player()
        
        # 触发事件
        event_bus.emit(GameEvent.MOVE_MADE, MoveEventData(-1, -1, color_str, []))
        
        new_player = self.game_state.get_current_player()
        event_bus.emit(GameEvent.PLAYER_CHANGED, {
            "player": 'black' if new_player == StoneColor.BLACK else 'white'
        })
        
        # 播放音效
        sound_manager.play('pass')
        
        logger.info(f"{color_str} passed")
    
    def get_valid_moves(self) -> List[Tuple[int, int]]:
        """
        获取所有合法的落子位置
        
        Returns:
            合法位置列表
        """
        valid_moves = []
        board_size = self.game_state.engine.board.size
        
        for y in range(board_size):
            for x in range(board_size):
                if self.game_state.is_valid_move(x, y):
                    valid_moves.append((x, y))
        
        return valid_moves
    
    def get_last_move(self) -> Optional[Tuple[int, int, str]]:
        """
        获取最后一步棋
        
        Returns:
            (x, y, color) 或 None
        """
        return self.last_move
    
    def suggest_move(self) -> Optional[Tuple[int, int]]:
        """
        获取建议的下一步（用于提示功能）
        
        Returns:
            建议的坐标或None
        """
        valid_moves = self.get_valid_moves()
        if not valid_moves:
            return None
        
        # 简单的启发式：优先选择棋盘中心区域
        board_size = self.game_state.engine.board.size
        center = board_size // 2
        
        # 按距离中心的远近排序
        def distance_to_center(pos):
            x, y = pos
            return abs(x - center) + abs(y - center)
        
        valid_moves.sort(key=distance_to_center)
        
        # 返回最接近中心的合法位置
        return valid_moves[0] if valid_moves else None
    
    def check_consecutive_passes(self) -> bool:
        """
        检查是否连续虚手（游戏结束条件之一）
        
        Returns:
            是否连续虚手
        """
        if len(self.game_state.history) < 2:
            return False
        
        # 检查最后两步是否都是虚手
        last_two = self.game_state.history[-2:]
        return all(move.x == -1 and move.y == -1 for move in last_two)
    
    def is_game_over(self) -> bool:
        """
        检查游戏是否结束
        
        Returns:
            是否结束
        """
        # 检查是否连续虚手
        if self.check_consecutive_passes():
            return True
        
        # 检查是否还有合法移动
        return len(self.get_valid_moves()) == 0