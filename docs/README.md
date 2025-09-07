# AI驱动的覆盖率收敛系统 🤖

基于三组件架构的SystemVerilog功能覆盖率智能验证系统，通过AI实现验证代码的自动生成与覆盖率收敛优化。

## � 项目目标

训练三个协同工作的AI组件来实现覆盖率的智能收敛：

1. **📖 规范理解AI** - 从RISC-V手册PDF内容确定代码编写方向
2. **🔧 代码生成AI** - 根据工具和规范方向智能生成SystemVerilog覆盖率代码  
3. **🎯 覆盖率反馈AI** - 基于覆盖率收集情况提供代码优化反馈

## 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                   AI驱动的覆盖率收敛系统                        │
├─────────────────┬─────────────────┬─────────────────────────┤
│   规范理解AI     │    代码生成AI    │     覆盖率反馈AI          │
│                │                │                        │
│ • 解析RISC-V手册 │ • 基于规范生成   │ • 分析覆盖率数据         │
│ • 提取验证要点   │   SystemVerilog │ • 识别覆盖率缺口         │
│ • 生成验证方向   │ • 模式化代码生成 │ • 优化代码建议           │
│ • NLP语义理解    │ • 自适应学习     │ • 强化学习反馈           │
└─────────────────┴─────────────────┴─────────────────────────┘
                            │
                    ┌───────▼────────┐
                    │   端到端流水线   │
                    │ • 数据收集      │
                    │ • 模型训练      │  
                    │ • 评估验证      │
                    │ • 持续优化      │
                    └────────────────┘
```

## 🚀 核心文件说明

### 核心管道系统
- **`end_to_end_pipeline.py`** - 完整的端到端集成管道
- **`enhanced_training_strategy.py`** - 增强的AI训练策略
- **`intelligent_coverage_feedback.py`** - 智能覆盖率反馈系统
- **`riscv_spec_parser.py`** - RISC-V规范智能解析器

### 基础框架
- **`architecture.py`** - 系统架构设计
- **`training_pipeline.py`** - 训练管道框架
- **`deep_code_analyzer.py`** - 深度代码分析器
- **`evaluation_framework.py`** - 评估框架

### 训练数据
- **`training_data/`** - AI训练数据集(402个样本)
- **`analysis_results/`** - 代码分析结果
- **`evaluation_results/`** - 评估结果

### 文档
- **`DEPLOYMENT_GUIDE.md`** - 完整部署和使用指南
- **`ROADMAP.md`** - 技术路线图和挑战分析

## 🎯 核心创新点

### 1. 多模态AI融合
- **文档理解**: PDF规范自动解析和需求提取
- **代码生成**: 基于上下文的SystemVerilog代码自动生成
- **反馈优化**: 覆盖率驱动的智能策略调整

### 2. 领域特化设计
- **RISC-V专门化**: 针对RISC-V特权架构的专门优化
- **验证导向**: 专为硬件验证工程师设计的工作流
- **工具集成**: 与主流EDA工具的无缝集成能力

### 3. 智能收敛算法
- **自适应策略**: 根据覆盖率状态动态调整生成策略
- **停滞检测**: 智能识别并处理覆盖率收敛停滞
- **质量保证**: 多维度代码质量评估和优化

## ⚡ 快速开始

```bash
# 1. 进入项目目录
cd /nfs/home/wuyuanlong/priv_selfcode

# 2. 运行端到端演示
python end_to_end_pipeline.py

# 3. 查看结果
ls pipeline_results/
```

## 📊 预期成果

### 效率提升
- **开发效率**: 预期提升70-80%覆盖率代码开发效率
- **覆盖率质量**: 发现更多边界情况和潜在问题
- **收敛速度**: 更快达到高覆盖率目标

### 研究价值
- **方法创新**: AI驱动的硬件验证方法学
- **工具贡献**: 开源的RISC-V验证AI工具链
- **学术影响**: 推动硬件验证自动化发展

## 🔬 技术特色

### 课程学习训练
```python
# 渐进式复杂度训练
complexity_levels = [1, 2, 3, 4, 5]  # 从简单到复杂
for level in complexity_levels:
    train_on_complexity_level(level)
```

### 智能反馈机制
```python
# 基于覆盖率状态的策略调整
if convergence_state == "stagnated":
    strategy = "diversification_exploration"
elif convergence_state == "slow_converging":
    strategy = "targeted_acceleration"
```

### 多维质量评估
```python
quality_score = (
    structure_quality * 0.3 +
    coverage_effectiveness * 0.4 +
    code_correctness * 0.3
)
```

## Technology Stack
- **NLP**: Transformers, LangChain, PDF parsing
- **Code Gen**: CodeT5, StarCoder, custom fine-tuning
- **RL**: PPO, Actor-Critic methods
- **Infrastructure**: Python, PyTorch, Weights & Biases

## Dataset Requirements
- RISC-V specifications (ISA, privileged, vector extensions)
- Existing verification code corpus
- Coverage reports and metrics
- Tool documentation and APIs
