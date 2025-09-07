#!/usr/bin/env python3
"""
覆盖率分析工具
统一的覆盖率分析命令行接口
"""

import os
import sys
import argparse
import json
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.analyzers.coverage_analyzer import CoverageAnalyzer
from src.utils.logging_utils import setup_logger

def main():
    parser = argparse.ArgumentParser(description='RISC-V 覆盖率分析工具')
    parser.add_argument('--input', '-i', required=True, 
                       help='输入覆盖率数据目录')
    parser.add_argument('--output', '-o', default='reports/coverage_reports/',
                       help='输出报告目录')
    parser.add_argument('--format', choices=['json', 'html', 'text'], default='json',
                       help='输出格式')
    parser.add_argument('--incremental', action='store_true',
                       help='增量分析模式')
    parser.add_argument('--baseline', help='基线数据文件（增量模式）')
    parser.add_argument('--risk-threshold', type=float, default=0.7,
                       help='风险评估阈值')
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='详细输出')
    
    args = parser.parse_args()
    
    # 设置日志
    logger = setup_logger('coverage_analysis', verbose=args.verbose)
    
    try:
        # 初始化分析器
        analyzer = CoverageAnalyzer(
            risk_threshold=args.risk_threshold,
            logger=logger
        )
        
        logger.info(f"开始分析覆盖率数据: {args.input}")
        
        # 执行分析
        if args.incremental and args.baseline:
            results = analyzer.analyze_incremental(
                current_data_path=args.input,
                baseline_path=args.baseline
            )
        else:
            results = analyzer.analyze_coverage(args.input)
        
        # 输出结果
        output_path = Path(args.output)
        output_path.mkdir(parents=True, exist_ok=True)
        
        if args.format == 'json':
            output_file = output_path / 'coverage_analysis.json'
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(results.to_dict(), f, indent=2, ensure_ascii=False)
            logger.info(f"JSON报告已保存: {output_file}")
            
        elif args.format == 'html':
            output_file = output_path / 'coverage_analysis.html'
            analyzer.generate_html_report(results, output_file)
            logger.info(f"HTML报告已保存: {output_file}")
            
        else:  # text format
            print(f"覆盖率分析结果:")
            print(f"总覆盖率: {results.coverage_percentage:.2f}%")
            print(f"高风险未覆盖行数: {results.high_risk_lines}")
            print(f"分析文件数: {results.total_files}")
        
        logger.info("覆盖率分析完成")
        
    except Exception as e:
        logger.error(f"分析失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
