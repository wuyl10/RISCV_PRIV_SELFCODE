#!/usr/bin/env python3
"""
增量行覆盖率分析器
支持叠加多个测试用例的覆盖率数据，分析覆盖率增长趋势和剩余未覆盖代码
"""

import os
import subprocess
import json
import shutil
import time
from collections import defaultdict, Counter
from datetime import datetime

class IncrementalCoverageAnalyzer:
    def __init__(self, base_dir="."):
        self.base_dir = base_dir
        self.coverage_history = []
        self.merged_coverage = {}
        self.coverage_baseline = None
        self.test_sessions = []
        
    def save_current_coverage_snapshot(self, test_name):
        """保存当前覆盖率快照"""
        print(f"📸 保存覆盖率快照: {test_name}")
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        snapshot_dir = f"coverage_snapshots/{timestamp}_{test_name}"
        os.makedirs(snapshot_dir, exist_ok=True)
        
        # 收集所有.gcda文件
        gcda_files = []
        result = subprocess.run(['find', self.base_dir, '-name', '*.gcda'], 
                               capture_output=True, text=True)
        
        if result.stdout:
            gcda_files = [f.strip() for f in result.stdout.split('\n') if f.strip()]
        
        print(f"🔍 发现 {len(gcda_files)} 个gcda文件")
        
        # 复制gcda文件到快照目录
        copied_files = 0
        for gcda_file in gcda_files:
            try:
                # 保持相对路径结构
                rel_path = os.path.relpath(gcda_file, self.base_dir)
                dest_path = os.path.join(snapshot_dir, rel_path)
                os.makedirs(os.path.dirname(dest_path), exist_ok=True)
                shutil.copy2(gcda_file, dest_path)
                copied_files += 1
            except Exception as e:
                print(f"⚠️  复制文件失败 {gcda_file}: {e}")
        
        # 运行gcov生成覆盖率数据
        coverage_data = self.analyze_snapshot_coverage(snapshot_dir)
        
        # 保存快照信息
        snapshot_info = {
            'timestamp': timestamp,
            'test_name': test_name,
            'snapshot_dir': snapshot_dir,
            'gcda_files_count': copied_files,
            'coverage_data': coverage_data
        }
        
        # 保存快照元数据
        with open(f"{snapshot_dir}/snapshot_info.json", 'w', encoding='utf-8') as f:
            json.dump(snapshot_info, f, ensure_ascii=False, indent=2)
        
        self.coverage_history.append(snapshot_info)
        print(f"✅ 快照保存完成: {copied_files} 个文件")
        
        return snapshot_info
    
    def analyze_snapshot_coverage(self, snapshot_dir):
        """分析快照的覆盖率数据"""
        coverage_data = {
            'total_lines': 0,
            'covered_lines': 0,
            'uncovered_lines': [],
            'file_coverage': {}
        }
        
        try:
            # 查找快照中的gcno文件
            result = subprocess.run(['find', snapshot_dir, '-name', '*.gcno'], 
                                  capture_output=True, text=True)
            
            # 如果快照中没有gcno文件，从原始位置查找
            if not result.stdout.strip():
                result = subprocess.run(['find', self.base_dir, '-name', '*.gcno'], 
                                      capture_output=True, text=True)
            
            gcno_files = [f.strip() for f in result.stdout.split('\n') if f.strip() and '.gcno' in f]
            
            for gcno_file in gcno_files:
                try:
                    # 获取对应的gcda文件
                    gcda_file = gcno_file.replace('.gcno', '.gcda')
                    
                    # 如果在快照目录中，查找对应的gcda文件
                    if snapshot_dir in gcno_file:
                        # gcno在快照中，查找对应的gcda
                        if not os.path.exists(gcda_file):
                            continue
                    else:
                        # gcno在原始位置，查找快照中的gcda
                        rel_path = os.path.relpath(gcda_file, self.base_dir)
                        snapshot_gcda = os.path.join(snapshot_dir, rel_path)
                        if os.path.exists(snapshot_gcda):
                            gcda_file = snapshot_gcda
                        else:
                            continue
                    
                    # 运行gcov
                    gcov_result = subprocess.run([
                        'gcov', '-b', '-c', gcno_file
                    ], capture_output=True, text=True, cwd=os.path.dirname(gcno_file))
                    
                    if gcov_result.returncode == 0:
                        file_data = self.parse_gcov_output(gcov_result.stdout, os.path.dirname(gcno_file))
                        if file_data:
                            coverage_data['total_lines'] += file_data['total_lines']
                            coverage_data['covered_lines'] += file_data['covered_lines']
                            coverage_data['uncovered_lines'].extend(file_data['uncovered_lines'])
                            
                            file_name = os.path.basename(gcno_file).replace('.gcno', '')
                            coverage_data['file_coverage'][file_name] = file_data
                            
                except Exception as e:
                    continue
                    
        except Exception as e:
            print(f"⚠️  分析快照覆盖率失败: {e}")
        
        return coverage_data
    
    def parse_gcov_output(self, gcov_output, base_dir):
        """解析gcov输出"""
        lines = gcov_output.split('\n')
        
        for line in lines:
            if 'Creating' in line and '.gcov' in line:
                gcov_file = line.split("'")[1] if "'" in line else None
                if gcov_file:
                    gcov_file_path = os.path.join(base_dir, gcov_file)
                    return self.parse_gcov_file(gcov_file_path)
        return None
    
    def parse_gcov_file(self, gcov_file_path):
        """解析.gcov文件"""
        if not os.path.exists(gcov_file_path):
            return None
            
        try:
            with open(gcov_file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
            
            file_data = {
                'total_lines': 0,
                'covered_lines': 0,
                'uncovered_lines': [],
                'line_coverage': {}
            }
            
            for line in lines:
                parts = line.split(':', 2)
                if len(parts) < 3:
                    continue
                
                exec_count = parts[0].strip()
                line_number = parts[1].strip()
                source_code = parts[2].rstrip('\n')
                
                # 跳过非代码行
                if not source_code.strip() or source_code.strip().startswith('//') or source_code.strip().startswith('#'):
                    continue
                
                file_data['total_lines'] += 1
                
                if exec_count == '#####':
                    # 未覆盖的行
                    file_data['uncovered_lines'].append({
                        'line_number': line_number,
                        'code': source_code.strip()
                    })
                    file_data['line_coverage'][line_number] = 0
                elif exec_count.isdigit() and int(exec_count) > 0:
                    # 已覆盖的行
                    file_data['covered_lines'] += 1
                    file_data['line_coverage'][line_number] = int(exec_count)
                
            return file_data
            
        except Exception as e:
            print(f"⚠️  解析gcov文件失败 {gcov_file_path}: {e}")
            return None
    
    def merge_coverage_data(self):
        """合并所有快照的覆盖率数据"""
        print("🔄 合并所有覆盖率数据...")
        
        merged_line_coverage = defaultdict(lambda: defaultdict(int))
        merged_file_data = defaultdict(lambda: {
            'total_lines': 0,
            'covered_lines': set(),
            'all_lines': set(),
            'max_execution_counts': defaultdict(int)
        })
        
        # 合并所有快照的数据
        for snapshot in self.coverage_history:
            coverage_data = snapshot.get('coverage_data', {})
            file_coverage = coverage_data.get('file_coverage', {})
            
            for file_name, file_data in file_coverage.items():
                line_coverage = file_data.get('line_coverage', {})
                
                # 记录总行数
                merged_file_data[file_name]['total_lines'] = max(
                    merged_file_data[file_name]['total_lines'],
                    file_data.get('total_lines', 0)
                )
                
                # 合并行覆盖率
                for line_num, exec_count in line_coverage.items():
                    merged_file_data[file_name]['all_lines'].add(line_num)
                    
                    if exec_count > 0:
                        merged_file_data[file_name]['covered_lines'].add(line_num)
                        # 保留最大执行次数
                        merged_file_data[file_name]['max_execution_counts'][line_num] = max(
                            merged_file_data[file_name]['max_execution_counts'][line_num],
                            exec_count
                        )
        
        # 计算合并后的覆盖率统计
        merged_stats = {
            'total_lines': 0,
            'covered_lines': 0,
            'coverage_percentage': 0,
            'file_details': {},
            'uncovered_summary': []
        }
        
        for file_name, file_data in merged_file_data.items():
            total_lines = len(file_data['all_lines'])
            covered_lines = len(file_data['covered_lines'])
            coverage_pct = (covered_lines / total_lines * 100) if total_lines > 0 else 0
            
            merged_stats['total_lines'] += total_lines
            merged_stats['covered_lines'] += covered_lines
            
            # 找出仍未覆盖的行
            uncovered_lines = file_data['all_lines'] - file_data['covered_lines']
            
            merged_stats['file_details'][file_name] = {
                'total_lines': total_lines,
                'covered_lines': covered_lines,
                'uncovered_lines': len(uncovered_lines),
                'coverage_percentage': coverage_pct,
                'uncovered_line_numbers': sorted(list(uncovered_lines))
            }
            
            if uncovered_lines:
                merged_stats['uncovered_summary'].append({
                    'file': file_name,
                    'uncovered_count': len(uncovered_lines),
                    'coverage_percentage': coverage_pct
                })
        
        # 计算整体覆盖率
        if merged_stats['total_lines'] > 0:
            merged_stats['coverage_percentage'] = (
                merged_stats['covered_lines'] / merged_stats['total_lines'] * 100
            )
        
        self.merged_coverage = merged_stats
        return merged_stats
    
    def analyze_coverage_progression(self):
        """分析覆盖率增长趋势"""
        print("📈 分析覆盖率增长趋势...")
        
        progression = []
        cumulative_covered_lines = set()
        cumulative_total_lines = set()
        
        for i, snapshot in enumerate(self.coverage_history):
            coverage_data = snapshot.get('coverage_data', {})
            file_coverage = coverage_data.get('file_coverage', {})
            
            # 累计已覆盖的行
            session_covered = set()
            session_total = set()
            
            for file_name, file_data in file_coverage.items():
                line_coverage = file_data.get('line_coverage', {})
                
                for line_num, exec_count in line_coverage.items():
                    line_id = f"{file_name}:{line_num}"
                    session_total.add(line_id)
                    cumulative_total_lines.add(line_id)
                    
                    if exec_count > 0:
                        session_covered.add(line_id)
                        cumulative_covered_lines.add(line_id)
            
            # 计算累计覆盖率
            cumulative_coverage = (len(cumulative_covered_lines) / len(cumulative_total_lines) * 100) if cumulative_total_lines else 0
            
            # 计算本次新增覆盖
            if i == 0:
                new_covered = len(session_covered)
            else:
                prev_covered = set()
                for j in range(i):
                    prev_snapshot = self.coverage_history[j]
                    prev_coverage_data = prev_snapshot.get('coverage_data', {})
                    prev_file_coverage = prev_coverage_data.get('file_coverage', {})
                    
                    for file_name, file_data in prev_file_coverage.items():
                        line_coverage = file_data.get('line_coverage', {})
                        for line_num, exec_count in line_coverage.items():
                            if exec_count > 0:
                                prev_covered.add(f"{file_name}:{line_num}")
                
                new_covered = len(cumulative_covered_lines - prev_covered)
            
            progression.append({
                'test_session': snapshot['test_name'],
                'timestamp': snapshot['timestamp'],
                'session_lines_covered': len(session_covered),
                'session_total_lines': len(session_total),
                'cumulative_lines_covered': len(cumulative_covered_lines),
                'cumulative_total_lines': len(cumulative_total_lines),
                'cumulative_coverage_percentage': cumulative_coverage,
                'new_lines_covered': new_covered
            })
        
        return progression
    
    def generate_incremental_report(self):
        """生成增量覆盖率报告"""
        print("📋 生成增量覆盖率分析报告...")
        
        # 合并覆盖率数据
        merged_stats = self.merge_coverage_data()
        
        # 分析增长趋势
        progression = self.analyze_coverage_progression()
        
        # 生成报告
        report = {
            'analysis_timestamp': datetime.now().isoformat(),
            'test_sessions_count': len(self.coverage_history),
            'merged_coverage_stats': merged_stats,
            'coverage_progression': progression,
            'recommendations': self.generate_recommendations(merged_stats)
        }
        
        # 保存报告
        with open('incremental_coverage_analysis.json', 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        return report
    
    def generate_recommendations(self, merged_stats):
        """生成测试建议"""
        recommendations = []
        
        # 按未覆盖行数排序文件
        uncovered_files = sorted(
            merged_stats['uncovered_summary'],
            key=lambda x: x['uncovered_count'],
            reverse=True
        )
        
        if uncovered_files:
            top_files = uncovered_files[:5]
            recommendations.append({
                'priority': 'HIGH',
                'category': 'TARGET_FILES',
                'description': f"重点关注以下 {len(top_files)} 个文件，它们有最多的未覆盖代码行",
                'files': [f['file'] for f in top_files]
            })
        
        # 整体覆盖率建议
        overall_coverage = merged_stats['coverage_percentage']
        if overall_coverage < 50:
            recommendations.append({
                'priority': 'HIGH',
                'category': 'OVERALL_COVERAGE',
                'description': f"整体覆盖率只有 {overall_coverage:.1f}%，需要大幅增加测试用例"
            })
        elif overall_coverage < 80:
            recommendations.append({
                'priority': 'MEDIUM',
                'category': 'OVERALL_COVERAGE',
                'description': f"覆盖率 {overall_coverage:.1f}% 还有提升空间，建议增加边界测试"
            })
        else:
            recommendations.append({
                'priority': 'LOW',
                'category': 'OVERALL_COVERAGE',
                'description': f"覆盖率 {overall_coverage:.1f}% 已经很好，可以关注代码质量"
            })
        
        return recommendations
    
    def print_incremental_summary(self, report):
        """打印增量分析摘要"""
        print("\n" + "="*70)
        print("📊 INCREMENTAL COVERAGE ANALYSIS SUMMARY")
        print("="*70)
        
        merged_stats = report['merged_coverage_stats']
        progression = report['coverage_progression']
        
        print(f"\n🔍 测试会话总数: {report['test_sessions_count']}")
        print(f"📈 最终覆盖率: {merged_stats['coverage_percentage']:.2f}%")
        print(f"📊 总代码行数: {merged_stats['total_lines']:,}")
        print(f"✅ 已覆盖行数: {merged_stats['covered_lines']:,}")
        print(f"❌ 未覆盖行数: {merged_stats['total_lines'] - merged_stats['covered_lines']:,}")
        
        print(f"\n📈 覆盖率增长趋势:")
        for i, step in enumerate(progression):
            print(f"  {i+1:2d}. {step['test_session']}: "
                  f"{step['cumulative_coverage_percentage']:.1f}% "
                  f"(+{step['new_lines_covered']} 新覆盖行)")
        
        print(f"\n🎯 未覆盖文件 Top 5:")
        uncovered_files = sorted(
            merged_stats['uncovered_summary'],
            key=lambda x: x['uncovered_count'],
            reverse=True
        )
        
        for i, file_info in enumerate(uncovered_files[:5], 1):
            print(f"  {i:2d}. {file_info['file']}: "
                  f"{file_info['uncovered_count']} 行未覆盖 "
                  f"({file_info['coverage_percentage']:.1f}% 覆盖率)")
        
        print(f"\n💡 改进建议:")
        for i, rec in enumerate(report['recommendations'], 1):
            print(f"  {i}. 【{rec['priority']}】{rec['description']}")
    
    def run_incremental_analysis(self, test_sessions):
        """运行增量覆盖率分析"""
        print("🚀 启动增量覆盖率分析")
        print("="*70)
        
        print("📝 测试会话计划:")
        for i, session in enumerate(test_sessions, 1):
            print(f"  {i}. {session}")
        
        # 如果传入的是测试会话名称列表，提示用户运行测试
        if isinstance(test_sessions[0], str):
            print("\n⚠️  请按以下步骤运行增量分析:")
            print("1. 运行第一个测试用例")
            print("2. 调用 save_current_coverage_snapshot('test1')")
            print("3. 运行第二个测试用例")
            print("4. 调用 save_current_coverage_snapshot('test2')")
            print("5. 继续添加更多测试...")
            print("6. 最后调用 generate_incremental_report()")
            return None
        
        # 如果已经有快照数据，直接分析
        if self.coverage_history:
            report = self.generate_incremental_report()
            self.print_incremental_summary(report)
            
            print(f"\n✅ 增量分析完成!")
            print(f"📄 详细报告已保存: incremental_coverage_analysis.json")
            
            return report
        else:
            print("❌ 没有找到覆盖率快照数据")
            return None

if __name__ == "__main__":
    analyzer = IncrementalCoverageAnalyzer()
    
    # 示例用法
    test_sessions = [
        "basic_arithmetic_tests",
        "memory_management_tests", 
        "error_handling_tests",
        "edge_case_tests"
    ]
    
    analyzer.run_incremental_analysis(test_sessions)
