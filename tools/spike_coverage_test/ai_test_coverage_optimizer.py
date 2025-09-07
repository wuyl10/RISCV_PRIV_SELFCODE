#!/usr/bin/env python3
"""
AI测试覆盖率迭代优化分析器
基于spike覆盖率数据，识别未覆盖的关键代码，指导AI测试用例优化
"""

import json
import os
from collections import defaultdict, Counter

class AITestCoverageOptimizer:
    def __init__(self, coverage_report_path="line_coverage_bug_analysis.json"):
        self.coverage_report_path = coverage_report_path
        self.coverage_data = None
        self.optimization_priorities = []
        
    def load_coverage_data(self):
        """加载覆盖率分析报告"""
        try:
            with open(self.coverage_report_path, 'r', encoding='utf-8') as f:
                self.coverage_data = json.load(f)
            print(f"✅ 覆盖率数据加载成功: {self.coverage_report_path}")
            return True
        except Exception as e:
            print(f"❌ 加载覆盖率数据失败: {e}")
            return False
    
    def analyze_critical_uncovered_areas(self):
        """分析关键未覆盖区域"""
        if not self.coverage_data:
            return None
        
        print("🔍 分析关键未覆盖区域...")
        
        # 按风险级别分类未覆盖代码
        high_risk_files = self.coverage_data["detailed_findings"]["high_risk_uncovered"]
        error_handling_files = self.coverage_data["detailed_findings"]["error_handling_gaps"] 
        memory_issues_files = self.coverage_data["detailed_findings"]["memory_management_issues"]
        
        # 分析高风险未覆盖代码模式
        uncovered_patterns = {
            'privilege_instructions': [],
            'csr_operations': [],
            'memory_management': [],
            'exception_handling': [],
            'interrupt_handling': [],
            'floating_point': [],
            'vector_operations': [],
            'hypervisor_extensions': []
        }
        
        print(f"📊 高风险文件分析 ({len(high_risk_files)} 个文件):")
        
        # 分析每个高风险文件
        for i, file_info in enumerate(high_risk_files[:10]):  # 分析前10个最重要的
            file_name = file_info['file']
            lines = file_info['lines']
            
            print(f"\n🔥 #{i+1} 高风险文件: {os.path.basename(file_name)}")
            print(f"   未覆盖行数: {len(lines)}")
            
            # 分析代码模式
            patterns_found = self.categorize_uncovered_code(file_name, lines)
            
            # 显示关键未覆盖代码示例
            print(f"   关键未覆盖代码:")
            for j, line in enumerate(lines[:3]):  # 显示前3行
                code = line['code'][:60] + "..." if len(line['code']) > 60 else line['code']
                print(f"     L{line['line_number']}: {code}")
            
            if len(lines) > 3:
                print(f"     ... 还有 {len(lines)-3} 行未覆盖")
        
        return uncovered_patterns
    
    def categorize_uncovered_code(self, file_name, lines):
        """将未覆盖代码按功能分类"""
        patterns = {
            'privilege_instructions': 0,
            'csr_operations': 0, 
            'memory_management': 0,
            'exception_handling': 0,
            'interrupt_handling': 0,
            'floating_point': 0,
            'vector_operations': 0,
            'hypervisor_extensions': 0
        }
        
        # 检查文件名模式
        file_base = os.path.basename(file_name).lower()
        
        if any(keyword in file_base for keyword in ['csr', 'privilege', 'priv']):
            patterns['csr_operations'] += len(lines)
        elif any(keyword in file_base for keyword in ['float', 'f32', 'f64', 'f128']):
            patterns['floating_point'] += len(lines)
        elif any(keyword in file_base for keyword in ['vector', 'v_', 'vse', 'vlm']):
            patterns['vector_operations'] += len(lines)
        elif any(keyword in file_base for keyword in ['interrupt', 'exception', 'trap']):
            patterns['interrupt_handling'] += len(lines)
        elif any(keyword in file_base for keyword in ['memory', 'mmu', 'page']):
            patterns['memory_management'] += len(lines)
        elif any(keyword in file_base for keyword in ['hyp', 'hv', 'rvh']):
            patterns['hypervisor_extensions'] += len(lines)
        
        # 检查代码内容模式
        for line in lines:
            code = line['code'].lower()
            
            if any(keyword in code for keyword in ['mret', 'sret', 'ecall', 'ebreak', 'wfi']):
                patterns['privilege_instructions'] += 1
            elif any(keyword in code for keyword in ['csr', 'mstatus', 'sstatus', 'satp']):
                patterns['csr_operations'] += 1
            elif any(keyword in code for keyword in ['malloc', 'free', 'mmap', 'page']):
                patterns['memory_management'] += 1
            elif any(keyword in code for keyword in ['exception', 'interrupt', 'trap']):
                patterns['exception_handling'] += 1
        
        return patterns
    
    def generate_test_optimization_recommendations(self):
        """生成测试优化建议"""
        if not self.coverage_data:
            return None
        
        print("\n🎯 生成AI测试优化建议...")
        
        recommendations = {
            'immediate_priorities': [],
            'medium_term_goals': [],
            'long_term_improvements': [],
            'specific_test_cases': []
        }
        
        summary = self.coverage_data["summary"]
        risk_analysis = self.coverage_data["risk_analysis"]
        
        # 基于覆盖率统计生成建议
        coverage_pct = summary["overall_coverage_percentage"]
        high_risk_count = risk_analysis["high_risk_uncovered"]
        
        print(f"📊 当前覆盖率状态:")
        print(f"   整体覆盖率: {coverage_pct:.2f}%")
        print(f"   高风险未覆盖: {high_risk_count:,} 行")
        print(f"   分析文件数: {summary['files_analyzed']:,}")
        
        # 立即优先级建议
        if coverage_pct < 1.0:
            recommendations['immediate_priorities'].append({
                'priority': 'CRITICAL',
                'action': '大幅扩展AI测试用例覆盖面',
                'target': '将覆盖率从 {:.2f}% 提升到至少 5%'.format(coverage_pct),
                'focus_areas': [
                    '基础特权指令测试',
                    'CSR访问测试',
                    '内存管理基础功能',
                    '异常处理基本路径'
                ]
            })
        
        if high_risk_count > 5000:
            recommendations['immediate_priorities'].append({
                'priority': 'HIGH',
                'action': '重点关注高风险未覆盖代码',
                'target': '将高风险未覆盖行数从 {:,} 减少到 2000 以下'.format(high_risk_count),
                'focus_areas': [
                    '条件分支和错误处理',
                    '边界条件测试',
                    '异常情况覆盖'
                ]
            })
        
        # 分析具体未覆盖区域，生成测试用例建议
        high_risk_files = self.coverage_data["detailed_findings"]["high_risk_uncovered"]
        
        print(f"\n📝 具体测试用例建议 (基于前5个高风险文件):")
        
        for i, file_info in enumerate(high_risk_files[:5]):
            file_name = os.path.basename(file_info['file'])
            lines = file_info['lines']
            
            # 基于文件名和代码内容生成测试建议
            test_suggestions = self.generate_specific_test_cases(file_name, lines)
            
            print(f"\n🔧 #{i+1} 文件: {file_name}")
            print(f"   未覆盖行数: {len(lines)}")
            print(f"   建议测试用例:")
            
            for suggestion in test_suggestions[:3]:  # 显示前3个建议
                print(f"     ✨ {suggestion}")
            
            recommendations['specific_test_cases'].extend(test_suggestions)
        
        return recommendations
    
    def generate_specific_test_cases(self, file_name, uncovered_lines):
        """基于未覆盖代码生成具体测试用例建议"""
        suggestions = []
        
        # 基于文件名推断功能域
        file_lower = file_name.lower()
        
        if 'float' in file_lower or 'f32' in file_lower or 'f64' in file_lower:
            suggestions.extend([
                f"添加浮点运算边界条件测试 (针对 {file_name})",
                f"测试浮点异常处理和NaN传播",
                f"验证浮点舍入模式和精度处理"
            ])
        
        elif 'csr' in file_lower or 'privilege' in file_lower:
            suggestions.extend([
                f"扩展CSR读写权限测试 (针对 {file_name})",
                f"测试特权级别转换边界条件",
                f"验证CSR字段组合和状态机"
            ])
        
        elif 'vector' in file_lower or 'v_' in file_lower:
            suggestions.extend([
                f"添加向量指令组合测试 (针对 {file_name})",
                f"测试向量长度和元素宽度变化",
                f"验证向量掩码和缺省值处理"
            ])
        
        elif 'memory' in file_lower or 'mmu' in file_lower:
            suggestions.extend([
                f"扩展内存管理单元测试 (针对 {file_name})",
                f"测试页表遍历和权限检查",
                f"验证地址翻译缓存一致性"
            ])
        
        else:
            # 基于代码内容推断
            code_content = ' '.join([line.get('code', '') for line in uncovered_lines[:5]])
            
            if any(keyword in code_content.lower() for keyword in ['if', 'else', 'switch', 'case']):
                suggestions.append(f"添加条件分支覆盖测试 (针对 {file_name})")
            
            if any(keyword in code_content.lower() for keyword in ['error', 'exception', 'fail']):
                suggestions.append(f"扩展错误处理路径测试 (针对 {file_name})")
            
            if any(keyword in code_content.lower() for keyword in ['return', 'goto', 'break']):
                suggestions.append(f"测试控制流跳转和返回路径 (针对 {file_name})")
        
        return suggestions
    
    def create_optimization_plan(self):
        """创建完整的优化计划"""
        print("\n📋 创建AI测试覆盖率优化计划...")
        
        recommendations = self.generate_test_optimization_recommendations()
        
        if not recommendations:
            return None
        
        plan = {
            'analysis_date': '2025-09-07',
            'current_status': {
                'coverage_percentage': self.coverage_data["summary"]["overall_coverage_percentage"],
                'high_risk_uncovered': self.coverage_data["risk_analysis"]["high_risk_uncovered"],
                'files_analyzed': self.coverage_data["summary"]["files_analyzed"]
            },
            'optimization_phases': {
                'phase_1_immediate': {
                    'duration': '1-2 weeks',
                    'goal': '将覆盖率提升到 2-5%',
                    'actions': recommendations['immediate_priorities']
                },
                'phase_2_expansion': {
                    'duration': '2-4 weeks', 
                    'goal': '将覆盖率提升到 10-15%',
                    'actions': recommendations['medium_term_goals']
                },
                'phase_3_optimization': {
                    'duration': '4-8 weeks',
                    'goal': '将覆盖率提升到 25%+',
                    'actions': recommendations['long_term_improvements']
                }
            },
            'specific_test_cases': recommendations['specific_test_cases'][:20],  # 前20个建议
            'monitoring_metrics': [
                '每周覆盖率增长百分比',
                '高风险未覆盖行数减少',
                '新发现bug数量',
                '测试用例执行效率'
            ]
        }
        
        # 保存优化计划
        with open('ai_test_optimization_plan.json', 'w', encoding='utf-8') as f:
            json.dump(plan, f, ensure_ascii=False, indent=2)
        
        return plan
    
    def print_optimization_summary(self, plan):
        """打印优化计划摘要"""
        if not plan:
            return
        
        print("\n" + "="*70)
        print("🎯 AI测试覆盖率优化计划摘要")
        print("="*70)
        
        current = plan['current_status']
        print(f"\n📊 当前状态:")
        print(f"   覆盖率: {current['coverage_percentage']:.2f}%")
        print(f"   高风险未覆盖: {current['high_risk_uncovered']:,} 行")
        print(f"   分析文件: {current['files_analyzed']:,} 个")
        
        phases = plan['optimization_phases']
        print(f"\n🚀 优化阶段:")
        
        for phase_name, phase_info in phases.items():
            phase_display = phase_name.replace('_', ' ').title()
            print(f"\n   📅 {phase_display}:")
            print(f"      时间: {phase_info['duration']}")
            print(f"      目标: {phase_info['goal']}")
            
            if phase_info['actions']:
                print(f"      行动:")
                for action in phase_info['actions'][:2]:  # 显示前2个行动
                    priority = action.get('priority', 'NORMAL')
                    action_text = action.get('action', action.get('description', str(action)))
                    print(f"        🎯 [{priority}] {action_text}")
        
        test_cases = plan['specific_test_cases']
        print(f"\n💡 优先测试用例建议 (前10个):")
        for i, suggestion in enumerate(test_cases[:10], 1):
            print(f"   {i:2d}. {suggestion}")
        
        print(f"\n📈 监控指标:")
        for metric in plan['monitoring_metrics']:
            print(f"   📊 {metric}")
        
        print(f"\n✅ 优化计划已保存: ai_test_optimization_plan.json")
    
    def run_optimization_analysis(self):
        """运行完整的优化分析"""
        print("🚀 启动AI测试覆盖率优化分析")
        print("="*70)
        
        # 1. 加载覆盖率数据
        if not self.load_coverage_data():
            return None
        
        # 2. 分析关键未覆盖区域
        uncovered_patterns = self.analyze_critical_uncovered_areas()
        
        # 3. 生成优化计划
        plan = self.create_optimization_plan()
        
        # 4. 打印摘要
        self.print_optimization_summary(plan)
        
        return plan

if __name__ == "__main__":
    optimizer = AITestCoverageOptimizer()
    optimizer.run_optimization_analysis()
