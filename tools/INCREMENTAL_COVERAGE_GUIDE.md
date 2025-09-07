# 增量覆盖率分析使用指南

## 概述

增量覆盖率分析允许你在添加新测试用例后，叠加查看覆盖率的提升情况，更精确地识别哪些代码仍未被测试覆盖。

## 主要功能

### 1. 覆盖率快照保存
保存当前测试运行后的覆盖率状态，作为后续比较的基线。

### 2. 增量分析
比较新测试运行与之前快照的覆盖率差异，显示：
- 新增覆盖的代码行
- 仍未覆盖的代码行  
- 覆盖率回归情况
- 整体覆盖率提升

### 3. 趋势分析
跟踪多次测试运行的覆盖率增长趋势。

## 使用方法

### 基本工作流程

#### 1. 建立基线
```bash
# 运行你的基础测试套件
make test_basic
# 或者运行任何生成.gcda文件的测试

# 保存基线覆盖率快照
python3 line_coverage_bug_detector.py --snapshot "basic_tests"
```

#### 2. 添加测试并分析增量
```bash
# 运行额外的测试用例
make test_advanced

# 进行增量分析
python3 line_coverage_bug_detector.py --incremental "advanced_tests"
```

#### 3. 继续添加更多测试
```bash
# 运行边界测试
make test_edge_cases

# 再次分析增量
python3 line_coverage_bug_detector.py --incremental "edge_case_tests"
```

### 高级用法

#### 使用 IncrementalCoverageAnalyzer 类
```python
from incremental_coverage_analyzer import IncrementalCoverageAnalyzer

analyzer = IncrementalCoverageAnalyzer()

# 在每次测试运行后保存快照
analyzer.save_current_coverage_snapshot("test_session_1")
# ... 运行更多测试 ...
analyzer.save_current_coverage_snapshot("test_session_2")

# 生成完整的增量分析报告
report = analyzer.generate_incremental_report()
analyzer.print_incremental_summary(report)
```

## 输出文件说明

### 快照文件
- `coverage_snapshot_TIMESTAMP_TESTNAME.json`: 特定测试的覆盖率快照
- `coverage_baseline.json`: 当前基线数据

### 分析报告
- `incremental_analysis_TESTNAME.json`: 增量分析详细报告
- `incremental_coverage_analysis.json`: 完整增量分析报告

### 快照目录
- `coverage_snapshots/TIMESTAMP_TESTNAME/`: 包含gcda文件的快照目录

## 报告内容解读

### 增量分析报告包含
1. **整体覆盖率变化**
   - 基线覆盖率 vs 当前覆盖率
   - 改善程度 (百分点)
   - 新增覆盖行数

2. **文件级别改善**
   - 每个文件的覆盖率变化
   - 改善最大的文件排名

3. **新增覆盖代码**
   - 具体新覆盖的文件和行号
   - 按文件分组显示

4. **仍未覆盖代码**
   - 经过多轮测试仍未覆盖的代码
   - 按风险级别分类

## 实际使用场景

### 场景1: 渐进式测试开发
```bash
# 第一轮：基础功能测试
make test_basic
python3 line_coverage_bug_detector.py --snapshot "round1_basic"

# 第二轮：错误处理测试  
make test_error_handling
python3 line_coverage_bug_detector.py --incremental "round2_error_handling"

# 第三轮：边界条件测试
make test_edge_cases  
python3 line_coverage_bug_detector.py --incremental "round3_edge_cases"
```

### 场景2: 团队协作测试
```bash
# 开发者A的测试
python3 line_coverage_bug_detector.py --snapshot "dev_a_tests"

# 开发者B添加测试
python3 line_coverage_bug_detector.py --incremental "dev_b_tests"  

# QA团队补充测试
python3 line_coverage_bug_detector.py --incremental "qa_tests"
```

### 场景3: 持续集成
```bash
# 在CI/CD管道中
./run_tests.sh
python3 line_coverage_bug_detector.py --incremental "ci_build_$BUILD_NUMBER"
```

## 最佳实践

### 1. 命名规范
使用有意义的测试名称：
- `basic_functionality`
- `error_handling`  
- `edge_cases`
- `performance_tests`
- `integration_tests`

### 2. 定期清理
```bash
# 清理旧快照（保留最近10个）
find coverage_snapshots -type d -name "*_*" | sort | head -n -10 | xargs rm -rf
```

### 3. 关注趋势
- 监控覆盖率增长是否放缓
- 识别难以覆盖的代码区域
- 优先处理高风险未覆盖代码

### 4. 与Bug检测结合
```bash
# 在每次增量分析后运行bug检测
python3 line_coverage_bug_detector.py --incremental "new_tests"
python3 uncovered_code_analyzer.py  # 分析剩余未覆盖代码的bug风险
```

## 故障排除

### 1. 没有找到gcda文件
确保测试运行时使用了覆盖率编译选项：
```bash
gcc -fprofile-arcs -ftest-coverage -o test_program test.c
```

### 2. 覆盖率数据不准确
可能需要清理之前的覆盖率数据：
```bash
find . -name "*.gcda" -delete
# 重新运行测试
```

### 3. 内存不足
对于大型项目，可以分批处理：
```bash
# 只分析特定目录
python3 line_coverage_bug_detector.py --incremental "test" --dir "src/critical"
```

## 与其他工具集成

### 与 lcov 集成
```bash
# 生成lcov报告
lcov --capture --directory . --output-file coverage.info
genhtml coverage.info --output-directory coverage_html

# 然后运行增量分析
python3 line_coverage_bug_detector.py --incremental "lcov_test"
```

### 与 IDE 集成
在VS Code中可以通过任务配置：
```json
{
    "label": "Incremental Coverage Analysis",
    "type": "shell", 
    "command": "python3 line_coverage_bug_detector.py --incremental ${input:testName}",
    "group": "test"
}
```
