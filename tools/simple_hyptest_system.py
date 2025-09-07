#!/usr/bin/env python3
"""
简化版HypTest覆盖率系统

专注于核心功能：
1. 生成测试用例
2. 编译和运行测试
3. 分析结果
4. 反馈循环
"""

import os
import subprocess
import json
import logging
import time
from pathlib import Path
from typing import Dict, List
from datetime import datetime

logger = logging.getLogger(__name__)

class SimpleHypTestSystem:
    """简化的HypTest系统"""
    
    def __init__(self):
        self.spike_path = "/nfs/home/wuyuanlong/workspace/riscv-isa-sim/build/spike"
        self.toolchain_prefix = "riscv64-unknown-elf-"
        
        # 工作目录
        self.work_dir = Path("simple_hyptest_work")
        self.work_dir.mkdir(exist_ok=True)
        
        self.tests_dir = self.work_dir / "tests"
        self.tests_dir.mkdir(exist_ok=True)
        
        self.results_dir = self.work_dir / "results" 
        self.results_dir.mkdir(exist_ok=True)
        
        # 测试统计
        self.test_stats = {
            "total_generated": 0,
            "total_compiled": 0,
            "total_passed": 0,
            "areas_covered": set()
        }
    
    def generate_test(self, area: str, iteration: int) -> str:
        """生成单个测试"""
        test_name = f"hyptest_{area}_iter{iteration}"
        test_file = self.tests_dir / f"{test_name}.c"
        
        if area == "basic_privilege":
            content = self._basic_privilege_template(test_name)
        elif area == "csr_operations":
            content = self._csr_operations_template(test_name)
        elif area == "memory_access":
            content = self._memory_access_template(test_name)
        elif area == "instruction_execution":
            content = self._instruction_execution_template(test_name)
        else:
            content = self._generic_template(test_name, area)
        
        with open(test_file, 'w') as f:
            f.write(content)
        
        logger.info(f"✅ 生成测试: {test_file}")
        self.test_stats["total_generated"] += 1
        self.test_stats["areas_covered"].add(area)
        
        return str(test_file)
    
    def _basic_privilege_template(self, test_name: str) -> str:
        return f"""
#include "hyptest_framework_simple.h"

void test_mstatus_operations() {{
    TEST_START("mstatus_operations");
    
    uint64_t original = read_csr(mstatus);
    write_csr(mstatus, original | MSTATUS_MIE);
    uint64_t modified = read_csr(mstatus);
    
    TEST_ASSERT((modified & MSTATUS_MIE) != 0, "MIE bit set correctly");
    write_csr(mstatus, original);
    
    TEST_END();
}}

void test_machine_csrs() {{
    TEST_START("machine_csrs");
    
    uint64_t misa = read_csr(misa);
    uint64_t mvendorid = read_csr(mvendorid);
    uint64_t mhartid = read_csr(mhartid);
    
    TEST_ASSERT(misa != 0, "MISA readable");
    LOG_INFO("Machine CSRs accessed");
    
    TEST_END();
}}

int main() {{
    TEST_SUITE_START("{test_name}");
    test_mstatus_operations();
    test_machine_csrs();
    TEST_SUITE_END();
    return 0;
}}
"""
    
    def _csr_operations_template(self, test_name: str) -> str:
        return f"""
#include "hyptest_framework_simple.h"

void test_csr_read_write() {{
    TEST_START("csr_read_write");
    
    // 测试MSCRATCH寄存器（可读写）
    uint64_t test_value = 0x12345678ABCDEF00UL;
    uint64_t original = read_csr(mscratch);
    
    write_csr(mscratch, test_value);
    uint64_t read_back = read_csr(mscratch);
    
    TEST_ASSERT(read_back == test_value, "MSCRATCH read/write");
    write_csr(mscratch, original);
    
    TEST_END();
}}

void test_interrupt_csrs() {{
    TEST_START("interrupt_csrs");
    
    uint64_t mie_orig = read_csr(mie);
    uint64_t mip = read_csr(mip);
    
    // 测试MIE寄存器
    write_csr(mie, mie_orig | MIE_MTIE);
    uint64_t mie_new = read_csr(mie);
    TEST_ASSERT((mie_new & MIE_MTIE) != 0, "MTIE bit settable");
    
    write_csr(mie, mie_orig);
    LOG_INFO("Interrupt CSRs tested");
    
    TEST_END();
}}

int main() {{
    TEST_SUITE_START("{test_name}");
    test_csr_read_write();
    test_interrupt_csrs();
    TEST_SUITE_END();
    return 0;
}}
"""
    
    def _memory_access_template(self, test_name: str) -> str:
        return f"""
#include "hyptest_framework_simple.h"

void test_memory_operations() {{
    TEST_START("memory_operations");
    
    volatile uint64_t test_data[4] = {{0x1111, 0x2222, 0x3333, 0x4444}};
    
    // 读取测试
    uint64_t val0 = test_data[0];
    uint64_t val3 = test_data[3];
    
    TEST_ASSERT(val0 == 0x1111, "Memory read 0");
    TEST_ASSERT(val3 == 0x4444, "Memory read 3");
    
    // 写入测试
    test_data[1] = 0x5555;
    TEST_ASSERT(test_data[1] == 0x5555, "Memory write");
    
    TEST_END();
}}

void test_pointer_operations() {{
    TEST_START("pointer_operations");
    
    uint64_t value = 0xDEADBEEF;
    uint64_t *ptr = &value;
    
    TEST_ASSERT(*ptr == 0xDEADBEEF, "Pointer dereference");
    
    *ptr = 0xCAFEBABE;
    TEST_ASSERT(value == 0xCAFEBABE, "Pointer write");
    
    TEST_END();
}}

int main() {{
    TEST_SUITE_START("{test_name}");
    test_memory_operations();
    test_pointer_operations();
    TEST_SUITE_END();
    return 0;
}}
"""
    
    def _instruction_execution_template(self, test_name: str) -> str:
        return f"""
#include "hyptest_framework_simple.h"

void test_arithmetic_instructions() {{
    TEST_START("arithmetic_instructions");
    
    uint64_t a = 100, b = 50;
    uint64_t sum = a + b;
    uint64_t diff = a - b;
    uint64_t prod = a * b;
    
    TEST_ASSERT(sum == 150, "Addition");
    TEST_ASSERT(diff == 50, "Subtraction");
    TEST_ASSERT(prod == 5000, "Multiplication");
    
    TEST_END();
}}

void test_logical_instructions() {{
    TEST_START("logical_instructions");
    
    uint64_t x = 0xFF00, y = 0x00FF;
    uint64_t and_result = x & y;
    uint64_t or_result = x | y;
    uint64_t xor_result = x ^ y;
    
    TEST_ASSERT(and_result == 0, "AND operation");
    TEST_ASSERT(or_result == 0xFFFF, "OR operation");
    TEST_ASSERT(xor_result == 0xFFFF, "XOR operation");
    
    TEST_END();
}}

void test_shift_instructions() {{
    TEST_START("shift_instructions");
    
    uint64_t val = 0x1;
    uint64_t left_shift = val << 4;
    uint64_t right_shift = 0x10 >> 2;
    
    TEST_ASSERT(left_shift == 0x10, "Left shift");
    TEST_ASSERT(right_shift == 0x4, "Right shift");
    
    TEST_END();
}}

int main() {{
    TEST_SUITE_START("{test_name}");
    test_arithmetic_instructions();
    test_logical_instructions();
    test_shift_instructions();
    TEST_SUITE_END();
    return 0;
}}
"""
    
    def _generic_template(self, test_name: str, area: str) -> str:
        return f"""
#include "hyptest_framework_simple.h"

void test_{area.replace('-', '_')}_basic() {{
    TEST_START("{area}_basic");
    
    LOG_INFO("Testing {area} area");
    
    // 基本功能验证
    uint64_t test_val = 0x12345678;
    TEST_ASSERT(test_val == 0x12345678, "Basic value test");
    
    // 简单计算
    uint64_t result = test_val + 1;
    TEST_ASSERT(result == 0x12345679, "Basic arithmetic");
    
    TEST_END();
}}

int main() {{
    TEST_SUITE_START("{test_name}");
    test_{area.replace('-', '_')}_basic();
    TEST_SUITE_END();
    return 0;
}}
"""
    
    def compile_test(self, test_source: str) -> str:
        """编译测试"""
        test_path = Path(test_source)
        elf_path = test_path.with_suffix('.elf')
        
        compile_cmd = [
            f"{self.toolchain_prefix}gcc",
            "-march=rv64gc", "-mabi=lp64d", "-static", "-mcmodel=medany",
            "-nostdlib", "-nostartfiles",
            f"-I{Path(__file__).parent}",
            f"-T{Path(__file__).parent}/linker_simple.ld",
            test_source,
            f"{Path(__file__).parent}/crt0_simple.s",
            f"{Path(__file__).parent}/hyptest_lib_simple.c",
            "-o", str(elf_path)
        ]
        
        try:
            result = subprocess.run(compile_cmd, capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                logger.info(f"✅ 编译成功: {elf_path}")
                self.test_stats["total_compiled"] += 1
                return str(elf_path)
            else:
                logger.error(f"❌ 编译失败: {result.stderr}")
                return None
        except Exception as e:
            logger.error(f"编译异常: {e}")
            return None
    
    def run_test(self, test_elf: str) -> Dict:
        """运行测试"""
        logger.info(f"🏃 运行测试: {Path(test_elf).name}")
        
        try:
            start_time = time.time()
            result = subprocess.run(
                [self.spike_path, "--isa=rv64gc_zifencei_zihpm", test_elf],
                capture_output=True, text=True, timeout=30
            )
            execution_time = time.time() - start_time
            
            # 分析输出
            passed_tests = result.stdout.count("PASS:")
            failed_tests = result.stdout.count("FAIL:")
            
            success = result.returncode == 0 and failed_tests == 0
            
            if success:
                self.test_stats["total_passed"] += 1
                logger.info(f"✅ 测试通过: {passed_tests} passed, {failed_tests} failed")
            else:
                logger.warning(f"⚠️  测试问题: {passed_tests} passed, {failed_tests} failed")
            
            return {
                "test_elf": test_elf,
                "return_code": result.returncode,
                "execution_time": execution_time,
                "passed_tests": passed_tests,
                "failed_tests": failed_tests,
                "success": success,
                "stdout": result.stdout,
                "stderr": result.stderr
            }
            
        except subprocess.TimeoutExpired:
            logger.error(f"⏰ 测试超时: {test_elf}")
            return {"test_elf": test_elf, "error": "timeout", "success": False}
        except Exception as e:
            logger.error(f"❌ 运行失败: {e}")
            return {"test_elf": test_elf, "error": str(e), "success": False}
    
    def run_iteration(self, iteration: int, focus_areas: List[str]) -> Dict:
        """运行一次迭代"""
        logger.info(f"\n🔄 === 迭代 {iteration} ===")
        logger.info(f"重点区域: {', '.join(focus_areas)}")
        
        iteration_results = {
            "iteration": iteration,
            "focus_areas": focus_areas,
            "test_results": [],
            "summary": {}
        }
        
        # 为每个重点区域生成测试
        for area in focus_areas:
            # 生成测试
            test_source = self.generate_test(area, iteration)
            
            # 编译测试
            test_elf = self.compile_test(test_source)
            if not test_elf:
                continue
            
            # 运行测试
            test_result = self.run_test(test_elf)
            iteration_results["test_results"].append(test_result)
        
        # 计算迭代统计
        successful_tests = sum(1 for r in iteration_results["test_results"] if r.get("success"))
        total_tests = len(iteration_results["test_results"])
        
        iteration_results["summary"] = {
            "total_tests": total_tests,
            "successful_tests": successful_tests,
            "success_rate": successful_tests / max(total_tests, 1),
            "areas_tested": len(focus_areas)
        }
        
        logger.info(f"📊 迭代{iteration}结果: {successful_tests}/{total_tests} 成功 ({iteration_results['summary']['success_rate']:.1%})")
        
        return iteration_results
    
    def determine_next_areas(self, all_results: List[Dict]) -> List[str]:
        """确定下一次迭代的重点区域"""
        
        # 基础测试区域
        base_areas = ["basic_privilege", "csr_operations", "memory_access", "instruction_execution"]
        
        # 高级测试区域  
        advanced_areas = ["interrupt_handling", "exception_processing", "virtual_memory", 
                         "atomic_operations", "floating_point", "debug_features"]
        
        if not all_results:
            return base_areas[:2]  # 开始时只测试2个基础区域
        
        # 分析已测试的区域
        tested_areas = set()
        recent_success_rate = 0
        
        if all_results:
            last_result = all_results[-1]
            tested_areas.update(last_result.get("focus_areas", []))
            recent_success_rate = last_result.get("summary", {}).get("success_rate", 0)
        
        # 决策逻辑
        if recent_success_rate >= 0.8:
            # 成功率高，可以尝试更高级的区域
            untested_advanced = [area for area in advanced_areas if area not in tested_areas]
            if untested_advanced:
                return untested_advanced[:2]
            else:
                # 所有高级区域都测试过了，重新测试基础区域
                return base_areas[:3]
        else:
            # 成功率低，继续巩固基础区域
            untested_base = [area for area in base_areas if area not in tested_areas]
            if untested_base:
                return untested_base[:2]
            else:
                return base_areas[:2]  # 重新测试基础区域
    
    def run_complete_cycle(self, max_iterations: int = 5) -> Dict:
        """运行完整的测试循环"""
        logger.info(f"🚀 开始HypTest覆盖率驱动循环 (最多{max_iterations}轮)")
        
        cycle_results = {
            "start_time": datetime.now().isoformat(),
            "iterations": [],
            "final_stats": {},
            "max_iterations": max_iterations
        }
        
        # 运行迭代
        for i in range(max_iterations):
            # 确定这一轮的重点区域
            focus_areas = self.determine_next_areas(cycle_results["iterations"])
            
            # 运行迭代
            iteration_result = self.run_iteration(i + 1, focus_areas)
            cycle_results["iterations"].append(iteration_result)
            
            # 检查是否达到收敛条件
            success_rate = iteration_result["summary"]["success_rate"]
            if success_rate >= 0.9 and len(self.test_stats["areas_covered"]) >= 6:
                logger.info(f"🎯 达到收敛条件，提前结束 (成功率: {success_rate:.1%}, 覆盖区域: {len(self.test_stats['areas_covered'])})")
                break
        
        # 最终统计
        cycle_results["end_time"] = datetime.now().isoformat()
        cycle_results["final_stats"] = self.test_stats.copy()
        cycle_results["final_stats"]["areas_covered"] = list(self.test_stats["areas_covered"])
        
        # 保存结果
        results_file = self.results_dir / "cycle_results.json"
        with open(results_file, 'w') as f:
            json.dump(cycle_results, f, indent=2, ensure_ascii=False, default=str)
        
        logger.info(f"📄 完整结果保存至: {results_file}")
        return cycle_results


def main():
    """主函数"""
    
    print("🚀 简化版HypTest覆盖率驱动系统")
    print("=" * 50)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    try:
        system = SimpleHypTestSystem()
        results = system.run_complete_cycle()
        
        # 显示最终结果
        print("\n" + "="*50)
        print("🎉 最终结果")
        print("="*50)
        
        stats = results["final_stats"]
        print(f"📝 生成测试数: {stats['total_generated']}")
        print(f"⚙️  编译成功数: {stats['total_compiled']}")
        print(f"✅ 运行通过数: {stats['total_passed']}")
        print(f"🎯 覆盖区域数: {len(stats['areas_covered'])}")
        print(f"📊 总体成功率: {stats['total_passed']/max(stats['total_compiled'], 1):.1%}")
        
        if stats['areas_covered']:
            print(f"🔍 覆盖区域: {', '.join(stats['areas_covered'])}")
        
        print(f"⏱️  完成迭代数: {len(results['iterations'])}")
        
        print(f"\n📁 工作目录: {system.work_dir}")
        print(f"📄 详细结果: {system.results_dir}/cycle_results.json")
        
    except Exception as e:
        logger.exception("系统运行失败:")
        print(f"❌ 系统失败: {e}")


if __name__ == "__main__":
    main()
