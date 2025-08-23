"""
AI控制器 - 管理AI玩家和AI相关功能
"""
import logging
import threading
import time
from typing import Optional, Tuple, Dict
from models import GameState, StoneColor
from ai import RandomAI, BasicAI, AdvancedAI, AIInterface
from utils.event_bus import event_bus, GameEvent
from controllers.move_controller import MoveController

logger = logging.getLogger(__name__)

class AIController:
    """AI控制器类"""
    
    def __init__(self, game_state: GameState, move_controller: MoveController):
        """
        初始化AI控制器
        
        Args:
            game_state: 游戏状态对象
            move_controller: 移动控制器
        """
        self.game_state = game_state
        self.move_controller = move_controller
        
        # AI实例
        self.ai_players: Dict[StoneColor, Optional[AIInterface]] = {
            StoneColor.BLACK: None,
            StoneColor.WHITE: None
        }
        
        # AI配置
        self.ai_level = 'basic'
        self.ai_thinking = False
        self.ai_thread = None
        
        # AI思考时间设置（毫秒）
        self.thinking_time = {
            'random': 200,
            'basic': 500,
            'advanced': 1000
        }
        
        # 注册事件监听
        self._register_events()
    
    def _register_events(self):
        """注册事件监听器"""
        event_bus.on(GameEvent.PLAYER_CHANGED, self._on_player_changed, self)
        event_bus.on(GameEvent.AI_LEVEL_CHANGED, self._on_ai_level_changed, self)
    
    def _on_player_changed(self, data):
        """处理玩家切换事件"""
        if not self.ai_thinking:
            self.check_ai_move()
    
    def _on_ai_level_changed(self, data):
        """处理AI难度改变事件"""
        if 'level' in data:
            self.set_ai_level(data['level'])
    
    def set_ai_enabled(self, color: StoneColor, enabled: bool):
        """
        设置AI启用状态
        
        Args:
            color: 棋子颜色
            enabled: 是否启用
        """
        if enabled:
            if self.ai_players[color] is None:
                self.ai_players[color] = self._create_ai(color)
                logger.info(f"AI enabled for {color.value}")
        else:
            self.ai_players[color] = None
            logger.info(f"AI disabled for {color.value}")
        
        # 触发AI切换事件
        event_bus.emit(GameEvent.AI_TOGGLED, {
            "color": color.value,
            "enabled": enabled
        })
        
        # 检查是否需要AI移动
        if enabled:
            self.check_ai_move()
    
    def set_ai_level(self, level: str):
        """
        设置AI难度
        
        Args:
            level: 难度级别 ('random', 'basic', 'advanced')
        """
        if level not in ['random', 'basic', 'advanced']:
            logger.warning(f"Invalid AI level: {level}")
            return
        
        self.ai_level = level
        
        # 重新创建所有启用的AI
        for color, ai in self.ai_players.items():
            if ai is not None:
                self.ai_players[color] = self._create_ai(color)
        
        logger.info(f"AI level set to: {level}")
    
    def _create_ai(self, color: StoneColor) -> AIInterface:
        """
        创建AI实例
        
        Args:
            color: 棋子颜色
            
        Returns:
            AI实例
        """
        if self.ai_level == 'random':
            return RandomAI(color, self.ai_level)
        elif self.ai_level == 'basic':
            return BasicAI(color, self.ai_level)
        elif self.ai_level == 'advanced':
            return AdvancedAI(color, self.ai_level)
        else:
            return BasicAI(color, 'basic')
    
    def check_ai_move(self):
        """检查是否需要AI移动"""
        if self.ai_thinking:
            return
        
        current_player = self.game_state.get_current_player()
        ai = self.ai_players.get(current_player)
        
        if ai is not None:
            self.ai_thinking = True
            event_bus.emit(GameEvent.AI_THINKING_START, {"color": current_player.value})
            
            # 在新线程中执行AI思考
            self.ai_thread = threading.Thread(
                target=self._ai_think_and_move,
                args=(ai, current_player)
            )
            self.ai_thread.daemon = True
            self.ai_thread.start()
    
    def _ai_think_and_move(self, ai: AIInterface, color: StoneColor):
        """
        AI思考并执行移动（在独立线程中运行）
        
        Args:
            ai: AI实例
            color: 棋子颜色
        """
        try:
            # 获取思考时间
            think_time = self.thinking_time.get(self.ai_level, 500) / 1000.0
            start_time = time.time()
            
            # 获取所有合法移动
            valid_moves = self.move_controller.get_valid_moves()
            
            if valid_moves:
                # AI选择移动
                move = ai.get_move(self.game_state.get_current_board(), valid_moves)
                
                # 确保最小思考时间
                elapsed = time.time() - start_time
                if elapsed < think_time:
                    time.sleep(think_time - elapsed)
                
                if move:
                    x, y = move
                    # 在主线程中执行移动
                    self._execute_ai_move(x, y)
                else:
                    # AI选择虚手
                    self._execute_ai_pass()
            else:
                # 没有合法移动，虚手
                time.sleep(think_time)
                self._execute_ai_pass()
            
        except Exception as e:
            logger.error(f"Error in AI thinking: {e}")
        finally:
            self.ai_thinking = False
            event_bus.emit(GameEvent.AI_THINKING_END, {"color": color.value})
    
    def _execute_ai_move(self, x: int, y: int):
        """
        执行AI移动（需要在主线程中调用）
        
        Args:
            x: 横坐标
            y: 纵坐标
        """
        # 这里应该通过事件或回调在主线程中执行
        # 为了简化，直接调用移动控制器
        success, captured = self.move_controller.make_move(x, y)
        if success:
            logger.info(f"AI moved to ({x}, {y})")
    
    def _execute_ai_pass(self):
        """执行AI虚手"""
        self.move_controller.pass_move()
        logger.info("AI passed")
    
    def get_ai_hint(self) -> Optional[Tuple[int, int]]:
        """
        获取AI建议的下一步
        
        Returns:
            建议的坐标或None
        """
        current_player = self.game_state.get_current_player()
        
        # 创建临时AI来获取建议
        temp_ai = self._create_ai(current_player)
        valid_moves = self.move_controller.get_valid_moves()
        
        if valid_moves:
            move = temp_ai.get_move(self.game_state.get_current_board(), valid_moves)
            return move
        
        return None
    
    def analyze_position(self) -> Dict:
        """
        分析当前局面
        
        Returns:
            分析结果字典
        """
        # 创建高级AI进行分析
        analyzer = AdvancedAI(self.game_state.get_current_player(), 'advanced')
        
        # 获取所有合法移动的评分
        valid_moves = self.move_controller.get_valid_moves()
        move_evaluations = []
        
        for x, y in valid_moves:
            # 使用AI的评估函数
            score = analyzer._comprehensive_evaluate(
                self.game_state.get_current_board(), x, y
            )
            move_evaluations.append({
                "x": x,
                "y": y,
                "score": score
            })
        
        # 排序找出最佳移动
        move_evaluations.sort(key=lambda m: m['score'], reverse=True)
        
        # 计算局势评估
        black_score, white_score = self.game_state.calculate_score()
        
        return {
            "best_moves": move_evaluations[:5],  # 前5个最佳移动
            "black_score": black_score,
            "white_score": white_score,
            "current_player": self.game_state.get_current_player().value,
            "total_moves": len(self.game_state.history),
            "advantage": "black" if black_score > white_score else "white" if white_score > black_score else "even"
        }
    
    def is_ai_enabled(self, color: StoneColor) -> bool:
        """
        检查指定颜色是否启用了AI
        
        Args:
            color: 棋子颜色
            
        Returns:
            是否启用
        """
        return self.ai_players.get(color) is not None
    
    def stop_ai_thinking(self):
        """停止AI思考（用于快速退出）"""
        self.ai_thinking = False
        if self.ai_thread and self.ai_thread.is_alive():
            # 等待线程结束（最多1秒）
            self.ai_thread.join(timeout=1.0)