"""
棋盘画布 - 负责棋盘和棋子的绘制
"""
import tkinter as tk
from typing import Optional, Callable, Tuple
from models.board import Board
from models.stone import StoneColor
from views.stone_render import StoneRenderer, StoneStyle
from utils.animation import AnimationManager, EasingFunctions
import config

class BoardCanvas:
    """棋盘画布组件"""
    
    def __init__(self, parent, controller, board_size: int = 19, 
                 on_click: Optional[Callable] = None):
        self.parent = parent
        self.controller = controller
        self.board_size = board_size
        self.cell_size = config.CELL_SIZES.get(board_size, 30)
        self.on_click = on_click
        # 创建画布
        self.canvas = tk.Canvas(
            parent,
            width=self.board_size * self.cell_size + self.cell_size,
            height=self.board_size * self.cell_size + self.cell_size,
            bg=config.COLORS['board_bg'],
            highlightthickness=0
        )
        
        # 初始化渲染器和动画管理器
        self.stone_render = StoneRenderer(self.canvas)
        self.animation_manager = AnimationManager(self.canvas)

        # 动画设置
        self.animations_enabled = True
        self.stone_style = StoneStyle.REALISTIC
        

        # 绑定鼠标移动事件
        self.canvas.bind("<Motion>", self._handle_mouse_move)
        self.canvas.bind("<Leave>", self._handle_mouse_leave)

        # 悬停预览相关
        self.hover_pos = None
        self.hover_preview_enabled = True
        
        # 绑定点击事件
        self.canvas.bind("<Button-1>", self._handle_click)

        # 当前鼠标位置的提示
        self.hover_stone = None
               
        # 石子标签字典
        self.stone_tags = {}
        
        self.update_size()
        self.draw_board()
    
    def update_size(self):
        """更新画布大小"""
        canvas_size = self.board_size * self.cell_size + self.cell_size
        self.canvas.config(width=canvas_size, height=canvas_size)
    
    def set_board_size(self, size: int):
        """设置棋盘大小"""
        self.board_size = size
        self.cell_size = config.CELL_SIZES.get(size, 30)
        self.update_size()
        self.clear()
        self.draw_board()
    
    def draw_board(self):
        """绘制棋盘网格"""
        # 清除旧的网格
        self.canvas.delete("grid")
        self.canvas.delete("star")
        
        # 绘制网格线
        for i in range(self.board_size):
            # 垂直线
            x = self.cell_size * i + self.cell_size // 2
            self.canvas.create_line(
                x, self.cell_size // 2,
                x, self.cell_size * (self.board_size - 1) + self.cell_size // 2,
                fill=config.COLORS['grid_line'],
                width=1,
                tags="grid"
            )
            
            # 水平线
            y = self.cell_size * i + self.cell_size // 2
            self.canvas.create_line(
                self.cell_size // 2, y,
                self.cell_size * (self.board_size - 1) + self.cell_size // 2, y,
                fill=config.COLORS['grid_line'],
                width=1,
                tags="grid"
            )
        
        # 绘制星位点
        self._draw_star_points()
    
    def _draw_star_points(self):
        """绘制星位点"""
        star_points = config.STAR_POINTS.get(self.board_size, [])
        
        for x, y in star_points:
            self._draw_star_point(x, y)
    
    def _draw_star_point(self, x: int, y: int):
        """绘制单个星位点"""
        radius = 3
        cx = self.cell_size * x + self.cell_size // 2
        cy = self.cell_size * y + self.cell_size // 2
        
        self.canvas.create_oval(
            cx - radius, cy - radius,
            cx + radius, cy + radius,
            fill=config.COLORS['star_point'],
            outline="",
            tags="star"
        )
    
    def draw_stone(self, x: int, y: int, color: StoneColor):
        """绘制棋子"""
        if color == StoneColor.EMPTY:
            return
        
        # 移除旧棋子（如果存在）
        self.remove_stone(x, y)
        
        # 计算棋子位置和大小
        cx = self.cell_size * x + self.cell_size // 2
        cy = self.cell_size * y + self.cell_size // 2
        radius = self.cell_size // 2 - 2
        
        # 绘制棋子
        stone_color = config.COLORS['black_stone'] if color == StoneColor.BLACK else config.COLORS['white_stone']
        outline_color = 'white' if color == StoneColor.BLACK else 'black'
        
        tag = f"stone_{x}_{y}"
        self.canvas.create_oval(
            cx - radius, cy - radius,
            cx + radius, cy + radius,
            fill=stone_color,
            outline=outline_color,
            width=1,
            tags=("stone", tag)
        )
        
        self.stone_tags[(x, y)] = tag

        # 使用渲染器绘制
        stone_id = self.stone_render.render_stone(
            x, y, color, self.cell_size, self.stone_style
        )

        # 添加动画效果
        if self.animations_enabled:
            # 弹跳进入效果
            self.animation_manager.bounce_in(stone_id, duration=400)
            
            # 播放音效
            from utils.sound_manager import sound_manager
            sound_manager.play('place_stone')
    
    def remove_stone(self, x: int, y: int):
        """移除棋子"""
        if (x, y) in self.stone_tags:
            self.canvas.delete(self.stone_tags[(x, y)])
            del self.stone_tags[(x, y)]
    
    def update_board(self, board: Board):
        """更新整个棋盘显示"""
        # 清除所有棋子
        self.canvas.delete("stone")
        self.stone_tags.clear()
        
        # 重新绘制所有棋子
        for stone in board.get_all_stones():
            self.draw_stone(stone.x, stone.y, stone.color)
    
    def highlight_last_move(self, x: int, y: int):
        """高亮显示最后一步"""
        # 清除之前的高亮
        self.canvas.delete("highlight")
        
        # 绘制高亮标记
        cx = self.cell_size * x + self.cell_size // 2
        cy = self.cell_size * y + self.cell_size // 2
        radius = self.cell_size // 4
        
        self.canvas.create_oval(
            cx - radius, cy - radius,
            cx + radius, cy + radius,
            fill="red",
            outline="",
            tags="highlight"
        )
    
    def show_territory(self, territory_map: dict):
        """显示领地标记"""
        self.canvas.delete("territory")
        
        for (x, y), owner in territory_map.items():
            if owner:
                cx = self.cell_size * x + self.cell_size // 2
                cy = self.cell_size * y + self.cell_size // 2
                radius = self.cell_size // 6
                
                color = "black" if owner == StoneColor.BLACK else "white"
                self.canvas.create_rectangle(
                    cx - radius, cy - radius,
                    cx + radius, cy + radius,
                    fill=color,
                    outline="",
                    tags="territory"
                )
    
    def clear_territory(self):
        """清除领地标记"""
        self.canvas.delete("territory")
    
    def clear(self):
        """清除画布"""
        self.canvas.delete("all")
        self.stone_tags.clear()
    
    def _handle_click(self, event):
        """处理点击事件"""
        if self.on_click:
            # 转换为棋盘坐标
            x = event.x // self.cell_size
            y = event.y // self.cell_size
            
            # 检查坐标是否有效
            if 0 <= x < self.board_size and 0 <= y < self.board_size:
                self.on_click(x, y)


    def _handle_mouse_move(self, event):
        """处理鼠标移动事件"""
        if not self.hover_preview_enabled:
            return
        
        # 转换为棋盘坐标
        x = event.x // self.cell_size
        y = event.y // self.cell_size
        
        # 检查坐标是否有效
        if 0 <= x < self.board_size and 0 <= y < self.board_size:
            # 如果位置改变
            if self.hover_pos != (x, y):
                self.hover_pos = (x, y)
                
                # 检查位置是否为空
                if self.controller.is_position_empty(x, y):
                    # 显示预览
                    self.show_preview_stone(x, y)
                else:
                    # 清除预览
                    self.canvas.delete("preview")
        else:
            self._handle_mouse_leave(event)

    def _handle_mouse_leave(self, event):
        """处理鼠标离开事件"""
        self.hover_pos = None
        self.canvas.delete("preview")

    def get_canvas(self) -> tk.Canvas:
        """获取画布对象"""
        return self.canvas
    
    def pack(self, **kwargs):
        """打包画布"""
        self.canvas.pack(**kwargs)
    
    def grid(self, **kwargs):
        """网格布局"""
        self.canvas.grid(**kwargs)
        
    def toggle_coordinates(self):
        """切换坐标显示"""
        # 添加坐标显示的切换逻辑
        self.show_coordinates = not getattr(self, 'show_coordinates', False)
        self.draw_board()

    def toggle_last_move_marker(self):
        """切换最后一手标记显示"""
        self.show_last_move = not getattr(self, 'show_last_move', False)
        self.draw_board()

    def clear_board(self):
        """清空棋盘（只清除棋子，保留网格）"""
        self.canvas.delete("stone")
        self.canvas.delete("highlight")
        self.stone_tags.clear()

    def redraw_all_stones(self):
        """重绘所有棋子"""
        # 用于切换棋子样式时重绘
        pass

    def show_hover_stone(self, x: int, y: int):
        """显示悬停提示棋子"""
        # 删除之前的提示
        self.canvas.delete("hover")
        
        # 计算位置
        cx = self.cell_size * x + self.cell_size // 2
        cy = self.cell_size * y + self.cell_size // 2
        radius = self.cell_size // 2 - 2
        
        # 获取当前玩家颜色
        current_color = self.controller.get_current_player_color()
        stone_color = config.COLORS['black_stone'] if current_color == 'black' else config.COLORS['white_stone']
        
        # 绘制半透明提示棋子
        self.canvas.create_oval(
            cx - radius, cy - radius,
            cx + radius, cy + radius,
            fill=stone_color,
            outline='green',
            width=2,
            stipple='gray50',
            tags="hover"
        )
        
        # 3秒后自动消失
        self.canvas.after(3000, lambda: self.canvas.delete("hover"))

    def show_preview_stone(self, x: int, y: int, color: str = None):
        """显示预览棋子"""
        # 删除之前的预览
        self.canvas.delete("preview")
        
        # 获取当前玩家颜色
        if color is None:
            color = self.controller.get_current_player_color()
        
        # 渲染预览棋子
        self.stone_render.render_preview_stone(
            x, y, color, self.cell_size, alpha=0.5
        )

    def animate_capture(self, x: int, y: int, callback=None):
        """吃子动画"""
        tag = f"stone_{x}_{y}"
        items = self.canvas.find_withtag(tag)
        
        if items and self.animations_enabled:
            # 先脉冲，然后淡出
            def fade_and_remove():
                self.animation_manager.fade_out(
                    items[0], 
                    duration=300,
                    on_complete=lambda: self.remove_stone(x, y)
                )
            
            self.animation_manager.pulse(
                items[0], 
                scale=1.3, 
                duration=200,
                on_complete=fade_and_remove
            )
        else:
            self.remove_stone(x, y)
        
        if callback:
            callback()

    def set_stone_style(self, style: StoneStyle):
        """设置棋子样式"""
        self.stone_style = style
        self.stone_render.set_style(style)
        # 重绘所有棋子
        self.redraw_all_stones()

    def set_animations_enabled(self, enabled: bool):
        """设置动画启用状态"""
        self.animations_enabled = enabled
        self.animation_manager.set_enabled(enabled)