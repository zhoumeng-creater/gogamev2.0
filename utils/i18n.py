"""
国际化支持 - 管理多语言
"""
import json
import os
from typing import Dict
import config

class I18n:
    """国际化管理器"""
    
    def __init__(self, language=None):
        self.current_language = language or config.DEFAULT_LANGUAGE
        self.translations: Dict[str, dict] = {}
        self.load_translations()
    
    def load_translations(self):
        """加载所有语言文件"""
        locales_dir = config.LOCALES_DIR
        
        # 加载中文
        zh_path = os.path.join(locales_dir, 'zh_CN.json')
        if os.path.exists(zh_path):
            with open(zh_path, 'r', encoding='utf-8') as f:
                self.translations['zh_CN'] = json.load(f)
        
        # 加载英文
        en_path = os.path.join(locales_dir, 'en_US.json')
        if os.path.exists(en_path):
            with open(en_path, 'r', encoding='utf-8') as f:
                self.translations['en_US'] = json.load(f)
    
    def set_language(self, language: str):
        """设置当前语言"""
        if language in self.translations:
            self.current_language = language
    
    def get(self, key: str, default: str = None) -> str:
        """获取翻译文本"""
        if self.current_language in self.translations:
            translation = self.translations[self.current_language].get(key, default or key)
            return translation
        return default or key
    
    def get_current_language(self) -> str:
        """获取当前语言"""
        return self.current_language
    
    def get_available_languages(self) -> list:
        """获取可用语言列表"""
        return list(self.translations.keys())
    
    def format(self, key: str, **kwargs) -> str:
        """获取并格式化翻译文本"""
        text = self.get(key)
        try:
            return text.format(**kwargs)
        except:
            return text

# 全局实例
i18n = I18n()