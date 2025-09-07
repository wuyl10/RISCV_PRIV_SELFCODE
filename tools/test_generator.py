#!/usr/bin/env python3
"""
测试生成工具
统一的AI测试用例生成命令行接口
"""

import os
import sys
import argparse
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.generators.ai_test_generator import AITestGenerator
from src.generators.coverage_driven_generator import CoverageDrivenGenerator
from src.utils.logging_utils import setup_logger

def main():
    parser = argparse.ArgumentParser(description='RISC-V AI测试生成工具')
    parser.add_argument('--target', choices=['privilege', 'csr', 'memory', 'exception'], 
                       default='privilege', help='测试目标类型')
    parser.add_argument('--output', '-o', required=True,
                       help='输出目录')
    parser.add_argument('--count', '-c', type=int, default=10,
                       help='生成测试数量')
    parser.add_argument('--coverage-driven', action='store_true',
                       help='启用覆盖率驱动生成')
    parser.add_argument('--baseline', help='覆盖率基线数据目录（覆盖率驱动模式）')
    parser.add_argument('--complexity', choices=['basic', 'advanced', 'expert'], 
                       default='advanced', help='测试复杂度')
    parser.add_argument('--format', choices=['c', 'asm'], default='c',
                       help='输出格式')
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='详细输出')
    
    args = parser.parse_args()
    
    # 设置日志
    logger = setup_logger('test_generation', verbose=args.verbose)
    
    try:
        output_path = Path(args.output)
        output_path.mkdir(parents=True, exist_ok=True)
        
        if args.coverage_driven:
            if not args.baseline:
                logger.error("覆盖率驱动模式需要指定 --baseline 参数")
                sys.exit(1)
                
            logger.info("使用覆盖率驱动生成器")
            generator = CoverageDrivenGenerator(
                baseline_path=args.baseline,
                logger=logger
            )
            
            tests = generator.generate_targeted_tests(
                target_type=args.target,
                count=args.count,
                complexity=args.complexity
            )
        else:
            logger.info("使用AI测试生成器") 
            generator = AITestGenerator(logger=logger)
            
            tests = generator.generate_tests(
                target_type=args.target,
                count=args.count,
                complexity=args.complexity,
                output_format=args.format
            )
        
        # 保存生成的测试
        for i, test in enumerate(tests):
            if args.format == 'c':
                filename = f"{args.target}_test_{i+1:03d}.c"
            else:
                filename = f"{args.target}_test_{i+1:03d}.S"
                
            test_file = output_path / filename
            with open(test_file, 'w', encoding='utf-8') as f:
                f.write(test)
            
            logger.info(f"生成测试文件: {test_file}")
        
        logger.info(f"成功生成 {len(tests)} 个测试用例")
        
    except Exception as e:
        logger.error(f"生成失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
