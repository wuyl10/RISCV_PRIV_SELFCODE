#!/usr/bin/env python3
"""
行覆盖率Bug检测器
专注于细粒度的行级覆盖率分析，用于发现潜在的bug和未测试的代码路径
"""

import os
import subprocess
import json
import re
from collections import defaultdict, Counter
from datetime import datetime
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

class LineCoverageBugDetector:
    def __init__(self):
        self.coverage_data = {}
        self.uncovered_lines = defaultdict(list)
        self.bug_risk_areas = {}
        self.critical_functions = set()
        self.total_lines = 0
        self.covered_lines = 0
        self.baseline_coverage = None  # 用于增量分析
        self.incremental_mode = False
        
    def analyze_line_coverage(self):
        """分析详细的行覆盖率"""
        print("🔍 开始细粒度行覆盖率分析...")
        
        try:
            # 使用gcov生成详细的行覆盖率报告
            result = subprocess.run(['find', '.', '-name', '*.gcno'], 
                                  capture_output=True, text=True)
            
            gcno_files = result.stdout.strip().split('\n')
            gcno_files = [f for f in gcno_files if f and '.gcno' in f]
            
            print(f"📊 发现 {len(gcno_files)} 个gcno文件")
            
            # 支持增量分析：检查是否存在之前的覆盖率数据
            baseline_file = "coverage_baseline.json"
            if os.path.exists(baseline_file):
                print("📈 检测到基线覆盖率数据，将进行增量分析")
                with open(baseline_file, 'r', encoding='utf-8') as f:
                    self.baseline_coverage = json.load(f)
            
            line_analysis = {}
            total_files_analyzed = 0
            
            for gcno_file in gcno_files:
                if not gcno_file:
                    continue
                    
                try:
                    # 获取对应的源文件路径
                    gcda_file = gcno_file.replace('.gcno', '.gcda')
                    
                    if os.path.exists(gcda_file):
                        # 运行gcov获取行覆盖率
                        gcov_result = subprocess.run([
                            'gcov', '-b', '-c', gcno_file
                        ], capture_output=True, text=True, cwd=os.path.dirname(gcno_file))
                        
                        # 解析gcov输出
                        if gcov_result.returncode == 0:
                            self.parse_gcov_output(gcov_result.stdout, os.path.dirname(gcno_file))
                            total_files_analyzed += 1
                            
                except Exception as e:
                    continue
                    
            print(f"✅ 成功分析了 {total_files_analyzed} 个文件的行覆盖率")
            return total_files_analyzed > 0
            
        except Exception as e:
            print(f"❌ 行覆盖率分析失败: {e}")
            return False
    
    def parse_gcov_output(self, gcov_output, base_dir):
        """解析gcov输出，提取行覆盖率信息"""
        lines = gcov_output.split('\n')
        current_file = None
        
        for line in lines:
            if 'Creating' in line and '.gcov' in line:
                # 提取文件名
                gcov_file = line.split("'")[1] if "'" in line else None
                if gcov_file:
                    current_file = os.path.join(base_dir, gcov_file)
                    self.parse_gcov_file(current_file)
    
    def parse_gcov_file(self, gcov_file_path):
        """解析.gcov文件获取详细的行覆盖率"""
        if not os.path.exists(gcov_file_path):
            return
            
        try:
            with open(gcov_file_path, 'r') as f:
                lines = f.readlines()
            
            file_data = {
                'total_lines': 0,
                'covered_lines': 0,
                'uncovered_lines': [],
                'execution_counts': {},
                'critical_uncovered': []
            }
            
            for line_num, line in enumerate(lines, 1):
                # gcov格式: execution_count:line_number:source_code
                parts = line.split(':', 2)
                if len(parts) >= 3:
                    exec_count = parts[0].strip()
                    source_line_num = parts[1].strip()
                    source_code = parts[2] if len(parts) > 2 else ""
                    
                    # 跳过空行和注释
                    if not source_code.strip() or source_code.strip().startswith('//'):
                        continue
                        
                    file_data['total_lines'] += 1
                    self.total_lines += 1
                    
                    if exec_count == '#####':
                        # 未覆盖的行
                        file_data['uncovered_lines'].append({
                            'line_number': source_line_num,
                            'code': source_code.strip(),
                            'risk_level': self.assess_bug_risk(source_code.strip())
                        })
                    elif exec_count.isdigit() and int(exec_count) > 0:
                        # 已覆盖的行
                        file_data['covered_lines'] += 1
                        self.covered_lines += 1
                        file_data['execution_counts'][source_line_num] = int(exec_count)
            
            # 识别关键未覆盖区域
            file_data['critical_uncovered'] = [
                line for line in file_data['uncovered_lines'] 
                if line['risk_level'] == 'HIGH'
            ]
            
            self.coverage_data[gcov_file_path] = file_data
            
        except Exception as e:
            print(f"⚠️  解析gcov文件失败 {gcov_file_path}: {e}")
    
    def assess_bug_risk(self, code_line):
        """评估代码行的bug风险级别"""
        code = code_line.lower().strip()
        
        # 高风险模式
        high_risk_patterns = [
            r'if\s*\(',           # 条件语句
            r'else\s*if\s*\(',    # else if
            r'while\s*\(',        # 循环
            r'for\s*\(',          # for循环
            r'switch\s*\(',       # switch语句
            r'case\s+\w+:',       # case标签
            r'default\s*:',       # default标签
            r'return\s+',         # 返回语句
            r'break\s*;',         # break语句
            r'continue\s*;',      # continue语句
            r'goto\s+\w+',        # goto语句
            r'assert\s*\(',       # 断言
            r'malloc\s*\(',       # 内存分配
            r'free\s*\(',         # 内存释放
            r'null',              # 空指针相关
            r'error',             # 错误处理
            r'exception',         # 异常处理
        ]
        
        # 中等风险模式
        medium_risk_patterns = [
            r'=\s*\w+\s*\(',      # 函数调用赋值
            r'\+\+',              # 自增
            r'--',                # 自减
            r'&\w+',              # 取地址
            r'\*\w+',             # 解引用
        ]
        
        # 检查高风险模式
        for pattern in high_risk_patterns:
            if re.search(pattern, code, re.IGNORECASE):
                return 'HIGH'
        
        # 检查中等风险模式
        for pattern in medium_risk_patterns:
            if re.search(pattern, code, re.IGNORECASE):
                return 'MEDIUM'
        
        return 'LOW'
    
    def save_coverage_snapshot(self, test_name=""):
        """保存当前覆盖率快照供后续增量分析使用"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S") if 'datetime' in globals() else ""
        snapshot_name = f"coverage_snapshot_{timestamp}_{test_name}.json"
        
        snapshot_data = {
            'timestamp': timestamp,
            'test_name': test_name,
            'coverage_data': self.coverage_data,
            'total_lines': self.total_lines,
            'covered_lines': self.covered_lines,
            'summary': {
                'files_analyzed': len(self.coverage_data),
                'coverage_percentage': (self.covered_lines / self.total_lines * 100) if self.total_lines > 0 else 0
            }
        }
        
        # 保存快照
        with open(snapshot_name, 'w', encoding='utf-8') as f:
            json.dump(snapshot_data, f, ensure_ascii=False, indent=2)
        
        # 更新基线数据
        with open("coverage_baseline.json", 'w', encoding='utf-8') as f:
            json.dump(snapshot_data, f, ensure_ascii=False, indent=2)
        
        print(f"✅ 覆盖率快照已保存: {snapshot_name}")
        return snapshot_name
    
    def load_coverage_snapshot(self, snapshot_file):
        """加载覆盖率快照进行比较分析"""
        try:
            with open(snapshot_file, 'r', encoding='utf-8') as f:
                snapshot_data = json.load(f)
            self.baseline_coverage = snapshot_data
            print(f"📂 已加载覆盖率快照: {snapshot_file}")
            return True
        except Exception as e:
            print(f"❌ 加载快照失败: {e}")
            return False
    
    def compare_with_baseline(self):
        """与基线覆盖率进行比较分析"""
        if not self.baseline_coverage:
            print("⚠️  没有基线覆盖率数据，无法进行增量分析")
            return None
        
        print("🔄 进行增量覆盖率分析...")
        
        baseline_data = self.baseline_coverage.get('coverage_data', {})
        current_data = self.coverage_data
        
        comparison = {
            'newly_covered_lines': [],
            'still_uncovered_lines': [],
            'regression_lines': [],  # 之前覆盖现在未覆盖的行
            'coverage_improvement': {}
        }
        
        # 分析每个文件的覆盖率变化
        all_files = set(baseline_data.keys()) | set(current_data.keys())
        
        for file_path in all_files:
            baseline_file = baseline_data.get(file_path, {})
            current_file = current_data.get(file_path, {})
            
            baseline_covered = set()
            current_covered = set()
            
            # 提取已覆盖的行号
            if 'execution_counts' in baseline_file:
                baseline_covered = set(baseline_file['execution_counts'].keys())
            
            if 'execution_counts' in current_file:
                current_covered = set(current_file['execution_counts'].keys())
            
            # 新增覆盖的行
            newly_covered = current_covered - baseline_covered
            if newly_covered:
                comparison['newly_covered_lines'].extend([
                    {'file': file_path, 'line': line} for line in newly_covered
                ])
            
            # 回归的行（之前覆盖现在不覆盖）
            regression = baseline_covered - current_covered
            if regression:
                comparison['regression_lines'].extend([
                    {'file': file_path, 'line': line} for line in regression
                ])
            
            # 计算覆盖率改善
            baseline_coverage_pct = (len(baseline_covered) / baseline_file.get('total_lines', 1) * 100) if baseline_file.get('total_lines', 0) > 0 else 0
            current_coverage_pct = (len(current_covered) / current_file.get('total_lines', 1) * 100) if current_file.get('total_lines', 0) > 0 else 0
            
            if baseline_coverage_pct != current_coverage_pct:
                comparison['coverage_improvement'][file_path] = {
                    'baseline_coverage': baseline_coverage_pct,
                    'current_coverage': current_coverage_pct,
                    'improvement': current_coverage_pct - baseline_coverage_pct
                }
        
        # 计算整体改善
        baseline_total_covered = self.baseline_coverage.get('covered_lines', 0)
        baseline_total_lines = self.baseline_coverage.get('total_lines', 1)
        baseline_overall = (baseline_total_covered / baseline_total_lines * 100) if baseline_total_lines > 0 else 0
        
        current_overall = (self.covered_lines / self.total_lines * 100) if self.total_lines > 0 else 0
        
        comparison['overall_improvement'] = {
            'baseline_coverage': baseline_overall,
            'current_coverage': current_overall,
            'improvement': current_overall - baseline_overall,
            'newly_covered_count': len(comparison['newly_covered_lines']),
            'regression_count': len(comparison['regression_lines'])
        }
        
        return comparison
    
    def print_incremental_analysis(self, comparison):
        """打印增量分析结果"""
        if not comparison:
            return
        
        print("\n" + "="*60)
        print("📈 INCREMENTAL COVERAGE ANALYSIS")
        print("="*60)
        
        overall = comparison['overall_improvement']
        print(f"\n🔍 整体覆盖率变化:")
        print(f"   基线覆盖率: {overall['baseline_coverage']:.2f}%")
        print(f"   当前覆盖率: {overall['current_coverage']:.2f}%")
        print(f"   改善程度: {overall['improvement']:+.2f}%")
        
        if overall['newly_covered_count'] > 0:
            print(f"\n✅ 新增覆盖: {overall['newly_covered_count']} 行")
            
        if overall['regression_count'] > 0:
            print(f"\n⚠️  覆盖率回归: {overall['regression_count']} 行")
            
        # 显示改善最大的文件
        improvements = comparison['coverage_improvement']
        if improvements:
            sorted_improvements = sorted(
                improvements.items(),
                key=lambda x: x[1]['improvement'],
                reverse=True
            )
            
            print(f"\n📊 文件覆盖率改善 Top 5:")
            for i, (file_path, data) in enumerate(sorted_improvements[:5], 1):
                print(f"   {i}. {os.path.basename(file_path)}: "
                      f"{data['baseline_coverage']:.1f}% → {data['current_coverage']:.1f}% "
                      f"({data['improvement']:+.1f}%)")
    
    def analyze_incremental_coverage(self, test_name=""):
        """进行增量覆盖率分析"""
        # 首先运行常规分析
        if not self.analyze_line_coverage():
            print("❌ 无法获取当前覆盖率数据")
            return None
        
        # 与基线进行比较
        comparison = self.compare_with_baseline()
        
        if comparison:
            self.print_incremental_analysis(comparison)
            
            # 保存增量分析结果
            incremental_report = {
                'test_name': test_name,
                'timestamp': datetime.now().isoformat() if 'datetime' in globals() else "",
                'comparison_results': comparison,
                'current_coverage_data': {
                    'total_lines': self.total_lines,
                    'covered_lines': self.covered_lines,
                    'coverage_percentage': (self.covered_lines / self.total_lines * 100) if self.total_lines > 0 else 0
                }
            }
            
            with open(f'incremental_analysis_{test_name}.json', 'w', encoding='utf-8') as f:
                json.dump(incremental_report, f, ensure_ascii=False, indent=2)
            
            print(f"\n✅ 增量分析报告已保存: incremental_analysis_{test_name}.json")
        
        # 保存新的快照作为下次的基线
        self.save_coverage_snapshot(test_name)
        
        return comparison
    
    def identify_bug_hotspots(self):
        """识别潜在的bug热点区域"""
        print("🔥 识别潜在bug热点区域...")
        
        hotspots = {
            'high_risk_uncovered': [],
            'critical_paths': [],
            'error_handling_gaps': [],
            'memory_management_issues': []
        }
        
        for file_path, data in self.coverage_data.items():
            # 高风险未覆盖代码
            high_risk_lines = [
                line for line in data['uncovered_lines'] 
                if line['risk_level'] == 'HIGH'
            ]
            
            if high_risk_lines:
                hotspots['high_risk_uncovered'].append({
                    'file': file_path,
                    'lines': high_risk_lines,
                    'count': len(high_risk_lines)
                })
            
            # 错误处理缺失
            error_lines = [
                line for line in data['uncovered_lines']
                if any(keyword in line['code'].lower() 
                      for keyword in ['error', 'fail', 'exception', 'assert'])
            ]
            
            if error_lines:
                hotspots['error_handling_gaps'].append({
                    'file': file_path,
                    'lines': error_lines
                })
            
            # 内存管理问题
            memory_lines = [
                line for line in data['uncovered_lines']
                if any(keyword in line['code'].lower() 
                      for keyword in ['malloc', 'free', 'null', 'ptr'])
            ]
            
            if memory_lines:
                hotspots['memory_management_issues'].append({
                    'file': file_path,
                    'lines': memory_lines
                })
        
        self.bug_risk_areas = hotspots
        return hotspots
    
    def generate_bug_risk_report(self):
        """生成bug风险分析报告"""
        print("📋 生成bug风险分析报告...")
        
        # 计算整体覆盖率
        overall_coverage = (self.covered_lines / self.total_lines * 100) if self.total_lines > 0 else 0
        
        # 统计未覆盖行的风险分布
        risk_distribution = Counter()
        total_uncovered = 0
        
        for file_data in self.coverage_data.values():
            for line in file_data['uncovered_lines']:
                risk_distribution[line['risk_level']] += 1
                total_uncovered += 1
        
        report = {
            'summary': {
                'total_lines_analyzed': self.total_lines,
                'covered_lines': self.covered_lines,
                'uncovered_lines': total_uncovered,
                'overall_coverage_percentage': round(overall_coverage, 2),
                'files_analyzed': len(self.coverage_data)
            },
            'risk_analysis': {
                'high_risk_uncovered': risk_distribution['HIGH'],
                'medium_risk_uncovered': risk_distribution['MEDIUM'],
                'low_risk_uncovered': risk_distribution['LOW'],
                'total_uncovered': total_uncovered
            },
            'bug_hotspots': {
                'high_risk_files': len(self.bug_risk_areas.get('high_risk_uncovered', [])),
                'error_handling_gaps': len(self.bug_risk_areas.get('error_handling_gaps', [])),
                'memory_issues': len(self.bug_risk_areas.get('memory_management_issues', []))
            },
            'detailed_findings': self.bug_risk_areas
        }
        
        # 保存报告
        with open('line_coverage_bug_analysis.json', 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        return report
    
    def create_visualization(self, report):
        """创建可视化图表"""
        print("📊 创建bug风险可视化图表...")
        
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle('Line Coverage Bug Risk Analysis', fontsize=16, fontweight='bold')
        
        # 1. 整体覆盖率饼图
        coverage_data = [
            report['summary']['covered_lines'],
            report['summary']['uncovered_lines']
        ]
        labels = ['Covered Lines', 'Uncovered Lines']
        colors = ['green', 'red']
        
        ax1.pie(coverage_data, labels=labels, autopct='%1.1f%%', colors=colors, startangle=90)
        ax1.set_title(f"Overall Line Coverage\n({report['summary']['overall_coverage_percentage']:.1f}%)")
        
        # 2. 风险级别分布
        risk_data = [
            report['risk_analysis']['high_risk_uncovered'],
            report['risk_analysis']['medium_risk_uncovered'], 
            report['risk_analysis']['low_risk_uncovered']
        ]
        risk_labels = ['HIGH Risk', 'MEDIUM Risk', 'LOW Risk']
        risk_colors = ['red', 'orange', 'yellow']
        
        bars = ax2.bar(risk_labels, risk_data, color=risk_colors)
        ax2.set_title('Uncovered Lines Risk Distribution')
        ax2.set_ylabel('Number of Lines')
        
        # 添加数值标签
        for bar, value in zip(bars, risk_data):
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height,
                    f'{value}', ha='center', va='bottom')
        
        # 3. Bug热点分布
        hotspot_data = [
            report['bug_hotspots']['high_risk_files'],
            report['bug_hotspots']['error_handling_gaps'],
            report['bug_hotspots']['memory_issues']
        ]
        hotspot_labels = ['High Risk\nFiles', 'Error Handling\nGaps', 'Memory\nIssues']
        
        bars3 = ax3.bar(hotspot_labels, hotspot_data, color=['red', 'orange', 'purple'])
        ax3.set_title('Bug Hotspot Categories')
        ax3.set_ylabel('Number of Issues')
        
        for bar, value in zip(bars3, hotspot_data):
            height = bar.get_height()
            ax3.text(bar.get_x() + bar.get_width()/2., height,
                    f'{value}', ha='center', va='bottom')
        
        # 4. 覆盖率质量评级
        coverage_pct = report['summary']['overall_coverage_percentage']
        high_risk_pct = (report['risk_analysis']['high_risk_uncovered'] / 
                        report['summary']['uncovered_lines'] * 100) if report['summary']['uncovered_lines'] > 0 else 0
        
        quality_score = coverage_pct - (high_risk_pct * 0.5)
        
        if quality_score >= 95:
            quality = 'EXCELLENT'
            color = 'green'
        elif quality_score >= 85:
            quality = 'GOOD'
            color = 'lightgreen'
        elif quality_score >= 70:
            quality = 'FAIR'
            color = 'yellow'
        else:
            quality = 'POOR'
            color = 'red'
        
        ax4.bar(['Quality Score'], [quality_score], color=color)
        ax4.set_title(f'Coverage Quality: {quality}')
        ax4.set_ylabel('Quality Score')
        ax4.set_ylim(0, 100)
        ax4.text(0, quality_score + 2, f'{quality_score:.1f}%', 
                ha='center', va='bottom', fontweight='bold')
        
        plt.tight_layout()
        plt.savefig('line_coverage_bug_analysis.png', dpi=300, bbox_inches='tight')
        print("✅ 可视化图表已保存: line_coverage_bug_analysis.png")
    
    def print_summary_report(self, report):
        """打印摘要报告"""
        print("\n" + "="*60)
        print("🔍 LINE COVERAGE BUG DETECTION REPORT")
        print("="*60)
        
        print(f"\n📊 Overall Statistics:")
        print(f"   Total Lines Analyzed: {report['summary']['total_lines_analyzed']:,}")
        print(f"   Covered Lines: {report['summary']['covered_lines']:,}")
        print(f"   Uncovered Lines: {report['summary']['uncovered_lines']:,}")
        print(f"   Coverage Percentage: {report['summary']['overall_coverage_percentage']:.2f}%")
        print(f"   Files Analyzed: {report['summary']['files_analyzed']}")
        
        print(f"\n🚨 Risk Analysis:")
        print(f"   HIGH Risk Uncovered Lines: {report['risk_analysis']['high_risk_uncovered']} ⚠️")
        print(f"   MEDIUM Risk Uncovered Lines: {report['risk_analysis']['medium_risk_uncovered']}")
        print(f"   LOW Risk Uncovered Lines: {report['risk_analysis']['low_risk_uncovered']}")
        
        print(f"\n🔥 Bug Hotspots:")
        print(f"   Files with High Risk Issues: {report['bug_hotspots']['high_risk_files']}")
        print(f"   Error Handling Gaps: {report['bug_hotspots']['error_handling_gaps']}")
        print(f"   Memory Management Issues: {report['bug_hotspots']['memory_issues']}")
        
        # 风险评估
        high_risk_lines = report['risk_analysis']['high_risk_uncovered']
        if high_risk_lines > 0:
            print(f"\n⚠️  WARNING: {high_risk_lines} high-risk lines are uncovered!")
            print("   These lines may contain potential bugs and should be prioritized for testing.")
        else:
            print(f"\n✅ GOOD: No high-risk uncovered lines detected!")
    
    def run_analysis(self, incremental=False, test_name=""):
        """运行完整的行覆盖率bug检测分析"""
        print("🚀 启动行覆盖率Bug检测分析")
        print("="*60)
        
        if incremental:
            print("📈 增量分析模式")
            return self.analyze_incremental_coverage(test_name)
        else:
            print("🔍 常规分析模式")
            
            # 1. 分析行覆盖率
            if not self.analyze_line_coverage():
                print("❌ 无法获取行覆盖率数据")
                return None
            
            # 2. 识别bug热点
            self.identify_bug_hotspots()
            
            # 3. 生成报告
            report = self.generate_bug_risk_report()
            
            # 4. 创建可视化
            self.create_visualization(report)
            
            # 5. 打印摘要
            self.print_summary_report(report)
            
            print(f"\n✅ 分析完成! 检查以下文件:")
            print(f"   - line_coverage_bug_analysis.json (详细报告)")
            print(f"   - line_coverage_bug_analysis.png (可视化图表)")
            
            return report

if __name__ == "__main__":
    import sys
    
    detector = LineCoverageBugDetector()
    
    # 检查命令行参数
    if len(sys.argv) > 1:
        if sys.argv[1] == "--incremental":
            test_name = sys.argv[2] if len(sys.argv) > 2 else "test"
            print(f"🔄 运行增量分析: {test_name}")
            detector.run_analysis(incremental=True, test_name=test_name)
        elif sys.argv[1] == "--snapshot":
            test_name = sys.argv[2] if len(sys.argv) > 2 else "baseline"
            print(f"📸 保存覆盖率快照: {test_name}")
            detector.analyze_line_coverage()
            detector.save_coverage_snapshot(test_name)
        else:
            print("用法:")
            print("  python3 line_coverage_bug_detector.py                    # 常规分析")
            print("  python3 line_coverage_bug_detector.py --snapshot [name]  # 保存快照")
            print("  python3 line_coverage_bug_detector.py --incremental [name] # 增量分析")
    else:
        detector.run_analysis()
