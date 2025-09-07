"""
PRIV_SELFCODE - RISC-V 超级用户特权级测试与覆盖率分析平台

主要功能模块:
- analyzers: 覆盖率和代码分析
- generators: AI测试用例生成  
- integrations: 外部工具集成(Spike, HypTest)
- utils: 通用工具函数
"""

__version__ = "1.0.0"
__author__ = "RISC-V Team"
__description__ = "RISC-V Privileged Code Testing and Coverage Analysis Platform"

from .analyzers import *
from .generators import *
from .integrations import *
from .utils import *
