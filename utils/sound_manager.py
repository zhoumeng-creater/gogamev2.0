"""
音效管理器 - 处理游戏音效
"""
import os
import pygame
import config
from typing import Optional

class SoundManager:
    """音效管理器"""
    
    def __init__(self):
        self.enabled = config.SOUND_ENABLED
        self.volume = config.SOUND_VOLUME
        self.initialized = False
        self.sounds = {}
        
        if self.enabled:
            self.initialize()
    
    def initialize(self):
        """初始化pygame音频系统"""
        try:
            pygame.mixer.init()
            self.initialized = True
            self.load_sounds()
        except pygame.error as e:
            print(f"Failed to initialize sound system: {e}")
            self.enabled = False
            self.initialized = False
    
    def load_sounds(self):
        """加载所有音效文件"""
        if not self.initialized:
            return
        
        # 加载落子音效
        place_stone_path = os.path.join(config.SOUNDS_DIR, 'place_stone.wav')
        if os.path.exists(place_stone_path):
            try:
                self.sounds['place_stone'] = pygame.mixer.Sound(place_stone_path)
                self.sounds['place_stone'].set_volume(self.volume)
            except pygame.error as e:
                print(f"Failed to load sound {place_stone_path}: {e}")
    
    def play(self, sound_name: str):
        """播放指定音效"""
        if not self.enabled or not self.initialized:
            return
        
        if sound_name in self.sounds:
            try:
                self.sounds[sound_name].play()
            except pygame.error as e:
                print(f"Failed to play sound {sound_name}: {e}")
    
    def set_volume(self, volume: float):
        """设置音量（0.0 - 1.0）"""
        self.volume = max(0.0, min(1.0, volume))
        for sound in self.sounds.values():
            sound.set_volume(self.volume)
    
    def toggle(self):
        """切换音效开关"""
        self.enabled = not self.enabled
        if self.enabled and not self.initialized:
            self.initialize()
    
    def is_enabled(self) -> bool:
        """检查音效是否启用"""
        return self.enabled and self.initialized
    
    def cleanup(self):
        """清理音频系统"""
        if self.initialized:
            pygame.mixer.quit()
            self.initialized = False

# 全局实例
sound_manager = SoundManager()