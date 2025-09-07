# RISCV_PRIV_SELFCODE

🚀 **RISC-V Privileged Architecture Self-Testing Framework with AI-Driven Coverage Analysis**

一个基于AI驱动的RISC-V特权架构自测试框架，专注于通过智能测试生成和增量覆盖率分析来验证RISC-V处理器的特权功能。

[![RISC-V](https://img.shields.io/badge/RISC--V-Privileged-blue)](https://riscv.org/)
[![Coverage](https://img.shields.io/badge/Coverage-5.48%25-orange)](docs/COVERAGE_ITERATION_PLAN.md)
[![AI Tests](https://img.shields.io/badge/AI%20Tests-22%20Functions-green)](workspace/hyp_test_framework/)
[![License](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)

## 🎯 项目概述

本项目是一个完整的RISC-V特权架构验证平台，结合了AI测试生成、增量覆盖率分析和自动化测试收敛技术。通过与Spike RISC-V ISA模拟器的深度集成，实现了对RISC-V特权功能的全面验证。

### 🔥 核心特性

- **🤖 AI驱动测试生成**: 智能生成针对特权架构的测试用例
- **📊 增量覆盖率分析**: 实时监控和分析代码覆盖率提升
- **🎯 覆盖率收敛**: 基于反馈的测试优化和收敛控制
- **🔍 深度功能验证**: 全面覆盖CSR访问、异常处理、特权级切换
- **📈 可视化分析**: 覆盖率趋势分析和热点识别
- **🛠️ 模块化设计**: 清晰的架构分离和可扩展性

## 📁 项目结构

```
RISCV_PRIV_SELFCODE/
├── 📂 src/                     # 核心源代码模块
│   ├── analyzers/              # 覆盖率分析器
│   ├── generators/             # AI测试生成器
│   ├── integrations/           # 工具链集成
│   ├── models/                 # 数据模型
│   └── utils/                  # 通用工具
├── 📂 workspace/               # 主要工作空间
│   ├── hyp_test_framework/     # HYP测试框架
│   ├── spike_coverage_data/    # Spike覆盖率数据
│   └── simple_coverage_analysis.py
├── 📂 tools/                   # 分析和生成工具
│   ├── ai_coverage_analyzer.py
│   ├── coverage_driven_test_generator.py
│   ├── incremental_coverage_analyzer.py
│   ├── spike_coverage_analyzer.py
│   └── hyptest_coverage_system.py
├── 📂 docs/                    # 文档系统
│   ├── coverage_analysis/      # 覆盖率分析文档
│   ├── project_reports/        # 项目报告
│   └── reference/              # 参考文档
├── 📂 configs/                 # 配置文件
├── 📂 tests/                   # 测试套件
├── 📂 scripts/                 # 脚本工具
├── 📂 reports/                 # 分析报告
├── 📂 examples/                # 示例代码
└── 📂 archive/                 # 归档文件
```

## 🚀 快速开始

### 前置要求

```bash
# RISC-V GNU 工具链
riscv64-unknown-elf-gcc --version

# Spike RISC-V ISA 模拟器
spike --help

# Python 依赖
pip install -r requirements.txt
```

### 安装和运行

1. **克隆项目**
```bash
git clone https://github.com/yourusername/RISCV_PRIV_SELFCODE.git
cd RISCV_PRIV_SELFCODE
```

2. **编译测试框架**
```bash
cd workspace/hyp_test_framework
make PLAT=spike
```

3. **运行基础测试**
```bash
spike build/spike/rvh_test.elf
```

4. **分析覆盖率**
```bash
cd ../../workspace
python3 simple_coverage_analysis.py
```

## 📊 当前成果

### 覆盖率基线 (2025年9月7日)
- **总体函数覆盖率**: 609/11,110 (5.48%)
- **测试执行轮次**: 11次
- **AI生成测试函数**: 22个

### 指令类别覆盖率
| 指令类别 | 覆盖率 | 执行/总数 | 优先级 |
|---------|--------|----------|--------|
| 分支指令 | 12.5%  | 8/64     | 🔥 高  |
| 跳转指令 | 10.0%  | 4/40     | 🔥 高  |
| CSR指令  | 8.3%   | 4/48     | 🔥 高  |
| 逻辑指令 | 5.7%   | 85/1,484 | 🟡 中  |
| 内存指令 | 1.5%   | 14/949   | 🟡 中  |
| 算术指令 | 0.8%   | 12/1,474 | 🟢 低  |
| 系统指令 | 2.1%   | 1/48     | 🔥 高  |
| 特权指令 | 2.5%   | 1/40     | 🔥 高  |

## 🤖 AI测试生成

### 核心AI测试模块

1. **ai_generated_tests.c** - 基础AI测试
2. **ai_privileged_instruction_tests.c** - 特权指令测试  
3. **ai_privileged_combinations.c** - 指令组合测试
4. **ai_advanced_privilege_tests.c** - 高级特权测试
5. **ai_error_condition_tests.c** - 错误条件测试

### 测试覆盖范围

- ✅ **调试和跟踪边界**: EBREAK指令行为，断点地址记录
- ✅ **虚拟内存边界**: SATP模式转换，ASID字段边界  
- ✅ **特权级转换边界**: MPP值处理，MRET操作
- ✅ **CSR写保护**: MISA寄存器只读行为，供应商ID寄存器
- ✅ **地址对齐错误**: EPC寄存器对齐，TVEC寄存器模式位
- ✅ **性能计数器边界**: 基础性能计数器访问，禁用控制
- ✅ **中断和定时器边界**: 中断使能位操作，时间相关CSR
- ✅ **内存保护边界**: SATP寄存器操作，PMP操作
- ✅ **异常嵌套优先级**: 基础异常优先级，ECALL和EBREAK
- ✅ **CSR特权访问违规**: M级CSR访问，S级CSR访问

## 📈 覆盖率迭代

### 改进计划

#### 第1阶段: 特权指令覆盖 (目标: +2.5%)
- **重点指令**: mret, sret, wfi, sfence_vma
- **预期时间**: 2-3天
- **验证方法**: 增量覆盖率对比

#### 第2阶段: 异常处理完整性 (目标: +5%)
- **重点领域**: 异常嵌套，优先级处理，恢复机制
- **预期时间**: 1周
- **验证方法**: 功能正确性验证

#### 第3阶段: 向量和扩展 (目标: +10%)
- **重点领域**: 向量指令，密码学扩展，自定义指令
- **预期时间**: 2-3周
- **验证方法**: 全面回归测试

## 🛠️ 核心工具

### 覆盖率分析工具
- **spike_coverage_analyzer.py** - Spike覆盖率分析
- **incremental_coverage_analyzer.py** - 增量覆盖率分析
- **line_coverage_analyzer.py** - 行级覆盖率分析

### AI测试生成工具  
- **coverage_driven_test_generator.py** - 覆盖率驱动测试生成
- **ai_coverage_analyzer.py** - AI覆盖率分析
- **hyptest_coverage_system.py** - 综合测试系统

### 实用工具
- **practical_spike_coverage.py** - 实用覆盖率收集
- **coverage_summary.py** - 覆盖率总结
- **detailed_spike_coverage.py** - 详细覆盖率分析

## 📚 文档

- 📖 [覆盖率迭代计划](docs/COVERAGE_ITERATION_PLAN.md)
- 📖 [GCOV机制说明](docs/GCOV_EXPLANATION.md) 
- 📖 [GCOV更新机制](docs/GCOV_UPDATE_MECHANISM.md)
- 📖 [项目执行总结](PROJECT_EXECUTION_SUMMARY.md)
- 📖 [项目清理计划](PROJECT_CLEANUP_PLAN.md)

## 🤝 贡献指南

### 开发流程

1. **Fork项目并创建分支**
```bash
git checkout -b feature/new-test-generator
```

2. **添加测试并验证**
```bash
# 添加新的AI测试
cd workspace/hyp_test_framework
# 编辑测试文件，运行验证
make PLAT=spike && spike build/spike/rvh_test.elf
```

3. **分析覆盖率改进**
```bash
cd ../../workspace  
python3 simple_coverage_analysis.py
```

4. **提交和Push**
```bash
git add . && git commit -m "Add: new AI test for vector instructions"
git push origin feature/new-test-generator
```

### 贡献方向

- 🎯 **AI测试用例扩展** - 增加新的测试场景
- 📊 **覆盖率分析优化** - 改进分析算法
- 🔧 **工具链集成** - 支持更多RISC-V工具
- 📚 **文档完善** - 提升文档质量
- 🐛 **Bug修复** - 修复发现的问题

## 📊 技术栈

- **核心语言**: C/C++ (测试框架), Python (分析工具)
- **目标架构**: RISC-V (rv64imacfd_zicsr_zicbom)
- **工具链**: RISC-V GNU Toolchain
- **模拟器**: Spike RISC-V ISA Simulator
- **覆盖率**: GCC gcov/gcda/gcno
- **AI框架**: 自研覆盖率驱动生成
- **依赖管理**: Python pip, Make

## 🔗 相关链接

- [RISC-V Foundation](https://riscv.org/)
- [RISC-V Privileged Spec](https://github.com/riscv/riscv-isa-manual)
- [Spike RISC-V ISA Simulator](https://github.com/riscv-software-src/riscv-isa-sim)
- [RISC-V GNU Toolchain](https://github.com/riscv-collab/riscv-gnu-toolchain)

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🙏 致谢

- RISC-V Foundation 提供的优秀架构规范
- Spike 模拟器开发团队的卓越工作
- RISC-V GNU 工具链维护者的持续贡献
- 开源社区的支持和反馈

---

⭐ **如果这个项目对你有帮助，请给个Star支持！**

🔗 **欢迎Fork并贡献你的改进！**
