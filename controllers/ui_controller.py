"""
UI控制器 - 处理纯UI相关的逻辑
"""
import tkinter as tk
from tkinter import messagebox, colorchooser, font
import json
import os
from config import COLORS, ASSETS_DIR

class UIController:
    """UI控制器类 - 管理UI主题、动画、用户偏好等"""
    def __init__(self, main_window):
        self.main_window = main_window
        self.preferences = self.load_preferences()
        self.theme = self.preferences.get('theme', 'default')
        self.animations_enabled = self.preferences.get('animations', True)
        self.last_move_marker = None
        self.territory_markers = []
        self.analysis_markers = []
        
    def load_preferences(self):
        """加载用户偏好设置"""
        pref_file = os.path.join(ASSETS_DIR, 'preferences.json')
        if os.path.exists(pref_file):
            try:
                with open(pref_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
        
        # 返回默认设置
        return {
            'theme': 'default',
            'animations': True,
            'show_coordinates': True,
            'show_last_move': True,
            'board_color': COLORS['board_bg'],
            'grid_color': COLORS['grid_line'],
            'sound_volume': 0.7,
            'auto_save': False,
            'auto_save_interval': 300,  # 5分钟
            'window_geometry': None,
            'board_style': 'classic',  # classic, modern, minimalist
            'stone_style': 'realistic',  # realistic, flat, gradient
        }

    def save_preferences(self):
        """保存用户偏好设置"""
        pref_file = os.path.join(ASSETS_DIR, 'preferences.json')
        try:
            os.makedirs(ASSETS_DIR, exist_ok=True)
            with open(pref_file, 'w', encoding='utf-8') as f:
                json.dump(self.preferences, f, indent=2)
        except Exception as e:
            print(f"保存偏好设置失败: {e}")

    def apply_theme(self, theme_name):
        """应用UI主题"""
        themes = {
            'default': {
                'board_bg': '#F4D0A4',
                'grid_line': '#8B4513',
                'button_bg': '#E0E0E0',
                'button_fg': '#000000',
                'text_fg': '#000000',
            },
            'dark': {
                'board_bg': '#2E2E2E',
                'grid_line': '#808080',
                'button_bg': '#404040',
                'button_fg': '#FFFFFF',
                'text_fg': '#FFFFFF',
            },
            'wood': {
                'board_bg': '#DEB887',
                'grid_line': '#654321',
                'button_bg': '#D2691E',
                'button_fg': '#FFFFFF',
                'text_fg': '#000000',
            },
            'modern': {
                'board_bg': '#F5F5F5',
                'grid_line': '#333333',
                'button_bg': '#4CAF50',
                'button_fg': '#FFFFFF',
                'text_fg': '#333333',
            }
        }
        
        if theme_name not in themes:
            theme_name = 'default'
        
        theme = themes[theme_name]
        self.theme = theme_name
        self.preferences['theme'] = theme_name
        
        # 应用主题到各个组件
        self.apply_colors(theme)
        self.save_preferences()

    def apply_colors(self, colors):
        """应用颜色方案到UI组件"""
        # 更新全局颜色配置
        for key, value in colors.items():
            if key in COLORS:
                COLORS[key] = value
        
        # 更新主窗口背景
        self.main_window.root.configure(bg=colors['board_bg'])
        
        # 更新棋盘画布
        if hasattr(self.main_window, 'board_canvas'):
            self.main_window.board_canvas.canvas.configure(bg=colors['board_bg'])
            self.main_window.board_canvas.draw_board()
        
        # 更新控制面板
        if hasattr(self.main_window, 'control_panel'):
            self.update_control_panel_colors(colors)
        
        # 更新状态栏
        if hasattr(self.main_window, 'status_bar'):
            self.main_window.status_bar.configure(bg=colors['board_bg'])
            for widget in self.main_window.status_bar.winfo_children():
                if isinstance(widget, tk.Label):
                    widget.configure(bg=colors['board_bg'], fg=colors['text_fg'])

    def update_control_panel_colors(self, colors):
        """更新控制面板颜色"""
        panel = self.main_window.control_panel
        panel.frame.configure(bg=colors['board_bg'])
        
        # 递归更新所有子组件
        def update_widget_colors(widget):
            if isinstance(widget, tk.Frame):
                widget.configure(bg=colors['board_bg'])
            elif isinstance(widget, tk.Label):
                widget.configure(bg=colors['board_bg'], fg=colors['text_fg'])
            elif isinstance(widget, tk.Button):
                widget.configure(bg=colors['button_bg'], fg=colors['button_fg'])
            
            for child in widget.winfo_children():
                update_widget_colors(child)
        
        update_widget_colors(panel.frame)

    def show_theme_selector(self):
        """显示主题选择对话框"""
        dialog = tk.Toplevel(self.main_window.root)
        dialog.title("选择主题")
        dialog.geometry("300x400")
        dialog.resizable(False, False)
        
        tk.Label(dialog, text="选择界面主题", font=('Arial', 14, 'bold')).pack(pady=10)
        
        themes = [
            ('默认', 'default'),
            ('深色', 'dark'),
            ('木纹', 'wood'),
            ('现代', 'modern')
        ]
        
        for display_name, theme_name in themes:
            btn = tk.Button(
                dialog,
                text=display_name,
                command=lambda t=theme_name: [self.apply_theme(t), dialog.destroy()],
                width=20,
                height=2
            )
            btn.pack(pady=5)
        
        # 自定义颜色按钮
        tk.Button(
            dialog,
            text="自定义颜色...",
            command=lambda: [self.show_color_customizer(), dialog.destroy()],
            width=20,
            height=2
        ).pack(pady=10)
        
        # 取消按钮
        tk.Button(
            dialog,
            text="取消",
            command=dialog.destroy,
            width=20
        ).pack(pady=5)
        
        # 居中显示
        dialog.transient(self.main_window.root)
        dialog.grab_set()
        self.center_dialog(dialog)

    def show_color_customizer(self):
        """显示颜色自定义对话框"""
        dialog = tk.Toplevel(self.main_window.root)
        dialog.title("自定义颜色")
        dialog.geometry("400x300")
        
        current_colors = {
            '棋盘背景': COLORS.get('board_bg', '#F4D0A4'),
            '网格线': COLORS.get('grid_line', '#8B4513'),
        }
        
        color_vars = {}
        
        for i, (name, default_color) in enumerate(current_colors.items()):
            tk.Label(dialog, text=name).grid(row=i, column=0, padx=10, pady=5)
            
            color_var = tk.StringVar(value=default_color)
            color_vars[name] = color_var
            
            color_label = tk.Label(dialog, width=10, bg=default_color)
            color_label.grid(row=i, column=1, padx=5, pady=5)
            
            tk.Button(
                dialog,
                text="选择...",
                command=lambda l=color_label, v=color_var: self.choose_color(l, v)
            ).grid(row=i, column=2, padx=5, pady=5)
        
        # 应用和取消按钮
        button_frame = tk.Frame(dialog)
        button_frame.grid(row=len(current_colors), column=0, columnspan=3, pady=20)
        
        tk.Button(
            button_frame,
            text="应用",
            command=lambda: self.apply_custom_colors(color_vars, dialog)
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            button_frame,
            text="取消",
            command=dialog.destroy
        ).pack(side=tk.LEFT, padx=5)
        
        dialog.transient(self.main_window.root)
        dialog.grab_set()
        self.center_dialog(dialog)

    def choose_color(self, label, var):
        """选择颜色"""
        color = colorchooser.askcolor(initialcolor=var.get())
        if color[1]:  # color[1] 是十六进制颜色值
            var.set(color[1])
            label.configure(bg=color[1])

    def apply_custom_colors(self, color_vars, dialog):
        """应用自定义颜色"""
        custom_theme = {
            'board_bg': color_vars['棋盘背景'].get(),
            'grid_line': color_vars['网格线'].get(),
            'button_bg': '#E0E0E0',
            'button_fg': '#000000',
            'text_fg': '#000000',
        }
        
        self.apply_colors(custom_theme)
        self.preferences['custom_colors'] = custom_theme
        self.save_preferences()
        dialog.destroy()

    def animate_stone_placement(self, x, y, color, callback=None):
        """动画显示落子效果"""
        if not self.animations_enabled:
            if callback:
                callback()
            return
        
        canvas = self.main_window.board_canvas.canvas
        cell_size = self.main_window.board_canvas.cell_size
        
        # 计算位置
        center_x = cell_size * x + cell_size // 2
        center_y = cell_size * y + cell_size // 2
        
        # 创建动画序列
        max_radius = cell_size // 2 - 2
        steps = 5
        
        def animate_step(step):
            if step <= steps:
                radius = max_radius * step // steps
                
                # 删除之前的临时圆
                canvas.delete("temp_stone")
                
                # 绘制新的圆
                stone_color = COLORS['black_stone'] if color == 'black' else COLORS['white_stone']
                canvas.create_oval(
                    center_x - radius, center_y - radius,
                    center_x + radius, center_y + radius,
                    fill=stone_color,
                    tags="temp_stone"
                )
                
                # 继续下一步动画
                self.main_window.root.after(30, lambda: animate_step(step + 1))
            else:
                # 动画结束，删除临时棋子
                canvas.delete("temp_stone")
                # 绘制最终的棋子
                self.main_window.board_canvas.draw_stone(x, y, color)
                if callback:
                    callback()
        
        # 开始动画
        animate_step(1)

    def show_last_move_marker(self, x, y):
        """显示最后一手标记"""
        if not self.preferences.get('show_last_move', True):
            return
        
        # 删除之前的标记
        if self.last_move_marker:
            self.main_window.board_canvas.canvas.delete(self.last_move_marker)
        
        canvas = self.main_window.board_canvas.canvas
        cell_size = self.main_window.board_canvas.cell_size
        
        # 计算位置
        center_x = cell_size * x + cell_size // 2
        center_y = cell_size * y + cell_size // 2
        
        # 绘制标记（一个小三角形或圆点）
        size = 5
        self.last_move_marker = canvas.create_polygon(
            center_x, center_y - size,
            center_x - size, center_y + size,
            center_x + size, center_y + size,
            fill='red', outline='darkred', width=1,
            tags="last_move"
        )

    def show_territory_preview(self, territories):
        """显示领地预览"""
        # 清除之前的标记
        self.clear_territory_markers()
        
        canvas = self.main_window.board_canvas.canvas
        cell_size = self.main_window.board_canvas.cell_size
        
        for x, y, owner in territories:
            center_x = cell_size * x + cell_size // 2
            center_y = cell_size * y + cell_size // 2
            
            # 使用半透明的方块标记领地
            color = '#00000040' if owner == 'black' else '#FFFFFF40'
            marker = canvas.create_rectangle(
                center_x - cell_size // 4,
                center_y - cell_size // 4,
                center_x + cell_size // 4,
                center_y + cell_size // 4,
                fill=color, outline='',
                tags="territory"
            )
            self.territory_markers.append(marker)

    def clear_territory_markers(self):
        """清除领地标记"""
        canvas = self.main_window.board_canvas.canvas
        for marker in self.territory_markers:
            canvas.delete(marker)
        self.territory_markers = []
        canvas.delete("territory")

    def show_analysis_overlay(self, analysis_data):
        """显示分析覆盖层"""
        # 清除之前的分析标记
        self.clear_analysis_markers()
        
        canvas = self.main_window.board_canvas.canvas
        cell_size = self.main_window.board_canvas.cell_size
        
        for x, y, score in analysis_data:
            center_x = cell_size * x + cell_size // 2
            center_y = cell_size * y + cell_size // 2
            
            # 根据分数显示不同颜色和大小的标记
            if score > 80:
                color = '#00FF00'  # 绿色 - 好着
                size = 8
            elif score > 60:
                color = '#FFFF00'  # 黄色 - 一般
                size = 6
            else:
                color = '#FF0000'  # 红色 - 不好
                size = 4
            
            marker = canvas.create_oval(
                center_x - size, center_y - size,
                center_x + size, center_y + size,
                fill=color, outline='', stipple='gray50',
                tags="analysis"
            )
            self.analysis_markers.append(marker)
            
            # 显示分数文本
            text = canvas.create_text(
                center_x, center_y,
                text=str(score),
                fill='blue',
                font=('Arial', 8),
                tags="analysis"
            )
            self.analysis_markers.append(text)

    def clear_analysis_markers(self):
        """清除分析标记"""
        canvas = self.main_window.board_canvas.canvas
        for marker in self.analysis_markers:
            canvas.delete(marker)
        self.analysis_markers = []
        canvas.delete("analysis")

    def toggle_fullscreen(self):
        """切换全屏模式"""
        current_state = self.main_window.root.attributes('-fullscreen')
        self.main_window.root.attributes('-fullscreen', not current_state)
        
        # 绑定Escape键退出全屏
        if not current_state:
            self.main_window.root.bind('<Escape>', lambda e: self.toggle_fullscreen())
        else:
            self.main_window.root.unbind('<Escape>')

    def show_coordinate_labels(self, show=True):
        """显示/隐藏坐标标签"""
        self.preferences['show_coordinates'] = show
        self.save_preferences()
        self.main_window.board_canvas.show_coordinates = show
        self.main_window.board_canvas.draw_board()

    def set_board_style(self, style):
        """设置棋盘风格"""
        styles = ['classic', 'modern', 'minimalist']
        if style in styles:
            self.preferences['board_style'] = style
            self.save_preferences()
            # 应用相应的视觉效果
            self.apply_board_style(style)

    def apply_board_style(self, style):
        """应用棋盘风格"""
        if style == 'classic':
            # 经典风格：传统木纹
            self.apply_theme('wood')
        elif style == 'modern':
            # 现代风格：简洁明快
            self.apply_theme('modern')
        elif style == 'minimalist':
            # 极简风格：黑白灰
            self.apply_theme('dark')

    def set_stone_style(self, style):
        """设置棋子风格"""
        styles = ['realistic', 'flat', 'gradient']
        if style in styles:
            self.preferences['stone_style'] = style
            self.save_preferences()
            # 重绘所有棋子
            self.main_window.board_canvas.stone_style = style
            self.main_window.board_canvas.redraw_all_stones()

    def export_board_image(self):
        """导出棋盘图片"""
        from tkinter import filedialog
        import subprocess
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("All files", "*.*")]
        )
        
        if filename:
            # 获取画布的PostScript
            ps = self.main_window.board_canvas.canvas.postscript()
            
            # 保存为临时PS文件
            temp_ps = filename.replace('.png', '.ps')
            with open(temp_ps, 'w') as f:
                f.write(ps)
            
            # 转换为PNG（需要ImageMagick或Ghostscript）
            try:
                subprocess.run(['convert', temp_ps, filename])
                os.remove(temp_ps)
                messagebox.showinfo("成功", f"棋盘已导出到: {filename}")
            except:
                messagebox.showerror("错误", "导出失败，请安装ImageMagick")

    def center_dialog(self, dialog):
        """居中显示对话框"""
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")

    def save_window_geometry(self):
        """保存窗口位置和大小"""
        geometry = self.main_window.root.geometry()
        self.preferences['window_geometry'] = geometry
        self.save_preferences()

    def restore_window_geometry(self):
        """恢复窗口位置和大小"""
        geometry = self.preferences.get('window_geometry')
        if geometry:
            try:
                self.main_window.root.geometry(geometry)
            except:
                pass