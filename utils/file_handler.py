"""
文件处理器 - 保存和加载棋谱
"""
import json
from typing import List, Tuple, Optional
from datetime import datetime

class FileHandler:
    """文件处理器"""
    
    @staticmethod
    def save_game(filepath: str, moves: List[Tuple[int, int, str]], 
                  board_size: int = 19, metadata: dict = None) -> bool:
        """
        保存棋谱到文件
        
        Args:
            filepath: 保存路径
            moves: 棋步列表
            board_size: 棋盘大小
            metadata: 额外的元数据
            
        Returns:
            是否保存成功
        """
        try:
            game_data = {
                'version': '1.0',
                'board_size': board_size,
                'moves': moves,
                'date': datetime.now().isoformat(),
                'total_moves': len(moves)
            }
            
            if metadata:
                game_data['metadata'] = metadata
            
            # 根据文件扩展名选择保存格式
            if filepath.endswith('.json'):
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(game_data, f, indent=2, ensure_ascii=False)
            else:
                # 默认保存为文本格式（SGF简化版）
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(f"# Go Game Record\n")
                    f.write(f"# Date: {game_data['date']}\n")
                    f.write(f"# Board Size: {board_size}\n")
                    f.write(f"# Total Moves: {len(moves)}\n")
                    f.write("#\n")
                    
                    for i, (x, y, color) in enumerate(moves, 1):
                        f.write(f"{i}. {color[0].upper()}[{x},{y}]\n")
            
            return True
            
        except Exception as e:
            print(f"Failed to save game: {e}")
            return False
    
    @staticmethod
    def load_game(filepath: str) -> Optional[dict]:
        """
        从文件加载棋谱
        
        Args:
            filepath: 文件路径
            
        Returns:
            包含游戏数据的字典，失败返回None
        """
        try:
            if filepath.endswith('.json'):
                # 加载JSON格式
                with open(filepath, 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                # 加载文本格式
                moves = []
                board_size = 19
                
                with open(filepath, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        
                        # 跳过注释和空行
                        if not line or line.startswith('#'):
                            # 尝试解析棋盘大小
                            if 'Board Size:' in line:
                                try:
                                    board_size = int(line.split(':')[1].strip())
                                except:
                                    pass
                            continue
                        
                        # 解析棋步
                        try:
                            # 格式: "1. B[3,3]" 或 "1. W[15,15]"
                            parts = line.split('.')
                            if len(parts) >= 2:
                                move_part = parts[1].strip()
                                color = 'black' if move_part[0] == 'B' else 'white'
                                
                                # 提取坐标
                                coord_str = move_part[2:-1]  # 去掉 "B[" 和 "]"
                                x, y = map(int, coord_str.split(','))
                                
                                moves.append((x, y, color))
                        except Exception as e:
                            # 尝试简单格式 "x,y,color"
                            try:
                                x, y, color = line.split(',')
                                moves.append((int(x), int(y), color.strip()))
                            except:
                                continue
                
                return {
                    'board_size': board_size,
                    'moves': moves,
                    'version': '1.0'
                }
                
        except Exception as e:
            print(f"Failed to load game: {e}")
            return None
    
    @staticmethod
    def export_sgf(moves: List[Tuple[int, int, str]], board_size: int = 19) -> str:
        """
        导出为SGF格式字符串
        
        Args:
            moves: 棋步列表
            board_size: 棋盘大小
            
        Returns:
            SGF格式字符串
        """
        sgf = f"(;GM[1]FF[4]SZ[{board_size}]"
        
        for x, y, color in moves:
            # SGF使用字母坐标 a-s
            x_char = chr(ord('a') + x)
            y_char = chr(ord('a') + y)
            color_char = 'B' if color == 'black' else 'W'
            sgf += f";{color_char}[{x_char}{y_char}]"
        
        sgf += ")"
        return sgf
    
    @staticmethod
    def import_sgf(sgf_content: str) -> Optional[dict]:
        """
        从SGF格式导入
        
        Args:
            sgf_content: SGF格式内容
            
        Returns:
            包含游戏数据的字典
        """
        try:
            moves = []
            board_size = 19
            
            # 简单的SGF解析
            import re
            
            # 提取棋盘大小
            size_match = re.search(r'SZ\[(\d+)\]', sgf_content)
            if size_match:
                board_size = int(size_match.group(1))
            
            # 提取棋步
            move_pattern = re.compile(r'([BW])\[([a-s])([a-s])\]')
            for match in move_pattern.finditer(sgf_content):
                color = 'black' if match.group(1) == 'B' else 'white'
                x = ord(match.group(2)) - ord('a')
                y = ord(match.group(3)) - ord('a')
                moves.append((x, y, color))
            
            return {
                'board_size': board_size,
                'moves': moves,
                'version': '1.0'
            }
            
        except Exception as e:
            print(f"Failed to import SGF: {e}")
            return None