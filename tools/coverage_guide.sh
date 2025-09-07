#!/bin/bash

# 覆盖率驱动测试收敛系统 - 使用指南
# Coverage-Driven Test Convergence System - User Guide

echo "🎯 Spike覆盖率驱动测试收敛系统"
echo "基于论文: Test Selection For RTL Coverage By Unsupervised Learning"
echo "================================================================"
echo

# 显示帮助信息
show_help() {
    echo "📚 使用方法:"
    echo "  $0 [命令] [选项]"
    echo
    echo "🚀 快速开始:"
    echo "  $0 verify          # 验证环境配置"
    echo "  $0 demo            # 运行演示模式"
    echo "  $0 run             # 开始完整收敛过程"
    echo
    echo "🔧 高级选项:"
    echo "  $0 test-only       # 仅运行测试选择"
    echo "  $0 analyze         # 分析现有结果"
    echo
    echo "📊 自定义参数:"
    echo "  --framework DIR    # HypTest框架路径"
    echo "  --target RATIO     # 目标覆盖率 (0.0-1.0)"
    echo "  --ratio RATIO      # 测试选择比例 (0.0-1.0)"
    echo "  --iterations NUM   # 最大迭代次数"
    echo
    echo "💡 示例:"
    echo "  $0 demo --target 0.85"
    echo "  $0 run --framework ./my_hyptest --ratio 0.2"
    echo
}

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# 检查核心文件
check_core_files() {
    local missing=false
    
    if [[ ! -f "$SCRIPT_DIR/start_coverage_convergence.sh" ]]; then
        echo "❌ 缺少核心启动脚本: start_coverage_convergence.sh"
        missing=true
    fi
    
    if [[ ! -f "$SCRIPT_DIR/verify_environment.sh" ]]; then
        echo "❌ 缺少环境验证脚本: verify_environment.sh"
        missing=true
    fi
    
    if [[ ! -f "$SCRIPT_DIR/spike_coverage_test_selector.py" ]]; then
        echo "❌ 缺少核心测试选择器: spike_coverage_test_selector.py"
        missing=true
    fi
    
    if [[ "$missing" == true ]]; then
        echo "请确保在正确的目录中运行此脚本"
        exit 1
    fi
}

# 主要命令处理
case "${1:-help}" in
    "verify"|"check")
        echo "🔍 验证系统环境..."
        echo
        check_core_files
        exec "$SCRIPT_DIR/verify_environment.sh"
        ;;
    
    "demo")
        echo "🎬 启动演示模式..."
        echo "这将运行一个小规模的覆盖率收敛演示"
        echo
        check_core_files
        shift
        exec "$SCRIPT_DIR/start_coverage_convergence.sh" --demo "$@"
        ;;
    
    "run"|"start")
        echo "🚀 开始完整覆盖率收敛过程..."
        echo "这可能需要较长时间，请耐心等待"
        echo
        check_core_files
        shift
        exec "$SCRIPT_DIR/start_coverage_convergence.sh" "$@"
        ;;
    
    "test-only")
        echo "🧪 仅运行测试选择（不进行收敛）..."
        echo
        check_core_files
        shift
        exec "$SCRIPT_DIR/start_coverage_convergence.sh" --test-only "$@"
        ;;
    
    "analyze")
        echo "📊 分析现有结果..."
        echo
        check_core_files
        shift
        exec "$SCRIPT_DIR/start_coverage_convergence.sh" --analyze-only "$@"
        ;;
    
    "help"|"-h"|"--help")
        show_help
        ;;
    
    *)
        echo "❓ 未知命令: $1"
        echo
        show_help
        exit 1
        ;;
esac
