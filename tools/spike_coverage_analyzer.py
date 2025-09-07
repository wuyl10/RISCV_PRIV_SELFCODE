#!/usr/bin/env python3
"""
Spike 覆盖率分析器 - 专门用于分析 hyp_test AI 测试用例的覆盖率
使用 spike 的日志输出进行覆盖率分析和迭代优化
"""

import os
import sys
import subprocess
import json
import re
import time
from collections import defaultdict, Counter
from pathlib import Path

class SpikeCoverageAnalyzer:
    def __init__(self, elf_path, source_dir):
        self.elf_path = elf_path
        self.source_dir = source_dir
        self.spike_path = "/nfs/home/wuyuanlong/riscv/bin/spike"
        self.pk_path = "/nfs/home/wuyuanlong/riscv/riscv64-unknown-elf/bin/pk"
        
        # 覆盖率数据
        self.executed_instructions = set()
        self.executed_addresses = set()
        self.function_coverage = defaultdict(int)
        self.ai_test_coverage = defaultdict(dict)
        
        # AI 测试文件
        self.ai_test_files = [
            "ai_advanced_privilege_tests.c",
            "ai_error_condition_tests.c", 
            "ai_privileged_instruction_tests.c",
            "ai_privileged_combinations.c",
            "ai_generated_tests.c"
        ]

    def disassemble_elf(self):
        """反汇编 ELF 文件获取指令地址映射"""
        print("📋 反汇编 ELF 文件...")
        
        cmd = ["riscv64-unknown-elf-objdump", "-d", self.elf_path]
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"❌ 反汇编失败: {result.stderr}")
            return {}
            
        # 解析反汇编输出
        addr_to_func = {}
        current_func = None
        
        for line in result.stdout.split('\n'):
            # 函数标签
            if '<' in line and '>:' in line:
                match = re.search(r'<(.+)>:', line)
                if match:
                    current_func = match.group(1)
            
            # 指令地址
            match = re.match(r'\s*([0-9a-f]+):\s+([0-9a-f]+)\s+(.+)', line)
            if match and current_func:
                addr = int(match.group(1), 16)
                addr_to_func[addr] = current_func
                
        return addr_to_func

    def run_spike_with_trace(self):
        """运行 spike 并收集执行跟踪"""
        print("🚀 运行 spike 进行执行跟踪...")
        
        # 使用 spike 的日志功能
        cmd = [
            self.spike_path,
            "--log-commits",
            "--log-cache-miss", 
            "--isa=rv64imacfd_zicsr_zicbom",
            "-m0x80000000:0x10000000",
            self.elf_path
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            return result.stdout, result.stderr
        except subprocess.TimeoutExpired:
            print("⏰ Spike 执行超时")
            return "", ""
        except Exception as e:
            print(f"❌ Spike 执行失败: {e}")
            return "", ""

    def parse_spike_trace(self, trace_output):
        """解析 spike 跟踪输出"""
        print("📊 解析执行跟踪...")
        
        executed_pcs = set()
        instruction_count = 0
        
        for line in trace_output.split('\n'):
            line = line.strip()
            
            # 解析指令执行记录
            # spike 日志格式通常是: core   0: 0x0000000080000000 (0x00000297) auipc   t0, 0x0
            match = re.search(r'core\s+\d+:\s+0x([0-9a-f]+)\s+\([0-9a-fx]+\)', line)
            if match:
                pc = int(match.group(1), 16)
                executed_pcs.add(pc)
                instruction_count += 1
                
        self.executed_addresses = executed_pcs
        print(f"✅ 解析完成: 执行了 {instruction_count} 条指令，涉及 {len(executed_pcs)} 个不同地址")
        
        return executed_pcs, instruction_count

    def analyze_ai_function_coverage(self, addr_to_func):
        """分析AI测试函数的覆盖率"""
        print("🤖 分析 AI 测试函数覆盖率...")
        
        ai_functions = defaultdict(set)
        
        # 识别AI测试相关函数
        for addr, func_name in addr_to_func.items():
            if addr in self.executed_addresses:
                # 检查是否是AI测试函数
                for test_file in self.ai_test_files:
                    test_prefix = test_file.replace('.c', '').replace('ai_', '')
                    if test_prefix in func_name.lower() or 'ai_' in func_name.lower():
                        ai_functions[test_file].add(func_name)
                        self.function_coverage[func_name] += 1
        
        return ai_functions

    def get_source_function_mapping(self):
        """获取源代码函数映射"""
        print("📂 分析源代码函数...")
        
        source_functions = defaultdict(list)
        
        for test_file in self.ai_test_files:
            file_path = os.path.join(self.source_dir, test_file)
            if os.path.exists(file_path):
                with open(file_path, 'r') as f:
                    content = f.read()
                    
                # 简单的函数识别
                functions = re.findall(r'void\s+(\w+)\s*\(', content)
                functions.extend(re.findall(r'int\s+(\w+)\s*\(', content))
                
                source_functions[test_file] = functions
                
        return source_functions

    def generate_coverage_report(self, ai_functions, source_functions, executed_pcs, instruction_count):
        """生成覆盖率报告"""
        print("📈 生成覆盖率报告...")
        
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        report_file = f"/nfs/home/wuyuanlong/priv_selfcode/tools/spike_ai_coverage_report_{timestamp}.json"
        
        report = {
            "timestamp": timestamp,
            "elf_file": self.elf_path,
            "execution_summary": {
                "total_instructions_executed": instruction_count,
                "unique_addresses_executed": len(executed_pcs),
                "execution_range": {
                    "min_address": hex(min(executed_pcs)) if executed_pcs else "0x0",
                    "max_address": hex(max(executed_pcs)) if executed_pcs else "0x0"
                }
            },
            "ai_test_coverage": {},
            "uncovered_functions": {},
            "coverage_recommendations": []
        }
        
        # 分析每个AI测试文件的覆盖率
        for test_file in self.ai_test_files:
            executed_functions = ai_functions.get(test_file, set())
            source_functions_list = source_functions.get(test_file, [])
            
            covered_count = len(executed_functions)
            total_count = len(source_functions_list)
            coverage_percentage = (covered_count / total_count * 100) if total_count > 0 else 0
            
            uncovered = set(source_functions_list) - executed_functions
            
            report["ai_test_coverage"][test_file] = {
                "total_functions": total_count,
                "covered_functions": covered_count,
                "coverage_percentage": round(coverage_percentage, 2),
                "executed_functions": list(executed_functions),
                "uncovered_functions": list(uncovered)
            }
            
            if uncovered:
                report["uncovered_functions"][test_file] = list(uncovered)
        
        # 生成优化建议
        report["coverage_recommendations"] = self.generate_optimization_recommendations(report)
        
        # 保存报告
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
            
        print(f"✅ 覆盖率报告已保存: {report_file}")
        
        # 打印摘要
        self.print_coverage_summary(report)
        
        return report_file

    def generate_optimization_recommendations(self, report):
        """生成覆盖率优化建议"""
        recommendations = []
        
        for test_file, coverage_data in report["ai_test_coverage"].items():
            coverage_pct = coverage_data["coverage_percentage"]
            uncovered = coverage_data["uncovered_functions"]
            
            if coverage_pct < 50:
                recommendations.append({
                    "priority": "HIGH",
                    "file": test_file,
                    "issue": f"覆盖率过低 ({coverage_pct}%)",
                    "suggestion": "检查测试用例是否正确调用了所有测试函数"
                })
            elif coverage_pct < 80:
                recommendations.append({
                    "priority": "MEDIUM", 
                    "file": test_file,
                    "issue": f"覆盖率需要提升 ({coverage_pct}%)",
                    "suggestion": f"重点关注未覆盖函数: {', '.join(uncovered[:3])}"
                })
            
            if len(uncovered) > 5:
                recommendations.append({
                    "priority": "MEDIUM",
                    "file": test_file,
                    "issue": f"未覆盖函数过多 ({len(uncovered)}个)",
                    "suggestion": "考虑添加更多测试用例或检查函数调用链"
                })
        
        return recommendations

    def print_coverage_summary(self, report):
        """打印覆盖率摘要"""
        print("\n" + "="*60)
        print("🎯 AI测试用例覆盖率分析摘要")
        print("="*60)
        
        total_functions = 0
        total_covered = 0
        
        for test_file, data in report["ai_test_coverage"].items():
            total_functions += data["total_functions"]
            total_covered += data["covered_functions"]
            
            print(f"\n📋 {test_file}")
            print(f"   函数总数: {data['total_functions']}")
            print(f"   已覆盖:   {data['covered_functions']}")
            print(f"   覆盖率:   {data['coverage_percentage']}%")
            
            if data["uncovered_functions"]:
                print(f"   未覆盖:   {', '.join(data['uncovered_functions'][:3])}")
                if len(data["uncovered_functions"]) > 3:
                    print(f"            ...还有 {len(data['uncovered_functions'])-3} 个")
        
        overall_coverage = (total_covered / total_functions * 100) if total_functions > 0 else 0
        print(f"\n🎯 整体覆盖率: {total_covered}/{total_functions} ({overall_coverage:.1f}%)")
        
        print(f"\n📊 执行统计:")
        print(f"   指令执行数: {report['execution_summary']['total_instructions_executed']}")
        print(f"   地址覆盖数: {report['execution_summary']['unique_addresses_executed']}")
        
        if report["coverage_recommendations"]:
            print(f"\n💡 优化建议:")
            for rec in report["coverage_recommendations"][:3]:
                print(f"   [{rec['priority']}] {rec['file']}: {rec['suggestion']}")

    def run_analysis(self):
        """运行完整的覆盖率分析"""
        print("🔍 开始 Spike AI 测试用例覆盖率分析...")
        
        # 1. 反汇编ELF
        addr_to_func = self.disassemble_elf()
        
        # 2. 运行spike跟踪
        trace_stdout, trace_stderr = self.run_spike_with_trace()
        
        if not trace_stdout and not trace_stderr:
            print("❌ 无法获取执行跟踪")
            return None
            
        # 3. 解析跟踪结果  
        executed_pcs, instruction_count = self.parse_spike_trace(trace_stdout + trace_stderr)
        
        # 4. 分析AI函数覆盖率
        ai_functions = self.analyze_ai_function_coverage(addr_to_func)
        
        # 5. 获取源代码函数映射
        source_functions = self.get_source_function_mapping()
        
        # 6. 生成报告
        report_file = self.generate_coverage_report(ai_functions, source_functions, executed_pcs, instruction_count)
        
        return report_file

def main():
    if len(sys.argv) < 2:
        print("使用方法: python3 spike_coverage_analyzer.py <elf_file> [source_dir]")
        sys.exit(1)
    
    elf_file = sys.argv[1]
    source_dir = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(elf_file)
    
    if not os.path.exists(elf_file):
        print(f"❌ ELF文件不存在: {elf_file}")
        sys.exit(1)
    
    analyzer = SpikeCoverageAnalyzer(elf_file, source_dir)
    report_file = analyzer.run_analysis()
    
    if report_file:
        print(f"\n✅ 分析完成! 报告文件: {report_file}")
    else:
        print("❌ 分析失败")
        sys.exit(1)

if __name__ == "__main__":
    main()
