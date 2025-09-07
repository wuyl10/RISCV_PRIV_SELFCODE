# AI驱动RISC-V特权指令验证系统部署指南

## 🎯 系统概述

本系统实现了一个完整的AI驱动RISC-V特权指令验证代码自动生成框架，包含三个核心AI组件：

1. **规范理解AI** - 从RISC-V手册PDF提取测试需求
2. **代码生成AI** - 基于工具API和需求生成SystemVerilog覆盖率代码  
3. **覆盖率反馈AI** - 根据覆盖率结果优化代码生成策略

## 🛠️ 环境配置

### 系统要求
- Python 3.8+
- 8GB+ RAM
- GPU支持（可选，用于加速模型训练）

### 依赖安装

```bash
# 基础依赖
pip install torch transformers sentence-transformers
pip install numpy matplotlib pandas
pip install spacy nltk
pip install PyMuPDF  # 用于PDF解析

# 下载spaCy英文模型
python -m spacy download en_core_web_sm

# 科学计算支持
pip install scikit-learn scipy

# 可视化增强
pip install seaborn plotly
```

## 🚀 快速开始

### 1. 运行演示版本

```bash
cd /nfs/home/wuyuanlong/priv_selfcode
python end_to_end_pipeline.py
```

这将运行一个完整的演示，使用预定义的RISC-V特权指令需求。

### 2. 使用真实PDF规范

```bash
# 将RISC-V规范PDF放到指定位置
python end_to_end_pipeline.py --spec-pdf /path/to/riscv-privileged-spec.pdf
```

### 3. 自定义配置运行

```python
from end_to_end_pipeline import EndToEndPipeline, PipelineConfig

config = PipelineConfig(
    workspace_path="/your/workspace/path",
    max_iterations=100,        # 最大迭代次数
    convergence_threshold=95.0, # 收敛阈值(%)
    stagnation_limit=20,       # 停滞检测窗口
    enable_visualization=True   # 启用可视化
)

pipeline = EndToEndPipeline(config)
result = pipeline.run_full_pipeline("/path/to/spec.pdf")
```

## 📋 使用流程

### 步骤1：准备规范文档
将RISC-V特权架构规范PDF放置在可访问的路径中。系统会自动：
- 解析PDF内容
- 提取测试相关的章节
- 识别特权级别和指令类型
- 生成结构化的测试需求

### 步骤2：运行管道
系统将自动执行以下循环：
1. 基于当前需求生成SystemVerilog覆盖率代码
2. 模拟运行并评估覆盖率
3. 分析覆盖率gaps并生成反馈
4. 调整生成策略并进入下一轮

### 步骤3：分析结果
系统会在 `pipeline_results/` 目录下生成：
- 每轮迭代的生成代码
- 覆盖率趋势图
- 收敛分析报告
- 最终综合报告

## 📊 输出文件说明

```
pipeline_results/
├── iteration_001/
│   ├── generated_code.sv      # 生成的SystemVerilog代码
│   └── result.json           # 迭代结果元数据
├── iteration_002/
│   └── ...
├── coverage_trends.png       # 覆盖率趋势可视化
├── comprehensive_report.md   # 综合分析报告
├── final_report.json        # 最终结果摘要
└── pipeline_YYYYMMDD_HHMMSS.log  # 执行日志
```

## 🔧 高级配置

### 自定义代码生成模板

编辑 `riscv_spec_parser.py` 中的 `SpecificationToCodeGenerator` 类：

```python
def load_code_templates(self) -> Dict[str, str]:
    return {
        "custom_coverage": '''
        // 您的自定义覆盖率模板
        covergroup custom_cg @(posedge clk);
            // ...
        endgroup
        '''
    }
```

### 调整反馈策略

修改 `intelligent_coverage_feedback.py` 中的优化策略：

```python
def handle_stagnation(self, snapshot: CoverageSnapshot) -> List[OptimizationAction]:
    # 自定义停滞处理策略
    actions = []
    # 添加您的策略逻辑
    return actions
```

### 集成外部仿真器

替换 `end_to_end_pipeline.py` 中的模拟评估函数：

```python
def simulate_coverage_evaluation(self, generated_code: str) -> Dict[str, float]:
    # 调用真实的仿真器
    # 例如：VCS, ModelSim, Verilator等
    return self.run_external_simulator(generated_code)
```

## 📈 性能优化建议

### 1. 模型训练优化
- 使用GPU加速训练
- 实施课程学习策略
- 采用迁移学习预训练模型

### 2. 覆盖率评估优化
- 并行运行多个仿真
- 使用增量覆盖率分析
- 实施智能采样策略

### 3. 内存管理
- 限制历史数据保存量
- 使用增量模型更新
- 实施数据压缩存储

## 🧪 实验配置建议

### 小规模验证
```python
config = PipelineConfig(
    max_iterations=20,
    convergence_threshold=80.0,
    stagnation_limit=5
)
```

### 中等规模项目
```python
config = PipelineConfig(
    max_iterations=50,
    convergence_threshold=90.0,
    stagnation_limit=10
)
```

### 大规模研究项目
```python
config = PipelineConfig(
    max_iterations=200,
    convergence_threshold=95.0,
    stagnation_limit=20
)
```

## 🐛 常见问题解决

### Q: PDF解析失败
**A:** 检查PDF文件格式和权限，确保安装了PyMuPDF库

### Q: 模型训练内存不足
**A:** 减小batch_size，使用模型量化，或增加虚拟内存

### Q: 覆盖率收敛缓慢
**A:** 调整学习率，增加探索策略，或使用更复杂的奖励函数

### Q: 生成代码质量差
**A:** 增加训练数据，使用更大的预训练模型，或改进代码模板

## 📚 扩展开发

### 添加新的指令类型支持
1. 在 `riscv_spec_parser.py` 中添加新的指令模式识别
2. 在 `SpecificationToCodeGenerator` 中添加相应的代码模板
3. 更新覆盖率反馈策略

### 集成新的仿真工具
1. 创建新的仿真器接口类
2. 实现覆盖率数据解析
3. 更新管道配置

### 添加可视化功能
1. 扩展 `CoverageVisualization` 类
2. 添加新的图表类型
3. 集成交互式仪表板

## 📞 技术支持

遇到问题时，请检查：
1. 日志文件中的详细错误信息
2. 依赖库版本兼容性
3. 系统资源使用情况

建议在Issues中提供：
- 完整的错误日志
- 系统环境信息
- 重现步骤

## 🔮 未来发展方向

1. **多模态学习** - 结合代码、文档和仿真结果的联合学习
2. **强化学习增强** - 更复杂的奖励函数和策略优化
3. **实时适应** - 在线学习和动态策略调整
4. **云端部署** - 分布式训练和推理服务
5. **标准化接口** - 与主流EDA工具的标准化集成

---

🎯 **目标：通过AI自动化，将RISC-V特权指令验证的覆盖率开发效率提升70-80%，同时发现更多边界情况和潜在bug。**
