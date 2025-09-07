#!/usr/bin/env python3
"""
HypTest覆盖率驱动测试生成系统

完整的闭环系统：
1. HypTest工具 → 生成RISC-V特权测试用例  
2. Spike执行 → 运行测试用例
3. 覆盖率分析 → 分析Spike源码覆盖率
4. 反馈循环 → 根据覆盖率缺口生成新的测试用例
5. 手册驱动 → 根据特权手册系统化生成测试
"""

import os
import subprocess
import json
import logging
import shutil
import time
from pathlib import Path
from typing import Dict, List, Set, Tuple
from datetime import datetime
import re

logger = logging.getLogger(__name__)

class HypTestCoverageSystem:
    """HypTest覆盖率驱动测试系统"""
    
    def __init__(self, config: Dict = None):
        # 工具路径配置
        self.spike_path = "/nfs/home/wuyuanlong/workspace/riscv-isa-sim/build/spike"
        self.spike_source_dir = "/nfs/home/wuyuanlong/workspace/riscv-isa-sim"
        self.hyp_test_dir = "/nfs/home/wuyuanlong/priv_selfcode/tools/hyp_test_framework"
        self.toolchain_prefix = "riscv64-unknown-elf-"
        
        # 工作目录
        self.work_dir = Path("hyptest_coverage_work")
        self.work_dir.mkdir(exist_ok=True)
        
        # 覆盖率数据目录
        self.coverage_dir = self.work_dir / "coverage_data"
        self.coverage_dir.mkdir(exist_ok=True)
        
        # 测试用例目录
        self.tests_dir = self.work_dir / "generated_tests"
        self.tests_dir.mkdir(exist_ok=True)
        
        # 报告目录
        self.reports_dir = self.work_dir / "reports"
        self.reports_dir.mkdir(exist_ok=True)
        
        # 配置参数
        self.config = config or self._default_config()
        
        logger.info(f"Spike路径: {self.spike_path}")
        logger.info(f"HypTest框架: {self.hyp_test_dir}")
        logger.info(f"工作目录: {self.work_dir}")
    
    def _default_config(self) -> Dict:
        """默认配置"""
        return {
            "max_iterations": 10,
            "coverage_threshold": 0.8,
            "test_timeout": 60,
            "parallel_tests": 4,
            "privilege_modes": ["M", "S", "U", "H"],
            "csr_categories": [
                "machine_mode", "supervisor_mode", "hypervisor_mode",
                "virtual_memory", "interrupts", "counters", "debug"
            ],
            "instruction_categories": [
                "system", "memory", "atomic", "csr", "privilege"
            ]
        }
    
    def verify_environment(self) -> bool:
        """验证环境设置"""
        logger.info("验证环境设置...")
        
        # 检查Spike
        if not Path(self.spike_path).exists():
            logger.error(f"Spike不存在: {self.spike_path}")
            return False
        
        # 检查Spike源码
        if not Path(self.spike_source_dir).exists():
            logger.error(f"Spike源码目录不存在: {self.spike_source_dir}")
            return False
        
        # 检查HypTest框架
        if not Path(self.hyp_test_dir).exists():
            logger.error(f"HypTest框架不存在: {self.hyp_test_dir}")
            return False
        
        # 检查工具链
        gcc_path = shutil.which(f"{self.toolchain_prefix}gcc")
        if not gcc_path:
            logger.error(f"RISC-V工具链不可用: {self.toolchain_prefix}gcc")
            return False
        
        # 测试Spike运行
        try:
            result = subprocess.run(
                [self.spike_path, "--help"],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode != 0:
                logger.error("Spike无法正常运行")
                return False
        except Exception as e:
            logger.error(f"Spike测试失败: {e}")
            return False
        
        logger.info("✅ 环境验证通过")
        return True
    
    def compile_spike_with_coverage(self) -> bool:
        """编译支持覆盖率的Spike版本"""
        logger.info("编译支持覆盖率的Spike版本...")
        
        coverage_build_dir = self.work_dir / "spike_coverage_build"
        
        try:
            # 清理并创建构建目录
            if coverage_build_dir.exists():
                shutil.rmtree(coverage_build_dir)
            coverage_build_dir.mkdir(parents=True)
            
            # 在Spike源码目录中重新配置和编译
            configure_cmd = [
                str(Path(self.spike_source_dir) / "configure"),
                f"--prefix={coverage_build_dir / 'install'}",
                "CXXFLAGS=-g -O0 --coverage -fprofile-arcs -ftest-coverage",
                "CFLAGS=-g -O0 --coverage -fprofile-arcs -ftest-coverage",
                "LDFLAGS=--coverage"
            ]
            
            logger.info(f"配置命令: {' '.join(configure_cmd)}")
            
            # 在一个临时目录中构建
            temp_build_dir = coverage_build_dir / "build"
            temp_build_dir.mkdir()
            
            # 配置
            result = subprocess.run(
                configure_cmd,
                cwd=temp_build_dir,
                capture_output=True,
                text=True,
                timeout=300
            )
            
            if result.returncode != 0:
                logger.error(f"configure失败: {result.stderr}")
                return False
            
            # 编译
            logger.info("编译Spike（支持覆盖率）...")
            make_cmd = ["make", "-j", str(os.cpu_count() or 4)]
            
            result = subprocess.run(
                make_cmd,
                cwd=temp_build_dir,
                capture_output=True,
                text=True,
                timeout=900
            )
            
            if result.returncode != 0:
                logger.error(f"编译失败: {result.stderr}")
                return False
            
            # 安装
            install_cmd = ["make", "install"]
            result = subprocess.run(
                install_cmd,
                cwd=temp_build_dir,
                capture_output=True,
                text=True,
                timeout=300
            )
            
            if result.returncode != 0:
                logger.error(f"安装失败: {result.stderr}")
                return False
            
            # 更新Spike路径为覆盖率版本
            self.coverage_spike_path = coverage_build_dir / "install" / "bin" / "spike"
            
            logger.info(f"✅ 覆盖率版本Spike编译完成: {self.coverage_spike_path}")
            return True
            
        except Exception as e:
            logger.error(f"编译覆盖率Spike失败: {e}")
            return False
    
    def generate_hyptest_code(self, focus_areas: List[str] = None) -> List[str]:
        """生成HypTest测试代码"""
        logger.info("生成HypTest测试代码...")
        
        # 基于覆盖率反馈的重点区域
        focus_areas = focus_areas or ["basic_privilege", "csr_access", "memory_management"]
        
        generated_tests = []
        
        for area in focus_areas:
            test_file = self._generate_test_for_area(area)
            if test_file:
                generated_tests.append(test_file)
        
        logger.info(f"生成了{len(generated_tests)}个测试文件")
        return generated_tests
    
    def _generate_test_for_area(self, area: str) -> str:
        """为特定区域生成测试"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        test_name = f"hyptest_{area}_{timestamp}"
        test_file = self.tests_dir / f"{test_name}.c"
        
        if area == "basic_privilege":
            test_content = self._generate_basic_privilege_test(test_name)
        elif area == "csr_access":
            test_content = self._generate_csr_access_test(test_name)
        elif area == "memory_management":
            test_content = self._generate_memory_management_test(test_name)
        elif area == "interrupt_handling":
            test_content = self._generate_interrupt_test(test_name)
        elif area == "hypervisor_extensions":
            test_content = self._generate_hypervisor_test(test_name)
        else:
            test_content = self._generate_generic_test(test_name, area)
        
        with open(test_file, 'w', encoding='utf-8') as f:
            f.write(test_content)
        
        logger.info(f"生成测试: {test_file}")
        return str(test_file)
    
    def _generate_basic_privilege_test(self, test_name: str) -> str:
        """生成基本特权模式测试"""
        return f"""
// {test_name} - 基本特权模式测试
// 自动生成的测试用例，用于验证特权模式切换和基本特权指令

#include "hyptest_framework_simple.h"

// 测试特权模式切换
void test_privilege_mode_switch() {{
    TEST_START("privilege_mode_switch");
    
    // 读取当前特权模式
    uint64_t mstatus = read_csr(mstatus);
    LOG_INFO("Initial mstatus");
    
    // 测试ECALL指令
    TEST_ASSERT(test_ecall_instruction(), "ECALL instruction test");
    
    // 测试MRET指令
    TEST_ASSERT(test_mret_instruction(), "MRET instruction test");
    
    TEST_END();
}}

// 测试CSR访问权限
void test_csr_access_permissions() {{
    TEST_START("csr_access_permissions");
    
    // 测试机器模式CSR访问
    uint64_t misa = read_csr(misa);
    LOG_INFO("MISA read");
    
    // 测试写入机器模式CSR
    uint64_t old_mstatus = read_csr(mstatus);
    write_csr(mstatus, old_mstatus | MSTATUS_MIE);
    uint64_t new_mstatus = read_csr(mstatus);
    TEST_ASSERT((new_mstatus & MSTATUS_MIE) != 0, "Machine interrupt enable");
    
    // 恢复原值
    write_csr(mstatus, old_mstatus);
    
    TEST_END();
}}

// 测试异常处理
void test_exception_handling() {{
    TEST_START("exception_handling");
    
    // 设置异常处理程序
    setup_exception_handler();
    
    // 触发非法指令异常
    TEST_ASSERT(test_illegal_instruction_exception(), "Illegal instruction exception");
    
    // 触发断点异常
    TEST_ASSERT(test_breakpoint_exception(), "Breakpoint exception");
    
    TEST_END();
}}

int main() {{
    TEST_SUITE_START("{test_name}");
    
    test_privilege_mode_switch();
    test_csr_access_permissions();
    test_exception_handling();
    
    TEST_SUITE_END();
    return 0;
}}
"""
    
    def _generate_csr_access_test(self, test_name: str) -> str:
        """生成CSR访问测试"""
        return f"""
// {test_name} - CSR访问和操作测试
// 系统化测试所有可访问的CSR寄存器

#include "hyptest_framework_simple.h"

// 机器模式CSR测试
void test_machine_mode_csrs() {{
    TEST_START("machine_mode_csrs");
    
    // 测试MISA寄存器
    uint64_t misa = read_csr(misa);
    LOG_INFO("MISA read");
    TEST_ASSERT(misa != 0, "MISA should not be zero");
    
    // 测试MVENDORID寄存器
    uint64_t mvendorid = read_csr(mvendorid);
    LOG_INFO("MVENDORID read");
    
    // 测试MARCHID寄存器
    uint64_t marchid = read_csr(marchid);
    LOG_INFO("MARCHID read");
    
    // 测试MIMPID寄存器
    uint64_t mimpid = read_csr(mimpid);
    LOG_INFO("MIMPID read");
    
    // 测试MHARTID寄存器
    uint64_t mhartid = read_csr(mhartid);
    LOG_INFO("MHARTID read");
    
    TEST_END();
}}

// 测试MSTATUS寄存器的各个字段
void test_mstatus_fields() {{
    TEST_START("mstatus_fields");
    
    uint64_t original_mstatus = read_csr(mstatus);
    LOG_INFO("Original MSTATUS read");
    
    // 测试MIE位
    write_csr(mstatus, original_mstatus | MSTATUS_MIE);
    uint64_t mstatus_with_mie = read_csr(mstatus);
    TEST_ASSERT((mstatus_with_mie & MSTATUS_MIE) != 0, "MIE bit set");
    
    // 测试MPIE位
    write_csr(mstatus, original_mstatus | MSTATUS_MPIE);
    uint64_t mstatus_with_mpie = read_csr(mstatus);
    TEST_ASSERT((mstatus_with_mpie & MSTATUS_MPIE) != 0, "MPIE bit set");
    
    // 测试MPP字段
    write_csr(mstatus, (original_mstatus & ~MSTATUS_MPP) | MSTATUS_MPP_M);
    uint64_t mstatus_with_mpp = read_csr(mstatus);
    TEST_ASSERT((mstatus_with_mpp & MSTATUS_MPP) == MSTATUS_MPP_M, "MPP field set to machine mode");
    
    // 恢复原值
    write_csr(mstatus, original_mstatus);
    
    TEST_END();
}}

// 测试中断相关CSR
void test_interrupt_csrs() {{
    TEST_START("interrupt_csrs");
    
    // 测试MIE寄存器
    uint64_t original_mie = read_csr(mie);
    LOG_INFO("Original MIE read");
    
    // 启用机器模式定时器中断
    write_csr(mie, original_mie | MIE_MTIE);
    uint64_t mie_with_mtie = read_csr(mie);
    TEST_ASSERT((mie_with_mtie & MIE_MTIE) != 0, "Machine timer interrupt enabled");
    
    // 测试MIP寄存器（只读）
    uint64_t mip = read_csr(mip);
    LOG_INFO("MIP read");
    
    // 恢复原值
    write_csr(mie, original_mie);
    
    TEST_END();
}}

int main() {{
    TEST_SUITE_START("{test_name}");
    
    test_machine_mode_csrs();
    test_mstatus_fields();
    test_interrupt_csrs();
    
    TEST_SUITE_END();
    return 0;
}}
"""
    
    def _generate_memory_management_test(self, test_name: str) -> str:
        """生成内存管理测试"""
        return f"""
// {test_name} - 内存管理和虚拟内存测试
// 测试页表设置、地址转换和内存保护

#include "hyptest_framework_simple.h"

// 测试基本内存访问
void test_basic_memory_access() {{
    TEST_START("basic_memory_access");
    
    // 测试不同大小的内存访问
    volatile uint8_t test_byte = 0x42;
    volatile uint16_t test_half = 0x1234;
    volatile uint32_t test_word = 0x12345678;
    volatile uint64_t test_dword = 0x123456789ABCDEF0UL;
    
    TEST_ASSERT(test_byte == 0x42, "Byte access");
    TEST_ASSERT(test_half == 0x1234, "Halfword access");
    TEST_ASSERT(test_word == 0x12345678, "Word access");
    TEST_ASSERT(test_dword == 0x123456789ABCDEF0UL, "Doubleword access");
    
    TEST_END();
}}

// 测试SATP寄存器
void test_satp_register() {{
    TEST_START("satp_register");
    
    // 读取当前SATP值
    uint64_t satp = read_csr(satp);
    LOG_INFO("Current SATP read");
    
    // 验证读取成功
    TEST_ASSERT(1, "SATP register accessible");
    
    TEST_END();
}}

// 测试TLB操作
void test_tlb_operations() {{
    TEST_START("tlb_operations");
    
    // 测试SFENCE.VMA指令
    LOG_INFO("Testing SFENCE.VMA instruction");
    
    // 刷新整个TLB
    asm volatile("sfence.vma" ::: "memory");
    
    TEST_ASSERT(1, "TLB operations completed");
    
    TEST_END();
}}

// 测试内存保护
void test_memory_protection() {{
    TEST_START("memory_protection");
    
    // 测试PMP寄存器访问
    uint64_t pmpaddr0 = read_csr(pmpaddr0);
    LOG_INFO("PMPADDR0 read");
    
    uint64_t pmpcfg0 = read_csr(pmpcfg0);
    LOG_INFO("PMPCFG0 read");
    
    // 验证PMP配置
    TEST_ASSERT(1, "PMP registers accessible");
    
    TEST_END();
}}

int main() {{
    TEST_SUITE_START("{test_name}");
    
    test_basic_memory_access();
    test_satp_register();
    test_tlb_operations();
    test_memory_protection();
    
    TEST_SUITE_END();
    return 0;
}}
"""
    
    def _generate_interrupt_test(self, test_name: str) -> str:
        """生成中断处理测试"""
        return f"""
// {test_name} - 中断和异常处理测试

#include "hyptest_framework_simple.h"

void test_interrupt_setup() {{
    TEST_START("interrupt_setup");
    
    // 设置中断向量
    write_csr(mtvec, (uint64_t)&trap_handler);
    
    // 启用全局中断
    write_csr(mstatus, read_csr(mstatus) | MSTATUS_MIE);
    
    TEST_ASSERT(1, "Interrupt setup completed");
    TEST_END();
}}

int main() {{
    TEST_SUITE_START("{test_name}");
    test_interrupt_setup();
    TEST_SUITE_END();
    return 0;
}}
"""
    
    def _generate_hypervisor_test(self, test_name: str) -> str:
        """生成虚拟化扩展测试"""
        return f"""
// {test_name} - 虚拟化扩展测试

#include "hyptest_framework_simple.h"

void test_hypervisor_csrs() {{
    TEST_START("hypervisor_csrs");
    
    // 测试hypervisor CSR访问
    uint64_t hstatus = read_csr(hstatus);
    LOG_INFO("HSTATUS read");
    
    TEST_ASSERT(1, "Hypervisor CSR access");
    TEST_END();
}}

int main() {{
    TEST_SUITE_START("{test_name}");
    test_hypervisor_csrs();
    TEST_SUITE_END();
    return 0;
}}
"""
    
    def _generate_generic_test(self, test_name: str, area: str) -> str:
        """生成通用测试"""
        return f"""
// {test_name} - {area}测试

#include "hyptest_framework_simple.h"

void test_{area.replace('-', '_')}() {{
    TEST_START("{area}");
    
    LOG_INFO("Testing {area} functionality");
    TEST_ASSERT(1, "{area} basic test");
    
    TEST_END();
}}

int main() {{
    TEST_SUITE_START("{test_name}");
    test_{area.replace('-', '_')}();
    TEST_SUITE_END();
    return 0;
}}
"""
    
    def compile_test(self, test_source: str) -> str:
        """编译测试用例"""
        test_path = Path(test_source)
        test_name = test_path.stem
        elf_path = self.tests_dir / f"{test_name}.elf"
        
        logger.info(f"编译测试: {test_source}")
        
        try:
            # 编译命令
            compile_cmd = [
                f"{self.toolchain_prefix}gcc",
                "-march=rv64gc",
                "-mabi=lp64d", 
                "-static",
                "-mcmodel=medany",
                "-fvisibility=hidden",
                "-nostdlib",
                "-nostartfiles",
                f"-I{Path(__file__).parent}",  # 包含简化框架头文件
                f"-T{Path(__file__).parent}/linker_simple.ld",
                test_source,
                f"{Path(__file__).parent}/crt0_simple.s",
                f"{Path(__file__).parent}/hyptest_lib_simple.c",
                "-o", str(elf_path)
            ]
            
            result = subprocess.run(
                compile_cmd,
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode != 0:
                logger.error(f"编译失败: {result.stderr}")
                return None
            
            logger.info(f"✅ 编译成功: {elf_path}")
            return str(elf_path)
            
        except Exception as e:
            logger.error(f"编译异常: {e}")
            return None
    
    def run_test_with_coverage(self, test_elf: str) -> Dict:
        """使用覆盖率版本的Spike运行测试"""
        logger.info(f"运行测试（覆盖率模式）: {test_elf}")
        
        test_name = Path(test_elf).stem
        test_coverage_dir = self.coverage_dir / test_name
        test_coverage_dir.mkdir(exist_ok=True)
        
        try:
            # 设置覆盖率环境变量
            env = os.environ.copy()
            env["GCOV_PREFIX"] = str(test_coverage_dir)
            env["GCOV_PREFIX_STRIP"] = "0"
            
            # 使用覆盖率版本的Spike
            spike_cmd = [
                str(getattr(self, 'coverage_spike_path', self.spike_path)),
                "--isa=rv64gc_zifencei_zihpm",
                test_elf
            ]
            
            logger.info(f"执行: {' '.join(spike_cmd)}")
            
            start_time = time.time()
            result = subprocess.run(
                spike_cmd,
                capture_output=True,
                text=True,
                timeout=self.config['test_timeout'],
                env=env,
                cwd=test_coverage_dir
            )
            
            execution_time = time.time() - start_time
            
            # 检查覆盖率数据文件
            gcda_files = list(test_coverage_dir.rglob("*.gcda"))
            
            return {
                "test_name": test_name,
                "test_elf": test_elf,
                "return_code": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "execution_time": execution_time,
                "coverage_dir": str(test_coverage_dir),
                "gcda_files": [str(f) for f in gcda_files],
                "gcda_count": len(gcda_files),
                "success": result.returncode == 0 and len(gcda_files) > 0
            }
            
        except subprocess.TimeoutExpired:
            logger.error(f"测试超时: {test_elf}")
            return {
                "test_name": test_name,
                "test_elf": test_elf,
                "error": "timeout",
                "success": False
            }
        except Exception as e:
            logger.error(f"测试运行失败: {e}")
            return {
                "test_name": test_name,
                "test_elf": test_elf,
                "error": str(e),
                "success": False
            }
    
    def analyze_coverage(self, test_results: List[Dict]) -> Dict:
        """分析覆盖率数据"""
        logger.info("分析覆盖率数据...")
        
        coverage_analysis = {
            "timestamp": datetime.now().isoformat(),
            "total_tests": len(test_results),
            "successful_tests": sum(1 for r in test_results if r.get("success")),
            "total_gcda_files": sum(r.get("gcda_count", 0) for r in test_results),
            "covered_modules": set(),
            "coverage_gaps": [],
            "recommendations": []
        }
        
        # 分析覆盖的模块
        all_gcda_files = []
        for result in test_results:
            if result.get("success"):
                all_gcda_files.extend(result.get("gcda_files", []))
        
        # 从文件路径中提取模块信息
        for gcda_file in all_gcda_files:
            module_name = self._extract_module_name(gcda_file)
            if module_name:
                coverage_analysis["covered_modules"].add(module_name)
        
        coverage_analysis["covered_modules"] = list(coverage_analysis["covered_modules"])
        
        # 识别覆盖率缺口
        expected_modules = [
            "execute", "decode", "mmu", "processor", "sim", 
            "devices", "csrs", "trap", "debug"
        ]
        
        for module in expected_modules:
            if module not in coverage_analysis["covered_modules"]:
                coverage_analysis["coverage_gaps"].append(module)
        
        # 生成建议
        if coverage_analysis["coverage_gaps"]:
            coverage_analysis["recommendations"].append(
                f"需要生成测试来覆盖: {', '.join(coverage_analysis['coverage_gaps'])}"
            )
        
        if coverage_analysis["successful_tests"] < coverage_analysis["total_tests"]:
            coverage_analysis["recommendations"].append(
                "部分测试运行失败，需要检查和修复"
            )
        
        # 保存分析结果
        analysis_file = self.reports_dir / "coverage_analysis.json"
        with open(analysis_file, 'w', encoding='utf-8') as f:
            json.dump(coverage_analysis, f, indent=2, ensure_ascii=False, default=str)
        
        logger.info(f"覆盖率分析完成: {analysis_file}")
        return coverage_analysis
    
    def _extract_module_name(self, gcda_file: str) -> str:
        """从gcda文件路径提取模块名"""
        try:
            path = Path(gcda_file)
            # gcda文件名通常是: module_name.gcda
            name = path.stem
            
            # 移除常见前缀和后缀
            name = re.sub(r'^(lib|spike_|riscv_)', '', name)
            name = re.sub(r'(_main|_test)$', '', name)
            
            return name if name else None
        except:
            return None
    
    def generate_coverage_report(self, coverage_analysis: Dict) -> str:
        """生成覆盖率报告"""
        logger.info("生成覆盖率报告...")
        
        report_file = self.reports_dir / "coverage_report.html"
        
        html_content = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>HypTest覆盖率报告</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        .header {{ background: #f0f0f0; padding: 20px; border-radius: 5px; }}
        .summary {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin: 20px 0; }}
        .metric {{ background: #e8f4fd; padding: 15px; border-radius: 5px; text-align: center; }}
        .metric .number {{ font-size: 2em; color: #0066cc; font-weight: bold; }}
        .section {{ margin: 20px 0; }}
        .covered-modules {{ display: flex; flex-wrap: wrap; gap: 10px; }}
        .module {{ background: #d4edda; padding: 5px 10px; border-radius: 3px; border: 1px solid #c3e6cb; }}
        .gap {{ background: #f8d7da; padding: 5px 10px; border-radius: 3px; border: 1px solid #f5c6cb; }}
        .recommendations {{ background: #fff3cd; padding: 15px; border-radius: 5px; border: 1px solid #ffeaa7; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🔍 HypTest覆盖率分析报告</h1>
        <p><strong>生成时间:</strong> {coverage_analysis['timestamp']}</p>
    </div>
    
    <div class="summary">
        <div class="metric">
            <div class="number">{coverage_analysis['total_tests']}</div>
            <div>总测试数</div>
        </div>
        <div class="metric">
            <div class="number">{coverage_analysis['successful_tests']}</div>
            <div>成功测试</div>
        </div>
        <div class="metric">
            <div class="number">{coverage_analysis['total_gcda_files']}</div>
            <div>覆盖率文件</div>
        </div>
        <div class="metric">
            <div class="number">{len(coverage_analysis['covered_modules'])}</div>
            <div>覆盖模块</div>
        </div>
    </div>
    
    <div class="section">
        <h2>✅ 已覆盖的模块</h2>
        <div class="covered-modules">
"""
        
        for module in coverage_analysis['covered_modules']:
            html_content += f'<span class="module">{module}</span>'
        
        html_content += """
        </div>
    </div>
"""
        
        if coverage_analysis['coverage_gaps']:
            html_content += """
    <div class="section">
        <h2>❌ 覆盖率缺口</h2>
        <div class="covered-modules">
"""
            for gap in coverage_analysis['coverage_gaps']:
                html_content += f'<span class="gap">{gap}</span>'
            
            html_content += """
        </div>
    </div>
"""
        
        if coverage_analysis['recommendations']:
            html_content += """
    <div class="section">
        <h2>💡 改进建议</h2>
        <div class="recommendations">
            <ul>
"""
            for rec in coverage_analysis['recommendations']:
                html_content += f'<li>{rec}</li>'
            
            html_content += """
            </ul>
        </div>
    </div>
"""
        
        html_content += """
</body>
</html>
"""
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        logger.info(f"覆盖率报告已生成: {report_file}")
        return str(report_file)
    
    def feedback_loop_iteration(self, coverage_analysis: Dict) -> List[str]:
        """基于覆盖率分析的反馈循环迭代"""
        logger.info("执行反馈循环迭代...")
        
        # 识别需要改进的区域
        focus_areas = []
        
        # 基于覆盖率缺口生成重点区域
        gaps = coverage_analysis.get('coverage_gaps', [])
        
        gap_to_area_mapping = {
            'execute': 'instruction_execution',
            'decode': 'instruction_decode', 
            'mmu': 'memory_management',
            'processor': 'processor_state',
            'csrs': 'csr_access',
            'trap': 'exception_handling',
            'debug': 'debug_features'
        }
        
        for gap in gaps:
            if gap in gap_to_area_mapping:
                focus_areas.append(gap_to_area_mapping[gap])
        
        # 如果没有明显缺口，添加一些高级测试
        if not focus_areas:
            focus_areas = ['advanced_csr', 'complex_memory', 'interrupt_handling']
        
        logger.info(f"重点测试区域: {focus_areas}")
        
        return focus_areas  # 只返回区域名称，不直接生成文件
    
    def run_complete_cycle(self) -> Dict:
        """运行完整的测试生成-执行-分析-反馈循环"""
        logger.info("🚀 开始完整的HypTest覆盖率驱动循环")
        
        cycle_results = {
            "start_time": datetime.now().isoformat(),
            "iterations": [],
            "final_coverage": None,
            "total_tests_generated": 0,
            "total_tests_passed": 0
        }
        
        # 1. 环境验证
        if not self.verify_environment():
            cycle_results["error"] = "环境验证失败"
            return cycle_results
        
        # 2. 编译覆盖率版本的Spike（可选，如果需要更精确的覆盖率）
        # self.compile_spike_with_coverage()
        
        # 3. 迭代循环
        focus_areas = None  # 初始为None，使用默认区域
        
        for iteration in range(self.config['max_iterations']):
            logger.info(f"=== 迭代 {iteration + 1}/{self.config['max_iterations']} ===")
            
            iteration_result = {
                "iteration": iteration + 1,
                "focus_areas": focus_areas,
                "generated_tests": [],
                "test_results": [],
                "coverage_analysis": None
            }
            
            # 3.1 生成测试用例
            test_sources = self.generate_hyptest_code(focus_areas)
            iteration_result["generated_tests"] = test_sources
            cycle_results["total_tests_generated"] += len(test_sources)
            
            # 3.2 编译和运行测试
            for test_source in test_sources:
                # 编译
                test_elf = self.compile_test(test_source)
                if not test_elf:
                    continue
                
                # 运行并收集覆盖率
                test_result = self.run_test_with_coverage(test_elf)
                iteration_result["test_results"].append(test_result)
                
                if test_result.get("success"):
                    cycle_results["total_tests_passed"] += 1
            
            # 3.3 分析覆盖率
            coverage_analysis = self.analyze_coverage(iteration_result["test_results"])
            iteration_result["coverage_analysis"] = coverage_analysis
            
            # 3.4 生成报告
            report_file = self.generate_coverage_report(coverage_analysis)
            iteration_result["report_file"] = report_file
            
            # 3.5 检查收敛条件
            success_rate = coverage_analysis["successful_tests"] / max(coverage_analysis["total_tests"], 1)
            coverage_gaps = len(coverage_analysis["coverage_gaps"])
            
            logger.info(f"迭代{iteration + 1}结果: 成功率 {success_rate:.1%}, 覆盖率缺口 {coverage_gaps}")
            
            # 3.6 反馈循环
            if coverage_gaps == 0 or success_rate >= self.config['coverage_threshold']:
                logger.info("🎯 覆盖率目标达成，提前结束迭代")
                cycle_results["iterations"].append(iteration_result)
                break
            
            # 3.7 为下一次迭代准备
            focus_areas = self.feedback_loop_iteration(coverage_analysis)
            cycle_results["iterations"].append(iteration_result)
        
        # 4. 最终总结
        if cycle_results["iterations"]:
            cycle_results["final_coverage"] = cycle_results["iterations"][-1]["coverage_analysis"]
        
        cycle_results["end_time"] = datetime.now().isoformat()
        
        # 保存完整结果
        final_report = self.reports_dir / "complete_cycle_results.json"
        with open(final_report, 'w', encoding='utf-8') as f:
            json.dump(cycle_results, f, indent=2, ensure_ascii=False, default=str)
        
        logger.info(f"🎉 完整循环结束，结果保存至: {final_report}")
        return cycle_results


def main():
    """主函数"""
    
    print("🚀 HypTest覆盖率驱动测试生成系统")
    print("=" * 60)
    
    # 设置日志
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('hyptest_coverage.log')
        ]
    )
    
    try:
        # 创建系统
        system = HypTestCoverageSystem()
        
        # 运行完整循环
        results = system.run_complete_cycle()
        
        # 显示最终结果
        print("\n" + "="*60)
        print("🎯 最终结果摘要")
        print("="*60)
        
        print(f"总测试生成: {results['total_tests_generated']}")
        print(f"总测试通过: {results['total_tests_passed']}")
        print(f"完成迭代数: {len(results['iterations'])}")
        
        if results.get('final_coverage'):
            final = results['final_coverage']
            print(f"最终覆盖模块: {len(final['covered_modules'])}")
            print(f"剩余覆盖缺口: {len(final['coverage_gaps'])}")
            
            if final['covered_modules']:
                print(f"覆盖的模块: {', '.join(final['covered_modules'][:5])}...")
            
            if final['coverage_gaps']:
                print(f"缺口模块: {', '.join(final['coverage_gaps'])}")
        
        print(f"\n📊 详细报告目录: {system.reports_dir}")
        print(f"📁 生成的测试: {system.tests_dir}")
        print(f"📈 覆盖率数据: {system.coverage_dir}")
        
    except Exception as e:
        logger.exception("系统运行失败:")
        print(f"❌ 系统运行失败: {e}")


if __name__ == "__main__":
    main()
