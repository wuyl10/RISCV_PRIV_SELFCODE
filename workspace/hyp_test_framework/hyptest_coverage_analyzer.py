#!/usr/bin/env python3
"""
HypTest ELF覆盖率分析器
专门分析hyp_test生成的ELF文件在spike上的运行覆盖率
并提供迭代优化建议
"""

import os
import subprocess
import json
import re
from collections import defaultdict, Counter
from datetime import datetime

class HypTestCoverageAnalyzer:
    def __init__(self, elf_path="build/spike/rvh_test.elf"):
        self.elf_path = elf_path
        self.coverage_data = {}
        self.uncovered_areas = []
        self.ai_test_functions = []
        self.spike_coverage = {}
        self.optimization_suggestions = []
        
    def extract_ai_test_functions(self):
        """从ELF文件中提取AI测试函数"""
        print("🔍 从ELF文件中提取AI测试函数...")
        
        try:
            # 使用RISC-V objdump提取符号表
            result = subprocess.run([
                'riscv64-unknown-elf-objdump', '-t', self.elf_path
            ], capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"⚠️  objdump失败，尝试使用readelf...")
                result = subprocess.run([
                    'riscv64-unknown-elf-readelf', '-s', self.elf_path
                ], capture_output=True, text=True)
            
            # 提取AI测试函数
            ai_functions = []
            for line in result.stdout.split('\n'):
                if 'ai_test_' in line and ('FUNC' in line or 'Function' in line):
                    # 解析函数名
                    parts = line.split()
                    for part in parts:
                        if part.startswith('ai_test_'):
                            ai_functions.append(part)
                            break
            
            self.ai_test_functions = list(set(ai_functions))  # 去重
            print(f"✅ 发现 {len(self.ai_test_functions)} 个AI测试函数")
            
            for func in sorted(self.ai_test_functions):
                print(f"   📋 {func}")
                
            return self.ai_test_functions
            
        except Exception as e:
            print(f"❌ 提取AI测试函数失败: {e}")
            return []
    
    def analyze_spike_trace(self):
        """分析spike运行轨迹获取覆盖率信息"""
        print("\n🏃 分析spike运行轨迹...")
        
        try:
            # 运行spike并收集轨迹信息
            print("📊 运行spike收集执行轨迹...")
            result = subprocess.run([
                'spike', '--log-commits', self.elf_path
            ], capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                print("✅ spike运行成功")
                
                # 分析提交日志
                commit_lines = result.stderr.split('\n')
                executed_addresses = set()
                function_coverage = defaultdict(int)
                
                for line in commit_lines:
                    if line.startswith('core   0:'):
                        # 解析地址和指令
                        parts = line.split()
                        if len(parts) >= 4:
                            addr_part = parts[2]  # 0x开头的地址
                            if addr_part.startswith('0x'):
                                executed_addresses.add(addr_part)
                
                print(f"📈 执行了 {len(executed_addresses)} 个不同的地址")
                
                self.spike_coverage = {
                    'executed_addresses': executed_addresses,
                    'total_addresses': len(executed_addresses),
                    'function_coverage': dict(function_coverage)
                }
                
                return True
            else:
                print(f"❌ spike运行失败: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"❌ spike轨迹分析失败: {e}")
            return False
    
    def analyze_elf_sections(self):
        """分析ELF文件的代码段，找出未覆盖的区域"""
        print("\n🔍 分析ELF文件代码段...")
        
        try:
            # 获取代码段信息
            result = subprocess.run([
                'riscv64-unknown-elf-readelf', '-S', self.elf_path
            ], capture_output=True, text=True)
            
            sections = {}
            for line in result.stdout.split('\n'):
                if '.text' in line and 'PROGBITS' in line:
                    parts = line.split()
                    if len(parts) >= 6:
                        addr = parts[3]
                        size = parts[5]
                        sections['.text'] = {
                            'address': addr,
                            'size': int(size, 16) if size.startswith('0x') else int(size, 16)
                        }
            
            # 获取反汇编代码
            result = subprocess.run([
                'riscv64-unknown-elf-objdump', '-d', self.elf_path
            ], capture_output=True, text=True)
            
            # 解析反汇编，找出AI测试函数的地址范围
            ai_function_ranges = {}
            current_function = None
            
            for line in result.stdout.split('\n'):
                # 检查函数开始
                for func in self.ai_test_functions:
                    if f'<{func}>' in line:
                        addr_match = re.search(r'^([0-9a-f]+)', line)
                        if addr_match:
                            current_function = func
                            ai_function_ranges[func] = {
                                'start': addr_match.group(1),
                                'instructions': [],
                                'addresses': []
                            }
                        break
                
                # 收集当前函数的指令
                if current_function and current_function in ai_function_ranges:
                    addr_match = re.search(r'^\s*([0-9a-f]+):', line)
                    if addr_match:
                        addr = addr_match.group(1)
                        ai_function_ranges[current_function]['addresses'].append(f"0x{addr}")
                        ai_function_ranges[current_function]['instructions'].append(line.strip())
                    elif line.strip() == '' or not line.startswith(' '):
                        # 函数结束
                        if current_function in ai_function_ranges and ai_function_ranges[current_function]['addresses']:
                            current_function = None
            
            self.ai_function_ranges = ai_function_ranges
            print(f"✅ 分析了 {len(ai_function_ranges)} 个AI函数的地址范围")
            
            return ai_function_ranges
            
        except Exception as e:
            print(f"❌ ELF段分析失败: {e}")
            return {}
    
    def calculate_coverage_gaps(self):
        """计算覆盖率缺口"""
        print("\n📊 计算覆盖率缺口...")
        
        executed_addrs = self.spike_coverage.get('executed_addresses', set())
        gaps = {}
        
        for func_name, func_data in self.ai_function_ranges.items():
            func_addrs = set(func_data['addresses'])
            executed_in_func = func_addrs.intersection(executed_addrs)
            uncovered_in_func = func_addrs - executed_addrs
            
            coverage_pct = (len(executed_in_func) / len(func_addrs) * 100) if func_addrs else 0
            
            gaps[func_name] = {
                'total_instructions': len(func_addrs),
                'executed_instructions': len(executed_in_func),
                'uncovered_instructions': len(uncovered_in_func),
                'coverage_percentage': coverage_pct,
                'uncovered_addresses': list(uncovered_in_func),
                'executed_addresses': list(executed_in_func)
            }
            
            print(f"   📋 {func_name}: {coverage_pct:.1f}% 覆盖率 "
                  f"({len(executed_in_func)}/{len(func_addrs)} 指令)")
        
        self.coverage_gaps = gaps
        return gaps
    
    def identify_optimization_targets(self):
        """识别优化目标和建议"""
        print("\n🎯 识别优化目标...")
        
        suggestions = []
        
        # 按覆盖率排序，找出最需要优化的函数
        sorted_functions = sorted(
            self.coverage_gaps.items(),
            key=lambda x: x[1]['coverage_percentage']
        )
        
        print("📈 覆盖率排名 (从低到高):")
        for i, (func_name, data) in enumerate(sorted_functions, 1):
            coverage = data['coverage_percentage']
            uncovered = data['uncovered_instructions']
            
            print(f"   {i:2d}. {func_name}")
            print(f"       覆盖率: {coverage:.1f}%")
            print(f"       未覆盖指令: {uncovered}个")
            
            # 生成优化建议
            if coverage < 50:
                priority = "🔴 HIGH"
                suggestion = f"函数 {func_name} 覆盖率过低 ({coverage:.1f}%)，需要检查测试逻辑是否正确执行"
            elif coverage < 80:
                priority = "🟡 MEDIUM"
                suggestion = f"函数 {func_name} 覆盖率中等 ({coverage:.1f}%)，可能有分支未测试到"
            else:
                priority = "🟢 LOW"
                suggestion = f"函数 {func_name} 覆盖率良好 ({coverage:.1f}%)，可作为参考"
            
            suggestions.append({
                'function': func_name,
                'priority': priority,
                'coverage': coverage,
                'uncovered_count': uncovered,
                'suggestion': suggestion
            })
        
        self.optimization_suggestions = suggestions
        return suggestions
    
    def generate_detailed_analysis_report(self):
        """生成详细的分析报告"""
        print("\n📋 生成详细分析报告...")
        
        report = {
            'analysis_timestamp': datetime.now().isoformat(),
            'elf_file': self.elf_path,
            'summary': {
                'total_ai_functions': len(self.ai_test_functions),
                'total_executed_addresses': len(self.spike_coverage.get('executed_addresses', [])),
                'functions_analyzed': len(self.coverage_gaps)
            },
            'ai_functions': self.ai_test_functions,
            'coverage_details': self.coverage_gaps,
            'optimization_suggestions': self.optimization_suggestions,
            'next_iteration_targets': []
        }
        
        # 识别下一轮迭代的目标
        high_priority = [s for s in self.optimization_suggestions if 'HIGH' in s['priority']]
        medium_priority = [s for s in self.optimization_suggestions if 'MEDIUM' in s['priority']]
        
        next_targets = []
        if high_priority:
            next_targets.extend(high_priority[:3])  # 最多3个高优先级
        if len(next_targets) < 5:
            next_targets.extend(medium_priority[:5-len(next_targets)])
        
        report['next_iteration_targets'] = next_targets
        
        # 保存报告
        with open('hyptest_coverage_analysis.json', 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        return report
    
    def print_summary(self, report):
        """打印分析摘要"""
        print("\n" + "="*70)
        print("🔍 HYPTEST ELF COVERAGE ANALYSIS SUMMARY")
        print("="*70)
        
        summary = report['summary']
        print(f"\n📊 基本统计:")
        print(f"   ELF文件: {report['elf_file']}")
        print(f"   AI测试函数总数: {summary['total_ai_functions']}")
        print(f"   执行地址总数: {summary['total_executed_addresses']}")
        print(f"   分析函数数: {summary['functions_analyzed']}")
        
        # 整体覆盖率统计
        total_instructions = sum(data['total_instructions'] for data in self.coverage_gaps.values())
        total_executed = sum(data['executed_instructions'] for data in self.coverage_gaps.values())
        overall_coverage = (total_executed / total_instructions * 100) if total_instructions > 0 else 0
        
        print(f"\n📈 整体覆盖率:")
        print(f"   总指令数: {total_instructions}")
        print(f"   已执行指令: {total_executed}")
        print(f"   整体覆盖率: {overall_coverage:.2f}%")
        
        # 优先级分布
        priority_counts = Counter()
        for suggestion in self.optimization_suggestions:
            if 'HIGH' in suggestion['priority']:
                priority_counts['HIGH'] += 1
            elif 'MEDIUM' in suggestion['priority']:
                priority_counts['MEDIUM'] += 1
            else:
                priority_counts['LOW'] += 1
        
        print(f"\n🎯 优化优先级分布:")
        print(f"   🔴 HIGH优先级: {priority_counts['HIGH']} 个函数")
        print(f"   🟡 MEDIUM优先级: {priority_counts['MEDIUM']} 个函数")
        print(f"   🟢 LOW优先级: {priority_counts['LOW']} 个函数")
        
        # 下一轮迭代建议
        print(f"\n🚀 下一轮迭代建议:")
        next_targets = report['next_iteration_targets']
        for i, target in enumerate(next_targets, 1):
            print(f"   {i}. {target['priority']} {target['function']}")
            print(f"      覆盖率: {target['coverage']:.1f}%，未覆盖: {target['uncovered_count']} 指令")
            print(f"      建议: {target['suggestion']}")
            print()
    
    def run_full_analysis(self):
        """运行完整的覆盖率分析"""
        print("🚀 开始HypTest ELF覆盖率分析")
        print("="*70)
        
        # 检查ELF文件
        if not os.path.exists(self.elf_path):
            print(f"❌ ELF文件不存在: {self.elf_path}")
            return None
        
        print(f"📁 分析ELF文件: {self.elf_path}")
        
        # 1. 提取AI测试函数
        if not self.extract_ai_test_functions():
            print("❌ 无法提取AI测试函数")
            return None
        
        # 2. 分析spike轨迹
        if not self.analyze_spike_trace():
            print("❌ spike轨迹分析失败")
            return None
        
        # 3. 分析ELF段和函数地址
        if not self.analyze_elf_sections():
            print("❌ ELF段分析失败")
            return None
        
        # 4. 计算覆盖率缺口
        self.calculate_coverage_gaps()
        
        # 5. 识别优化目标
        self.identify_optimization_targets()
        
        # 6. 生成报告
        report = self.generate_detailed_analysis_report()
        
        # 7. 打印摘要
        self.print_summary(report)
        
        print(f"\n✅ 分析完成!")
        print(f"📄 详细报告已保存: hyptest_coverage_analysis.json")
        
        return report

if __name__ == "__main__":
    import sys
    
    elf_path = sys.argv[1] if len(sys.argv) > 1 else "build/spike/rvh_test.elf"
    
    analyzer = HypTestCoverageAnalyzer(elf_path)
    analyzer.run_full_analysis()
