"""
动画系统 - 提供流畅的UI动画效果
"""
import tkinter as tk
from typing import Callable, Optional, Tuple, List
import math
import time
import logging

logger = logging.getLogger(__name__)

class EasingFunctions:
    """缓动函数集合"""
    
    @staticmethod
    def linear(t: float) -> float:
        """线性缓动"""
        return t
    
    @staticmethod
    def ease_in_quad(t: float) -> float:
        """二次缓入"""
        return t * t
    
    @staticmethod
    def ease_out_quad(t: float) -> float:
        """二次缓出"""
        return t * (2 - t)
    
    @staticmethod
    def ease_in_out_quad(t: float) -> float:
        """二次缓入缓出"""
        if t < 0.5:
            return 2 * t * t
        return -1 + (4 - 2 * t) * t
    
    @staticmethod
    def ease_in_cubic(t: float) -> float:
        """三次缓入"""
        return t * t * t
    
    @staticmethod
    def ease_out_cubic(t: float) -> float:
        """三次缓出"""
        return (t - 1) ** 3 + 1
    
    @staticmethod
    def ease_in_out_cubic(t: float) -> float:
        """三次缓入缓出"""
        if t < 0.5:
            return 4 * t * t * t
        return (t - 1) * (2 * t - 2) ** 2 + 1
    
    @staticmethod
    def ease_out_bounce(t: float) -> float:
        """弹跳缓出"""
        if t < 1 / 2.75:
            return 7.5625 * t * t
        elif t < 2 / 2.75:
            t -= 1.5 / 2.75
            return 7.5625 * t * t + 0.75
        elif t < 2.5 / 2.75:
            t -= 2.25 / 2.75
            return 7.5625 * t * t + 0.9375
        else:
            t -= 2.625 / 2.75
            return 7.5625 * t * t + 0.984375
    
    @staticmethod
    def ease_out_elastic(t: float) -> float:
        """弹性缓出"""
        if t == 0 or t == 1:
            return t
        p = 0.3
        return math.pow(2, -10 * t) * math.sin((t - p / 4) * (2 * math.pi) / p) + 1

class Animation:
    """单个动画对象"""
    
    def __init__(self, canvas: tk.Canvas, item_id: int, 
                 property_name: str, start_value: float, end_value: float,
                 duration: int, easing: Callable[[float], float] = None,
                 on_complete: Optional[Callable] = None):
        """
        初始化动画
        
        Args:
            canvas: 画布对象
            item_id: 画布项ID
            property_name: 要动画的属性名
            start_value: 起始值
            end_value: 结束值
            duration: 持续时间（毫秒）
            easing: 缓动函数
            on_complete: 完成回调
        """
        self.canvas = canvas
        self.item_id = item_id
        self.property_name = property_name
        self.start_value = start_value
        self.end_value = end_value
        self.duration = duration
        self.easing = easing or EasingFunctions.ease_out_quad
        self.on_complete = on_complete
        
        self.start_time = None
        self.is_running = False
        self.is_cancelled = False
    
    def start(self):
        """开始动画"""
        if not self.is_running:
            self.is_running = True
            self.is_cancelled = False
            self.start_time = time.time() * 1000  # 转换为毫秒
            self._update()
    
    def _update(self):
        """更新动画帧"""
        if self.is_cancelled or not self.is_running:
            return
        
        current_time = time.time() * 1000
        elapsed = current_time - self.start_time
        progress = min(elapsed / self.duration, 1.0)
        
        # 应用缓动函数
        eased_progress = self.easing(progress)
        
        # 计算当前值
        current_value = self.start_value + (self.end_value - self.start_value) * eased_progress
        
        # 更新画布项属性
        self._apply_value(current_value)
        
        if progress < 1.0:
            # 继续动画
            self.canvas.after(16, self._update)  # 约60fps
        else:
            # 动画完成
            self.is_running = False
            if self.on_complete:
                self.on_complete()
    
    def _apply_value(self, value: float):
        """应用属性值"""
        # 这里需要根据不同的属性类型处理
        # 简化处理，可以扩展
        pass
    
    def cancel(self):
        """取消动画"""
        self.is_cancelled = True
        self.is_running = False

class AnimationManager:
    """动画管理器"""
    
    def __init__(self, canvas: tk.Canvas):
        """
        初始化动画管理器
        
        Args:
            canvas: 画布对象
        """
        self.canvas = canvas
        self.animations: List[Animation] = []
        self.enabled = True
    
    def fade_in(self, item_id: int, duration: int = 300, 
                on_complete: Optional[Callable] = None):
        """
        淡入动画
        
        Args:
            item_id: 画布项ID
            duration: 持续时间
            on_complete: 完成回调
        """
        if not self.enabled:
            if on_complete:
                on_complete()
            return
        
        # 设置初始透明度
        self.canvas.itemconfig(item_id, state='hidden')
        
        def update_opacity(step):
            if step <= 10:
                # 渐显
                if step == 10:
                    self.canvas.itemconfig(item_id, state='normal')
                else:
                    # 使用stipple模拟透明度
                    stipples = ['gray12', 'gray25', 'gray50', 'gray75', '']
                    stipple_index = min(step // 2, len(stipples) - 1)
                    self.canvas.itemconfig(item_id, state='normal', 
                                         stipple=stipples[stipple_index])
                
                self.canvas.after(duration // 10, lambda: update_opacity(step + 1))
            else:
                self.canvas.itemconfig(item_id, stipple='')
                if on_complete:
                    on_complete()
        
        update_opacity(0)
    
    def fade_out(self, item_id: int, duration: int = 300,
                 on_complete: Optional[Callable] = None):
        """
        淡出动画
        
        Args:
            item_id: 画布项ID
            duration: 持续时间
            on_complete: 完成回调
        """
        if not self.enabled:
            self.canvas.itemconfig(item_id, state='hidden')
            if on_complete:
                on_complete()
            return
        
        def update_opacity(step):
            if step <= 10:
                # 渐隐
                stipples = ['', 'gray75', 'gray50', 'gray25', 'gray12']
                stipple_index = min(step // 2, len(stipples) - 1)
                
                if step == 10:
                    self.canvas.itemconfig(item_id, state='hidden')
                else:
                    self.canvas.itemconfig(item_id, stipple=stipples[stipple_index])
                
                self.canvas.after(duration // 10, lambda: update_opacity(step + 1))
            else:
                if on_complete:
                    on_complete()
        
        update_opacity(0)
    
    def scale(self, item_id: int, from_scale: float, to_scale: float,
              duration: int = 300, easing: Optional[Callable] = None,
              on_complete: Optional[Callable] = None):
        """
        缩放动画
        
        Args:
            item_id: 画布项ID
            from_scale: 起始缩放
            to_scale: 目标缩放
            duration: 持续时间
            easing: 缓动函数
            on_complete: 完成回调
        """
        if not self.enabled:
            if on_complete:
                on_complete()
            return
        
        # 获取项的中心点
        coords = self.canvas.coords(item_id)
        if len(coords) >= 4:
            center_x = (coords[0] + coords[2]) / 2
            center_y = (coords[1] + coords[3]) / 2
        else:
            center_x = center_y = 0
        
        easing = easing or EasingFunctions.ease_out_cubic
        steps = duration // 16  # 约60fps
        
        def update_scale(step):
            if step <= steps:
                progress = step / steps
                eased = easing(progress)
                current_scale = from_scale + (to_scale - from_scale) * eased
                
                # 缩放
                self.canvas.scale(item_id, center_x, center_y, 
                                current_scale / from_scale, 
                                current_scale / from_scale)
                from_scale_new = current_scale
                
                self.canvas.after(16, lambda: update_scale(step + 1))
            else:
                if on_complete:
                    on_complete()
        
        update_scale(0)
    
    def move_to(self, item_id: int, target_x: float, target_y: float,
                duration: int = 300, easing: Optional[Callable] = None,
                on_complete: Optional[Callable] = None):
        """
        移动动画
        
        Args:
            item_id: 画布项ID
            target_x: 目标X坐标
            target_y: 目标Y坐标
            duration: 持续时间
            easing: 缓动函数
            on_complete: 完成回调
        """
        if not self.enabled:
            coords = self.canvas.coords(item_id)
            if len(coords) >= 2:
                dx = target_x - coords[0]
                dy = target_y - coords[1]
                self.canvas.move(item_id, dx, dy)
            if on_complete:
                on_complete()
            return
        
        # 获取当前位置
        coords = self.canvas.coords(item_id)
        if len(coords) < 2:
            if on_complete:
                on_complete()
            return
        
        start_x, start_y = coords[0], coords[1]
        easing = easing or EasingFunctions.ease_in_out_cubic
        steps = duration // 16
        
        def update_position(step):
            if step <= steps:
                progress = step / steps
                eased = easing(progress)
                
                current_x = start_x + (target_x - start_x) * eased
                current_y = start_y + (target_y - start_y) * eased
                
                # 计算增量移动
                current_coords = self.canvas.coords(item_id)
                if len(current_coords) >= 2:
                    dx = current_x - current_coords[0]
                    dy = current_y - current_coords[1]
                    self.canvas.move(item_id, dx, dy)
                
                self.canvas.after(16, lambda: update_position(step + 1))
            else:
                if on_complete:
                    on_complete()
        
        update_position(0)
    
    def bounce_in(self, item_id: int, duration: int = 500,
                  on_complete: Optional[Callable] = None):
        """
        弹跳进入动画
        
        Args:
            item_id: 画布项ID
            duration: 持续时间
            on_complete: 完成回调
        """
        # 组合缩放和淡入
        self.canvas.itemconfig(item_id, state='hidden')
        
        def show_and_scale():
            self.canvas.itemconfig(item_id, state='normal')
            self.scale(item_id, 0.3, 1.0, duration, 
                      EasingFunctions.ease_out_bounce, on_complete)
        
        self.canvas.after(50, show_and_scale)
    
    def pulse(self, item_id: int, scale: float = 1.2, duration: int = 300,
              on_complete: Optional[Callable] = None):
        """
        脉冲动画
        
        Args:
            item_id: 画布项ID
            scale: 脉冲缩放比例
            duration: 持续时间
            on_complete: 完成回调
        """
        def scale_back():
            self.scale(item_id, scale, 1.0, duration // 2,
                      EasingFunctions.ease_in_quad, on_complete)
        
        self.scale(item_id, 1.0, scale, duration // 2,
                  EasingFunctions.ease_out_quad, scale_back)
    
    def shake(self, item_id: int, intensity: float = 5, duration: int = 300,
              on_complete: Optional[Callable] = None):
        """
        震动动画
        
        Args:
            item_id: 画布项ID
            intensity: 震动强度
            duration: 持续时间
            on_complete: 完成回调
        """
        if not self.enabled:
            if on_complete:
                on_complete()
            return
        
        coords = self.canvas.coords(item_id)
        if len(coords) < 2:
            if on_complete:
                on_complete()
            return
        
        original_x = coords[0]
        shakes = 6
        shake_duration = duration // shakes
        
        def do_shake(count):
            if count < shakes:
                # 随机偏移
                offset = intensity * (1 if count % 2 == 0 else -1)
                offset *= (1 - count / shakes)  # 逐渐减弱
                
                current_coords = self.canvas.coords(item_id)
                if len(current_coords) >= 2:
                    dx = original_x + offset - current_coords[0]
                    self.canvas.move(item_id, dx, 0)
                
                self.canvas.after(shake_duration, lambda: do_shake(count + 1))
            else:
                # 恢复原位
                current_coords = self.canvas.coords(item_id)
                if len(current_coords) >= 2:
                    dx = original_x - current_coords[0]
                    self.canvas.move(item_id, dx, 0)
                
                if on_complete:
                    on_complete()
        
        do_shake(0)
    
    def set_enabled(self, enabled: bool):
        """
        设置动画启用状态
        
        Args:
            enabled: 是否启用
        """
        self.enabled = enabled
    
    def cancel_all(self):
        """取消所有动画"""
        for animation in self.animations:
            animation.cancel()
        self.animations.clear()