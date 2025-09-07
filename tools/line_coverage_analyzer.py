#!/usr/bin/env python3
"""
行覆盖率详细分析器
专门分析哪些代码行没有被执行，并提供详细的未覆盖代码分析
"""

import os
import subprocess
import json
from collections import defaultdict
import re

class LineCoverageAnalyzer:
    def __init__(self):
        self.uncovered_lines = defaultdict(list)
        self.covered_lines = defaultdict(list)
        self.file_coverage_stats = {}
        self.total_lines = 0
        self.total_covered = 0
        
    def run_gcov_analysis(self):
        """运行gcov分析获取行覆盖率数据"""
        print("🔍 开始行覆盖率分析...")
        
        try:
            # 查找所有.gcda文件
            result = subprocess.run(['find', '.', '-name', '*.gcda'], 
                                  capture_output=True, text=True)
            
            gcda_files = [f.strip() for f in result.stdout.split('\n') if f.strip()]
            print(f"📊 发现 {len(gcda_files)} 个gcda文件")
            
            analyzed_files = 0
            
            for gcda_file in gcda_files:
                try:
                    # 运行gcov
                    dir_path = os.path.dirname(gcda_file)
                    base_name = os.path.basename(gcda_file).replace('.gcda', '')
                    
                    gcov_result = subprocess.run([
                        'gcov', '-l', '-p', gcda_file
                    ], capture_output=True, text=True, cwd=dir_path)
                    
                    if gcov_result.returncode == 0:
                        self.parse_gcov_files(dir_path)
                        analyzed_files += 1
                        
                except Exception as e:
                    print(f"⚠️  处理 {gcda_file} 时出错: {e}")
                    continue
            
            print(f"✅ 成功分析了 {analyzed_files} 个文件")
            return analyzed_files > 0
            
        except Exception as e:
            print(f"❌ gcov分析失败: {e}")
            return False
    
    def parse_gcov_files(self, directory):
        """解析目录中的.gcov文件"""
        try:
            # 查找目录中的.gcov文件
            gcov_files = []
            for file in os.listdir(directory):
                if file.endswith('.gcov'):
                    gcov_files.append(os.path.join(directory, file))
            
            for gcov_file in gcov_files:
                self.parse_single_gcov_file(gcov_file)
                
        except Exception as e:
            print(f"⚠️  解析gcov文件时出错: {e}")
    
    def parse_single_gcov_file(self, gcov_file):
        """解析单个.gcov文件"""
        try:
            with open(gcov_file, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
            
            # 从文件名提取源文件信息
            source_file = os.path.basename(gcov_file).replace('.gcov', '')
            
            # 跳过明显的临时文件
            if source_file.startswith('#') or 'tmp' in source_file.lower():
                return
            
            file_stats = {
                'total_lines': 0,
                'covered_lines': 0,
                'uncovered_lines': 0,
                'coverage_percentage': 0
            }
            
            current_uncovered = []
            current_covered = []
            
            for line in lines:
                if not line.strip():
                    continue
                
                # gcov格式解析: execution_count:line_number:source_code
                parts = line.split(':', 2)
                if len(parts) < 3:
                    continue
                
                exec_count = parts[0].strip()
                line_number = parts[1].strip()
                source_code = parts[2].rstrip('\n')
                
                # 跳过非代码行
                if not self.is_executable_line(source_code):
                    continue
                
                file_stats['total_lines'] += 1
                self.total_lines += 1
                
                if exec_count == '#####':
                    # 未覆盖的行
                    file_stats['uncovered_lines'] += 1
                    current_uncovered.append({
                        'line_number': line_number,
                        'code': source_code.strip(),
                        'function': self.extract_function_name(source_code)
                    })
                elif exec_count != '-' and exec_count.isdigit():
                    # 已覆盖的行
                    file_stats['covered_lines'] += 1
                    self.total_covered += 1
                    current_covered.append({
                        'line_number': line_number,
                        'code': source_code.strip(),
                        'exec_count': int(exec_count)
                    })
            
            # 计算覆盖率
            if file_stats['total_lines'] > 0:
                file_stats['coverage_percentage'] = (
                    file_stats['covered_lines'] / file_stats['total_lines'] * 100
                )
            
            # 只记录有意义的文件
            if file_stats['total_lines'] > 0:
                self.file_coverage_stats[source_file] = file_stats
                self.uncovered_lines[source_file] = current_uncovered
                self.covered_lines[source_file] = current_covered
                
        except Exception as e:
            print(f"⚠️  解析 {gcov_file} 时出错: {e}")
    
    def is_executable_line(self, code):
        """判断是否为可执行的代码行"""
        code = code.strip()
        
        # 空行
        if not code:
            return False
        
        # 注释行
        if code.startswith('//') or code.startswith('/*') or code.startswith('*'):
            return False
        
        # 预处理指令
        if code.startswith('#'):
            return False
        
        # 只有花括号的行
        if code in ['{', '}']:
            return False
        
        # 标签
        if code.endswith(':') and not any(keyword in code for keyword in ['case', 'default']):
            return False
        
        return True
    
    def extract_function_name(self, code):
        """从代码行中提取函数名（如果有）"""
        # 简单的函数名提取
        if '(' in code and ')' in code:
            # 查找函数调用模式
            match = re.search(r'(\w+)\s*\(', code)
            if match:
                return match.group(1)
        return None
    
    def analyze_uncovered_code(self):
        """分析未覆盖的代码"""
        print("\n🔍 分析未覆盖的代码行...")
        
        uncovered_analysis = {
            'total_uncovered_lines': 0,
            'files_with_uncovered': 0,
            'uncovered_by_type': defaultdict(int),
            'critical_uncovered': [],
            'function_gaps': defaultdict(list)
        }
        
        for file_name, uncovered_list in self.uncovered_lines.items():
            if not uncovered_list:
                continue
            
            uncovered_analysis['files_with_uncovered'] += 1
            uncovered_analysis['total_uncovered_lines'] += len(uncovered_list)
            
            print(f"\n📄 {file_name}: {len(uncovered_list)} 行未覆盖")
            
            for line_info in uncovered_list:
                code = line_info['code']
                line_num = line_info['line_number']
                
                # 分类未覆盖的代码
                code_type = self.classify_code_line(code)
                uncovered_analysis['uncovered_by_type'][code_type] += 1
                
                # 打印未覆盖的行
                print(f"   行 {line_num}: {code[:80]}{'...' if len(code) > 80 else ''}")
                
                # 检查是否为关键代码
                if self.is_critical_code(code):
                    uncovered_analysis['critical_uncovered'].append({
                        'file': file_name,
                        'line': line_num,
                        'code': code,
                        'type': code_type
                    })
                
                # 记录函数级别的缺失
                if line_info['function']:
                    uncovered_analysis['function_gaps'][line_info['function']].append({
                        'file': file_name,
                        'line': line_num,
                        'code': code
                    })
        
        return uncovered_analysis
    
    def classify_code_line(self, code):
        """分类代码行类型"""
        code_lower = code.lower()
        
        if any(keyword in code_lower for keyword in ['if', 'else', 'elif']):
            return 'conditional'
        elif any(keyword in code_lower for keyword in ['for', 'while', 'do']):
            return 'loop'
        elif any(keyword in code_lower for keyword in ['switch', 'case', 'default']):
            return 'switch'
        elif any(keyword in code_lower for keyword in ['return']):
            return 'return'
        elif any(keyword in code_lower for keyword in ['break', 'continue', 'goto']):
            return 'control_flow'
        elif any(keyword in code_lower for keyword in ['malloc', 'free', 'new', 'delete']):
            return 'memory_management'
        elif any(keyword in code_lower for keyword in ['error', 'exception', 'assert']):
            return 'error_handling'
        elif '(' in code and ')' in code:
            return 'function_call'
        elif '=' in code:
            return 'assignment'
        else:
            return 'other'
    
    def is_critical_code(self, code):
        """判断是否为关键代码"""
        critical_keywords = [
            'error', 'fail', 'exception', 'assert', 'abort',
            'malloc', 'free', 'null', 'nullptr',
            'return', 'break', 'continue',
            'if', 'else', 'switch', 'case', 'default'
        ]
        
        code_lower = code.lower()
        return any(keyword in code_lower for keyword in critical_keywords)
    
    def generate_coverage_report(self):
        """生成详细的覆盖率报告"""
        print("\n📋 生成行覆盖率报告...")
        
        # 运行未覆盖代码分析
        uncovered_analysis = self.analyze_uncovered_code()
        
        # 计算整体统计
        overall_coverage = (self.total_covered / self.total_lines * 100) if self.total_lines > 0 else 0
        
        report = {
            'summary': {
                'total_lines': self.total_lines,
                'covered_lines': self.total_covered,
                'uncovered_lines': self.total_lines - self.total_covered,
                'overall_coverage_percentage': round(overall_coverage, 2),
                'files_analyzed': len(self.file_coverage_stats)
            },
            'file_details': {},
            'uncovered_analysis': uncovered_analysis
        }
        
        # 添加文件详细信息
        for file_name, stats in self.file_coverage_stats.items():
            report['file_details'][file_name] = {
                'stats': stats,
                'uncovered_lines': self.uncovered_lines.get(file_name, []),
                'covered_count': len(self.covered_lines.get(file_name, []))
            }
        
        # 保存报告
        with open('detailed_line_coverage_report.json', 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        return report
    
    def print_summary(self, report):
        """打印分析摘要"""
        print("\n" + "="*60)
        print("📊 LINE COVERAGE ANALYSIS SUMMARY")
        print("="*60)
        
        summary = report['summary']
        print(f"总代码行数: {summary['total_lines']:,}")
        print(f"已覆盖行数: {summary['covered_lines']:,}")
        print(f"未覆盖行数: {summary['uncovered_lines']:,}")
        print(f"整体覆盖率: {summary['overall_coverage_percentage']:.2f}%")
        print(f"分析文件数: {summary['files_analyzed']}")
        
        # 未覆盖分析
        uncovered = report['uncovered_analysis']
        print(f"\n🔍 未覆盖代码分析:")
        print(f"未覆盖行总数: {uncovered['total_uncovered_lines']}")
        print(f"有未覆盖代码的文件: {uncovered['files_with_uncovered']}")
        print(f"关键未覆盖行: {len(uncovered['critical_uncovered'])}")
        
        # 按类型分布
        print(f"\n📋 未覆盖代码类型分布:")
        for code_type, count in uncovered['uncovered_by_type'].items():
            print(f"  {code_type}: {count} 行")
        
        # 文件覆盖率排名（最差的前10个）
        file_coverage = [(name, stats['coverage_percentage']) 
                        for name, stats in report['file_details'].items()]
        file_coverage.sort(key=lambda x: x[1])
        
        print(f"\n📉 覆盖率最低的文件 (前10个):")
        for i, (file_name, coverage) in enumerate(file_coverage[:10], 1):
            print(f"  {i:2d}. {file_name}: {coverage:.1f}%")
        
        # 关键未覆盖代码
        if uncovered['critical_uncovered']:
            print(f"\n⚠️  关键未覆盖代码 (前10行):")
            for i, item in enumerate(uncovered['critical_uncovered'][:10], 1):
                print(f"  {i:2d}. {item['file']}:{item['line']} - {item['code'][:60]}{'...' if len(item['code']) > 60 else ''}")
    
    def run_analysis(self):
        """运行完整的行覆盖率分析"""
        print("🚀 启动详细行覆盖率分析")
        print("="*60)
        
        # 1. 运行gcov分析
        if not self.run_gcov_analysis():
            print("❌ 无法获取覆盖率数据")
            return None
        
        # 2. 生成报告
        report = self.generate_coverage_report()
        
        # 3. 打印摘要
        self.print_summary(report)
        
        print(f"\n✅ 分析完成!")
        print(f"📄 详细报告已保存: detailed_line_coverage_report.json")
        
        return report

if __name__ == "__main__":
    analyzer = LineCoverageAnalyzer()
    analyzer.run_analysis()
