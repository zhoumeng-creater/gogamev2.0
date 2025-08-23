"""
SGF格式处理器 - 支持标准SGF格式的读写
SGF (Smart Game Format) 是围棋棋谱的标准格式
"""
import re
import os
from typing import List, Tuple, Dict, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class SGFHandler:
    """SGF格式处理器"""
    
    # SGF属性映射
    PROPERTIES = {
        'GM': 'game_type',      # 游戏类型 (1=围棋)
        'FF': 'file_format',    # 文件格式版本
        'CA': 'charset',        # 字符集
        'SZ': 'board_size',     # 棋盘大小
        'KM': 'komi',          # 贴目
        'PB': 'black_player',   # 黑方玩家
        'PW': 'white_player',   # 白方玩家
        'BR': 'black_rank',     # 黑方段位
        'WR': 'white_rank',     # 白方段位
        'DT': 'date',          # 日期
        'TM': 'time_limit',    # 时限
        'RE': 'result',        # 结果
        'RU': 'rules',         # 规则
        'GN': 'game_name',     # 对局名称
        'PC': 'place',         # 地点
        'AN': 'annotator',     # 注解者
        'CP': 'copyright',     # 版权
        'SO': 'source',        # 来源
        'US': 'user',          # 用户
        'GC': 'game_comment',  # 对局注释
        'HA': 'handicap',      # 让子
        'AB': 'add_black',     # 添加黑子
        'AW': 'add_white',     # 添加白子
        'B': 'black_move',     # 黑棋落子
        'W': 'white_move',     # 白棋落子
        'C': 'comment',        # 注释
        'N': 'node_name',      # 节点名称
        'BL': 'black_time',    # 黑方剩余时间
        'WL': 'white_time',    # 白方剩余时间
        'OB': 'black_overtime', # 黑方读秒
        'OW': 'white_overtime', # 白方读秒
    }
    
    def __init__(self):
        """初始化SGF处理器"""
        self.game_tree = None
        self.current_node = None
        self.metadata = {}
        self.moves = []
    
    def parse(self, sgf_content: str) -> Optional[Dict]:
        """
        解析SGF内容
        
        Args:
            sgf_content: SGF格式字符串
            
        Returns:
            包含游戏信息的字典
        """
        try:
            # 清理内容
            sgf_content = sgf_content.strip()
            
            # 基本验证
            if not sgf_content.startswith('(') or not sgf_content.endswith(')'):
                logger.error("Invalid SGF format: missing parentheses")
                return None
            
            # 移除最外层括号
            sgf_content = sgf_content[1:-1].strip()
            
            # 分离节点
            nodes = self._split_nodes(sgf_content)
            
            if not nodes:
                logger.error("No nodes found in SGF")
                return None
            
            # 解析根节点（游戏信息）
            self._parse_root_node(nodes[0])
            
            # 解析移动节点
            for node in nodes[1:]:
                self._parse_move_node(node)
            
            return {
                'metadata': self.metadata,
                'moves': self.moves,
                'board_size': self.metadata.get('board_size', 19)
            }
            
        except Exception as e:
            logger.error(f"Failed to parse SGF: {e}")
            return None
    
    def _split_nodes(self, content: str) -> List[str]:
        """
        分割SGF节点
        
        Args:
            content: SGF内容
            
        Returns:
            节点列表
        """
        nodes = []
        current_node = ""
        in_brackets = False
        bracket_depth = 0
        
        for char in content:
            if char == '[':
                in_brackets = True
                bracket_depth += 1
            elif char == ']':
                bracket_depth -= 1
                if bracket_depth == 0:
                    in_brackets = False
            elif char == ';' and not in_brackets:
                if current_node:
                    nodes.append(current_node)
                current_node = ""
                continue
            
            current_node += char
        
        if current_node:
            nodes.append(current_node)
        
        return nodes
    
    def _parse_root_node(self, node: str):
        """
        解析根节点
        
        Args:
            node: 节点内容
        """
        properties = self._extract_properties(node)
        
        for prop, value in properties.items():
            if prop in self.PROPERTIES:
                prop_name = self.PROPERTIES[prop]
                
                # 特殊处理某些属性
                if prop == 'SZ':
                    self.metadata[prop_name] = int(value)
                elif prop == 'KM':
                    self.metadata[prop_name] = float(value)
                elif prop == 'HA':
                    self.metadata[prop_name] = int(value)
                elif prop == 'DT':
                    self.metadata[prop_name] = self._parse_date(value)
                else:
                    self.metadata[prop_name] = value
    
    def _parse_move_node(self, node: str):
        """
        解析移动节点
        
        Args:
            node: 节点内容
        """
        properties = self._extract_properties(node)
        
        for prop, value in properties.items():
            if prop == 'B':
                # 黑棋落子
                x, y = self._parse_coordinate(value)
                if x >= 0 and y >= 0:
                    self.moves.append((x, y, 'black'))
            elif prop == 'W':
                # 白棋落子
                x, y = self._parse_coordinate(value)
                if x >= 0 and y >= 0:
                    self.moves.append((x, y, 'white'))
    
    def _extract_properties(self, node: str) -> Dict[str, str]:
        """
        提取节点属性
        
        Args:
            node: 节点内容
            
        Returns:
            属性字典
        """
        properties = {}
        
        # 匹配属性模式 XX[value]
        pattern = r'([A-Z]+)\[(.*?)\]'
        matches = re.findall(pattern, node)
        
        for prop, value in matches:
            properties[prop] = value
        
        return properties
    
    def _parse_coordinate(self, coord: str) -> Tuple[int, int]:
        """
        解析SGF坐标
        
        Args:
            coord: SGF坐标字符串 (如 'dd')
            
        Returns:
            (x, y) 坐标，虚手返回 (-1, -1)
        """
        if not coord or coord == '' or coord == 'tt':
            # 虚手
            return -1, -1
        
        if len(coord) != 2:
            logger.warning(f"Invalid coordinate: {coord}")
            return -1, -1
        
        try:
            x = ord(coord[0]) - ord('a')
            y = ord(coord[1]) - ord('a')
            
            # 验证范围
            board_size = self.metadata.get('board_size', 19)
            if 0 <= x < board_size and 0 <= y < board_size:
                return x, y
            else:
                logger.warning(f"Coordinate out of range: {coord}")
                return -1, -1
                
        except Exception as e:
            logger.error(f"Failed to parse coordinate {coord}: {e}")
            return -1, -1
    
    def _parse_date(self, date_str: str) -> str:
        """
        解析日期字符串
        
        Args:
            date_str: 日期字符串
            
        Returns:
            格式化的日期字符串
        """
        # SGF日期格式可能是 YYYY-MM-DD 或其他格式
        return date_str
    
    def generate(self, moves: List[Tuple[int, int, str]], 
                 board_size: int = 19,
                 metadata: Optional[Dict] = None) -> str:
        """
        生成SGF格式字符串
        
        Args:
            moves: 移动列表
            board_size: 棋盘大小
            metadata: 元数据
            
        Returns:
            SGF格式字符串
        """
        sgf = "(;"
        
        # 添加游戏信息
        sgf += "GM[1]"  # 围棋
        sgf += "FF[4]"  # SGF版本4
        sgf += f"SZ[{board_size}]"
        sgf += "CA[UTF-8]"
        
        # 添加元数据
        if metadata:
            if 'black_player' in metadata:
                sgf += f"PB[{metadata['black_player']}]"
            if 'white_player' in metadata:
                sgf += f"PW[{metadata['white_player']}]"
            if 'date' in metadata:
                sgf += f"DT[{metadata['date']}]"
            if 'result' in metadata:
                sgf += f"RE[{metadata['result']}]"
            if 'komi' in metadata:
                sgf += f"KM[{metadata['komi']}]"
            if 'game_name' in metadata:
                sgf += f"GN[{metadata['game_name']}]"
            if 'place' in metadata:
                sgf += f"PC[{metadata['place']}]"
        
        # 默认值
        if 'DT' not in sgf:
            sgf += f"DT[{datetime.now().strftime('%Y-%m-%d')}]"
        
        sgf += "AP[GoGame:1.0]"  # 应用程序
        
        # 添加移动
        for x, y, color in moves:
            sgf += ";"
            
            if x < 0 or y < 0:
                # 虚手
                coord = ""
            else:
                # 转换为SGF坐标
                coord = chr(ord('a') + x) + chr(ord('a') + y)
            
            if color == 'black':
                sgf += f"B[{coord}]"
            else:
                sgf += f"W[{coord}]"
        
        sgf += ")"
        
        return sgf
    
    def save_to_file(self, filepath: str, moves: List[Tuple[int, int, str]], 
                     board_size: int = 19, metadata: Optional[Dict] = None) -> bool:
        """
        保存SGF到文件
        
        Args:
            filepath: 文件路径
            moves: 移动列表
            board_size: 棋盘大小
            metadata: 元数据
            
        Returns:
            是否成功
        """
        try:
            sgf_content = self.generate(moves, board_size, metadata)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(sgf_content)
            
            logger.info(f"SGF saved to {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save SGF: {e}")
            return False
    
    def load_from_file(self, filepath: str) -> Optional[Dict]:
        """
        从文件加载SGF
        
        Args:
            filepath: 文件路径
            
        Returns:
            游戏数据字典
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                sgf_content = f.read()
            
            return self.parse(sgf_content)
            
        except Exception as e:
            logger.error(f"Failed to load SGF: {e}")
            return None
    
    def validate_sgf(self, content: str) -> bool:
        """
        验证SGF格式是否合法
        
        Args:
            content: SGF内容
            
        Returns:
            是否合法
        """
        # 基本格式检查
        if not content.strip().startswith('(') or not content.strip().endswith(')'):
            return False
        
        # 检查括号匹配
        bracket_count = 0
        paren_count = 0
        
        for char in content:
            if char == '(':
                paren_count += 1
            elif char == ')':
                paren_count -= 1
            elif char == '[':
                bracket_count += 1
            elif char == ']':
                bracket_count -= 1
            
            if paren_count < 0 or bracket_count < 0:
                return False
        
        return paren_count == 0 and bracket_count == 0