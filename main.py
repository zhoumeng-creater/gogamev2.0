"""
围棋游戏主程序入口
"""
import sys
import os
import tkinter as tk
from controllers.game_controller import GameController

def main():
    """主函数"""
    root = tk.Tk()
    root.title("围棋游戏 - Go Game")
    # 设置窗口图标（如果有的话）
    # root.iconbitmap('assets/images/icon.ico')

    # 创建游戏控制器
    game_controller = GameController(root)

    # 设置窗口关闭事件
    root.protocol("WM_DELETE_WINDOW", game_controller.on_closing)

    # 启动主循环
    root.mainloop()

if __name__ == "__main__":
    main()