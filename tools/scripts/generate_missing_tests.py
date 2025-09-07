#!/usr/bin/env python3
"""
RISC-V特权架构测试生成器 - 补充缺失的测试模块
基于特权手册分析，生成您还没有实现的重要测试用例
"""

import os
import sys
from pathlib import Path

class PrivilegedTestGenerator:
    """RISC-V特权架构测试生成器"""
    
    def __init__(self):
        self.base_path = Path("/nfs/home/wuyuanlong/priv_selfcode/tools/hyp_test_framework")
        self.test_modules = {
            "interrupt_tests": "中断和异常委托测试",
            "hypervisor_tests": "虚拟化扩展(H扩展)测试", 
            "pmp_tests": "物理内存保护(PMP)测试",
            "csr_privilege_tests": "CSR访问权限测试",
            "atomic_tests": "原子操作和同步测试",
            "memory_management_tests": "内存管理和TLB测试",
            "extension_state_tests": "扩展状态管理测试",
            "environment_config_tests": "环境配置测试"
        }
        
    def generate_interrupt_tests(self):
        """生成中断处理测试"""
        code = '''#include <rvh_test.h>
#include <page_tables.h>

// 外部中断测试
bool external_interrupt_test_1() {
    TEST_START();
    
    goto_priv(PRIV_M);
    // 启用机器模式外部中断
    CSRS(CSR_MIE, MIE_MEIE);
    CSRS(CSR_MSTATUS, MSTATUS_MIE);
    
    // 模拟外部中断触发
    CSRS(CSR_MIP, MIP_MEIP);
    
    TEST_SETUP_EXCEPT();
    // 等待中断处理
    __asm__ volatile("nop");
    
    TEST_ASSERT("Machine external interrupt should be handled",
        excpt.triggered == true &&
        excpt.cause == CAUSE_MACHINE_EXTERNAL_INTERRUPT
    );
    
    TEST_END();
}

// 软件中断测试
bool software_interrupt_test_1() {
    TEST_START();
    
    goto_priv(PRIV_M);
    // 启用机器模式软件中断
    CSRS(CSR_MIE, MIE_MSIE);
    CSRS(CSR_MSTATUS, MSTATUS_MIE);
    
    // 触发软件中断
    CSRS(CSR_MIP, MIP_MSIP);
    
    TEST_SETUP_EXCEPT();
    __asm__ volatile("nop");
    
    TEST_ASSERT("Machine software interrupt should be handled",
        excpt.triggered == true &&
        excpt.cause == CAUSE_MACHINE_SOFTWARE_INTERRUPT
    );
    
    TEST_END();
}

// 时钟中断测试
bool timer_interrupt_test_1() {
    TEST_START();
    
    goto_priv(PRIV_M);
    // 启用机器模式时钟中断
    CSRS(CSR_MIE, MIE_MTIE);
    CSRS(CSR_MSTATUS, MSTATUS_MIE);
    
    // 触发时钟中断
    CSRS(CSR_MIP, MIP_MTIP);
    
    TEST_SETUP_EXCEPT();
    __asm__ volatile("nop");
    
    TEST_ASSERT("Machine timer interrupt should be handled",
        excpt.triggered == true &&
        excpt.cause == CAUSE_MACHINE_TIMER_INTERRUPT
    );
    
    TEST_END();
}

// 中断委托测试
bool interrupt_delegation_test_1() {
    TEST_START();
    
    goto_priv(PRIV_M);
    // 将监管模式外部中断委托给S模式
    CSRS(CSR_MIDELEG, MIP_SEIP);
    
    goto_priv(PRIV_S);
    CSRS(CSR_SIE, SIE_SEIE);
    CSRS(CSR_SSTATUS, SSTATUS_SIE);
    
    // 触发监管模式外部中断
    goto_priv(PRIV_M);
    CSRS(CSR_MIP, MIP_SEIP);
    goto_priv(PRIV_S);
    
    TEST_SETUP_EXCEPT();
    __asm__ volatile("nop");
    
    TEST_ASSERT("Delegated supervisor external interrupt should be handled in S-mode",
        excpt.triggered == true &&
        excpt.cause == CAUSE_SUPERVISOR_EXTERNAL_INTERRUPT
    );
    
    TEST_END();
}

// 异常委托测试
bool exception_delegation_test_1() {
    TEST_START();
    
    goto_priv(PRIV_M);
    // 将非法指令异常委托给S模式
    CSRS(CSR_MEDELEG, (1ULL << CAUSE_ILLEGAL_INSTRUCTION));
    
    goto_priv(PRIV_U);
    TEST_SETUP_EXCEPT();
    
    // 执行特权指令(应该触发非法指令异常)
    __asm__ volatile("mret");
    
    TEST_ASSERT("Delegated illegal instruction exception should be handled in S-mode",
        excpt.triggered == true &&
        excpt.cause == CAUSE_ILLEGAL_INSTRUCTION
    );
    
    TEST_END();
}
'''
        
        return code
    
    def generate_hypervisor_tests(self):
        """生成虚拟化扩展测试"""
        code = '''#include <rvh_test.h>
#include <page_tables.h>

// VS模式基础测试
bool vs_mode_basic_test_1() {
    TEST_START();
    
    goto_priv(PRIV_M);
    // 启用虚拟化扩展
    CSRS(CSR_MSTATUS, MSTATUS_TVM);
    
    goto_priv(PRIV_HS);
    // 设置虚拟化状态
    CSRS(CSR_HSTATUS, HSTATUS_SPV);
    
    goto_priv(PRIV_VS);
    TEST_SETUP_EXCEPT();
    
    // 在VS模式下读取时间寄存器
    uint64_t time_val = CSRR(CSR_TIME);
    
    TEST_ASSERT("VS mode should access time CSR successfully",
        excpt.triggered == false &&
        time_val > 0
    );
    
    TEST_END();
}

// VU模式权限测试
bool vu_mode_privilege_test_1() {
    TEST_START();
    
    goto_priv(PRIV_M);
    CSRS(CSR_MSTATUS, MSTATUS_TVM);
    
    goto_priv(PRIV_HS);
    CSRS(CSR_HSTATUS, HSTATUS_SPV);
    
    goto_priv(PRIV_VU);
    TEST_SETUP_EXCEPT();
    
    // VU模式尝试访问特权CSR应该失败
    CSRR(CSR_SSTATUS);
    
    TEST_ASSERT("VU mode access to supervisor CSR should cause virtual instruction exception",
        excpt.triggered == true &&
        excpt.cause == CAUSE_VIRTUAL_INSTRUCTION
    );
    
    TEST_END();
}

// 两阶段地址翻译测试
bool two_stage_translation_test_2() {
    TEST_START();
    
    goto_priv(PRIV_M);
    setup_vm();  // 设置基础页表
    
    goto_priv(PRIV_HS);
    // 设置Guest页表
    setup_guest_vm();
    CSRW(CSR_HGATP, guest_page_table_base | SATP_MODE_SV39);
    
    goto_priv(PRIV_VS);
    TEST_SETUP_EXCEPT();
    
    // 访问需要两阶段翻译的地址
    volatile uint64_t *test_addr = (uint64_t*)0x80001000;
    uint64_t value = *test_addr;
    
    TEST_ASSERT("Two-stage address translation should work correctly",
        excpt.triggered == false
    );
    
    TEST_END();
}

// 虚拟中断测试
bool virtual_interrupt_test_1() {
    TEST_START();
    
    goto_priv(PRIV_M);
    CSRS(CSR_MSTATUS, MSTATUS_TVM);
    
    goto_priv(PRIV_HS);
    // 设置虚拟中断
    CSRS(CSR_HVIP, HVIP_VSEIP);
    CSRS(CSR_HIE, HIE_VSEIE);
    
    goto_priv(PRIV_VS);
    CSRS(CSR_SIE, SIE_SEIE);
    CSRS(CSR_SSTATUS, SSTATUS_SIE);
    
    TEST_SETUP_EXCEPT();
    __asm__ volatile("nop");
    
    TEST_ASSERT("Virtual supervisor external interrupt should be handled",
        excpt.triggered == true &&
        excpt.cause == CAUSE_SUPERVISOR_EXTERNAL_INTERRUPT
    );
    
    TEST_END();
}

// Hypervisor指令测试
bool hypervisor_load_store_test_1() {
    TEST_START();
    
    goto_priv(PRIV_M);
    setup_vm();
    
    goto_priv(PRIV_HS);
    setup_guest_vm();
    
    TEST_SETUP_EXCEPT();
    
    // 使用HLV指令加载Guest虚拟地址
    uint64_t guest_vaddr = 0x80002000;
    uint64_t value;
    
    __asm__ volatile(
        "hlv.d %0, (%1)" 
        : "=r"(value) 
        : "r"(guest_vaddr)
    );
    
    TEST_ASSERT("HLV instruction should work in HS mode",
        excpt.triggered == false
    );
    
    TEST_END();
}
'''
        
        return code
    
    def generate_pmp_tests(self):
        """生成PMP(物理内存保护)测试"""
        code = '''#include <rvh_test.h>
#include <page_tables.h>

// 基础PMP访问控制测试
bool pmp_basic_access_test_1() {
    TEST_START();
    
    goto_priv(PRIV_M);
    
    // 设置PMP区域0: 0x80000000-0x80010000, 只读
    uint64_t pmp_addr = 0x80010000 >> 2;  // PMP地址右移2位
    CSRW(CSR_PMPADDR0, pmp_addr);
    CSRW(CSR_PMPCFG0, PMP_R | PMP_NAPOT);  // NAPOT模式，只读
    
    goto_priv(PRIV_S);
    TEST_SETUP_EXCEPT();
    
    // 尝试读取被保护的内存区域
    volatile uint64_t *addr = (uint64_t*)0x80008000;
    uint64_t value = *addr;
    
    TEST_ASSERT("PMP should allow read access",
        excpt.triggered == false
    );
    
    TEST_END();
}

bool pmp_write_violation_test_1() {
    TEST_START();
    
    goto_priv(PRIV_M);
    
    // 设置PMP区域0: 只读权限
    uint64_t pmp_addr = 0x80010000 >> 2;
    CSRW(CSR_PMPADDR0, pmp_addr);
    CSRW(CSR_PMPCFG0, PMP_R | PMP_NAPOT);
    
    goto_priv(PRIV_S);
    TEST_SETUP_EXCEPT();
    
    // 尝试写入只读区域
    volatile uint64_t *addr = (uint64_t*)0x80008000;
    *addr = 0x12345678;
    
    TEST_ASSERT("PMP should prevent write access to read-only region",
        excpt.triggered == true &&
        excpt.cause == CAUSE_STORE_ACCESS_FAULT
    );
    
    TEST_END();
}

bool pmp_execute_test_1() {
    TEST_START();
    
    goto_priv(PRIV_M);
    
    // 设置PMP区域: 可执行权限
    uint64_t pmp_addr = 0x80010000 >> 2;
    CSRW(CSR_PMPADDR0, pmp_addr);
    CSRW(CSR_PMPCFG0, PMP_X | PMP_NAPOT);
    
    goto_priv(PRIV_S);
    TEST_SETUP_EXCEPT();
    
    // 跳转到被保护的可执行区域
    void (*func_ptr)(void) = (void*)0x80008000;
    func_ptr();
    
    TEST_ASSERT("PMP should allow execution in executable region",
        excpt.triggered == false
    );
    
    TEST_END();
}

bool pmp_tor_mode_test_1() {
    TEST_START();
    
    goto_priv(PRIV_M);
    
    // 设置PMP TOR模式: 地址范围 [pmpaddr0, pmpaddr1)
    CSRW(CSR_PMPADDR0, 0x80000000 >> 2);
    CSRW(CSR_PMPADDR1, 0x80010000 >> 2);
    CSRW(CSR_PMPCFG0, PMP_R | PMP_W | PMP_TOR);
    
    goto_priv(PRIV_U);
    TEST_SETUP_EXCEPT();
    
    // 访问TOR范围内的地址
    volatile uint64_t *addr = (uint64_t*)0x80008000;
    uint64_t value = *addr;
    
    TEST_ASSERT("PMP TOR mode should allow access within range",
        excpt.triggered == false
    );
    
    TEST_END();
}

bool pmp_lock_test_1() {
    TEST_START();
    
    goto_priv(PRIV_M);
    
    // 设置并锁定PMP条目
    CSRW(CSR_PMPADDR0, 0x80010000 >> 2);
    CSRW(CSR_PMPCFG0, PMP_R | PMP_L | PMP_NAPOT);  // 设置锁定位
    
    TEST_SETUP_EXCEPT();
    
    // 尝试修改已锁定的PMP条目
    CSRW(CSR_PMPCFG0, PMP_R | PMP_W | PMP_NAPOT);
    
    uint64_t cfg_after = CSRR(CSR_PMPCFG0);
    
    TEST_ASSERT("Locked PMP entry should not be modifiable",
        (cfg_after & PMP_W) == 0  // 写权限不应该被设置
    );
    
    TEST_END();
}
'''
        
        return code
    
    def generate_csr_privilege_tests(self):
        """生成CSR访问权限测试"""
        code = '''#include <rvh_test.h>
#include <page_tables.h>

// M模式独有CSR访问测试
bool machine_only_csr_test_1() {
    TEST_START();
    
    goto_priv(PRIV_S);
    TEST_SETUP_EXCEPT();
    
    // S模式尝试访问M模式独有的CSR
    CSRR(CSR_MSTATUS);
    
    TEST_ASSERT("S-mode should not access machine-only CSR",
        excpt.triggered == true &&
        excpt.cause == CAUSE_ILLEGAL_INSTRUCTION
    );
    
    TEST_END();
}

bool machine_only_csr_test_2() {
    TEST_START();
    
    goto_priv(PRIV_U);
    TEST_SETUP_EXCEPT();
    
    // U模式尝试访问M模式独有的CSR
    CSRR(CSR_MIE);
    
    TEST_ASSERT("U-mode should not access machine-only CSR",
        excpt.triggered == true &&
        excpt.cause == CAUSE_ILLEGAL_INSTRUCTION
    );
    
    TEST_END();
}

// 只读CSR写入测试
bool readonly_csr_write_test_1() {
    TEST_START();
    
    goto_priv(PRIV_M);
    TEST_SETUP_EXCEPT();
    
    // 尝试写入只读CSR (如mvendorid)
    CSRW(CSR_MVENDORID, 0x12345678);
    
    TEST_ASSERT("Writing to read-only CSR should cause illegal instruction exception",
        excpt.triggered == true &&
        excpt.cause == CAUSE_ILLEGAL_INSTRUCTION
    );
    
    TEST_END();
}

// WARL字段测试
bool warl_field_test_1() {
    TEST_START();
    
    goto_priv(PRIV_M);
    
    // 读取当前mstatus值
    uint64_t mstatus_orig = CSRR(CSR_MSTATUS);
    
    // 尝试写入无效的WARL值
    CSRW(CSR_MSTATUS, 0xFFFFFFFFFFFFFFFF);
    uint64_t mstatus_after = CSRR(CSR_MSTATUS);
    
    // 恢复原值
    CSRW(CSR_MSTATUS, mstatus_orig);
    
    TEST_ASSERT("WARL fields should filter invalid values",
        mstatus_after != 0xFFFFFFFFFFFFFFFF
    );
    
    TEST_END();
}

// CSR访问权限委托测试
bool csr_access_delegation_test_1() {
    TEST_START();
    
    goto_priv(PRIV_M);
    // 不启用时间CSR访问权限
    CSRC(CSR_MCOUNTEREN, MCOUNTEREN_TM);
    
    goto_priv(PRIV_S);
    TEST_SETUP_EXCEPT();
    
    // S模式尝试访问时间CSR
    CSRR(CSR_TIME);
    
    TEST_ASSERT("S-mode should not access time CSR when mcounteren.TM=0",
        excpt.triggered == true &&
        excpt.cause == CAUSE_ILLEGAL_INSTRUCTION
    );
    
    TEST_END();
}

bool csr_access_delegation_test_2() {
    TEST_START();
    
    goto_priv(PRIV_M);
    // 启用时间CSR访问权限
    CSRS(CSR_MCOUNTEREN, MCOUNTEREN_TM);
    
    goto_priv(PRIV_S);
    TEST_SETUP_EXCEPT();
    
    // S模式访问时间CSR
    uint64_t time_val = CSRR(CSR_TIME);
    
    TEST_ASSERT("S-mode should access time CSR when mcounteren.TM=1",
        excpt.triggered == false &&
        time_val > 0
    );
    
    TEST_END();
}
'''
        
        return code
    
    def generate_all_missing_tests(self):
        """生成所有缺失的测试文件"""
        tests = {
            "interrupt_tests.c": self.generate_interrupt_tests(),
            "hypervisor_tests.c": self.generate_hypervisor_tests(), 
            "pmp_tests.c": self.generate_pmp_tests(),
            "csr_privilege_tests.c": self.generate_csr_privilege_tests()
        }
        
        for filename, code in tests.items():
            file_path = self.base_path / filename
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(code)
            print(f"✅ 生成测试文件: {filename}")
        
        # 更新Makefile
        self.update_makefile(list(tests.keys()))
        
        # 生成测试注册建议
        self.generate_test_registration_suggestions(tests)
    
    def update_makefile(self, test_files):
        """更新Makefile以包含新的测试文件"""
        makefile_path = self.base_path / "Makefile"
        
        # 添加新的源文件到c_srcs
        new_files = ' '.join([f for f in test_files])
        print(f"📝 请将以下文件添加到Makefile的c_srcs中:")
        print(f"   {new_files}")
    
    def generate_test_registration_suggestions(self, tests):
        """生成测试注册建议"""
        print("\\n📋 建议添加到test_register.c的测试注册:")
        print("="*60)
        
        for filename, code in tests.items():
            module_name = filename.replace('.c', '')
            print(f"\\n// {module_name.upper()}模块测试")
            
            # 从代码中提取函数名
            import re
            functions = re.findall(r'bool (\\w+)\\(\\)', code)
            for func in functions:
                print(f"// TEST_REGISTER({func});")

if __name__ == "__main__":
    generator = PrivilegedTestGenerator()
    generator.generate_all_missing_tests()
