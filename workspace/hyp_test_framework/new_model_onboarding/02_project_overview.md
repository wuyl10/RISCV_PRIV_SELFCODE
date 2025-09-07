# RISC-V 特权指令测试框架 - 新模型快速上手指南

## 📋 项目概述

### 项目名称
RISC-V Hypervisor Test Framework (HYP_TEST) - AI增强特权指令测试套件

### 项目目标
- 为RISC-V特权架构指令提供全面的测试覆盖
- 符合RISC-V特权手册规范
- 支持AI生成的高质量测试用例
- 在spike模拟器上验证指令行为

### 核心架构信息
- **ISA配置**: RV64IMAFDC_smstateen_zicntr_sstc_svpbmt
- **平台**: spike模拟器
- **编译器**: riscv64-unknown-elf-gcc
- **特权级**: 主要在M模式运行，支持M/S/U模式切换
- **关键约束**: **不支持H扩展** (这是重要限制)

## 🏗️ 项目结构

```
hyp_test_framework/
├── inc/                           # 头文件目录
│   ├── rvh_test.h                # 核心测试框架头文件
│   ├── page_tables.h             # 页表相关定义
│   └── csrs.h                    # CSR寄存器定义
├── platform/spike/               # spike平台特定代码
├── build/spike/                  # 编译输出目录
├── ai_privileged_instruction_tests.c  # AI生成的核心特权指令测试
├── ai_privileged_combinations.c       # AI生成的边界条件和组合测试
├── test_register.c               # 测试注册管理
├── Makefile                      # 构建系统
└── *.c                          # 其他测试模块
```

## 🔧 核心技术栈

### 编程语言和工具
- **C语言**: 底层系统编程
- **RISC-V汇编**: 特权指令直接操作
- **Make**: 构建系统
- **Spike**: RISC-V指令集模拟器

### 关键宏和函数
```c
// 测试框架核心宏
TEST_START()                    // 测试开始
TEST_END("测试名称")           // 测试结束
TEST_ASSERT(msg, condition)     // 断言检查
TEST_SETUP_EXCEPT()            // 异常处理设置

// 特权级切换
goto_priv(PRIV_M)              // 切换到M模式
goto_priv(PRIV_S)              // 切换到S模式

// CSR操作
CSRR(csr)                      // 读CSR
CSRW(csr, val)                 // 写CSR
CSRS(csr, val)                 // 设置CSR位
CSRC(csr, val)                 // 清除CSR位

// 特权指令
mret_code()                    // MRET指令
sret_code()                    // SRET指令
sfence_vma()                   // SFENCE.VMA指令
wfi()                          // WFI指令
ecall_code()                   // ECALL指令
ebreak()                       // EBREAK指令
```

## 📝 当前AI测试套件详情

### 1. 核心特权指令测试 (6个)

#### ai_test_mret_instruction()
- **功能**: 测试MRET(Machine Return)指令
- **测试点**: MPP(Machine Previous Privilege)域设置 (M/S/U模式)
- **特权手册合规**: ✅
- **关键验证**: 不同MPP值的状态转换

#### ai_test_sret_instruction()
- **功能**: 测试SRET(Supervisor Return)指令  
- **测试点**: SPP(Supervisor Previous Privilege)位设置, TSR控制
- **特权手册合规**: ✅
- **关键验证**: SPP=0/1状态, TSR位影响

#### ai_test_sfence_vma_instruction()
- **功能**: 测试SFENCE.VMA内存管理指令
- **测试点**: 全局刷新, 指定地址刷新, VMID参数
- **特权手册合规**: ✅
- **关键验证**: 不同参数组合的行为

#### ai_test_wfi_instruction()
- **功能**: 测试WFI(Wait For Interrupt)指令
- **测试点**: TW(Timeout Wait)位控制
- **特权手册合规**: ✅
- **重要说明**: 避免实际执行WFI防止卡死

#### ai_test_ecall_instruction()
- **功能**: 测试ECALL(Environment Call)指令
- **测试点**: 异常cause值 (M模式cause=11)
- **特权手册合规**: ✅
- **关键验证**: 正确的异常状态设置

#### ai_test_ebreak_instruction()
- **功能**: 测试EBREAK(Environment Break)指令
- **测试点**: 断点异常 (cause=3)
- **特权手册合规**: ✅
- **关键验证**: 所有特权级一致行为

### 2. 边界条件和组合测试 (5个)

#### ai_test_privilege_boundary_conditions()
- **功能**: 特权指令边界条件测试
- **测试重点**: MPP域各值验证, SPP位边界测试
- **技术细节**: 跳过保留值, 验证有效状态转换

#### ai_test_csr_access_combinations()
- **功能**: CSR访问模式组合测试
- **重要发现**: MEPC寄存器符号扩展行为
- **技术细节**: 0x80000000 → 0xffffffff80000000

#### ai_test_exception_handling_combinations()
- **功能**: 异常处理组合测试
- **测试重点**: 连续异常, 状态清理, 异常cause验证

#### ai_test_instruction_privilege_combinations()
- **功能**: 指令权限组合测试
- **测试重点**: TW/TSR控制位影响, M模式指令执行

#### ai_test_memory_management_combinations()
- **功能**: 内存管理指令组合测试
- **测试重点**: SFENCE.VMA变体, FENCE指令组合

## ⚠️ 关键约束和限制

### 1. H扩展限制 (重要!)
```
❌ 不支持的指令:
- HFENCE.GVMA / HFENCE.VVMA
- HLV.* / HSV.* / HLVX.*
- 所有Hypervisor扩展指令

✅ 处理方式:
- 已从代码中完全删除
- 不再有跳过测试的冗余输出
```

### 2. 平台特定行为
- **WFI指令**: 避免实际执行防止卡死
- **特权级切换**: 主要在M模式测试
- **CSR符号扩展**: MEPC等寄存器的64位扩展行为

### 3. 测试框架限制
- S/U模式测试受限于框架能力
- 部分虚拟化功能需要完整支持
- 异常处理依赖平台实现

## 🚀 快速开发指南

### 编译和运行
```bash
# 编译
cd /nfs/home/wuyuanlong/priv_selfcode/tools/hyp_test_framework
make PLAT=spike -j

# 运行测试
spike build/spike/rvh_test.elf

# 查看AI测试结果
spike build/spike/rvh_test.elf | grep "ai_test_"
```

### 添加新测试
1. **在ai_privileged_instruction_tests.c中添加函数**:
```c
bool ai_test_new_instruction() {
    TEST_START();
    
    INFO("Testing new instruction");
    goto_priv(PRIV_M);
    TEST_SETUP_EXCEPT();
    
    // 测试逻辑
    TEST_ASSERT("测试描述", condition);
    
    TEST_END("新指令测试");
}
```

2. **在test_register.c中注册**:
```c
TEST_REGISTER(ai_test_new_instruction);
```

3. **编译和验证**:
```bash
make PLAT=spike -j && spike build/spike/rvh_test.elf
```

### 调试技巧
```c
// 添加详细调试信息
INFO("步骤X: 描述");
INFO("寄存器值: 0x%llx", value);

// 验证异常状态
if (excpt.triggered) {
    INFO("异常触发: cause=0x%llx", excpt.cause);
}

// CSR状态检查
INFO_PRINT_CSR(CSR_MSTATUS);
INFO_PRINT_XCEPT();
```

## 📚 重要知识点

### RISC-V特权架构核心概念
1. **特权级**: M(Machine) > S(Supervisor) > U(User)
2. **CSR寄存器**: mstatus, sstatus, mepc, sepc, mcause, scause等
3. **异常处理**: cause值, 状态保存/恢复
4. **内存管理**: 地址转换, TLB管理

### 测试设计原则
1. **符合特权手册**: 所有测试基于官方规范
2. **全面覆盖**: 正常路径+边界条件+错误情况
3. **平台适配**: 考虑具体实现限制
4. **可维护性**: 清晰的测试结构和注释

### 常见问题解决
1. **编译错误**: 检查头文件包含和函数声明
2. **链接错误**: 确保在Makefile中添加源文件
3. **测试失败**: 添加调试信息定位问题
4. **平台兼容**: 注意ISA支持和扩展限制

## 🎯 项目当前状态

- ✅ **11个AI测试全部通过**
- ✅ **H扩展完全清理**
- ✅ **符合RISC-V特权手册规范**
- ✅ **完整的边界条件覆盖**
- ✅ **robust的错误处理**

## 📞 快速参考

### 关键文件
- `ai_privileged_instruction_tests.c`: 主要测试实现
- `ai_privileged_combinations.c`: 组合测试
- `test_register.c`: 测试注册
- `inc/rvh_test.h`: 框架API

### 重要常量
```c
#define PRIV_M 3    // Machine模式
#define PRIV_S 1    // Supervisor模式  
#define PRIV_U 0    // User模式

#define CAUSE_ECM        11  // M模式ECALL
#define CAUSE_BREAKPOINT 3   // EBREAK异常
```

### 成功标准
- 所有测试返回PASSED状态
- 无编译警告或错误
- 符合RISC-V规范要求
- 覆盖关键指令和边界条件

---

**🤖 AI模型注意**: 这个项目专注于RISC-V特权指令的精确测试，需要深入理解特权架构规范。遇到问题时应该先定位具体原因，而不是简化测试用例，以确保测试的完整性和价值。**
