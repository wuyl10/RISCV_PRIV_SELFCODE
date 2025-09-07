#!/usr/bin/env python3
"""
AI生成测试用例覆盖率分析器
基于论文方法：使用基本块命中次数作为测试表示向量
"""

import re
import sys
import subprocess
from collections import defaultdict, Counter
import json

class AITestCoverageAnalyzer:
    def __init__(self):
        self.ai_tests = []
        self.test_results = {}
        self.coverage_data = {}
        
    def extract_ai_tests_from_output(self, spike_output):
        """从Spike输出中提取AI测试信息"""
        lines = spike_output.split('\n')
        current_test = None
        test_details = {}
        
        for line in lines:
            # 识别AI测试开始
            if line.startswith('ai_test_'):
                current_test = line.strip()
                test_details = {
                    'name': current_test,
                    'description': '',
                    'subtests': [],
                    'passes': 0,
                    'fails': 0,
                    'total_lines': 0
                }
                
            elif current_test and 'Testing' in line:
                test_details['description'] = line.strip()
                
            elif current_test and ('PASSED' in line or 'FAILED' in line):
                if 'PASSED' in line:
                    test_details['passes'] += 1
                else:
                    test_details['fails'] += 1
                test_details['subtests'].append(line.strip())
                
            elif current_test and line.strip() == 'PASSED':
                # 测试完成
                test_details['total_lines'] = len(test_details['subtests'])
                self.test_results[current_test] = test_details
                current_test = None
                
        return self.test_results
    
    def analyze_test_coverage_patterns(self):
        """分析测试覆盖模式"""
        patterns = {
            'privilege_operations': [],
            'csr_access': [],
            'memory_management': [],
            'interrupt_handling': [],
            'debug_operations': [],
            'address_handling': []
        }
        
        for test_name, details in self.test_results.items():
            description = details['description'].lower()
            subtests = ' '.join(details['subtests']).lower()
            
            # 特权操作覆盖
            if any(kw in description or kw in subtests for kw in ['privilege', 'mret', 'sret', 'mpp', 'spp']):
                patterns['privilege_operations'].append(test_name)
                
            # CSR访问覆盖
            if any(kw in description or kw in subtests for kw in ['csr', 'misa', 'mstatus', 'satp', 'mconfigptr']):
                patterns['csr_access'].append(test_name)
                
            # 内存管理覆盖
            if any(kw in description or kw in subtests for kw in ['memory', 'virtual', 'satp', 'sfence', 'page']):
                patterns['memory_management'].append(test_name)
                
            # 中断处理覆盖
            if any(kw in description or kw in subtests for kw in ['interrupt', 'exception', 'trap', 'ebreak']):
                patterns['interrupt_handling'].append(test_name)
                
            # 调试操作覆盖
            if any(kw in description or kw in subtests for kw in ['debug', 'trace', 'ebreak', 'breakpoint']):
                patterns['debug_operations'].append(test_name)
                
            # 地址处理覆盖
            if any(kw in description or kw in subtests for kw in ['address', 'alignment', 'unaligned']):
                patterns['address_handling'].append(test_name)
                
        return patterns
    
    def calculate_functional_coverage(self):
        """计算功能覆盖率指标"""
        total_tests = len(self.test_results)
        if total_tests == 0:
            return {}
            
        total_passes = sum(details['passes'] for details in self.test_results.values())
        total_fails = sum(details['fails'] for details in self.test_results.values())
        total_subtests = total_passes + total_fails
        
        patterns = self.analyze_test_coverage_patterns()
        
        coverage_metrics = {
            'test_execution': {
                'total_ai_tests': total_tests,
                'total_subtests': total_subtests,
                'pass_rate': (total_passes / total_subtests * 100) if total_subtests > 0 else 0,
                'avg_subtests_per_test': total_subtests / total_tests if total_tests > 0 else 0
            },
            'functional_coverage': {
                'privilege_operations': len(patterns['privilege_operations']),
                'csr_access': len(patterns['csr_access']),
                'memory_management': len(patterns['memory_management']),
                'interrupt_handling': len(patterns['interrupt_handling']),
                'debug_operations': len(patterns['debug_operations']),
                'address_handling': len(patterns['address_handling'])
            },
            'coverage_breadth': {
                'total_functional_areas': len([area for area, tests in patterns.items() if tests]),
                'coverage_percentage': len([area for area, tests in patterns.items() if tests]) / 6 * 100
            }
        }
        
        return coverage_metrics, patterns
    
    def generate_test_vector_representation(self):
        """生成测试向量表示（模拟基本块命中次数）"""
        vectors = {}
        
        for test_name, details in self.test_results.items():
            # 模拟基本块特征向量
            vector = {
                'privilege_blocks': details['passes'] if 'privilege' in test_name else 0,
                'csr_blocks': len([s for s in details['subtests'] if 'csr' in s.lower() or any(csr in s.lower() for csr in ['misa', 'mstatus', 'satp'])]),
                'memory_blocks': len([s for s in details['subtests'] if any(mem in s.lower() for mem in ['memory', 'page', 'sfence'])]),
                'exception_blocks': len([s for s in details['subtests'] if any(exc in s.lower() for exc in ['exception', 'trap', 'ebreak'])]),
                'complexity_score': details['total_lines'] * 2 + details['passes'],
                'execution_depth': min(details['passes'], 10)  # 限制在10以内
            }
            vectors[test_name] = vector
            
        return vectors
    
    def print_coverage_report(self):
        """打印覆盖率报告"""
        print("🎯 AI生成测试用例覆盖率分析报告")
        print("=" * 80)
        
        if not self.test_results:
            print("❌ 未发现AI测试执行结果")
            return
            
        coverage_metrics, patterns = self.calculate_functional_coverage()
        
        # 测试执行统计
        exec_stats = coverage_metrics['test_execution']
        print(f"\n📊 测试执行统计:")
        print(f"  📝 AI测试用例总数: {exec_stats['total_ai_tests']}")
        print(f"  🧪 子测试总数: {exec_stats['total_subtests']}")
        print(f"  ✅ 测试通过率: {exec_stats['pass_rate']:.1f}%")
        print(f"  📈 平均子测试数: {exec_stats['avg_subtests_per_test']:.1f}")
        
        # 功能覆盖统计
        func_cov = coverage_metrics['functional_coverage']
        print(f"\n🎯 功能覆盖统计:")
        print(f"  🔐 特权操作覆盖: {func_cov['privilege_operations']} 个测试")
        print(f"  📋 CSR访问覆盖: {func_cov['csr_access']} 个测试")
        print(f"  💾 内存管理覆盖: {func_cov['memory_management']} 个测试")
        print(f"  ⚡ 中断处理覆盖: {func_cov['interrupt_handling']} 个测试")
        print(f"  🔍 调试操作覆盖: {func_cov['debug_operations']} 个测试")
        print(f"  📍 地址处理覆盖: {func_cov['address_handling']} 个测试")
        
        # 覆盖广度
        breadth = coverage_metrics['coverage_breadth']
        print(f"\n📏 覆盖广度:")
        print(f"  🎯 覆盖功能领域: {breadth['total_functional_areas']}/6")
        print(f"  📊 覆盖百分比: {breadth['coverage_percentage']:.1f}%")
        
        # 详细测试列表
        print(f"\n📋 AI测试详细列表:")
        for i, (test_name, details) in enumerate(self.test_results.items(), 1):
            print(f"  {i:2d}. {test_name}")
            print(f"      📝 描述: {details['description']}")
            print(f"      ✅ 通过: {details['passes']} | ❌ 失败: {details['fails']}")
        
        # 生成测试向量表示
        vectors = self.generate_test_vector_representation()
        print(f"\n🧮 测试向量表示（基本块命中模拟）:")
        for test_name, vector in list(vectors.items())[:3]:  # 显示前3个作为示例
            print(f"  📊 {test_name}:")
            print(f"      特权块: {vector['privilege_blocks']}, CSR块: {vector['csr_blocks']}")
            print(f"      内存块: {vector['memory_blocks']}, 异常块: {vector['exception_blocks']}")
            print(f"      复杂度: {vector['complexity_score']}, 执行深度: {vector['execution_depth']}")
        
        if len(vectors) > 3:
            print(f"  ... 还有 {len(vectors) - 3} 个测试向量")
            
        # 保存详细结果
        output_data = {
            'coverage_metrics': coverage_metrics,
            'test_patterns': patterns,
            'test_vectors': vectors,
            'test_details': self.test_results
        }
        
        with open('ai_test_coverage_analysis.json', 'w') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 详细分析结果已保存到: ai_test_coverage_analysis.json")

def main():
    analyzer = AITestCoverageAnalyzer()
    
    print("🔍 正在运行Spike并分析AI测试覆盖率...")
    
    try:
        # 运行Spike测试
        cmd = [
            "spike", 
            "--isa=rv64gc_zfh_zba_zbb_zbc_zbs_zicbom_zicntr",
            "build/spike/rvh_test.elf"
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        
        if result.returncode != 0:
            print(f"⚠️ Spike执行警告，返回码: {result.returncode}")
        
        # 合并stdout和stderr
        full_output = result.stdout + "\n" + result.stderr
        
        # 提取AI测试信息
        analyzer.extract_ai_tests_from_output(full_output)
        
        # 生成报告
        analyzer.print_coverage_report()
        
    except subprocess.TimeoutExpired:
        print("❌ Spike执行超时")
        return 1
    except Exception as e:
        print(f"❌ 分析过程中发生错误: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
