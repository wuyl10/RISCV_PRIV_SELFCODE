"""
集成模块

提供与外部工具的集成:
- SpikeIntegration: Spike RISC-V模拟器集成
- HypTestIntegration: HypTest测试框架集成
"""

from .spike_integration import SpikeIntegration
from .hyptest_integration import HypTestIntegration

__all__ = ['SpikeIntegration', 'HypTestIntegration']
