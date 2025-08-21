# config.py
"""
配置文件 - 包含游戏的所有常量和设置
"""
import os
import sys

# 获取项目根目录
def get_project_root():
    """获取项目根目录，兼容打包后的程序"""
    if getattr(sys, 'frozen', False):
        # 如果是打包后的程序
        return sys._MEIPASS
    else:
        # 开发环境
        return os.path.dirname(os.path.abspath(__file__))

PROJECT_ROOT = get_project_root()
ASSETS_DIR = os.path.join(PROJECT_ROOT, 'assets')
SOUNDS_DIR = os.path.join(ASSETS_DIR, 'sounds')
LOCALES_DIR = os.path.join(ASSETS_DIR, 'locales')

# 棋盘配置
BOARD_SIZES = {
    'small': 9,
    'medium': 13,
    'large': 19
}

DEFAULT_BOARD_SIZE = 19

# UI配置
CELL_SIZES = {
    9: 45,
    13: 35,
    19: 25
}

# 颜色配置
COLORS = {
    'board_bg': '#F4D0A4',
    'grid_line': '#8B4513',
    'black_stone': 'black',
    'white_stone': 'white',
    'star_point': 'black'
}

# 星位点配置
STAR_POINTS = {
    19: [(3, 3), (3, 9), (3, 15), (9, 3), (9, 9), (9, 15), (15, 3), (15, 9), (15, 15)],
    13: [(3, 3), (3, 9), (9, 3), (9, 9), (6, 6)],
    9: [(2, 2), (2, 6), (6, 2), (6, 6), (4, 4)]
}

# AI配置
AI_LEVELS = {
    'random': 'Random',
    'basic': 'Basic',
    'advanced': 'Advanced'
}

# 音效配置
SOUND_ENABLED = True
SOUND_VOLUME = 0.5

# 游戏规则配置
ENABLE_KO_RULE = True
ENABLE_SUICIDE_RULE = True

# 默认语言
DEFAULT_LANGUAGE = 'zh_CN'