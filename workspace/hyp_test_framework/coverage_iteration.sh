#!/bin/bash
# HYP测试覆盖率迭代优化脚本

echo "🚀 HYP测试覆盖率迭代优化"
echo "=========================="

HYPS_DIR="/nfs/home/wuyuanlong/priv_selfcode/tools/hyp_test_framework"
TOOLS_DIR="/nfs/home/wuyuanlong/priv_selfcode/tools"

cd $HYPS_DIR

# 第一轮迭代 - 基础覆盖率提升
echo "📈 第一轮迭代: 基础覆盖率提升"
echo "目标: 将覆盖率从0.10%提升到1-2%"
echo

# 1. 编译当前AI测试
echo "🔧 编译当前AI测试..."
make clean PLAT=spike
make PLAT=spike

if [ $? -eq 0 ]; then
    echo "✅ 编译成功"
else
    echo "❌ 编译失败"
    exit 1
fi

# 2. 运行测试并生成覆盖率基线
echo "📊 运行测试并建立覆盖率基线..."
spike build/spike/rvh_test.elf

# 3. 分析覆盖率
echo "🔍 分析覆盖率数据..."
cd /nfs/home/wuyuanlong/priv_selfcode/tools/spike_coverage_test
python3 ../line_coverage_bug_detector.py --snapshot "iteration_1_baseline"

# 4. 显示当前状态
echo "📋 当前覆盖率状态:"
python3 ai_test_coverage_optimizer.py | grep "整体覆盖率\|高风险未覆盖"

echo
echo "💡 下一步行动建议:"
echo "1. 在ai_advanced_privilege_tests.c中添加128位浮点测试"
echo "2. 在ai_error_condition_tests.c中添加设备树错误处理" 
echo "3. 在ai_privileged_instruction_tests.c中添加陷阱处理测试"
echo "4. 添加内存分配器边界条件测试"
echo
echo "📝 执行命令:"
echo "   # 添加新测试后重新编译运行"
echo "   make clean PLAT=spike && make PLAT=spike"
echo "   spike build/spike/rvh_test.elf"
echo "   python3 ../line_coverage_bug_detector.py --incremental 'iteration_1_enhanced'"
