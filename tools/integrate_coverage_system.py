#!/usr/bin/env python3
"""
覆盖率收敛系统集成脚本

将覆盖率驱动的测试收敛系统集成到现有的hyp_test_framework中
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class CoverageIntegrator:
    """覆盖率系统集成器"""
    
    def __init__(self, framework_dir: str):
        self.framework_dir = Path(framework_dir)
        self.tools_dir = Path(__file__).parent
        
    def integrate(self):
        """执行集成流程"""
        logger.info("开始集成覆盖率收敛系统到测试框架")
        
        # 1. 验证目录结构
        if not self._validate_framework():
            return False
            
        # 2. 创建覆盖率工具目录
        if not self._setup_coverage_tools():
            return False
            
        # 3. 修改Makefile支持覆盖率测试
        if not self._update_makefile():
            return False
            
        # 4. 创建覆盖率相关的头文件
        if not self._create_coverage_headers():
            return False
            
        # 5. 生成启动脚本
        if not self._create_launch_scripts():
            return False
            
        logger.info("✅ 覆盖率收敛系统集成完成")
        return True
    
    def _validate_framework(self) -> bool:
        """验证测试框架"""
        logger.info("验证测试框架结构...")
        
        if not self.framework_dir.exists():
            logger.error(f"测试框架目录不存在: {self.framework_dir}")
            return False
            
        required_files = ['Makefile']
        for file in required_files:
            if not (self.framework_dir / file).exists():
                logger.warning(f"缺少文件: {file}，将尝试创建")
                
        return True
    
    def _setup_coverage_tools(self) -> bool:
        """设置覆盖率工具"""
        logger.info("设置覆盖率工具...")
        
        coverage_dir = self.framework_dir / "coverage_tools"
        coverage_dir.mkdir(exist_ok=True)
        
        # 复制覆盖率工具
        tools_to_copy = [
            'coverage_driven_convergence.py',
            'coverage_config.py', 
            'coverage_visualizer.py',
            'start_coverage_convergence.py',
            'COVERAGE_USAGE.md'
        ]
        
        for tool in tools_to_copy:
            src = self.tools_dir / tool
            dst = coverage_dir / tool
            if src.exists():
                shutil.copy2(src, dst)
                logger.info(f"复制: {tool}")
            else:
                logger.warning(f"工具文件不存在: {tool}")
        
        # 创建覆盖率配置
        config_cmd = f"cd {coverage_dir} && python3 start_coverage_convergence.py --create-config"
        try:
            subprocess.run(config_cmd, shell=True, check=True, capture_output=True)
            logger.info("创建覆盖率配置文件")
        except subprocess.CalledProcessError:
            logger.warning("无法创建配置文件，请手动创建")
        
        return True
    
    def _update_makefile(self) -> bool:
        """更新Makefile支持覆盖率"""
        logger.info("更新Makefile...")
        
        makefile_path = self.framework_dir / "Makefile"
        
        # 备份原始Makefile
        if makefile_path.exists():
            backup_path = makefile_path.with_suffix('.bak')
            shutil.copy2(makefile_path, backup_path)
            logger.info(f"备份Makefile到: {backup_path}")
        
        # 添加覆盖率目标
        coverage_targets = """

# 覆盖率收敛目标
.PHONY: coverage-check coverage-convergence coverage-report

coverage-check:
	@echo "检查覆盖率收敛环境..."
	cd coverage_tools && python3 start_coverage_convergence.py --check-only

coverage-convergence:
	@echo "开始覆盖率收敛..."
	$(MAKE) PLAT=$(PLAT) LOG_LEVEL=$(LOG_LEVEL) CROSS_COMPILE=$(CROSS_COMPILE) -j
	cd coverage_tools && python3 start_coverage_convergence.py --test-dir ..

coverage-report:
	@echo "生成覆盖率报告..."
	cd coverage_tools && python3 coverage_visualizer.py coverage_report.json --open-browser

coverage-demo:
	@echo "运行覆盖率演示..."
	cd coverage_tools && python3 demo_coverage_convergence.py

# 覆盖率相关的清理
coverage-clean:
	rm -rf coverage_tools/coverage_work
	rm -f coverage_tools/*.json
	rm -f coverage_tools/*.html
	rm -f coverage_tools/*.log
"""
        
        try:
            with open(makefile_path, 'a', encoding='utf-8') as f:
                f.write(coverage_targets)
            logger.info("添加覆盖率目标到Makefile")
        except Exception as e:
            logger.error(f"更新Makefile失败: {e}")
            return False
            
        return True
    
    def _create_coverage_headers(self) -> bool:
        """创建覆盖率相关头文件"""
        logger.info("创建覆盖率头文件...")
        
        coverage_header = self.framework_dir / "coverage_support.h"
        
        header_content = '''#ifndef COVERAGE_SUPPORT_H
#define COVERAGE_SUPPORT_H

#include "rvh_test.h"

// 覆盖率支持宏
#define COVERAGE_POINT(name) do { \\
    static volatile int coverage_##name = 0; \\
    coverage_##name++; \\
} while(0)

#define COVERAGE_BRANCH(condition, name) do { \\
    if (condition) { \\
        COVERAGE_POINT(name##_true); \\
    } else { \\
        COVERAGE_POINT(name##_false); \\
    } \\
} while(0)

// 覆盖率统计函数
extern void coverage_init(void);
extern void coverage_report(void);

#endif // COVERAGE_SUPPORT_H
'''
        
        try:
            with open(coverage_header, 'w', encoding='utf-8') as f:
                f.write(header_content)
            logger.info("创建覆盖率头文件")
        except Exception as e:
            logger.error(f"创建头文件失败: {e}")
            return False
        
        return True
    
    def _create_launch_scripts(self) -> bool:
        """创建启动脚本"""
        logger.info("创建启动脚本...")
        
        # Bash启动脚本
        bash_script = self.framework_dir / "run_coverage_convergence.sh"
        bash_content = '''#!/bin/bash

# Spike覆盖率收敛启动脚本

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
COVERAGE_DIR="$SCRIPT_DIR/coverage_tools"

echo "🎯 Spike覆盖率驱动测试收敛"
echo "工作目录: $SCRIPT_DIR"
echo "覆盖率工具: $COVERAGE_DIR"

# 检查工具目录
if [ ! -d "$COVERAGE_DIR" ]; then
    echo "❌ 覆盖率工具目录不存在: $COVERAGE_DIR"
    echo "请先运行集成脚本"
    exit 1
fi

cd "$COVERAGE_DIR"

# 解析命令行参数
TARGET=85
MAX_ITER=20
VERBOSE=""
DRY_RUN=""

while [[ $# -gt 0 ]]; do
    case $1 in
        --target)
            TARGET="$2"
            shift 2
            ;;
        --max-iter)
            MAX_ITER="$2"
            shift 2
            ;;
        --verbose)
            VERBOSE="--verbose"
            shift
            ;;
        --dry-run)
            DRY_RUN="--dry-run"
            shift
            ;;
        --help)
            echo "用法: $0 [选项]"
            echo "选项:"
            echo "  --target NUM     目标覆盖率 (默认: 85)"
            echo "  --max-iter NUM   最大迭代次数 (默认: 20)"
            echo "  --verbose        详细输出"
            echo "  --dry-run        干运行模式"
            echo "  --help           显示帮助"
            exit 0
            ;;
        *)
            echo "未知选项: $1"
            echo "使用 --help 查看帮助"
            exit 1
            ;;
    esac
done

echo "参数: 目标覆盖率=${TARGET}%, 最大迭代=${MAX_ITER}, 详细=${VERBOSE:-否}, 干运行=${DRY_RUN:-否}"

# 环境检查
echo "检查环境..."
python3 start_coverage_convergence.py --check-only
if [ $? -ne 0 ]; then
    echo "❌ 环境检查失败"
    exit 1
fi

# 运行收敛
echo "开始覆盖率收敛..."
python3 start_coverage_convergence.py \\
    --test-dir .. \\
    --target "$TARGET" \\
    --max-iter "$MAX_ITER" \\
    $VERBOSE \\
    $DRY_RUN

if [ $? -eq 0 ] && [ -z "$DRY_RUN" ]; then
    echo "生成可视化报告..."
    python3 coverage_visualizer.py coverage_report.json --output-text summary.txt
    echo "✅ 收敛完成，报告文件:"
    echo "  - JSON: $(pwd)/coverage_report.json"
    echo "  - HTML: $(pwd)/coverage_report.html" 
    echo "  - 摘要: $(pwd)/summary.txt"
fi
'''
        
        try:
            with open(bash_script, 'w', encoding='utf-8') as f:
                f.write(bash_content)
            os.chmod(bash_script, 0o755)
            logger.info("创建Bash启动脚本")
        except Exception as e:
            logger.error(f"创建启动脚本失败: {e}")
            return False
        
        # Python启动脚本
        py_script = self.framework_dir / "run_coverage_convergence.py"
        py_content = '''#!/usr/bin/env python3
"""
Python版本的覆盖率收敛启动脚本
"""

import sys
import subprocess
from pathlib import Path

def main():
    script_dir = Path(__file__).parent
    coverage_dir = script_dir / "coverage_tools"
    
    if not coverage_dir.exists():
        print("❌ 覆盖率工具目录不存在，请先运行集成脚本")
        return 1
    
    # 转发到覆盖率工具
    cmd = [
        sys.executable,
        str(coverage_dir / "start_coverage_convergence.py"),
        "--test-dir", str(script_dir)
    ] + sys.argv[1:]
    
    return subprocess.call(cmd)

if __name__ == "__main__":
    sys.exit(main())
'''
        
        try:
            with open(py_script, 'w', encoding='utf-8') as f:
                f.write(py_content)
            os.chmod(py_script, 0o755)
            logger.info("创建Python启动脚本")
        except Exception as e:
            logger.error(f"创建Python启动脚本失败: {e}")
            return False
        
        return True

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="覆盖率收敛系统集成工具")
    parser.add_argument(
        '--framework-dir',
        default='/nfs/home/wuyuanlong/priv_selfcode/tools/hyp_test_framework',
        help='测试框架目录'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='干运行模式，只显示将要执行的操作'
    )
    
    args = parser.parse_args()
    
    if args.dry_run:
        print("🔍 干运行模式 - 将要执行的操作:")
        print(f"1. 验证测试框架: {args.framework_dir}")
        print("2. 创建coverage_tools目录并复制工具")
        print("3. 更新Makefile添加覆盖率目标")
        print("4. 创建覆盖率支持头文件")
        print("5. 创建启动脚本")
        return 0
    
    integrator = CoverageIntegrator(args.framework_dir)
    
    if integrator.integrate():
        print("🎉 集成完成!")
        print(f"")
        print(f"使用方法:")
        print(f"  1. 进入测试框架目录: cd {args.framework_dir}")
        print(f"  2. 运行覆盖率检查: make coverage-check")
        print(f"  3. 开始覆盖率收敛: make coverage-convergence")
        print(f"  4. 生成可视化报告: make coverage-report")
        print(f"  5. 或直接运行: ./run_coverage_convergence.sh")
        print(f"")
        print(f"更多信息请查看: {args.framework_dir}/coverage_tools/COVERAGE_USAGE.md")
        return 0
    else:
        print("❌ 集成失败")
        return 1

if __name__ == "__main__":
    sys.exit(main())
