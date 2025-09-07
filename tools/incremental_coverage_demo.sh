#!/bin/bash
# 增量覆盖率分析演示脚本

echo "🚀 增量覆盖率分析演示"
echo "=================================="

# 检查是否在正确的目录
if [ ! -f "line_coverage_bug_detector.py" ]; then
    echo "❌ 请在包含 line_coverage_bug_detector.py 的目录中运行此脚本"
    exit 1
fi

echo "📋 演示流程:"
echo "1. 运行基础测试并保存覆盖率快照"
echo "2. 运行额外测试用例"
echo "3. 进行增量分析，查看覆盖率提升"
echo

# 步骤1: 保存基线覆盖率
echo "📸 步骤1: 保存当前覆盖率作为基线..."
python3 line_coverage_bug_detector.py --snapshot "baseline"

if [ $? -eq 0 ]; then
    echo "✅ 基线快照保存成功"
else
    echo "❌ 基线快照保存失败"
    exit 1
fi

echo
echo "💡 现在你可以:"
echo "   1. 运行新的测试用例"
echo "   2. 使用以下命令查看覆盖率增长:"
echo "      python3 line_coverage_bug_detector.py --incremental test_name"
echo
echo "🔍 示例工作流程:"
echo "   # 运行基础测试"
echo "   make test_basic"
echo "   python3 line_coverage_bug_detector.py --snapshot basic_tests"
echo
echo "   # 运行更多测试"
echo "   make test_advanced" 
echo "   python3 line_coverage_bug_detector.py --incremental advanced_tests"
echo
echo "   # 再运行边界测试"
echo "   make test_edge_cases"
echo "   python3 line_coverage_bug_detector.py --incremental edge_case_tests"

echo
echo "📊 查看增量分析结果:"
echo "   - incremental_analysis_*.json  (增量分析报告)"
echo "   - coverage_snapshot_*.json     (覆盖率快照)"
echo "   - coverage_baseline.json       (当前基线)"
