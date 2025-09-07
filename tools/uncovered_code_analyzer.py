#!/usr/bin/env python3
"""
未覆盖代码分析器 - 专门分析哪些代码没有执行到
重点关注潜在的bug和风险点
"""

import json
import os
import subprocess
from collections import defaultdict, Counter

class UncoveredCodeAnalyzer:
    def __init__(self):
        self.uncovered_analysis = {
            'critical_uncovered': [],
            'error_handling_missed': [],
            'memory_leaks_risk': [],
            'branch_coverage_gaps': [],
            'switch_case_missed': [],
            'return_path_missed': [],
            'total_uncovered_lines': 0
        }
        
    def load_coverage_data(self):
        """加载覆盖率数据"""
        try:
            if os.path.exists('detailed_line_coverage_report.json'):
                with open('detailed_line_coverage_report.json', 'r') as f:
                    return json.load(f)
            else:
                print("❌ 未找到覆盖率报告，请先运行行覆盖率分析")
                return None
        except Exception as e:
            print(f"❌ 读取覆盖率数据失败: {e}")
            return None
    
    def analyze_uncovered_patterns(self, coverage_data):
        """分析未覆盖代码的模式"""
        print("🔍 分析未覆盖代码模式...")
        
        for file_name, file_data in coverage_data['file_details'].items():
            uncovered_lines = file_data.get('uncovered_lines', [])
            
            if not uncovered_lines:
                continue
                
            print(f"\n📄 {file_name} ({len(uncovered_lines)} 行未覆盖):")
            
            for line_info in uncovered_lines:
                line_num = line_info['line_number']
                code = line_info['code']
                
                # 分析代码类型和风险
                risk_category = self.categorize_uncovered_code(code, file_name, line_num)
                
                if risk_category:
                    print(f"   ⚠️  行 {line_num}: {code[:70]}{'...' if len(code) > 70 else ''}")
                    print(f"       风险类型: {risk_category}")
                    
    def categorize_uncovered_code(self, code, file_name, line_num):
        """分类未覆盖代码并评估风险"""
        code_lower = code.lower().strip()
        
        risk_info = {
            'file': file_name,
            'line': line_num,
            'code': code,
            'risk_type': None
        }
        
        # 1. 错误处理相关
        if any(keyword in code_lower for keyword in ['error', 'exception', 'fail', 'assert', 'abort']):
            risk_info['risk_type'] = 'ERROR_HANDLING'
            self.uncovered_analysis['error_handling_missed'].append(risk_info)
            return 'ERROR_HANDLING - 错误处理代码未执行'
        
        # 2. 内存管理相关
        if any(keyword in code_lower for keyword in ['delete', 'free', 'malloc', 'new', 'alloc']):
            risk_info['risk_type'] = 'MEMORY_MANAGEMENT'
            self.uncovered_analysis['memory_leaks_risk'].append(risk_info)
            return 'MEMORY_MANAGEMENT - 内存管理代码未执行'
        
        # 3. 条件分支
        if any(keyword in code_lower for keyword in ['if', 'else', 'elif']):
            risk_info['risk_type'] = 'CONDITIONAL_BRANCH'
            self.uncovered_analysis['branch_coverage_gaps'].append(risk_info)
            return 'CONDITIONAL_BRANCH - 条件分支未覆盖'
        
        # 4. Switch case
        if any(keyword in code_lower for keyword in ['case', 'default', 'switch']):
            risk_info['risk_type'] = 'SWITCH_CASE'
            self.uncovered_analysis['switch_case_missed'].append(risk_info)
            return 'SWITCH_CASE - Switch分支未覆盖'
        
        # 5. 返回路径
        if 'return' in code_lower:
            risk_info['risk_type'] = 'RETURN_PATH'
            self.uncovered_analysis['return_path_missed'].append(risk_info)
            return 'RETURN_PATH - 返回路径未执行'
        
        # 6. 空指针检查
        if any(keyword in code_lower for keyword in ['null', 'nullptr', '== 0', '!=']):
            risk_info['risk_type'] = 'NULL_CHECK'
            self.uncovered_analysis['critical_uncovered'].append(risk_info)
            return 'NULL_CHECK - 空指针检查未执行'
        
        # 7. 资源释放
        if any(keyword in code_lower for keyword in ['close', 'release', 'cleanup', 'destroy']):
            risk_info['risk_type'] = 'RESOURCE_CLEANUP'
            self.uncovered_analysis['critical_uncovered'].append(risk_info)
            return 'RESOURCE_CLEANUP - 资源清理代码未执行'
        
        return None
    
    def find_critical_uncovered_areas(self, coverage_data):
        """找出关键的未覆盖区域"""
        print("\n🚨 关键未覆盖区域分析:")
        
        critical_files = []
        
        for file_name, file_data in coverage_data['file_details'].items():
            stats = file_data['stats']
            uncovered_lines = file_data.get('uncovered_lines', [])
            
            # 计算风险分数
            coverage_pct = stats.get('coverage_percentage', 0)
            uncovered_count = len(uncovered_lines)
            
            # 风险评分：覆盖率越低、未覆盖行数越多，风险越高
            risk_score = (100 - coverage_pct) * 0.7 + min(uncovered_count, 100) * 0.3
            
            if risk_score > 70:  # 高风险阈值
                critical_files.append({
                    'file': file_name,
                    'coverage_percentage': coverage_pct,
                    'uncovered_count': uncovered_count,
                    'risk_score': risk_score,
                    'critical_lines': self.extract_critical_lines(uncovered_lines)
                })
        
        # 按风险分数排序
        critical_files.sort(key=lambda x: x['risk_score'], reverse=True)
        
        print(f"发现 {len(critical_files)} 个高风险文件:")
        for i, file_info in enumerate(critical_files[:10], 1):  # 显示前10个
            print(f"{i:2d}. {file_info['file']}")
            print(f"    覆盖率: {file_info['coverage_percentage']:.1f}%")
            print(f"    未覆盖行数: {file_info['uncovered_count']}")
            print(f"    风险分数: {file_info['risk_score']:.1f}")
            print(f"    关键未覆盖行数: {len(file_info['critical_lines'])}")
            
            # 显示最关键的几行
            for j, line in enumerate(file_info['critical_lines'][:3], 1):
                print(f"      {j}. 行{line['line_number']}: {line['code'][:50]}{'...' if len(line['code']) > 50 else ''}")
            
        return critical_files
    
    def extract_critical_lines(self, uncovered_lines):
        """提取关键的未覆盖行"""
        critical_keywords = [
            'error', 'exception', 'fail', 'assert', 'abort',
            'malloc', 'free', 'delete', 'new',
            'null', 'nullptr', 'return',
            'if', 'else', 'switch', 'case', 'default'
        ]
        
        critical_lines = []
        for line_info in uncovered_lines:
            code = line_info['code'].lower()
            if any(keyword in code for keyword in critical_keywords):
                critical_lines.append(line_info)
                
        return critical_lines
    
    def generate_bug_risk_report(self):
        """生成bug风险报告"""
        print("\n📋 生成bug风险分析报告...")
        
        # 统计各类风险
        risk_summary = {
            'error_handling_gaps': len(self.uncovered_analysis['error_handling_missed']),
            'memory_leak_risks': len(self.uncovered_analysis['memory_leaks_risk']),
            'branch_coverage_gaps': len(self.uncovered_analysis['branch_coverage_gaps']),
            'switch_case_gaps': len(self.uncovered_analysis['switch_case_missed']),
            'return_path_gaps': len(self.uncovered_analysis['return_path_missed']),
            'critical_issues': len(self.uncovered_analysis['critical_uncovered']),
            'total_risk_lines': sum([
                len(self.uncovered_analysis['error_handling_missed']),
                len(self.uncovered_analysis['memory_leaks_risk']),
                len(self.uncovered_analysis['critical_uncovered'])
            ])
        }
        
        print("\n🚨 Bug风险统计:")
        print(f"错误处理缺失: {risk_summary['error_handling_gaps']} 行")
        print(f"内存泄漏风险: {risk_summary['memory_leak_risks']} 行")
        print(f"分支覆盖缺失: {risk_summary['branch_coverage_gaps']} 行")
        print(f"Switch分支缺失: {risk_summary['switch_case_gaps']} 行")
        print(f"返回路径缺失: {risk_summary['return_path_gaps']} 行")
        print(f"关键问题: {risk_summary['critical_issues']} 行")
        print(f"总风险行数: {risk_summary['total_risk_lines']} 行")
        
        # 保存详细报告
        report = {
            'risk_summary': risk_summary,
            'detailed_analysis': self.uncovered_analysis,
            'recommendations': self.generate_recommendations(risk_summary)
        }
        
        with open('uncovered_code_bug_analysis.json', 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
            
        return report
    
    def generate_recommendations(self, risk_summary):
        """生成测试建议"""
        recommendations = []
        
        if risk_summary['error_handling_gaps'] > 0:
            recommendations.append({
                'priority': 'HIGH',
                'category': 'ERROR_HANDLING',
                'issue': f"{risk_summary['error_handling_gaps']} 个错误处理路径未测试",
                'suggestion': "添加异常情况测试用例，确保错误处理逻辑正确"
            })
        
        if risk_summary['memory_leak_risks'] > 0:
            recommendations.append({
                'priority': 'HIGH',
                'category': 'MEMORY_MANAGEMENT',
                'issue': f"{risk_summary['memory_leak_risks']} 个内存管理代码未执行",
                'suggestion': "添加内存分配/释放的边界测试，使用内存检查工具验证"
            })
        
        if risk_summary['branch_coverage_gaps'] > 0:
            recommendations.append({
                'priority': 'MEDIUM',
                'category': 'BRANCH_COVERAGE',
                'issue': f"{risk_summary['branch_coverage_gaps']} 个条件分支未覆盖",
                'suggestion': "设计测试用例覆盖所有if/else分支路径"
            })
        
        if risk_summary['switch_case_gaps'] > 0:
            recommendations.append({
                'priority': 'MEDIUM',
                'category': 'SWITCH_COVERAGE',
                'issue': f"{risk_summary['switch_case_gaps']} 个switch分支未覆盖",
                'suggestion': "确保所有switch case和default分支都有对应测试"
            })
        
        return recommendations
    
    def print_detailed_findings(self, report):
        """打印详细发现"""
        print("\n" + "="*60)
        print("🔍 详细未覆盖代码分析结果")
        print("="*60)
        
        # 错误处理缺失
        if self.uncovered_analysis['error_handling_missed']:
            print(f"\n❌ 错误处理代码未执行 ({len(self.uncovered_analysis['error_handling_missed'])} 处):")
            for i, item in enumerate(self.uncovered_analysis['error_handling_missed'][:5], 1):
                print(f"  {i}. {item['file']}:{item['line']} - {item['code'][:60]}{'...' if len(item['code']) > 60 else ''}")
        
        # 内存管理风险
        if self.uncovered_analysis['memory_leaks_risk']:
            print(f"\n💧 内存管理代码未执行 ({len(self.uncovered_analysis['memory_leaks_risk'])} 处):")
            for i, item in enumerate(self.uncovered_analysis['memory_leaks_risk'][:5], 1):
                print(f"  {i}. {item['file']}:{item['line']} - {item['code'][:60]}{'...' if len(item['code']) > 60 else ''}")
        
        # 测试建议
        print(f"\n💡 测试改进建议:")
        for i, rec in enumerate(report['recommendations'], 1):
            print(f"  {i}. 【{rec['priority']}】{rec['category']}: {rec['suggestion']}")
    
    def run_analysis(self):
        """运行完整的未覆盖代码分析"""
        print("🚀 启动未覆盖代码bug分析")
        print("="*60)
        
        # 1. 加载覆盖率数据
        coverage_data = self.load_coverage_data()
        if not coverage_data:
            return None
        
        print(f"📊 整体覆盖率: {coverage_data['summary']['overall_coverage_percentage']:.1f}%")
        print(f"📄 分析文件数: {coverage_data['summary']['files_analyzed']}")
        print(f"📈 未覆盖行数: {coverage_data['summary']['uncovered_lines']:,}")
        
        # 2. 分析未覆盖模式
        self.analyze_uncovered_patterns(coverage_data)
        
        # 3. 找出关键区域
        critical_files = self.find_critical_uncovered_areas(coverage_data)
        
        # 4. 生成风险报告
        report = self.generate_bug_risk_report()
        
        # 5. 打印详细发现
        self.print_detailed_findings(report)
        
        print(f"\n✅ 分析完成!")
        print(f"📄 详细报告已保存: uncovered_code_bug_analysis.json")
        
        return report

if __name__ == "__main__":
    analyzer = UncoveredCodeAnalyzer()
    analyzer.run_analysis()
