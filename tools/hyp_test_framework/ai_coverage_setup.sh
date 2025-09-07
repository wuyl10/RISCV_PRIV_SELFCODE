#!/bin/bash
# AI测试用例覆盖率分析脚本

echo "🚀 开始AI测试用例覆盖率分析"
echo "=================================="

# 切换到hyp_test_framework目录
cd /nfs/home/wuyuanlong/priv_selfcode/tools/hyp_test_framework

echo "📋 当前AI测试文件:"
ls -la ai_*.c | sed 's/^/  /'
echo

# 检查AI测试文件行数
echo "📊 AI测试代码量统计:"
wc -l ai_*.c | sed 's/^/  /'
echo

# 清理之前的构建
echo "🧹 清理之前的构建文件..."
make clean PLAT=spike
echo

# 检查是否需要修改Makefile以支持覆盖率
echo "🔧 准备支持覆盖率的编译..."

# 创建覆盖率版本的Makefile备份
if [ ! -f "Makefile.coverage" ]; then
    echo "📄 创建覆盖率编译版本..."
    cp Makefile Makefile.coverage
    
    # 修改CFLAGS以包含覆盖率选项
    sed -i 's/CFLAGS = \$(GENERIC_FLAGS)/CFLAGS = $(GENERIC_FLAGS) -fprofile-arcs -ftest-coverage/' Makefile.coverage
    sed -i 's/LDFLAGS = -ffreestanding -nostartfiles -static \$(GENERIC_FLAGS)/LDFLAGS = -ffreestanding -nostartfiles -static $(GENERIC_FLAGS) -lgcov/' Makefile.coverage
    
    echo "✅ 覆盖率版本Makefile创建完成"
else
    echo "📄 覆盖率版本Makefile已存在"
fi

echo
echo "💡 接下来的步骤:"
echo "1. 使用覆盖率版本编译:"
echo "   make -f Makefile.coverage PLAT=spike"
echo
echo "2. 运行AI测试获取覆盖率数据:"
echo "   spike build/spike/rvh_test.elf"
echo
echo "3. 分析覆盖率:"
echo "   python3 ../line_coverage_bug_detector.py --snapshot 'ai_tests_baseline'"
echo
echo "4. 如需增量分析，添加更多测试后运行:"
echo "   python3 ../line_coverage_bug_detector.py --incremental 'ai_tests_enhanced'"
echo
