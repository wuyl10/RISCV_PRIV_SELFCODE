# 🎯 RISC-V 覆盖率迭代改进流程

## 📊 当前覆盖率基线状态

### 基线数据（2025年9月7日）
```
总体函数覆盖率: 609/11,110 (5.48%)
总执行轮次: 11次
关键指令覆盖率:
├── 分支指令: 12.5% (8/64)
├── 跳转指令: 10.0% (4/40)  
├── CSR指令:  8.3%  (4/48)
├── 逻辑指令: 5.7%  (85/1,484)
└── 系统指令: 2.1%  (1/48)
```

## 🔄 覆盖率迭代策略

### 第1阶段：基线建立 ✅ **已完成**
```bash
# 当前状态
cd /nfs/home/wuyuanlong/priv_selfcode/workspace/hyp_test_framework
make PLAT=spike && spike build/spike/rvh_test.elf

# 结果：建立了5.48%的覆盖率基线
```

### 第2阶段：增量改进目标 🎯 **进行中**
**目标**: 从5.48% → 10-15%

#### 2.1 识别覆盖空白
```bash
# 分析未覆盖的高价值指令
cd /nfs/home/wuyuanlong/priv_selfcode/tools
python3 coverage_driven_test_generator.py --analyze-gaps

# 重点关注：
# - 特权指令 (当前2.5%)
# - 系统调用 (当前2.1%) 
# - 异常处理路径
# - 向量指令 (当前0%)
```

#### 2.2 生成针对性测试
```bash
# 基于覆盖率反馈生成新测试
python3 coverage_driven_test_generator.py --target-category=system
python3 coverage_driven_test_generator.py --target-category=privileged
python3 coverage_driven_test_generator.py --target-category=vector
```

#### 2.3 增量验证
```bash
# 保存当前快照
python3 incremental_coverage_analyzer.py --snapshot baseline_v1

# 运行新测试
spike new_generated_tests.elf

# 分析增量
python3 incremental_coverage_analyzer.py --compare baseline_v1
```

## 🛠️ 具体迭代流程

### 迭代周期（建议每周期2-3天）

#### Day 1: 分析与规划
```bash
# 1. 分析当前覆盖状况
cd /nfs/home/wuyuanlong/priv_selfcode/workspace
python3 simple_coverage_analysis.py > current_status.txt

# 2. 识别优先改进目标
# 查看未覆盖的关键功能
grep "called 0" spike_coverage_data/*.gcov | head -20

# 3. 制定本轮迭代目标
# 例如：提升系统指令覆盖率 2.1% → 5%
```

#### Day 2: 测试生成与执行  
```bash
# 1. 生成针对性测试
cd /nfs/home/wuyuanlong/priv_selfcode/tools
python3 coverage_driven_test_generator.py \
    --focus-category=system \
    --target-improvement=3% \
    --output-dir=../workspace/generated_tests/

# 2. 编译新测试
cd ../workspace/generated_tests/
make PLAT=spike

# 3. 执行测试收集覆盖率
spike build/spike/new_tests.elf
```

#### Day 3: 验证与优化
```bash
# 1. 分析覆盖率提升
python3 incremental_coverage_analyzer.py --analyze-improvement

# 2. 验证功能正确性
# 确保新测试不仅提升覆盖率，还验证了功能

# 3. 更新基线
cp -r spike_coverage_data coverage_baseline_v2/
```

## 📈 迭代改进的具体方法

### 方法1: 指令分类覆盖
```python
# 按优先级顺序改进：
priorities = [
    'privileged',    # 特权指令 - 最高优先级
    'system',        # 系统调用
    'exception',     # 异常处理  
    'memory',        # 内存管理
    'vector',        # 向量扩展
    'crypto'         # 密码学扩展
]
```

### 方法2: 路径覆盖分析
```bash
# 识别未执行的代码路径
grep -n "####:" spike_coverage_data/*.gcov | \
grep -E "(if|while|for|switch)" | \
head -10
```

### 方法3: 边界测试生成
```python
# 生成边界值测试
test_scenarios = [
    'csr_boundary_values',      # CSR寄存器边界值
    'privilege_transitions',    # 特权级切换边界
    'memory_alignment_errors',  # 内存对齐错误
    'interrupt_nesting',        # 中断嵌套
    'exception_priorities'      # 异常优先级
]
```

## 🎯 预期迭代目标

### 短期目标（1-2周）
- **覆盖率**: 5.48% → 8-10%
- **重点**: 特权指令和系统调用覆盖

### 中期目标（1个月）  
- **覆盖率**: 10% → 15-20%
- **重点**: 异常处理和内存管理完整覆盖

### 长期目标（2-3个月）
- **覆盖率**: 20% → 30%+
- **重点**: 向量指令和扩展功能全覆盖

## 🔧 实际执行命令

### 启动下一轮迭代：
```bash
# 1. 当前状态分析
cd /nfs/home/wuyuanlong/priv_selfcode/workspace
python3 simple_coverage_analysis.py

# 2. 开始增量改进
cd ../tools
python3 coverage_driven_test_generator.py --start-iteration

# 3. 监控改进进展
python3 incremental_coverage_analyzer.py --monitor
```

这就是我们的覆盖率迭代改进策略！每个周期都会在现有基础上增加覆盖率，并确保功能正确性。🚀
