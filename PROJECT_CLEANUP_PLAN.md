# PRIV_SELFCODE 项目整理计划

## 📋 当前问题分析

### 1. 文件冗余问题
- **重复的分析报告**: 15+ 个 `.md` 报告文件混乱分布
- **重复的分析器**: `ai_coverage_analyzer.py` 同时存在于 `tools/` 和 `tools/hyp_test_framework/`
- **临时文件积累**: 大量 `.json`, `.log`, `.html` 临时结果文件
- **实验性代码**: 多个 `demo_*.py` 文件散布各处

### 2. 目录结构混乱
- **核心工具分散**: 主要功能分散在 `tools/` 的多个子目录
- **配置文件混乱**: 配置分散在根目录和 `configs/`
- **文档缺失**: `README.md` 为空，缺乏项目描述

### 3. 代码组织问题
- **功能重叠**: 多个文件实现类似的覆盖率分析功能
- **依赖混乱**: 工具间相互依赖关系不清晰
- **命名不统一**: 文件命名风格不一致

## 🎯 整理目标

### 主要目标
- 建立清晰的目录结构
- 消除冗余文件和重复代码
- 统一配置管理
- 完善文档体系
- 优化工具链集成

### 项目定位确认
**RISC-V 超级用户特权级测试与覆盖率分析平台**
- AI 测试用例生成
- Spike 模拟器集成
- 覆盖率分析与优化
- 迭代测试改进

## 📁 新目录结构设计

```
priv_selfcode/
├── README.md                    # 项目主文档
├── requirements.txt             # Python 依赖
├── setup.py                    # 安装配置
├── .gitignore                  # Git 忽略文件
│
├── configs/                    # 配置文件
│   ├── coverage_config.yaml   # 覆盖率分析配置
│   ├── spike_config.yaml      # Spike 模拟器配置
│   └── test_generation.yaml   # 测试生成配置
│
├── src/                        # 核心源码
│   ├── __init__.py
│   ├── analyzers/              # 分析器模块
│   │   ├── __init__.py
│   │   ├── coverage_analyzer.py      # 统一覆盖率分析
│   │   ├── spike_analyzer.py         # Spike 特定分析
│   │   └── ai_test_analyzer.py       # AI 测试分析
│   │
│   ├── generators/             # 生成器模块
│   │   ├── __init__.py
│   │   ├── ai_test_generator.py      # AI 测试生成
│   │   └── coverage_driven_generator.py # 覆盖率驱动生成
│   │
│   ├── integrations/           # 集成模块
│   │   ├── __init__.py
│   │   ├── spike_integration.py      # Spike 集成
│   │   └── hyptest_integration.py    # HypTest 集成
│   │
│   └── utils/                  # 工具模块
│       ├── __init__.py
│       ├── file_utils.py             # 文件操作
│       ├── config_utils.py           # 配置管理
│       └── logging_utils.py          # 日志管理
│
├── tools/                      # 工具脚本
│   ├── coverage_analysis.py           # 主覆盖率分析工具
│   ├── test_generator.py              # 主测试生成工具
│   ├── spike_runner.py                # Spike 运行工具
│   └── project_manager.py             # 项目管理工具
│
├── tests/                      # 测试用例
│   ├── unit/                   # 单元测试
│   ├── integration/            # 集成测试
│   └── fixtures/               # 测试数据
│
├── examples/                   # 使用示例
│   ├── basic_coverage/         # 基础覆盖率分析示例
│   ├── ai_generation/          # AI 生成示例
│   └── spike_integration/      # Spike 集成示例
│
├── docs/                       # 文档
│   ├── README.md              # 文档索引
│   ├── user_guide.md          # 用户指南
│   ├── developer_guide.md     # 开发指南
│   ├── api_reference.md       # API 参考
│   └── architecture.md        # 架构说明
│
├── workspace/                  # 工作区
│   ├── hyp_test_framework/    # HYP 测试框架 (保持现状)
│   └── spike_coverage_data/   # Spike 覆盖率数据
│
├── reports/                   # 分析报告 (整理后的)
│   ├── coverage_reports/      # 覆盖率报告
│   ├── test_reports/          # 测试报告
│   └── analysis_summaries/    # 分析总结
│
└── scripts/                   # 脚本工具
    ├── setup_environment.sh  # 环境设置
    ├── run_coverage_analysis.sh # 覆盖率分析
    ├── generate_tests.sh     # 测试生成
    └── cleanup.sh            # 清理脚本
```

## 🧹 清理行动计划

### 第一阶段：备份与分类
1. **备份重要数据**
   ```bash
   # 备份当前工作成果
   tar -czf priv_selfcode_backup_$(date +%Y%m%d_%H%M).tar.gz \
       tools/hyp_test_framework/ \
       tools/spike_coverage_test/ \
       tools/HYP_COVERAGE_ITERATION_RECORD.md
   ```

2. **文件分类分析**
   - 核心功能文件: 保留并重构
   - 重复文件: 合并或删除
   - 临时文件: 清理
   - 文档文件: 重新组织

### 第二阶段：目录重构
1. **创建新目录结构**
2. **迁移核心文件**
3. **合并重复功能**
4. **清理冗余文件**

### 第三阶段：代码重构
1. **统一模块接口**
2. **消除代码重复**
3. **优化依赖关系**
4. **标准化命名**

### 第四阶段：文档完善
1. **编写主 README**
2. **创建用户指南**
3. **整理 API 文档**
4. **更新配置说明**

## 📋 文件处理清单

### 🗑️ 需要删除的文件
```
# 重复的分析器
tools/ai_coverage_analyzer.py  # 与 hyp_test_framework/ 中的重复

# 过时的实验文件
tools/demo_*.py (8个文件)
tools/coverage_examples.py
tools/crt0_simple.s
tools/hyptest_framework_simple.h
tools/hyptest_lib_simple.c
tools/linker_simple.ld

# 临时结果文件
tools/*.json (15+ 个文件)
tools/*.log (2 个文件) 
tools/*.html (3 个文件)
tools/*.png (1 个文件)

# 重复的配置文件
tools/coverage_config.json  # 合并到 configs/
tools/coverage_config.py   # 重构为 src/utils/config_utils.py

# 过时的工作目录
tools/hyptest_coverage_work/
tools/spike_coverage_work/
```

### 🔄 需要重构的文件
```
# 合并功能相似的分析器
tools/line_coverage_bug_detector.py     → src/analyzers/coverage_analyzer.py
tools/spike_coverage_analyzer.py        → src/analyzers/spike_analyzer.py  
tools/uncovered_code_analyzer.py        → src/analyzers/coverage_analyzer.py
tools/riscv_kernel_analyzer.py          → src/analyzers/coverage_analyzer.py

# 重构生成器
tools/coverage_driven_test_generator.py → src/generators/coverage_driven_generator.py
train_code_generator.py                 → src/generators/ai_test_generator.py

# 重构集成模块
tools/hyptest_spike_integration.py      → src/integrations/spike_integration.py
tools/simple_hyptest_system.py          → src/integrations/hyptest_integration.py
```

### ✅ 需要保留的核心文件
```
# 核心测试框架 (保持现状)
tools/hyp_test_framework/           → workspace/hyp_test_framework/

# 重要分析数据 (移动到新位置)
tools/spike_coverage_test/          → workspace/spike_coverage_data/

# 重要文档 (整理后保留)
tools/HYP_COVERAGE_ITERATION_RECORD.md → reports/analysis_summaries/

# 核心配置
requirements.txt (保留)
setup.py (保留)
```

## 🚀 执行步骤

### 立即执行
1. **创建备份**
2. **建立新目录结构**  
3. **迁移核心文件**
4. **清理临时文件**

### 后续优化
1. **代码重构与合并**
2. **文档编写与完善**
3. **测试与验证**
4. **工具链优化**

## 🎯 预期效果

### 项目结构优化
- ✅ 清晰的模块分工
- ✅ 统一的配置管理
- ✅ 完善的文档体系
- ✅ 标准的工具链

### 文件大小减少
- 🗑️ 删除冗余文件 ~50%
- 📦 压缩临时数据 ~30%
- 🔄 代码重构优化 ~20%

### 开发效率提升  
- 🔍 快速定位功能模块
- 🛠️ 统一的工具接口
- 📚 完整的使用文档
- 🧪 标准的测试流程

---

**准备开始整理吗？请确认后我将开始执行清理计划。**
