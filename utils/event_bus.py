"""
事件总线系统 - 用于解耦组件间的通信
"""
from typing import Dict, List, Callable, Any
from enum import Enum
import weakref
import logging

logger = logging.getLogger(__name__)

class GameEvent(Enum):
    """游戏事件枚举"""
    # 游戏流程事件
    GAME_STARTED = "game_started"
    GAME_ENDED = "game_ended"
    GAME_RESET = "game_reset"
    
    # 移动事件
    MOVE_MADE = "move_made"
    MOVE_UNDONE = "move_undone"
    MOVE_REDONE = "move_redone"
    INVALID_MOVE = "invalid_move"
    
    # 棋子事件
    STONE_PLACED = "stone_placed"
    STONE_CAPTURED = "stone_captured"
    STONE_REMOVED = "stone_removed"
    
    # AI事件
    AI_THINKING_START = "ai_thinking_start"
    AI_THINKING_END = "ai_thinking_end"
    AI_LEVEL_CHANGED = "ai_level_changed"
    AI_TOGGLED = "ai_toggled"
    
    # UI事件
    BOARD_SIZE_CHANGED = "board_size_changed"
    THEME_CHANGED = "theme_changed"
    LANGUAGE_CHANGED = "language_changed"
    
    # 文件事件
    GAME_SAVED = "game_saved"
    GAME_LOADED = "game_loaded"
    
    # 状态更新事件
    PLAYER_CHANGED = "player_changed"
    SCORE_UPDATED = "score_updated"
    TERRITORY_CALCULATED = "territory_calculated"

class EventBus:
    """事件总线类"""
    
    def __init__(self):
        # 使用弱引用存储监听器，避免内存泄漏
        self._listeners: Dict[str, List[weakref.ref]] = {}
        self._event_queue = []
        self._processing = False
    
    def on(self, event: GameEvent, callback: Callable, owner: Any = None) -> None:
        """
        注册事件监听器
        
        Args:
            event: 事件类型
            callback: 回调函数
            owner: 回调函数的所有者（用于弱引用）
        """
        event_name = event.value if isinstance(event, GameEvent) else str(event)
        
        if event_name not in self._listeners:
            self._listeners[event_name] = []
        
        # 如果提供了owner，创建弱引用方法
        if owner:
            callback_ref = weakref.WeakMethod(callback)
        else:
            # 对于普通函数，创建弱引用
            callback_ref = weakref.ref(callback)
        
        self._listeners[event_name].append(callback_ref)
        logger.debug(f"Registered listener for event: {event_name}")
    
    def off(self, event: GameEvent, callback: Callable) -> None:
        """
        移除事件监听器
        
        Args:
            event: 事件类型
            callback: 要移除的回调函数
        """
        event_name = event.value if isinstance(event, GameEvent) else str(event)
        
        if event_name in self._listeners:
            # 移除已失效的引用和匹配的回调
            self._listeners[event_name] = [
                ref for ref in self._listeners[event_name]
                if ref() is not None and ref() != callback
            ]
    
    def emit(self, event: GameEvent, data: Any = None) -> None:
        """
        触发事件
        
        Args:
            event: 事件类型
            data: 事件数据
        """
        event_name = event.value if isinstance(event, GameEvent) else str(event)
        
        # 添加到事件队列
        self._event_queue.append((event_name, data))
        
        # 如果不在处理中，开始处理队列
        if not self._processing:
            self._process_queue()
    
    def emit_immediate(self, event: GameEvent, data: Any = None) -> None:
        """
        立即触发事件（跳过队列）
        
        Args:
            event: 事件类型
            data: 事件数据
        """
        event_name = event.value if isinstance(event, GameEvent) else str(event)
        self._dispatch_event(event_name, data)
    
    def _process_queue(self) -> None:
        """处理事件队列"""
        self._processing = True
        
        while self._event_queue:
            event_name, data = self._event_queue.pop(0)
            self._dispatch_event(event_name, data)
        
        self._processing = False
    
    def _dispatch_event(self, event_name: str, data: Any) -> None:
        """
        分发事件到监听器
        
        Args:
            event_name: 事件名称
            data: 事件数据
        """
        if event_name not in self._listeners:
            return
        
        # 清理已失效的弱引用并调用有效的回调
        valid_refs = []
        for callback_ref in self._listeners[event_name]:
            callback = callback_ref()
            if callback is not None:
                try:
                    callback(data)
                    valid_refs.append(callback_ref)
                except Exception as e:
                    logger.error(f"Error in event callback for {event_name}: {e}")
        
        # 更新监听器列表，移除失效的引用
        self._listeners[event_name] = valid_refs
        
        logger.debug(f"Dispatched event: {event_name} with data: {data}")
    
    def clear(self, event: GameEvent = None) -> None:
        """
        清除事件监听器
        
        Args:
            event: 要清除的事件类型，如果为None则清除所有
        """
        if event:
            event_name = event.value if isinstance(event, GameEvent) else str(event)
            if event_name in self._listeners:
                del self._listeners[event_name]
        else:
            self._listeners.clear()
        
        self._event_queue.clear()
    
    def has_listeners(self, event: GameEvent) -> bool:
        """
        检查事件是否有监听器
        
        Args:
            event: 事件类型
            
        Returns:
            是否有监听器
        """
        event_name = event.value if isinstance(event, GameEvent) else str(event)
        
        if event_name not in self._listeners:
            return False
        
        # 检查是否有有效的监听器
        return any(ref() is not None for ref in self._listeners[event_name])

# 全局事件总线实例
event_bus = EventBus()

# 事件数据类
class MoveEventData:
    """移动事件数据"""
    def __init__(self, x: int, y: int, color: str, captured: List = None):
        self.x = x
        self.y = y
        self.color = color
        self.captured = captured or []

class ScoreEventData:
    """分数事件数据"""
    def __init__(self, black_score: int, white_score: int, 
                 black_territory: int = 0, white_territory: int = 0):
        self.black_score = black_score
        self.white_score = white_score
        self.black_territory = black_territory
        self.white_territory = white_territory

class GameStateEventData:
    """游戏状态事件数据"""
    def __init__(self, board_size: int, current_player: str, move_count: int):
        self.board_size = board_size
        self.current_player = current_player
        self.move_count = move_count