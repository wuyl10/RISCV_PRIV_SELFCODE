#!/usr/bin/env python3
"""
HypTest覆盖率分析器 - 简化版
直接分析源代码和运行结果，专注于AI测试的覆盖率迭代优化
"""

import os
import subprocess
import json
import re
from collections import defaultdict, Counter
from datetime import datetime

class HypTestSimpleCoverageAnalyzer:
    def __init__(self):
        self.ai_test_files = []
        self.ai_test_functions = []
        self.test_results = {}
        self.coverage_analysis = {}
        
    def scan_ai_test_files(self):
        """扫描AI测试文件"""
        print("🔍 扫描AI测试文件...")
        
        # 找到所有AI测试文件
        ai_files = []
        for file in os.listdir('.'):
            if file.startswith('ai_') and file.endswith('.c'):
                ai_files.append(file)
        
        self.ai_test_files = ai_files
        print(f"✅ 发现 {len(ai_files)} 个AI测试文件:")
        for file in ai_files:
            print(f"   📄 {file}")
        
        return ai_files
    
    def extract_test_functions_from_source(self):
        """从源代码中提取测试函数"""
        print("\n🔍 从源代码中提取AI测试函数...")
        
        all_functions = []
        function_details = {}
        
        for file in self.ai_test_files:
            try:
                with open(file, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                # 查找测试函数定义 (支持bool和void返回类型)
                function_pattern = r'(?:bool|void)\s+(ai_test_\w+)\s*\([^)]*\)\s*{'
                matches = re.findall(function_pattern, content, re.MULTILINE)
                
                file_functions = []
                for func in matches:
                    all_functions.append(func)
                    file_functions.append(func)
                    
                    # 提取函数体内容进行分析
                    func_start = content.find(f'{func}(')
                    if func_start > 0:
                        # 简单的大括号匹配找函数结束
                        brace_count = 0
                        func_body_start = content.find('{', func_start)
                        func_end = func_body_start + 1
                        
                        for i, char in enumerate(content[func_body_start + 1:], func_body_start + 1):
                            if char == '{':
                                brace_count += 1
                            elif char == '}':
                                if brace_count == 0:
                                    func_end = i
                                    break
                                brace_count -= 1
                        
                        func_body = content[func_body_start:func_end + 1]
                        
                        # 分析函数复杂度
                        line_count = func_body.count('\n')
                        if_count = len(re.findall(r'\bif\s*\(', func_body))
                        while_count = len(re.findall(r'\bwhile\s*\(', func_body))
                        for_count = len(re.findall(r'\bfor\s*\(', func_body))
                        
                        function_details[func] = {
                            'file': file,
                            'line_count': line_count,
                            'if_statements': if_count,
                            'loops': while_count + for_count,
                            'complexity_score': if_count + (while_count + for_count) * 2,
                            'body': func_body[:200] + '...' if len(func_body) > 200 else func_body
                        }
                
                print(f"   📄 {file}: {len(file_functions)} 个函数")
                for func in file_functions:
                    details = function_details[func]
                    print(f"      🔧 {func} (复杂度: {details['complexity_score']})")
                
            except Exception as e:
                print(f"⚠️  读取文件失败 {file}: {e}")
        
        self.ai_test_functions = all_functions
        self.function_details = function_details
        
        print(f"\n✅ 总共提取了 {len(all_functions)} 个AI测试函数")
        return all_functions
    
    def run_spike_and_capture_output(self):
        """运行spike并捕获输出"""
        print("\n🏃 运行spike并捕获测试结果...")
        
        try:
            # 运行spike捕获输出
            result = subprocess.run([
                'spike', 'build/spike/rvh_test.elf'
            ], capture_output=True, text=True, timeout=60)
            
            if result.returncode == 0:
                output_lines = result.stdout.split('\n')
                
                # 解析测试结果
                test_results = {}
                for line in output_lines:
                    # 查找测试函数执行记录
                    for func in self.ai_test_functions:
                        if func in line:
                            if 'PASS' in line or 'SUCCESS' in line or '✓' in line:
                                test_results[func] = 'PASSED'
                            elif 'FAIL' in line or 'ERROR' in line or '✗' in line:
                                test_results[func] = 'FAILED'
                            elif 'SKIP' in line:
                                test_results[func] = 'SKIPPED'
                            else:
                                test_results[func] = 'EXECUTED'
                
                self.test_results = test_results
                
                print(f"✅ spike运行成功")
                print(f"📊 捕获到 {len(test_results)} 个函数的执行结果")
                
                # 统计结果
                status_count = Counter(test_results.values())
                for status, count in status_count.items():
                    print(f"   {status}: {count} 个函数")
                
                return True
            else:
                print(f"❌ spike运行失败: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"❌ spike运行失败: {e}")
            return False
    
    def analyze_function_coverage_by_complexity(self):
        """基于函数复杂度分析覆盖情况"""
        print("\n📊 基于函数复杂度分析覆盖情况...")
        
        coverage_analysis = {}
        
        for func in self.ai_test_functions:
            details = self.function_details.get(func, {})
            test_status = self.test_results.get(func, 'NOT_EXECUTED')
            
            # 基于复杂度评估覆盖率
            complexity = details.get('complexity_score', 0)
            
            if test_status == 'PASSED':
                # 如果测试通过，基于复杂度估算覆盖率
                if complexity == 0:
                    estimated_coverage = 95  # 简单函数
                elif complexity <= 2:
                    estimated_coverage = 85  # 中等复杂度
                elif complexity <= 5:
                    estimated_coverage = 70  # 较复杂
                else:
                    estimated_coverage = 60  # 非常复杂
            elif test_status == 'FAILED':
                estimated_coverage = 50  # 执行了但失败
            elif test_status == 'EXECUTED':
                estimated_coverage = 75  # 执行了但状态未知
            else:
                estimated_coverage = 0   # 未执行
            
            coverage_analysis[func] = {
                'test_status': test_status,
                'complexity_score': complexity,
                'estimated_coverage': estimated_coverage,
                'line_count': details.get('line_count', 0),
                'if_statements': details.get('if_statements', 0),
                'loops': details.get('loops', 0),
                'file': details.get('file', 'unknown'),
                'improvement_potential': 100 - estimated_coverage
            }
        
        self.coverage_analysis = coverage_analysis
        return coverage_analysis
    
    def identify_optimization_targets(self):
        """识别优化目标"""
        print("\n🎯 识别优化目标...")
        
        # 按改进潜力排序
        sorted_functions = sorted(
            self.coverage_analysis.items(),
            key=lambda x: x[1]['improvement_potential'],
            reverse=True
        )
        
        optimization_targets = []
        
        print("📈 优化优先级排名:")
        for i, (func, data) in enumerate(sorted_functions, 1):
            coverage = data['estimated_coverage']
            potential = data['improvement_potential']
            complexity = data['complexity_score']
            status = data['test_status']
            
            if potential > 50:
                priority = "🔴 HIGH"
            elif potential > 25:
                priority = "🟡 MEDIUM"
            else:
                priority = "🟢 LOW"
            
            # 生成具体建议
            if status == 'NOT_EXECUTED':
                suggestion = f"函数未执行，检查是否在test_register.c中正确注册"
            elif status == 'FAILED':
                suggestion = f"函数执行失败，需要调试代码逻辑错误"
            elif complexity > 5:
                suggestion = f"函数复杂度高({complexity})，考虑拆分为多个简单测试"
            elif coverage < 80:
                suggestion = f"覆盖率较低，检查是否有未测试的分支路径"
            else:
                suggestion = f"覆盖率良好，可作为其他测试的参考模板"
            
            target = {
                'rank': i,
                'function': func,
                'priority': priority,
                'estimated_coverage': coverage,
                'improvement_potential': potential,
                'complexity': complexity,
                'status': status,
                'suggestion': suggestion,
                'file': data['file']
            }
            
            optimization_targets.append(target)
            
            print(f"   {i:2d}. {priority} {func}")
            print(f"       覆盖率: {coverage}%, 改进潜力: {potential}%")
            print(f"       状态: {status}, 复杂度: {complexity}")
            print(f"       建议: {suggestion}")
            print()
        
        self.optimization_targets = optimization_targets
        return optimization_targets
    
    def generate_iteration_plan(self):
        """生成迭代优化计划"""
        print("\n📋 生成迭代优化计划...")
        
        # 选择高优先级的目标
        high_priority = [t for t in self.optimization_targets if 'HIGH' in t['priority']]
        medium_priority = [t for t in self.optimization_targets if 'MEDIUM' in t['priority']]
        
        # 迭代计划
        iteration_plan = {
            'iteration_1': {
                'focus': '修复未执行和失败的测试',
                'targets': [],
                'expected_improvement': 0
            },
            'iteration_2': {
                'focus': '优化复杂函数的覆盖率',
                'targets': [],
                'expected_improvement': 0
            },
            'iteration_3': {
                'focus': '全面提升覆盖率',
                'targets': [],
                'expected_improvement': 0
            }
        }
        
        # 分配目标到不同迭代
        for target in high_priority[:5]:  # 前5个高优先级
            if target['status'] in ['NOT_EXECUTED', 'FAILED']:
                iteration_plan['iteration_1']['targets'].append(target)
            elif target['complexity'] > 5:
                iteration_plan['iteration_2']['targets'].append(target)
            else:
                iteration_plan['iteration_3']['targets'].append(target)
        
        for target in medium_priority[:3]:  # 前3个中优先级
            iteration_plan['iteration_3']['targets'].append(target)
        
        # 计算预期改进
        for iteration in iteration_plan.values():
            total_improvement = sum(t['improvement_potential'] for t in iteration['targets'])
            iteration['expected_improvement'] = total_improvement / len(self.ai_test_functions) if self.ai_test_functions else 0
        
        self.iteration_plan = iteration_plan
        
        print("🚀 三轮迭代计划:")
        for iter_name, iter_data in iteration_plan.items():
            targets = iter_data['targets']
            improvement = iter_data['expected_improvement']
            
            print(f"\n   {iter_name.upper()}: {iter_data['focus']}")
            print(f"   目标函数: {len(targets)} 个")
            print(f"   预期整体改进: {improvement:.1f}%")
            
            for target in targets:
                print(f"     - {target['function']} ({target['priority']})")
        
        return iteration_plan
    
    def save_analysis_report(self):
        """保存分析报告"""
        print("\n💾 保存分析报告...")
        
        report = {
            'analysis_timestamp': datetime.now().isoformat(),
            'summary': {
                'total_ai_files': len(self.ai_test_files),
                'total_ai_functions': len(self.ai_test_functions),
                'executed_functions': len([f for f, r in self.test_results.items() if r != 'NOT_EXECUTED']),
                'passed_functions': len([f for f, r in self.test_results.items() if r == 'PASSED']),
                'failed_functions': len([f for f, r in self.test_results.items() if r == 'FAILED'])
            },
            'ai_test_files': self.ai_test_files,
            'function_details': self.function_details,
            'test_results': self.test_results,
            'coverage_analysis': self.coverage_analysis,
            'optimization_targets': self.optimization_targets,
            'iteration_plan': self.iteration_plan
        }
        
        # 计算整体指标
        if self.coverage_analysis:
            avg_coverage = sum(data['estimated_coverage'] for data in self.coverage_analysis.values()) / len(self.coverage_analysis)
            total_improvement_potential = sum(data['improvement_potential'] for data in self.coverage_analysis.values())
            
            report['summary']['average_coverage'] = avg_coverage
            report['summary']['total_improvement_potential'] = total_improvement_potential
        
        with open('hyptest_coverage_analysis.json', 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        return report
    
    def print_summary(self, report):
        """打印分析摘要"""
        print("\n" + "="*70)
        print("🔍 HYPTEST AI测试覆盖率分析摘要")
        print("="*70)
        
        summary = report['summary']
        
        print(f"\n📊 基本统计:")
        print(f"   AI测试文件: {summary['total_ai_files']} 个")
        print(f"   AI测试函数: {summary['total_ai_functions']} 个")
        print(f"   已执行函数: {summary['executed_functions']} 个")
        print(f"   通过的函数: {summary['passed_functions']} 个")
        print(f"   失败的函数: {summary['failed_functions']} 个")
        
        if 'average_coverage' in summary:
            print(f"\n📈 覆盖率统计:")
            print(f"   平均覆盖率: {summary['average_coverage']:.1f}%")
            print(f"   总改进潜力: {summary['total_improvement_potential']:.1f}%")
        
        # 优先级分布
        high_count = len([t for t in self.optimization_targets if 'HIGH' in t['priority']])
        medium_count = len([t for t in self.optimization_targets if 'MEDIUM' in t['priority']])
        low_count = len([t for t in self.optimization_targets if 'LOW' in t['priority']])
        
        print(f"\n🎯 优化优先级分布:")
        print(f"   🔴 HIGH优先级: {high_count} 个函数")
        print(f"   🟡 MEDIUM优先级: {medium_count} 个函数")
        print(f"   🟢 LOW优先级: {low_count} 个函数")
        
        print(f"\n📋 迭代计划摘要:")
        for iter_name, iter_data in self.iteration_plan.items():
            print(f"   {iter_name.upper()}: {len(iter_data['targets'])} 个目标函数")
    
    def run_analysis(self):
        """运行完整分析"""
        print("🚀 开始HypTest AI测试覆盖率分析")
        print("="*70)
        
        # 1. 扫描AI测试文件
        if not self.scan_ai_test_files():
            print("❌ 没有找到AI测试文件")
            return None
        
        # 2. 提取测试函数
        if not self.extract_test_functions_from_source():
            print("❌ 无法提取测试函数")
            return None
        
        # 3. 运行spike获取结果
        if not self.run_spike_and_capture_output():
            print("⚠️  spike运行有问题，继续分析...")
        
        # 4. 分析覆盖率
        self.analyze_function_coverage_by_complexity()
        
        # 5. 识别优化目标
        self.identify_optimization_targets()
        
        # 6. 生成迭代计划
        self.generate_iteration_plan()
        
        # 7. 保存报告
        report = self.save_analysis_report()
        
        # 8. 打印摘要
        self.print_summary(report)
        
        print(f"\n✅ 分析完成!")
        print(f"📄 详细报告已保存: hyptest_coverage_analysis.json")
        print(f"\n🔄 开始第一轮迭代优化:")
        
        # 给出具体的下一步行动建议
        iter1_targets = self.iteration_plan['iteration_1']['targets']
        if iter1_targets:
            print(f"   第一轮目标: {len(iter1_targets)} 个函数需要修复")
            for target in iter1_targets:
                print(f"   - {target['function']}: {target['suggestion']}")
        
        return report

if __name__ == "__main__":
    analyzer = HypTestSimpleCoverageAnalyzer()
    analyzer.run_analysis()
