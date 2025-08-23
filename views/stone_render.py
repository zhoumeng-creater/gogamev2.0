"""
棋子渲染器 - 提供多种棋子样式和渲染效果
"""
import tkinter as tk
from typing import Tuple, Optional, Dict, List
from enum import Enum
import math
import config

class StoneStyle(Enum):
    """棋子样式枚举"""
    FLAT = "flat"           # 纯色平面
    GRADIENT = "gradient"   # 渐变效果
    REALISTIC = "realistic" # 真实感（带阴影和高光）
    MINIMAL = "minimal"     # 极简风格

class StoneRenderer:
    """棋子渲染器"""
    
    def __init__(self, canvas: tk.Canvas):
        """
        初始化渲染器
        
        Args:
            canvas: 画布对象
        """
        self.canvas = canvas
        self.style = StoneStyle.REALISTIC
        self.shadow_enabled = True
        self.highlight_enabled = True
        self.stone_cache: Dict[str, int] = {}  # 缓存已创建的棋子
        
        # 颜色配置
        self.colors = {
            'black': {
                'main': '#000000',
                'shadow': '#666666',
                'highlight': '#333333',
                'gradient_start': '#1a1a1a',
                'gradient_end': '#000000'
            },
            'white': {
                'main': '#FFFFFF',
                'shadow': '#CCCCCC',
                'highlight': '#FFFFFF',
                'gradient_start': '#FFFFFF',
                'gradient_end': '#E0E0E0'
            }
        }
    
    def render_stone(self, x: int, y: int, color: str, cell_size: int, 
                    style: Optional[StoneStyle] = None) -> int:
        """
        渲染棋子
        
        Args:
            x: 棋盘X坐标
            y: 棋盘Y坐标
            color: 棋子颜色 ('black' 或 'white')
            cell_size: 格子大小
            style: 棋子样式（None则使用默认）
            
        Returns:
            画布项ID
        """
        style = style or self.style
        
        # 计算像素坐标
        center_x = x * cell_size + cell_size // 2
        center_y = y * cell_size + cell_size // 2
        radius = cell_size // 2 - 2
        
        # 根据样式渲染
        if style == StoneStyle.FLAT:
            return self._render_flat_stone(center_x, center_y, radius, color, x, y)
        elif style == StoneStyle.GRADIENT:
            return self._render_gradient_stone(center_x, center_y, radius, color, x, y)
        elif style == StoneStyle.REALISTIC:
            return self._render_realistic_stone(center_x, center_y, radius, color, x, y)
        elif style == StoneStyle.MINIMAL:
            return self._render_minimal_stone(center_x, center_y, radius, color, x, y)
        else:
            return self._render_flat_stone(center_x, center_y, radius, color, x, y)
    
    def _render_flat_stone(self, cx: int, cy: int, radius: int, 
                           color: str, board_x: int, board_y: int) -> int:
        """渲染纯色平面棋子"""
        tag = f"stone_{board_x}_{board_y}"
        
        # 主体
        stone_id = self.canvas.create_oval(
            cx - radius, cy - radius,
            cx + radius, cy + radius,
            fill=self.colors[color]['main'],
            outline=self.colors['black' if color == 'white' else 'white']['main'],
            width=1,
            tags=("stone", tag)
        )
        
        return stone_id
    
    def _render_gradient_stone(self, cx: int, cy: int, radius: int,
                               color: str, board_x: int, board_y: int) -> int:
        """渲染渐变效果棋子"""
        tag = f"stone_{board_x}_{board_y}"
        items = []
        
        # 创建多层圆形模拟渐变
        layers = 5
        for i in range(layers):
            layer_radius = radius * (layers - i) / layers
            
            # 计算渐变色
            if color == 'black':
                gray_value = int(20 + i * 10)
                fill_color = f"#{gray_value:02x}{gray_value:02x}{gray_value:02x}"
            else:
                gray_value = int(255 - i * 15)
                fill_color = f"#{gray_value:02x}{gray_value:02x}{gray_value:02x}"
            
            item = self.canvas.create_oval(
                cx - layer_radius, cy - layer_radius,
                cx + layer_radius, cy + layer_radius,
                fill=fill_color,
                outline='',
                tags=("stone", tag, f"layer_{i}")
            )
            items.append(item)
        
        # 添加边框
        border = self.canvas.create_oval(
            cx - radius, cy - radius,
            cx + radius, cy + radius,
            fill='',
            outline='#333333' if color == 'black' else '#CCCCCC',
            width=1,
            tags=("stone", tag, "border")
        )
        items.append(border)
        
        return items[0]  # 返回主要的ID
    
    def _render_realistic_stone(self, cx: int, cy: int, radius: int,
                                color: str, board_x: int, board_y: int) -> int:
        """渲染真实感棋子（带阴影和高光）"""
        tag = f"stone_{board_x}_{board_y}"
        items = []
        
        # 阴影
        if self.shadow_enabled:
            shadow_offset = 2
            shadow = self.canvas.create_oval(
                cx - radius + shadow_offset, 
                cy - radius + shadow_offset,
                cx + radius + shadow_offset, 
                cy + radius + shadow_offset,
                fill='#00000030',  # 半透明黑色
                outline='',
                stipple='gray50',
                tags=("stone", tag, "shadow")
            )
            items.append(shadow)
        
        # 主体
        main_color = self.colors[color]['main']
        stone = self.canvas.create_oval(
            cx - radius, cy - radius,
            cx + radius, cy + radius,
            fill=main_color,
            outline='',
            tags=("stone", tag, "main")
        )
        items.append(stone)
        
        # 内部渐变效果
        for i in range(3):
            inner_radius = radius * (0.9 - i * 0.15)
            offset = -radius * 0.15  # 偏移创建3D效果
            
            if color == 'black':
                gray_value = int(30 + i * 20)
                fill_color = f"#{gray_value:02x}{gray_value:02x}{gray_value:02x}"
            else:
                gray_value = int(255 - i * 10)
                fill_color = f"#{gray_value:02x}{gray_value:02x}{gray_value:02x}"
            
            inner = self.canvas.create_oval(
                cx - inner_radius + offset, 
                cy - inner_radius + offset,
                cx + inner_radius + offset, 
                cy + inner_radius + offset,
                fill=fill_color,
                outline='',
                stipple='gray75' if i > 0 else '',
                tags=("stone", tag, f"inner_{i}")
            )
            items.append(inner)
        
        # 高光
        if self.highlight_enabled:
            highlight_radius = radius * 0.3
            highlight_offset = -radius * 0.3
            
            highlight_color = '#FFFFFF' if color == 'black' else '#FFFFCC'
            highlight = self.canvas.create_oval(
                cx - highlight_radius + highlight_offset,
                cy - highlight_radius + highlight_offset,
                cx + highlight_radius + highlight_offset,
                cy + highlight_radius + highlight_offset,
                fill=highlight_color,
                outline='',
                stipple='gray50',
                tags=("stone", tag, "highlight")
            )
            items.append(highlight)
        
        # 边框
        border_color = '#1a1a1a' if color == 'black' else '#CCCCCC'
        border = self.canvas.create_oval(
            cx - radius, cy - radius,
            cx + radius, cy + radius,
            fill='',
            outline=border_color,
            width=1,
            tags=("stone", tag, "border")
        )
        items.append(border)
        
        return stone  # 返回主体ID
    
    def _render_minimal_stone(self, cx: int, cy: int, radius: int,
                              color: str, board_x: int, board_y: int) -> int:
        """渲染极简风格棋子"""
        tag = f"stone_{board_x}_{board_y}"
        
        # 简单的圆形，细边框
        stone_id = self.canvas.create_oval(
            cx - radius, cy - radius,
            cx + radius, cy + radius,
            fill=self.colors[color]['main'],
            outline='#666666',
            width=0.5,
            tags=("stone", tag)
        )
        
        return stone_id
    
    def render_preview_stone(self, x: int, y: int, color: str, 
                            cell_size: int, alpha: float = 0.5) -> int:
        """
        渲染预览棋子（半透明）
        
        Args:
            x: 棋盘X坐标
            y: 棋盘Y坐标
            color: 棋子颜色
            cell_size: 格子大小
            alpha: 透明度 (0-1)
            
        Returns:
            画布项ID
        """
        center_x = x * cell_size + cell_size // 2
        center_y = y * cell_size + cell_size // 2
        radius = cell_size // 2 - 2
        
        # 使用stipple模拟透明度
        stipple_patterns = ['gray12', 'gray25', 'gray50', 'gray75', '']
        stipple_index = int((1 - alpha) * (len(stipple_patterns) - 1))
        stipple = stipple_patterns[stipple_index]
        
        preview_id = self.canvas.create_oval(
            center_x - radius, center_y - radius,
            center_x + radius, center_y + radius,
            fill=self.colors[color]['main'],
            outline=self.colors[color]['highlight'],
            width=2,
            stipple=stipple,
            tags=("preview", "stone_preview")
        )
        
        return preview_id
    
    def render_marked_stone(self, x: int, y: int, color: str, 
                           cell_size: int, mark_type: str = "triangle") -> int:
        """
        渲染带标记的棋子
        
        Args:
            x: 棋盘X坐标
            y: 棋盘Y坐标
            color: 棋子颜色
            cell_size: 格子大小
            mark_type: 标记类型 ('triangle', 'square', 'circle', 'cross')
            
        Returns:
            画布项ID
        """
        # 先渲染普通棋子
        stone_id = self.render_stone(x, y, color, cell_size)
        
        # 添加标记
        center_x = x * cell_size + cell_size // 2
        center_y = y * cell_size + cell_size // 2
        mark_size = cell_size // 4
        mark_color = 'white' if color == 'black' else 'black'
        
        if mark_type == "triangle":
            # 三角形标记
            points = [
                center_x, center_y - mark_size,
                center_x - mark_size, center_y + mark_size,
                center_x + mark_size, center_y + mark_size
            ]
            self.canvas.create_polygon(
                points,
                fill='',
                outline=mark_color,
                width=2,
                tags=("mark", f"mark_{x}_{y}")
            )
        elif mark_type == "square":
            # 方形标记
            self.canvas.create_rectangle(
                center_x - mark_size, center_y - mark_size,
                center_x + mark_size, center_y + mark_size,
                fill='',
                outline=mark_color,
                width=2,
                tags=("mark", f"mark_{x}_{y}")
            )
        elif mark_type == "circle":
            # 圆形标记
            self.canvas.create_oval(
                center_x - mark_size, center_y - mark_size,
                center_x + mark_size, center_y + mark_size,
                fill='',
                outline=mark_color,
                width=2,
                tags=("mark", f"mark_{x}_{y}")
            )
        elif mark_type == "cross":
            # 十字标记
            self.canvas.create_line(
                center_x - mark_size, center_y,
                center_x + mark_size, center_y,
                fill=mark_color,
                width=2,
                tags=("mark", f"mark_{x}_{y}")
            )
            self.canvas.create_line(
                center_x, center_y - mark_size,
                center_x, center_y + mark_size,
                fill=mark_color,
                width=2,
                tags=("mark", f"mark_{x}_{y}")
            )
        
        return stone_id
    
    def set_style(self, style: StoneStyle):
        """
        设置棋子样式
        
        Args:
            style: 棋子样式
        """
        self.style = style
    
    def set_shadow_enabled(self, enabled: bool):
        """设置是否启用阴影"""
        self.shadow_enabled = enabled
    
    def set_highlight_enabled(self, enabled: bool):
        """设置是否启用高光"""
        self.highlight_enabled = enabled
    
    def clear_cache(self):
        """清除缓存"""
        self.stone_cache.clear()
    
    def remove_stone(self, x: int, y: int):
        """
        移除棋子
        
        Args:
            x: 棋盘X坐标
            y: 棋盘Y坐标
        """
        tag = f"stone_{x}_{y}"
        self.canvas.delete(tag)
        
        # 从缓存中移除
        cache_key = f"{x}_{y}"
        if cache_key in self.stone_cache:
            del self.stone_cache[cache_key]