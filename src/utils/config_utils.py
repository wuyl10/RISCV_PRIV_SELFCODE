"""
配置管理工具
"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any, Optional

class ConfigManager:
    """配置管理器"""
    
    def __init__(self, config_path: Optional[str] = None):
        """
        初始化配置管理器
        
        Args:
            config_path: 配置文件路径，默认使用项目根目录的configs/main_config.yaml
        """
        if config_path is None:
            # 获取项目根目录
            project_root = Path(__file__).parent.parent.parent
            config_path = project_root / "configs" / "main_config.yaml"
        
        self.config_path = Path(config_path)
        self._config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """加载配置文件"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            # 如果配置文件不存在，返回默认配置
            return self._get_default_config()
        except yaml.YAMLError as e:
            raise ValueError(f"配置文件格式错误: {e}")
    
    def _get_default_config(self) -> Dict[str, Any]:
        """获取默认配置"""
        return {
            'coverage': {
                'risk_threshold': 0.7,
                'output_path': 'reports/coverage_reports/'
            },
            'ai_generation': {
                'default_test_count': 50,
                'generator_type': 'hybrid'
            },
            'logging': {
                'level': 'INFO',
                'console': True
            }
        }
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        获取配置值，支持点号分隔的嵌套键
        
        Args:
            key: 配置键，如 'coverage.risk_threshold'
            default: 默认值
            
        Returns:
            配置值
        """
        keys = key.split('.')
        value = self._config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
                
        return value
    
    def set(self, key: str, value: Any) -> None:
        """
        设置配置值
        
        Args:
            key: 配置键
            value: 配置值
        """
        keys = key.split('.')
        config = self._config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
            
        config[keys[-1]] = value
    
    def save(self, path: Optional[str] = None) -> None:
        """
        保存配置到文件
        
        Args:
            path: 保存路径，默认使用原配置文件路径
        """
        if path is None:
            path = self.config_path
        
        with open(path, 'w', encoding='utf-8') as f:
            yaml.dump(self._config, f, default_flow_style=False, 
                     allow_unicode=True, indent=2)
    
    def get_section(self, section: str) -> Dict[str, Any]:
        """
        获取配置段
        
        Args:
            section: 配置段名称
            
        Returns:
            配置段字典
        """
        return self._config.get(section, {})
    
    def update_from_dict(self, updates: Dict[str, Any]) -> None:
        """
        从字典更新配置
        
        Args:
            updates: 更新字典
        """
        def deep_update(base_dict, update_dict):
            for key, value in update_dict.items():
                if key in base_dict and isinstance(base_dict[key], dict) and isinstance(value, dict):
                    deep_update(base_dict[key], value)
                else:
                    base_dict[key] = value
        
        deep_update(self._config, updates)
    
    def get_path(self, path_key: str, relative_to_project: bool = True) -> Path:
        """
        获取路径配置
        
        Args:
            path_key: 路径键名
            relative_to_project: 是否相对于项目根目录
            
        Returns:
            Path对象
        """
        path_value = self.get(f'paths.{path_key}', path_key)
        path = Path(path_value)
        
        if relative_to_project and not path.is_absolute():
            # 相对于项目根目录
            project_root = Path(__file__).parent.parent.parent
            path = project_root / path
            
        return path

# 全局配置管理器实例
config = ConfigManager()

def get_config() -> ConfigManager:
    """获取全局配置管理器实例"""
    return config
