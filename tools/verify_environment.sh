#!/bin/bash

# 验证覆盖率驱动测试收敛系统环境
# Verify environment for coverage-driven test convergence system

echo "🔍 验证覆盖率驱动测试收敛系统环境..."
echo "======================================================="

# 检查基本命令和工具
check_command() {
    local cmd="$1"
    local desc="$2"
    
    if command -v "$cmd" &> /dev/null; then
        echo "✅ $desc: $(which $cmd)"
        if [[ "$cmd" == "spike" ]]; then
            echo "   版本信息: $(spike --help 2>&1 | head -1 || echo '无法获取版本')"
        elif [[ "$cmd" == "riscv64-unknown-elf-gcc" ]]; then
            echo "   版本信息: $(riscv64-unknown-elf-gcc --version 2>&1 | head -1 || echo '无法获取版本')"
        elif [[ "$cmd" == "python3" ]]; then
            echo "   版本信息: $(python3 --version 2>&1 || echo '无法获取版本')"
        fi
    else
        echo "❌ $desc: 未找到"
        return 1
    fi
}

# 检查Python包
check_python_package() {
    local package="$1"
    local desc="$2"
    
    if python3 -c "import $package" &> /dev/null; then
        local version=$(python3 -c "import $package; print(getattr($package, '__version__', 'unknown'))" 2>/dev/null)
        echo "✅ $desc: 已安装 (版本: $version)"
    else
        echo "❌ $desc: 未安装"
        echo "   安装命令: pip3 install $package"
        return 1
    fi
}

# 检查文件存在
check_file() {
    local file="$1"
    local desc="$2"
    
    if [[ -f "$file" ]]; then
        echo "✅ $desc: $file"
    else
        echo "❌ $desc: $file (文件不存在)"
        return 1
    fi
}

# 检查目录存在
check_directory() {
    local dir="$1"
    local desc="$2"
    
    if [[ -d "$dir" ]]; then
        echo "✅ $desc: $dir"
    else
        echo "❌ $desc: $dir (目录不存在)"
        return 1
    fi
}

echo
echo "🔧 基本工具检查"
echo "----------------"
TOOLS_OK=true

check_command "python3" "Python 3" || TOOLS_OK=false
check_command "pip3" "pip3 包管理器" || TOOLS_OK=false
check_command "spike" "Spike RISC-V 模拟器" || TOOLS_OK=false
check_command "riscv64-unknown-elf-gcc" "RISC-V GCC 编译器" || TOOLS_OK=false
check_command "make" "Make 构建工具" || TOOLS_OK=false

echo
echo "📦 Python依赖检查"
echo "----------------"
PYTHON_OK=true

check_python_package "numpy" "NumPy 数值计算库" || PYTHON_OK=false
check_python_package "sklearn" "Scikit-learn 机器学习库" || PYTHON_OK=false
check_python_package "matplotlib" "Matplotlib 绘图库" || PYTHON_OK=false
check_python_package "pandas" "Pandas 数据处理库" || PYTHON_OK=false

echo
echo "📁 核心文件检查"
echo "----------------"
FILES_OK=true

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

check_file "$SCRIPT_DIR/spike_coverage_test_selector.py" "核心测试选择器" || FILES_OK=false
check_file "$SCRIPT_DIR/coverage_driven_test_generator.py" "覆盖率驱动测试生成器" || FILES_OK=false
check_file "$SCRIPT_DIR/hyptest_spike_integration.py" "HypTest集成系统" || FILES_OK=false
check_file "$SCRIPT_DIR/start_coverage_convergence.sh" "启动脚本" || FILES_OK=false
check_file "$SCRIPT_DIR/coverage_config.json" "覆盖率配置文件" || FILES_OK=false

echo
echo "🏗️ 工作环境检查"
echo "----------------"
ENV_OK=true

# 检查HypTest框架 (可选)
if [[ -d "hyp_test_framework" ]] || [[ -d "../hyp_test_framework" ]]; then
    if [[ -d "hyp_test_framework" ]]; then
        check_directory "hyp_test_framework" "HypTest框架目录"
    else
        check_directory "../hyp_test_framework" "HypTest框架目录"
    fi
else
    echo "⚠️  HypTest框架目录: 未找到 (可用 --framework 指定)"
fi

# 检查写权限
if [[ -w "." ]]; then
    echo "✅ 当前目录写权限: 可写"
else
    echo "❌ 当前目录写权限: 不可写"
    ENV_OK=false
fi

# 检查内存 (Linux)
if [[ -f "/proc/meminfo" ]]; then
    MEM_TOTAL=$(grep MemTotal /proc/meminfo | awk '{print $2}')
    MEM_GB=$((MEM_TOTAL / 1024 / 1024))
    if [[ $MEM_GB -ge 4 ]]; then
        echo "✅ 系统内存: ${MEM_GB}GB (充足)"
    else
        echo "⚠️  系统内存: ${MEM_GB}GB (可能不足，建议4GB+)"
    fi
fi

echo
echo "🎯 快速测试"
echo "----------"

# 测试Python导入
echo -n "测试Python模块导入..."
if python3 -c "
import numpy as np
from sklearn.ensemble import IsolationForest
import matplotlib.pyplot as plt
import pandas as pd
print('成功')
" 2>/dev/null; then
    echo " ✅"
else
    echo " ❌"
    echo "Python模块导入失败，请检查依赖安装"
    ENV_OK=false
fi

# 测试基本功能
echo -n "测试孤立森林算法..."
if python3 -c "
from sklearn.ensemble import IsolationForest
import numpy as np
data = np.random.randn(100, 5)
model = IsolationForest(contamination=0.1, random_state=42)
predictions = model.fit_predict(data)
print('成功')
" 2>/dev/null; then
    echo " ✅"
else
    echo " ❌"
    echo "机器学习算法测试失败"
    ENV_OK=false
fi

echo
echo "📋 总结"
echo "======="

if [[ "$TOOLS_OK" == true && "$PYTHON_OK" == true && "$FILES_OK" == true && "$ENV_OK" == true ]]; then
    echo "🎉 所有检查通过！系统准备就绪。"
    echo
    echo "🚀 您可以开始使用覆盖率驱动测试收敛系统："
    echo "   ./start_coverage_convergence.sh --demo      # 运行演示"
    echo "   ./start_coverage_convergence.sh             # 开始收敛"
    echo
    exit 0
else
    echo "⚠️  发现问题，请检查上述错误信息。"
    echo
    echo "🔧 常见解决方案："
    
    if [[ "$TOOLS_OK" == false ]]; then
        echo "• 安装缺失的系统工具"
        echo "• 确保RISC-V工具链正确安装"
        echo "• 确保Spike模拟器在PATH中"
    fi
    
    if [[ "$PYTHON_OK" == false ]]; then
        echo "• 运行: pip3 install numpy scikit-learn matplotlib pandas"
        echo "• 或使用: pip3 install -r requirements.txt"
    fi
    
    if [[ "$FILES_OK" == false ]]; then
        echo "• 确保在正确的项目目录中运行此脚本"
        echo "• 检查核心文件是否完整"
    fi
    
    if [[ "$ENV_OK" == false ]]; then
        echo "• 检查目录权限"
        echo "• 确保有足够的系统内存"
    fi
    
    echo
    exit 1
fi
