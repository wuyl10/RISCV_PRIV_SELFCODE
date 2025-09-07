#!/usr/bin/env python3
"""
AI Coverage Analyzer - 基于论文方法的覆盖率分析器
实现基本块命中计数向量提取和AI测试用例分析
"""

import os
import sys
import re
import json
from pathlib import Path
from collections import defaultdict, Counter
import numpy as np

class CoverageAnalyzer:
    def __init__(self, gcov_dir):
        self.gcov_dir = Path(gcov_dir)
        self.coverage_data = {}
        self.basic_block_counts = defaultdict(int)
        self.file_coverage = {}
        
    def parse_gcov_files(self):
        """解析gcov文件提取基本块覆盖率数据"""
        print(f"解析gcov目录: {self.gcov_dir}")
        
        gcov_files = list(self.gcov_dir.glob("*.gcov"))
        print(f"找到 {len(gcov_files)} 个gcov文件")
        
        for gcov_file in gcov_files:
            self.parse_single_gcov(gcov_file)
            
        return self.coverage_data
    
    def parse_single_gcov(self, gcov_file):
        """解析单个gcov文件"""
        try:
            with open(gcov_file, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
            
            filename = gcov_file.stem.replace('.gcov', '')
            if filename.endswith('.h') or filename.endswith('.cc'):
                filename = gcov_file.name.replace('.gcov', '')
            
            file_data = {
                'executed_lines': 0,
                'total_lines': 0,
                'basic_blocks': [],
                'hit_counts': []
            }
            
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                    
                # 解析gcov行格式: execution_count:line_number:source_code
                match = re.match(r'^\s*([#\-\d]+):\s*(\d+):\s*(.*)$', line)
                if match:
                    count_str, line_num, source_code = match.groups()
                    line_num = int(line_num)
                    
                    # 跳过头文件和注释行
                    if source_code.strip().startswith('//') or source_code.strip().startswith('/*'):
                        continue
                    
                    if count_str == '#####':
                        # 未执行的行
                        file_data['total_lines'] += 1
                        file_data['hit_counts'].append(0)
                    elif count_str == '-':
                        # 非可执行行
                        continue
                    elif count_str.isdigit():
                        # 执行的行
                        hit_count = int(count_str)
                        file_data['total_lines'] += 1
                        file_data['executed_lines'] += 1
                        file_data['hit_counts'].append(hit_count)
                        file_data['basic_blocks'].append({
                            'line': line_num,
                            'count': hit_count,
                            'code': source_code.strip()
                        })
                        
                        # 累积基本块命中计数
                        self.basic_block_counts[f"{filename}:{line_num}"] = hit_count
            
            if file_data['total_lines'] > 0:
                file_data['coverage_rate'] = file_data['executed_lines'] / file_data['total_lines']
                self.file_coverage[filename] = file_data
                
        except Exception as e:
            print(f"解析 {gcov_file} 时出错: {e}")
    
    def generate_basic_block_vector(self):
        """生成基本块命中计数向量"""
        print("\n生成基本块命中计数向量...")
        
        # 按文件名排序以确保向量的一致性
        sorted_blocks = sorted(self.basic_block_counts.items())
        
        vector = []
        block_names = []
        
        for block_name, count in sorted_blocks:
            vector.append(count)
            block_names.append(block_name)
        
        return np.array(vector), block_names
    
    def analyze_coverage_patterns(self):
        """分析覆盖率模式"""
        print("\n分析覆盖率模式...")
        
        vector, block_names = self.generate_basic_block_vector()
        
        analysis = {
            'total_basic_blocks': len(vector),
            'executed_blocks': np.count_nonzero(vector),
            'total_hits': np.sum(vector),
            'max_hits': np.max(vector) if len(vector) > 0 else 0,
            'mean_hits': np.mean(vector) if len(vector) > 0 else 0,
            'coverage_rate': np.count_nonzero(vector) / len(vector) if len(vector) > 0 else 0
        }
        
        # 找出热点基本块（执行次数最多的）
        if len(vector) > 0:
            hot_indices = np.argsort(vector)[-10:]  # 前10个热点
            analysis['hot_blocks'] = []
            for idx in reversed(hot_indices):
                if vector[idx] > 0:
                    analysis['hot_blocks'].append({
                        'block': block_names[idx],
                        'hits': int(vector[idx])
                    })
        
        return analysis, vector, block_names
    
    def detect_anomalies(self, vector, threshold_std=2.0):
        """检测异常基本块（按论文方法）"""
        if len(vector) == 0:
            return []
        
        # 计算统计特征
        mean_hits = np.mean(vector[vector > 0])  # 只考虑被执行的块
        std_hits = np.std(vector[vector > 0])
        
        anomalies = []
        for i, hits in enumerate(vector):
            if hits > 0:  # 只检查被执行的块
                z_score = abs(hits - mean_hits) / std_hits if std_hits > 0 else 0
                if z_score > threshold_std:
                    anomalies.append({
                        'index': i,
                        'hits': int(hits),
                        'z_score': float(z_score),
                        'type': 'high' if hits > mean_hits else 'low'
                    })
        
        return sorted(anomalies, key=lambda x: x['z_score'], reverse=True)
    
    def generate_report(self):
        """生成完整的覆盖率分析报告"""
        print("=== AI覆盖率分析报告 ===")
        
        # 解析gcov数据
        self.parse_gcov_files()
        
        # 分析覆盖率模式
        analysis, vector, block_names = self.analyze_coverage_patterns()
        
        print(f"\n基本块覆盖率统计:")
        print(f"  总基本块数: {analysis['total_basic_blocks']}")
        print(f"  已执行块数: {analysis['executed_blocks']}")
        print(f"  覆盖率: {analysis['coverage_rate']:.2%}")
        print(f"  总命中次数: {analysis['total_hits']}")
        print(f"  最大命中次数: {analysis['max_hits']}")
        print(f"  平均命中次数: {analysis['mean_hits']:.2f}")
        
        # 显示热点基本块
        if 'hot_blocks' in analysis:
            print(f"\n热点基本块 (top 10):")
            for i, block in enumerate(analysis['hot_blocks'][:10]):
                print(f"  {i+1}. {block['block']}: {block['hits']} 次")
        
        # 检测异常
        anomalies = self.detect_anomalies(vector)
        if anomalies:
            print(f"\n异常基本块检测 (z-score > 2.0):")
            for i, anomaly in enumerate(anomalies[:10]):
                block_name = block_names[anomaly['index']]
                print(f"  {i+1}. {block_name}: {anomaly['hits']} 次 "
                      f"(z-score: {anomaly['z_score']:.2f}, {anomaly['type']})")
        
        # 文件级覆盖率
        if self.file_coverage:
            print(f"\n文件级覆盖率:")
            sorted_files = sorted(self.file_coverage.items(), 
                                key=lambda x: x[1]['coverage_rate'], reverse=True)
            for filename, data in sorted_files[:10]:
                print(f"  {filename}: {data['coverage_rate']:.2%} "
                      f"({data['executed_lines']}/{data['total_lines']})")
        
        # 保存详细数据
        def convert_numpy_types(obj):
            """递归转换numpy类型为Python原生类型"""
            if isinstance(obj, np.integer):
                return int(obj)
            elif isinstance(obj, np.floating):
                return float(obj)
            elif isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, dict):
                return {key: convert_numpy_types(value) for key, value in obj.items()}
            elif isinstance(obj, list):
                return [convert_numpy_types(item) for item in obj]
            return obj
        
        report_data = {
            'analysis': convert_numpy_types(analysis),
            'vector': vector.tolist(),
            'block_names': block_names,
            'anomalies': convert_numpy_types(anomalies),
            'file_coverage': convert_numpy_types(self.file_coverage)
        }
        
        report_file = self.gcov_dir / 'ai_coverage_report.json'
        with open(report_file, 'w') as f:
            json.dump(report_data, f, indent=2)
        
        print(f"\n详细报告已保存到: {report_file}")
        
        return report_data

def main():
    if len(sys.argv) != 2:
        print("用法: python3 ai_coverage_analyzer.py <gcov_directory>")
        sys.exit(1)
    
    gcov_dir = sys.argv[1]
    
    if not os.path.exists(gcov_dir):
        print(f"错误: 目录 {gcov_dir} 不存在")
        sys.exit(1)
    
    analyzer = CoverageAnalyzer(gcov_dir)
    analyzer.generate_report()

if __name__ == "__main__":
    main()
