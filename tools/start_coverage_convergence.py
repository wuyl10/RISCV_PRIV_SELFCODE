#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
启动覆盖率驱动的测试收敛系统
Coverage-driven Test Convergence Starter

基于论文方法论的实现：
- 使用Spike快速功能仿真
- 无监督学习识别覆盖率模式
- 智能测试选择和生成
- 基于反馈的收敛控制
"""

import os
import sys
import json
import argparse
from pathlib import Path
import logging

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def setup_environment():
    """设置环境"""
    # 检查必要的工具和路径
    required_tools = ['spike', 'riscv64-unknown-elf-gcc']
    missing_tools = []
    
    for tool in required_tools:
        if os.system(f"which {tool} > /dev/null 2>&1") != 0:
            missing_tools.append(tool)
    
    if missing_tools:
        logger.error(f"Missing required tools: {missing_tools}")
        return False
    
    # 检查框架目录
    framework_dir = Path("hyp_test_framework")
    if not framework_dir.exists():
        logger.error("hyp_test_framework directory not found")
        return False
    
    # 创建工作目录
    work_dirs = [
        "coverage_convergence_work",
        "coverage_convergence_work/generated_tests",
        "coverage_convergence_work/coverage_data",
        "coverage_convergence_work/reports"
    ]
    
    for work_dir in work_dirs:
        Path(work_dir).mkdir(exist_ok=True)
    
    logger.info("Environment setup completed")
    return True

def start_convergence_system(config_file="coverage_config.json", **kwargs):
    """启动收敛系统"""
    
    # 导入主系统
    try:
        from coverage_driven_test_generator import CoverageConvergenceSystem
    except ImportError as e:
        logger.error(f"Failed to import coverage system: {e}")
        return False
    
    # 创建系统实例
    system = CoverageConvergenceSystem(config_file)
    
    # 应用命令行参数覆盖
    if kwargs.get('max_iterations'):
        system.controller.convergence_params['max_total_iterations'] = kwargs['max_iterations']
    
    if kwargs.get('target_coverage'):
        system.controller.target_coverage = kwargs['target_coverage'] / 100.0
    
    if kwargs.get('work_dir'):
        system.work_dir = Path(kwargs['work_dir'])
        system.work_dir.mkdir(exist_ok=True)
    
    # 运行收敛
    try:
        logger.info("Starting coverage-driven test convergence...")
        success = system.run_convergence()
        
        if success:
            logger.info("✅ Coverage convergence completed successfully!")
            logger.info(f"📊 Check reports in: {system.work_dir}")
            return True
        else:
            logger.error("❌ Coverage convergence failed")
            return False
            
    except Exception as e:
        logger.error(f"Error during convergence: {e}")
        return False

def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='启动基于Spike覆盖率的测试收敛系统',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  python start_coverage_convergence.py                    # 使用默认配置
  python start_coverage_convergence.py --target-coverage 90   # 设置目标覆盖率为90%
  python start_coverage_convergence.py --max-iterations 30    # 设置最大迭代次数
  python start_coverage_convergence.py --quick                # 快速测试模式
        """
    )
    
    parser.add_argument('--config', 
                       default='coverage_config.json',
                       help='配置文件路径 (默认: coverage_config.json)')
    
    parser.add_argument('--work-dir', 
                       default='coverage_convergence_work',
                       help='工作目录 (默认: coverage_convergence_work)')
    
    parser.add_argument('--max-iterations', 
                       type=int,
                       help='最大迭代次数')
    
    parser.add_argument('--target-coverage', 
                       type=float,
                       help='目标覆盖率百分比 (例如: 85.0)')
    
    parser.add_argument('--quick',
                       action='store_true',
                       help='快速测试模式 (较少迭代)')
    
    parser.add_argument('--setup-only',
                       action='store_true',
                       help='仅设置环境，不运行收敛')
    
    parser.add_argument('--verbose', '-v',
                       action='store_true',
                       help='详细输出')
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # 快速模式设置
    if args.quick:
        if not args.max_iterations:
            args.max_iterations = 5
        if not args.target_coverage:
            args.target_coverage = 70.0
    
    print("🚀 启动基于Spike覆盖率的测试收敛系统")
    print("=" * 60)
    
    # 设置环境
    if not setup_environment():
        logger.error("Environment setup failed")
        return 1
    
    if args.setup_only:
        logger.info("Environment setup completed (setup-only mode)")
        return 0
    
    # 显示配置
    print(f"📁 工作目录: {args.work_dir}")
    print(f"⚙️  配置文件: {args.config}")
    if args.max_iterations:
        print(f"🔄 最大迭代: {args.max_iterations}")
    if args.target_coverage:
        print(f"🎯 目标覆盖率: {args.target_coverage}%")
    print("=" * 60)
    
    # 启动收敛系统
    success = start_convergence_system(
        config_file=args.config,
        work_dir=args.work_dir,
        max_iterations=args.max_iterations,
        target_coverage=args.target_coverage
    )
    
    if success:
        print("\n🎉 收敛系统运行完成!")
        print(f"📊 查看详细报告: {args.work_dir}/convergence_report.html")
        return 0
    else:
        print("\n❌ 收敛系统运行失败")
        return 1

if __name__ == "__main__":
    sys.exit(main())
