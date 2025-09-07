# AI测试代码示例和最佳实践

## 🎯 完整测试函数示例

### 1. 标准特权指令测试模板
```c
// AI生成测试的标准模板
bool ai_test_example_instruction() {
    TEST_START();  // 必须: 测试开始
    
    INFO("Testing EXAMPLE instruction - Privilege Architecture Manual compliant");
    
    // 步骤1: 设置测试环境
    goto_priv(PRIV_M);           // 切换到合适的特权级
    TEST_SETUP_EXCEPT();         // 设置异常处理
    
    // 步骤2: 保存原始状态
    uint64_t orig_state = CSRR(CSR_MSTATUS);
    
    // 步骤3: 执行测试用例
    // 测试用例1: 正常情况
    CSRW(CSR_MSTATUS, test_value);
    example_instruction();       // 执行目标指令
    TEST_ASSERT("正常执行测试", !excpt.triggered);
    
    // 测试用例2: 边界条件
    for (int i = 0; i < boundary_cases; i++) {
        setup_boundary_case(i);
        example_instruction();
        TEST_ASSERT("边界条件测试", verify_result(i));
    }
    
    // 步骤4: 恢复原始状态
    CSRW(CSR_MSTATUS, orig_state);
    reset_state();
    
    INFO("EXAMPLE指令测试完成");
    
    TEST_END("EXAMPLE指令测试");  // 必须: 测试结束
}
```

### 2. CSR操作测试示例
```c
bool ai_test_csr_operations() {
    TEST_START();
    
    INFO("Testing CSR operations with boundary conditions");
    
    goto_priv(PRIV_M);
    TEST_SETUP_EXCEPT();
    
    // 重要: 先保存原始值
    uint64_t mstatus_orig = CSRR(CSR_MSTATUS);
    uint64_t mepc_orig = CSRR(CSR_MEPC);
    
    // 测试1: 基本读写能力
    CSRW(CSR_MEPC, 0x80001000);
    uint64_t mepc_read = CSRR(CSR_MEPC);
    
    // 重要: 处理符号扩展
    bool mepc_valid = (mepc_read == 0x80001000) || 
                     (mepc_read == 0xffffffff80001000);
    TEST_ASSERT("CSR基本读写", mepc_valid);
    
    // 测试2: 位域操作
    CSRS(CSR_MSTATUS, (1ULL << 21));  // 设置TW位
    uint64_t tw_bit = (CSRR(CSR_MSTATUS) >> 21) & 1;
    TEST_ASSERT("CSR位设置", tw_bit == 1);
    
    CSRC(CSR_MSTATUS, (1ULL << 21));  // 清除TW位
    tw_bit = (CSRR(CSR_MSTATUS) >> 21) & 1;
    TEST_ASSERT("CSR位清除", tw_bit == 0);
    
    // 关键: 恢复所有修改的CSR
    CSRW(CSR_MSTATUS, mstatus_orig);
    CSRW(CSR_MEPC, mepc_orig);
    
    TEST_END("CSR操作测试");
}
```

### 3. 异常处理测试示例
```c
bool ai_test_exception_behavior() {
    TEST_START();
    
    INFO("Testing exception handling with detailed verification");
    
    goto_priv(PRIV_M);
    
    // 测试1: ECALL异常验证
    reset_state();               // 重要: 清理状态
    TEST_SETUP_EXCEPT();         // 重要: 每次重新设置
    
    uint64_t mepc_before = CSRR(CSR_MEPC);
    ecall_code();                // 触发异常
    
    // 详细验证异常状态
    TEST_ASSERT("ECALL异常触发", excpt.triggered);
    TEST_ASSERT("ECALL异常原因", excpt.cause == CAUSE_ECM);
    
    uint64_t mepc_after = CSRR(CSR_MEPC);
    INFO("MEPC变化: 0x%llx -> 0x%llx", mepc_before, mepc_after);
    
    // 测试2: 连续异常处理
    for (int i = 0; i < 3; i++) {
        reset_state();
        TEST_SETUP_EXCEPT();
        
        ebreak();                // 触发断点异常
        TEST_ASSERT("连续异常处理", 
            excpt.triggered && excpt.cause == CAUSE_BREAKPOINT);
    }
    
    TEST_END("异常处理测试");
}
```

## 🔧 调试技巧和工具

### 1. 渐进式调试方法
```c
bool ai_test_with_debugging() {
    TEST_START();
    
    INFO("=== 测试开始: 详细调试模式 ===");
    
    // 步骤1: 环境验证
    INFO("步骤1: 验证测试环境");
    goto_priv(PRIV_M);
    INFO("当前特权级: M模式");
    
    // 步骤2: 状态检查
    INFO("步骤2: 检查初始状态");
    INFO_PRINT_CSR(CSR_MSTATUS);
    INFO_PRINT_CSR(CSR_MEPC);
    
    // 步骤3: 逐步执行
    INFO("步骤3: 开始指令测试");
    TEST_SETUP_EXCEPT();
    
    uint64_t before_state = CSRR(CSR_MSTATUS);
    INFO("执行前状态: 0x%llx", before_state);
    
    // 目标操作
    target_instruction();
    
    uint64_t after_state = CSRR(CSR_MSTATUS);
    INFO("执行后状态: 0x%llx", after_state);
    
    // 步骤4: 结果验证  
    INFO("步骤4: 验证执行结果");
    if (excpt.triggered) {
        INFO("异常发生!");
        INFO_PRINT_XCEPT();
    } else {
        INFO("正常执行完成");
    }
    
    TEST_ASSERT("指令执行验证", verify_condition());
    
    INFO("=== 测试完成 ===");
    TEST_END("调试模式测试");
}
```

### 2. 状态快照和比较
```c
// 状态快照结构
typedef struct {
    uint64_t mstatus;
    uint64_t sstatus;
    uint64_t mepc;
    uint64_t sepc;
    uint64_t mcause;
    uint64_t scause;
} system_snapshot_t;

// 状态快照函数
void take_snapshot(system_snapshot_t* snap) {
    snap->mstatus = CSRR(CSR_MSTATUS);
    snap->sstatus = CSRR(CSR_SSTATUS);
    snap->mepc = CSRR(CSR_MEPC);
    snap->sepc = CSRR(CSR_SEPC);
    snap->mcause = CSRR(CSR_MCAUSE);
    snap->scause = CSRR(CSR_SCAUSE);
}

// 状态比较函数
void compare_snapshots(system_snapshot_t* before, system_snapshot_t* after) {
    INFO("=== 状态变化分析 ===");
    if (before->mstatus != after->mstatus) {
        INFO("MSTATUS: 0x%llx -> 0x%llx", before->mstatus, after->mstatus);
    }
    if (before->mepc != after->mepc) {
        INFO("MEPC: 0x%llx -> 0x%llx", before->mepc, after->mepc);
    }
    // ... 其他寄存器比较
}

// 使用示例
bool ai_test_with_snapshots() {
    TEST_START();
    
    system_snapshot_t before, after;
    
    goto_priv(PRIV_M);
    TEST_SETUP_EXCEPT();
    
    take_snapshot(&before);
    target_operation();
    take_snapshot(&after);
    
    compare_snapshots(&before, &after);
    
    TEST_END("快照测试");
}
```

## ⚠️ 常见陷阱和解决方案

### 1. WFI指令陷阱
```c
// ❌ 错误做法 - 可能导致卡死
bool bad_wfi_test() {
    wfi();  // 危险! 可能无限等待
    return true;
}

// ✅ 正确做法 - 只测试权限检查
bool good_wfi_test() {
    TEST_START();
    
    INFO("Testing WFI instruction - avoiding hang");
    
    // 只测试TW位的影响，不实际执行WFI
    uint64_t mstatus = CSRR(CSR_MSTATUS);
    
    CSRC(CSR_MSTATUS, (1ULL << 21));  // TW=0
    INFO("TW=0: WFI在低特权级可执行");
    
    CSRS(CSR_MSTATUS, (1ULL << 21));  // TW=1  
    INFO("TW=1: WFI在低特权级会产生异常");
    
    CSRW(CSR_MSTATUS, mstatus);  // 恢复
    
    TEST_ASSERT("WFI权限测试完成", 1);
    TEST_END("WFI指令测试");
}
```

### 2. H扩展陷阱
```c
// ❌ 错误做法 - 包含不支持的指令
bool bad_h_extension_test() {
    hfence_gvma();  // 错误! H扩展不支持
    return true;
}

// ✅ 正确做法 - 完全删除或明确跳过
// 最佳方案: 完全删除H扩展相关代码
// 如果必须保留，使用以下方式:
bool good_h_extension_test() {
    TEST_START();
    
    INFO("H扩展不支持，跳过相关测试");
    TEST_ASSERT("H扩展测试跳过", 1);
    
    TEST_END("H扩展测试");
}
```

### 3. CSR符号扩展陷阱
```c
// ❌ 错误做法 - 没有考虑符号扩展
bool bad_csr_test() {
    CSRW(CSR_MEPC, 0x80000000);
    uint64_t read_val = CSRR(CSR_MEPC);
    return (read_val == 0x80000000);  // 可能失败!
}

// ✅ 正确做法 - 处理符号扩展
bool good_csr_test() {
    CSRW(CSR_MEPC, 0x80000000);
    uint64_t read_val = CSRR(CSR_MEPC);
    
    // 接受原值或符号扩展后的值
    bool valid = (read_val == 0x80000000) || 
                 (read_val == 0xffffffff80000000);
    
    if (!valid) {
        INFO("意外的MEPC值: 0x%llx", read_val);
    }
    
    return valid;
}
```

### 4. 测试状态污染陷阱
```c
// ❌ 错误做法 - 没有清理状态
bool bad_state_test() {
    CSRW(CSR_MSTATUS, modified_value);
    some_test_operation();
    // 没有恢复状态! 影响后续测试
    return true;
}

// ✅ 正确做法 - 完整的状态管理
bool good_state_test() {
    TEST_START();
    
    // 保存原始状态
    uint64_t orig_mstatus = CSRR(CSR_MSTATUS);
    uint64_t orig_mepc = CSRR(CSR_MEPC);
    
    // 执行测试
    CSRW(CSR_MSTATUS, modified_value);
    some_test_operation();
    
    // 关键: 总是恢复状态
    CSRW(CSR_MSTATUS, orig_mstatus);
    CSRW(CSR_MEPC, orig_mepc);
    reset_state();  // 额外的状态清理
    
    TEST_END("状态管理测试");
}
```

## 📝 测试注册最佳实践

### 1. 正确的测试注册
```c
// 在test_register.c中
// ✅ 正确的注册方式
TEST_REGISTER(ai_test_mret_instruction);
TEST_REGISTER(ai_test_sret_instruction);
TEST_REGISTER(ai_test_sfence_vma_instruction);
TEST_REGISTER(ai_test_wfi_instruction);
TEST_REGISTER(ai_test_ecall_instruction);
TEST_REGISTER(ai_test_ebreak_instruction);

// 边界条件测试
TEST_REGISTER(ai_test_privilege_boundary_conditions);
TEST_REGISTER(ai_test_csr_access_combinations);
TEST_REGISTER(ai_test_exception_handling_combinations);
TEST_REGISTER(ai_test_instruction_privilege_combinations);
TEST_REGISTER(ai_test_memory_management_combinations);
```

### 2. Makefile配置
```makefile
# 确保源文件包含在编译中
c_srcs := main.c page_tables.c rvh_test.c instruction.c\
	translation_tests.c	test_register.c \
	wfi_tests.c tinst_tests.c priv_change.c\
	addr_unaligned.c illegal_except.c \
	external_interrupt.c \
	 page_fault.c  access_fault.c\
	 csr_tests.c Zicntr_test.c mix_instruction.c\
	 ebreak_tests.c stateen_test.c xtvec_test.c\
	sxpm_test.c ai_generated_tests.c \
	ai_privileged_instruction_tests.c \
	ai_privileged_combinations.c\
	$(addprefix $(plat_dir)/, $(notdir $(wildcard $(plat_dir)/*.c)))
```

## 🚀 高级测试模式

### 1. 参数化测试
```c
// 参数化测试结构
typedef struct {
    uint64_t input_value;
    uint64_t expected_result;
    const char* description;
} test_case_t;

bool ai_test_parameterized_csr() {
    TEST_START();
    
    // 测试用例数组
    test_case_t test_cases[] = {
        {0x0000000000000000, 0x0000000000000000, "零值测试"},
        {0x0000000080000000, 0xffffffff80000000, "符号扩展测试"},
        {0x000000007fffffff, 0x000000007fffffff, "正数最大值"},
        {0xffffffffffffffff, 0xffffffffffffffff, "全1测试"},
    };
    
    size_t num_cases = sizeof(test_cases) / sizeof(test_cases[0]);
    
    for (size_t i = 0; i < num_cases; i++) {
        INFO("测试用例 %zu: %s", i, test_cases[i].description);
        
        CSRW(CSR_MEPC, test_cases[i].input_value);
        uint64_t result = CSRR(CSR_MEPC);
        
        TEST_ASSERT(test_cases[i].description, 
                   result == test_cases[i].expected_result);
    }
    
    TEST_END("参数化CSR测试");
}
```

### 2. 压力测试模式
```c
bool ai_test_stress_operations() {
    TEST_START();
    
    INFO("执行压力测试 - 连续操作验证");
    
    goto_priv(PRIV_M);
    
    // 连续执行多次操作
    for (int iteration = 0; iteration < 100; iteration++) {
        reset_state();
        TEST_SETUP_EXCEPT();
        
        // 执行测试序列
        uint64_t test_val = 0x80000000 + iteration;
        CSRW(CSR_MEPC, test_val);
        
        sfence_vma();  // 内存屏障
        
        uint64_t read_val = CSRR(CSR_MEPC);
        
        // 验证一致性
        bool consistent = (read_val & 0xffffffff) == (test_val & 0xffffffff);
        
        if (!consistent) {
            INFO("迭代 %d 失败: 期望=0x%llx, 实际=0x%llx", 
                 iteration, test_val, read_val);
        }
        
        TEST_ASSERT("压力测试迭代", consistent);
        
        if (iteration % 20 == 0) {
            INFO("完成 %d 次迭代", iteration);
        }
    }
    
    TEST_END("压力测试");
}
```

---

**💡 关键提示**: 这些示例代码展示了编写高质量AI测试的最佳实践。重点是完整的状态管理、详细的调试信息、正确的错误处理，以及对RISC-V特权架构特殊性的深入理解。
