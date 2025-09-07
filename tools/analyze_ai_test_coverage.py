#!/usr/bin/env python3
"""
分析AI生成的测试用例覆盖率
Analyze coverage of AI-generated test cases
"""

import os
import sys
import subprocess
import json
import re
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

class AITestCoverageAnalyzer:
    def __init__(self, framework_dir="/nfs/home/wuyuanlong/priv_selfcode/tools/hyp_test_framework"):
        self.framework_dir = Path(framework_dir)
        self.build_dir = self.framework_dir / "build" / "spike"
        self.spike_path = "/nfs/share/opt/riscv-isa-sim/bin/spike"
        self.results = {}
        
    def find_ai_tests(self):
        """查找所有AI生成的测试用例"""
        ai_tests = []
        
        # 查找ELF文件
        pattern = re.compile(r'^ai_.*\.elf$')
        for file in self.build_dir.iterdir():
            if pattern.match(file.name):
                ai_tests.append(file)
                
        return sorted(ai_tests)
    
    def analyze_test_content(self, test_path):
        """分析测试内容和特征"""
        try:
            # 查找对应的源文件
            source_file = self.framework_dir / f"{test_path.stem}.c"
            if not source_file.exists():
                return {"error": "源文件不存在"}
                
            with open(source_file, 'r') as f:
                content = f.read()
                
            analysis = {
                "source_lines": len(content.splitlines()),
                "has_csr_operations": "csr" in content.lower(),
                "has_privilege_ops": any(kw in content.lower() for kw in ["mret", "sret", "privilege", "trap"]),
                "has_memory_ops": any(kw in content.lower() for kw in ["load", "store", "memory", "page"]),
                "has_interrupts": "interrupt" in content.lower(),
                "has_exceptions": "exception" in content.lower(),
                "test_functions": len(re.findall(r'void\s+test_\w+', content)),
                "complexity_score": self._calculate_complexity(content)
            }
            
            return analysis
            
        except Exception as e:
            return {"error": str(e)}
    
    def _calculate_complexity(self, content):
        """计算测试复杂度评分"""
        score = 0
        
        # 基础分数：代码行数
        lines = len([line for line in content.splitlines() if line.strip() and not line.strip().startswith('//')])
        score += min(lines / 10, 10)  # 最高10分
        
        # 特权指令复杂度
        privilege_keywords = ["mret", "sret", "wfi", "sfence", "hfence"]
        score += sum(2 for kw in privilege_keywords if kw in content) 
        
        # CSR操作复杂度
        csr_ops = len(re.findall(r'csr\w+', content, re.IGNORECASE))
        score += min(csr_ops, 15)
        
        # 控制流复杂度
        control_flow = len(re.findall(r'\b(if|for|while|switch)\b', content))
        score += control_flow * 0.5
        
        return min(score, 50)  # 最高50分
    
    def run_spike_with_coverage(self, test_elf):
        """使用Spike运行测试并收集覆盖信息"""
        try:
            # 使用我们的覆盖率收集工具
            cmd = [
                self.spike_path,
                "--isa=rv64gc",
                "--log-commits",
                str(test_elf)
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            # 分析输出中的执行信息
            execution_info = self._analyze_spike_output(result.stdout, result.stderr)
            
            return {
                "return_code": result.returncode,
                "success": result.returncode == 0,
                "execution_info": execution_info,
                "stdout_lines": len(result.stdout.splitlines()),
                "stderr_lines": len(result.stderr.splitlines())
            }
            
        except subprocess.TimeoutExpired:
            return {"error": "执行超时"}
        except Exception as e:
            return {"error": str(e)}
    
    def _analyze_spike_output(self, stdout, stderr):
        """分析Spike输出信息"""
        info = {
            "instructions_executed": 0,
            "privilege_changes": 0,
            "csr_accesses": 0,
            "memory_accesses": 0,
            "branches_taken": 0,
            "exceptions_triggered": 0
        }
        
        # 分析指令执行
        commit_lines = [line for line in stdout.splitlines() if "core   0: 0x" in line]
        info["instructions_executed"] = len(commit_lines)
        
        # 分析特权级变化
        info["privilege_changes"] = len([line for line in commit_lines if any(inst in line for inst in ["mret", "sret", "trap"])])
        
        # 分析CSR访问
        info["csr_accesses"] = len([line for line in commit_lines if "csr" in line.lower()])
        
        # 分析内存访问
        memory_patterns = ["ld", "st", "load", "store"]
        info["memory_accesses"] = len([line for line in commit_lines if any(pat in line.lower() for pat in memory_patterns)])
        
        # 分析分支
        branch_patterns = ["beq", "bne", "blt", "bge", "bltu", "bgeu", "jal", "jalr"]
        info["branches_taken"] = len([line for line in commit_lines if any(pat in line.lower() for pat in branch_patterns)])
        
        # 分析异常
        if "exception" in stderr.lower() or "trap" in stderr.lower():
            info["exceptions_triggered"] = stderr.lower().count("exception") + stderr.lower().count("trap")
        
        return info
    
    def calculate_coverage_metrics(self, test_name, content_analysis, execution_info):
        """计算覆盖率相关指标"""
        metrics = {
            "functional_coverage": 0,
            "instruction_diversity": 0,
            "privilege_coverage": 0,
            "exception_coverage": 0,
            "overall_score": 0
        }
        
        # 功能覆盖率（基于执行的指令数量）
        if execution_info.get("success", False):
            inst_count = execution_info.get("execution_info", {}).get("instructions_executed", 0)
            metrics["functional_coverage"] = min(inst_count / 1000 * 100, 100)  # 假设1000条指令为满分
        
        # 指令多样性（基于不同类型的操作）
        diversity_score = 0
        exec_info = execution_info.get("execution_info", {})
        if exec_info.get("csr_accesses", 0) > 0:
            diversity_score += 20
        if exec_info.get("memory_accesses", 0) > 0:
            diversity_score += 20
        if exec_info.get("branches_taken", 0) > 0:
            diversity_score += 20
        if exec_info.get("privilege_changes", 0) > 0:
            diversity_score += 20
        if exec_info.get("exceptions_triggered", 0) > 0:
            diversity_score += 20
        metrics["instruction_diversity"] = diversity_score
        
        # 特权覆盖率
        if content_analysis.get("has_privilege_ops", False):
            priv_changes = exec_info.get("privilege_changes", 0)
            metrics["privilege_coverage"] = min(priv_changes * 25, 100)
        
        # 异常覆盖率
        if content_analysis.get("has_exceptions", False):
            exceptions = exec_info.get("exceptions_triggered", 0)
            metrics["exception_coverage"] = min(exceptions * 50, 100)
        
        # 总体评分
        weights = [0.3, 0.25, 0.25, 0.2]  # 各指标权重
        scores = [
            metrics["functional_coverage"],
            metrics["instruction_diversity"], 
            metrics["privilege_coverage"],
            metrics["exception_coverage"]
        ]
        metrics["overall_score"] = sum(w * s for w, s in zip(weights, scores))
        
        return metrics
    
    def analyze_all_ai_tests(self):
        """分析所有AI生成的测试用例"""
        ai_tests = self.find_ai_tests()
        
        print(f"🔍 发现 {len(ai_tests)} 个AI生成的测试用例")
        print("=" * 80)
        
        for test_path in ai_tests:
            print(f"\n📊 分析测试: {test_path.name}")
            print("-" * 60)
            
            # 分析测试内容
            content_analysis = self.analyze_test_content(test_path)
            
            # 运行测试并收集覆盖信息
            execution_info = self.run_spike_with_coverage(test_path)
            
            # 计算覆盖率指标
            coverage_metrics = self.calculate_coverage_metrics(
                test_path.stem, content_analysis, execution_info
            )
            
            # 保存结果
            self.results[test_path.stem] = {
                "content_analysis": content_analysis,
                "execution_info": execution_info,
                "coverage_metrics": coverage_metrics
            }
            
            # 显示结果
            self._print_test_results(test_path.stem, content_analysis, execution_info, coverage_metrics)
    
    def _print_test_results(self, test_name, content, execution, metrics):
        """打印测试结果"""
        print(f"🧬 测试内容分析:")
        if "error" not in content:
            print(f"  📝 源代码行数: {content['source_lines']}")
            print(f"  🔧 测试函数数量: {content['test_functions']}")
            print(f"  📊 复杂度评分: {content['complexity_score']:.1f}/50")
            print(f"  ✅ CSR操作: {'是' if content['has_csr_operations'] else '否'}")
            print(f"  🔐 特权操作: {'是' if content['has_privilege_ops'] else '否'}")
            print(f"  💾 内存操作: {'是' if content['has_memory_ops'] else '否'}")
        else:
            print(f"  ❌ 分析错误: {content['error']}")
        
        print(f"\n🚀 执行分析:")
        if execution.get("success", False):
            exec_info = execution.get("execution_info", {})
            print(f"  ✅ 执行成功")
            print(f"  📊 执行指令数: {exec_info.get('instructions_executed', 0)}")
            print(f"  🔄 特权级变化: {exec_info.get('privilege_changes', 0)}")
            print(f"  🎯 CSR访问: {exec_info.get('csr_accesses', 0)}")
            print(f"  💾 内存访问: {exec_info.get('memory_accesses', 0)}")
            print(f"  🌿 分支跳转: {exec_info.get('branches_taken', 0)}")
            print(f"  ⚠️  异常触发: {exec_info.get('exceptions_triggered', 0)}")
        else:
            print(f"  ❌ 执行失败: {execution.get('error', '未知错误')}")
        
        print(f"\n📈 覆盖率指标:")
        print(f"  🎯 功能覆盖率: {metrics['functional_coverage']:.1f}%")
        print(f"  🔀 指令多样性: {metrics['instruction_diversity']:.1f}%") 
        print(f"  🔐 特权覆盖率: {metrics['privilege_coverage']:.1f}%")
        print(f"  ⚠️  异常覆盖率: {metrics['exception_coverage']:.1f}%")
        print(f"  🏆 总体评分: {metrics['overall_score']:.1f}/100")
    
    def generate_summary_report(self):
        """生成汇总报告"""
        if not self.results:
            print("❌ 没有测试结果可用于生成报告")
            return
        
        print("\n" + "=" * 80)
        print("📊 AI生成测试用例覆盖率汇总报告")
        print("=" * 80)
        
        # 统计信息
        total_tests = len(self.results)
        successful_tests = sum(1 for r in self.results.values() if r["execution_info"].get("success", False))
        
        print(f"📈 总体统计:")
        print(f"  📝 测试用例总数: {total_tests}")
        print(f"  ✅ 成功执行: {successful_tests}")
        print(f"  ❌ 执行失败: {total_tests - successful_tests}")
        print(f"  🎯 成功率: {successful_tests/total_tests*100:.1f}%")
        
        # 覆盖率统计
        if successful_tests > 0:
            successful_results = [r for r in self.results.values() if r["execution_info"].get("success", False)]
            
            avg_functional = np.mean([r["coverage_metrics"]["functional_coverage"] for r in successful_results])
            avg_diversity = np.mean([r["coverage_metrics"]["instruction_diversity"] for r in successful_results])
            avg_privilege = np.mean([r["coverage_metrics"]["privilege_coverage"] for r in successful_results])
            avg_exception = np.mean([r["coverage_metrics"]["exception_coverage"] for r in successful_results])
            avg_overall = np.mean([r["coverage_metrics"]["overall_score"] for r in successful_results])
            
            print(f"\n📊 平均覆盖率:")
            print(f"  🎯 功能覆盖率: {avg_functional:.1f}%")
            print(f"  🔀 指令多样性: {avg_diversity:.1f}%")
            print(f"  🔐 特权覆盖率: {avg_privilege:.1f}%")
            print(f"  ⚠️  异常覆盖率: {avg_exception:.1f}%")
            print(f"  🏆 总体评分: {avg_overall:.1f}/100")
            
            # 找出最佳和最差测试
            best_test = max(successful_results, key=lambda x: x["coverage_metrics"]["overall_score"])
            worst_test = min(successful_results, key=lambda x: x["coverage_metrics"]["overall_score"])
            
            best_name = next(name for name, result in self.results.items() if result == best_test)
            worst_name = next(name for name, result in self.results.items() if result == worst_test)
            
            print(f"\n🏆 最佳测试: {best_name} (评分: {best_test['coverage_metrics']['overall_score']:.1f})")
            print(f"📉 待改进测试: {worst_name} (评分: {worst_test['coverage_metrics']['overall_score']:.1f})")
        
        # 保存详细结果
        output_file = "ai_test_coverage_analysis.json"
        with open(output_file, 'w') as f:
            json.dump(self.results, f, indent=2)
        print(f"\n💾 详细结果已保存到: {output_file}")
    
    def plot_coverage_comparison(self):
        """绘制覆盖率对比图"""
        if not self.results:
            return
            
        successful_results = [(name, result) for name, result in self.results.items() 
                            if result["execution_info"].get("success", False)]
        
        if len(successful_results) < 2:
            print("⚠️ 成功的测试用例不足，无法生成对比图")
            return
        
        names = [name.replace("ai_", "").replace("_", "\n") for name, _ in successful_results]
        functional = [result["coverage_metrics"]["functional_coverage"] for _, result in successful_results]
        diversity = [result["coverage_metrics"]["instruction_diversity"] for _, result in successful_results]
        privilege = [result["coverage_metrics"]["privilege_coverage"] for _, result in successful_results]
        exception = [result["coverage_metrics"]["exception_coverage"] for _, result in successful_results]
        
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))
        fig.suptitle('AI生成测试用例覆盖率分析', fontsize=16, fontweight='bold')
        
        # 功能覆盖率
        ax1.bar(names, functional, color='skyblue', alpha=0.7)
        ax1.set_title('功能覆盖率')
        ax1.set_ylabel('覆盖率 (%)')
        ax1.tick_params(axis='x', rotation=45)
        
        # 指令多样性
        ax2.bar(names, diversity, color='lightgreen', alpha=0.7)
        ax2.set_title('指令多样性')
        ax2.set_ylabel('多样性 (%)')
        ax2.tick_params(axis='x', rotation=45)
        
        # 特权覆盖率
        ax3.bar(names, privilege, color='orange', alpha=0.7)
        ax3.set_title('特权操作覆盖率')
        ax3.set_ylabel('覆盖率 (%)')
        ax3.tick_params(axis='x', rotation=45)
        
        # 异常覆盖率
        ax4.bar(names, exception, color='lightcoral', alpha=0.7)
        ax4.set_title('异常处理覆盖率')
        ax4.set_ylabel('覆盖率 (%)')
        ax4.tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        plt.savefig('ai_test_coverage_comparison.png', dpi=300, bbox_inches='tight')
        plt.show()
        print("📊 覆盖率对比图已保存为: ai_test_coverage_comparison.png")

def main():
    analyzer = AITestCoverageAnalyzer()
    
    print("🎯 AI生成测试用例覆盖率分析工具")
    print("=" * 80)
    
    try:
        # 分析所有AI测试
        analyzer.analyze_all_ai_tests()
        
        # 生成汇总报告
        analyzer.generate_summary_report()
        
        # 生成对比图
        analyzer.plot_coverage_comparison()
        
    except Exception as e:
        print(f"❌ 分析过程中发生错误: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
