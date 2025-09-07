#!/bin/bash
# -*- coding: utf-8 -*-
"""
HypTest-Spike覆盖率驱动测试收敛系统启动脚本
基于论文"Test Selection For RTL Coverage By Unsupervised Learning From Fast Functional Simulation"

使用方法:
./start_coverage_convergence.sh [选项]
"""

set -e

# 默认配置
HYPTEST_DIR="hyp_test_framework"
SPIKE_PATH="spike"
MAX_ITERATIONS=10
TARGET_COVERAGE=0.85
SELECTION_RATIO=0.2
OUTPUT_DIR="coverage_convergence_results"
VERBOSE=false

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 使用说明
show_usage() {
    cat << EOF
HypTest-Spike覆盖率驱动测试收敛系统

基于论文"Test Selection For RTL Coverage By Unsupervised Learning From Fast Functional Simulation"
实现智能测试选择和覆盖率收敛

使用方法: $0 [选项]

选项:
    -h, --help              显示此帮助信息
    -f, --framework DIR     指定HypTest框架目录 (默认: hyp_test_framework)
    -s, --spike PATH        指定Spike模拟器路径 (默认: spike)
    -i, --iterations NUM    最大迭代次数 (默认: 10)
    -t, --target RATIO      目标覆盖率 (0.0-1.0, 默认: 0.85)
    -r, --ratio RATIO       测试选择比例 (0.0-1.0, 默认: 0.2)
    -o, --output DIR        输出目录 (默认: coverage_convergence_results)
    -v, --verbose           详细输出
    --demo                  运行演示模式
    --test-only             仅运行测试选择，不进行收敛
    --analyze-only          仅分析现有结果

示例:
    # 使用默认配置运行
    $0
    
    # 自定义配置运行
    $0 -f ./my_hyptest -t 0.9 -i 15
    
    # 运行演示
    $0 --demo
    
    # 仅进行测试选择
    $0 --test-only -f ./hyp_test_framework

EOF
}

# 检查依赖
check_dependencies() {
    log_info "检查系统依赖..."
    
    # 检查Python
    if ! command -v python3 &> /dev/null; then
        log_error "Python3 未找到，请安装Python3"
        exit 1
    fi
    
    # 检查必要的Python包
    python3 -c "import numpy, sklearn, matplotlib" 2>/dev/null || {
        log_error "缺少必要的Python包，请安装: numpy, scikit-learn, matplotlib"
        log_info "安装命令: pip3 install numpy scikit-learn matplotlib pandas"
        exit 1
    }
    
    # 检查Spike
    if ! command -v "$SPIKE_PATH" &> /dev/null; then
        log_warning "Spike模拟器未找到: $SPIKE_PATH"
        log_info "请确保Spike已正确安装并在PATH中"
    fi
    
    # 检查RISC-V工具链
    if ! command -v riscv64-unknown-elf-gcc &> /dev/null; then
        log_warning "RISC-V工具链未找到"
        log_info "请确保RISC-V工具链已正确安装"
    fi
    
    log_success "依赖检查完成"
}

# 检查HypTest框架
check_hyptest_framework() {
    log_info "检查HypTest框架..."
    
    if [ ! -d "$HYPTEST_DIR" ]; then
        log_error "HypTest框架目录未找到: $HYPTEST_DIR"
        exit 1
    fi
    
    if [ ! -f "$HYPTEST_DIR/Makefile" ]; then
        log_error "HypTest框架Makefile未找到"
        exit 1
    fi
    
    log_success "HypTest框架检查完成"
}

# 准备工作环境
prepare_environment() {
    log_info "准备工作环境..."
    
    # 创建输出目录
    mkdir -p "$OUTPUT_DIR"
    
    # 检查配置文件
    if [ ! -f "coverage_config.json" ]; then
        log_info "创建默认配置文件: coverage_config.json"
        cat > coverage_config.json << 'EOF'
{
  "coverage_targets": {
    "global": {
      "target_percentage": 85.0,
      "minimum_acceptable": 70.0
    },
    "categories": {
      "privilege": {"target_percentage": 95.0, "priority": 10},
      "csr": {"target_percentage": 90.0, "priority": 9},
      "interrupt": {"target_percentage": 88.0, "priority": 9},
      "memory": {"target_percentage": 85.0, "priority": 8}
    }
  },
  "convergence_control": {
    "global_params": {
      "max_total_iterations": 20,
      "convergence_threshold": 0.5,
      "stagnation_limit": 3,
      "minimum_improvement": 1.0
    }
  }
}
EOF
    fi
    
    log_success "环境准备完成"
}

# 运行演示模式
run_demo() {
    log_info "运行演示模式..."
    
    # 编译测试用例
    log_info "编译测试用例..."
    cd "$HYPTEST_DIR"
    make PLAT=spike LOG_LEVEL=LOG_DETAIL CROSS_COMPILE=riscv64-unknown-elf- -j || {
        log_error "测试编译失败"
        exit 1
    }
    cd ..
    
    # 运行基本的测试选择演示
    log_info "运行测试选择演示..."
    python3 spike_coverage_test_selector.py \
        --test-pool "$HYPTEST_DIR/build/spike" \
        --selection-ratio 0.3 \
        --output-dir "$OUTPUT_DIR/demo"
    
    log_success "演示完成，结果保存在 $OUTPUT_DIR/demo"
}

# 运行测试选择
run_test_selection() {
    log_info "运行Spike覆盖率测试选择..."
    
    # 编译测试用例
    log_info "编译HypTest测试用例..."
    cd "$HYPTEST_DIR"
    make PLAT=spike LOG_LEVEL=LOG_DETAIL CROSS_COMPILE=riscv64-unknown-elf- -j || {
        log_error "测试编译失败"
        exit 1
    }
    cd ..
    
    # 运行测试选择
    python3 spike_coverage_test_selector.py \
        --test-pool "$HYPTEST_DIR/build/spike" \
        --selection-ratio "$SELECTION_RATIO" \
        --output-dir "$OUTPUT_DIR/test_selection"
    
    log_success "测试选择完成"
}

# 运行完整收敛
run_full_convergence() {
    log_info "运行完整的覆盖率收敛过程..."
    
    python3 hyptest_spike_integration.py \
        --framework-dir "$HYPTEST_DIR" \
        --spike-path "$SPIKE_PATH" \
        --max-iterations "$MAX_ITERATIONS" \
        --target-coverage "$TARGET_COVERAGE" \
        --selection-ratio "$SELECTION_RATIO" \
        --output-dir "$OUTPUT_DIR"
    
    log_success "覆盖率收敛完成"
}

# 分析结果
analyze_results() {
    log_info "分析覆盖率收敛结果..."
    
    if [ -f "$OUTPUT_DIR/final_integration_report.json" ]; then
        log_info "生成结果分析..."
        python3 -c "
import json
import sys

try:
    with open('$OUTPUT_DIR/final_integration_report.json', 'r') as f:
        report = json.load(f)
    
    summary = report.get('integration_summary', {})
    efficiency = report.get('efficiency_metrics', {})
    
    print('\n=== 覆盖率收敛结果分析 ===')
    print(f'总迭代次数: {summary.get(\"total_iterations\", 0)}')
    print(f'最终覆盖率: {summary.get(\"final_coverage\", 0):.1%}')
    print(f'目标覆盖率: {summary.get(\"target_coverage\", 0):.1%}')
    print(f'是否收敛: {\"是\" if summary.get(\"convergence_achieved\", False) else \"否\"}')
    print(f'收敛原因: {summary.get(\"convergence_reason\", \"未知\")}')
    print(f'生成测试总数: {efficiency.get(\"total_tests_generated\", 0)}')
    print(f'选择测试总数: {efficiency.get(\"total_tests_selected\", 0)}')
    print(f'选择效率: {efficiency.get(\"selection_efficiency\", 0):.1%}')
    print(f'每测试覆盖率: {efficiency.get(\"coverage_per_test\", 0):.3f}')
    
except Exception as e:
    print(f'分析失败: {e}')
    sys.exit(1)
"
        
        # 检查HTML报告
        if [ -f "$OUTPUT_DIR/integration_report.html" ]; then
            log_success "详细报告已生成: $OUTPUT_DIR/integration_report.html"
        fi
        
    else
        log_warning "未找到结果文件，可能收敛过程未完成"
    fi
}

# 解析命令行参数
parse_arguments() {
    while [[ $# -gt 0 ]]; do
        case $1 in
            -h|--help)
                show_usage
                exit 0
                ;;
            -f|--framework)
                HYPTEST_DIR="$2"
                shift 2
                ;;
            -s|--spike)
                SPIKE_PATH="$2"
                shift 2
                ;;
            -i|--iterations)
                MAX_ITERATIONS="$2"
                shift 2
                ;;
            -t|--target)
                TARGET_COVERAGE="$2"
                shift 2
                ;;
            -r|--ratio)
                SELECTION_RATIO="$2"
                shift 2
                ;;
            -o|--output)
                OUTPUT_DIR="$2"
                shift 2
                ;;
            -v|--verbose)
                VERBOSE=true
                shift
                ;;
            --demo)
                MODE="demo"
                shift
                ;;
            --test-only)
                MODE="test-only"
                shift
                ;;
            --analyze-only)
                MODE="analyze-only"
                shift
                ;;
            *)
                log_error "未知选项: $1"
                show_usage
                exit 1
                ;;
        esac
    done
}

# 主函数
main() {
    log_info "启动HypTest-Spike覆盖率驱动测试收敛系统"
    log_info "基于论文: Test Selection For RTL Coverage By Unsupervised Learning"
    
    # 显示配置
    cat << EOF

=== 当前配置 ===
HypTest目录: $HYPTEST_DIR
Spike路径: $SPIKE_PATH
最大迭代: $MAX_ITERATIONS
目标覆盖率: $TARGET_COVERAGE
选择比例: $SELECTION_RATIO
输出目录: $OUTPUT_DIR
运行模式: ${MODE:-full}

EOF
    
    # 执行相应模式
    case "${MODE:-full}" in
        demo)
            check_dependencies
            check_hyptest_framework
            prepare_environment
            run_demo
            ;;
        test-only)
            check_dependencies
            check_hyptest_framework
            prepare_environment
            run_test_selection
            ;;
        analyze-only)
            analyze_results
            ;;
        full)
            check_dependencies
            check_hyptest_framework
            prepare_environment
            run_full_convergence
            analyze_results
            ;;
        *)
            log_error "未知运行模式: $MODE"
            exit 1
            ;;
    esac
    
    log_success "系统运行完成！"
    
    # 显示结果位置
    if [ -d "$OUTPUT_DIR" ]; then
        log_info "结果文件位置: $OUTPUT_DIR"
        log_info "可查看以下文件:"
        ls -la "$OUTPUT_DIR"/ 2>/dev/null || true
    fi
}

# 脚本开始执行
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    parse_arguments "$@"
    main
fi
