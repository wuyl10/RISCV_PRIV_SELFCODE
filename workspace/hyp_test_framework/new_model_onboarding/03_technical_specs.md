# RISC-V 特权指令测试 - 技术规范文档

## 🔧 核心技术架构

### 系统架构图
```
┌─────────────────────────────────────────────────────────────┐
│                    RISC-V HYP_TEST Framework                │
├─────────────────────────────────────────────────────────────┤
│  Application Layer: AI Generated Privilege Tests           │
│  ├── ai_privileged_instruction_tests.c (核心指令)          │
│  ├── ai_privileged_combinations.c (边界组合)               │
│  └── test_register.c (测试注册管理)                        │
├─────────────────────────────────────────────────────────────┤
│  Framework Layer: HYP_TEST Core                            │
│  ├── rvh_test.h (测试框架API)                              │
│  ├── page_tables.h (内存管理)                              │
│  ├── csrs.h (CSR定义)                                      │
│  └── instruction.c (指令封装)                              │
├─────────────────────────────────────────────────────────────┤
│  Platform Layer: Spike Simulator                           │
│  ├── syscalls.c (系统调用)                                │
│  ├── handlers.S (异常处理)                                 │
│  └── boot.S (启动代码)                                     │
├─────────────────────────────────────────────────────────────┤
│  Hardware Layer: RISC-V RV64IMAFDC                         │
│  └── ISA: RV64IMAFDC_smstateen_zicntr_sstc_svpbmt         │
└─────────────────────────────────────────────────────────────┘
```

### ISA配置详情
```
Base ISA: RV64I (64位基础整数)
Extensions:
  - M: 乘除法扩展
  - A: 原子操作扩展  
  - F: 单精度浮点
  - D: 双精度浮点
  - C: 压缩指令扩展
  
Privileged Extensions:
  - smstateen: 状态使能扩展
  - zicntr: 基础计数器
  - sstc: 监管模式时间比较器
  - svpbmt: 页基内存类型

NOT SUPPORTED:
  - H: Hypervisor扩展 (明确不支持!)
```

## 📋 API参考手册

### 测试框架核心API

#### 测试生命周期管理
```c
// 测试开始 - 初始化测试环境
TEST_START()

// 测试结束 - 清理并返回结果
TEST_END("测试名称")

// 断言检查 - 验证条件
TEST_ASSERT("描述信息", boolean_condition)

// 异常处理设置
TEST_SETUP_EXCEPT()
```

#### 特权级控制
```c
// 切换到Machine模式
goto_priv(PRIV_M)

// 切换到Supervisor模式  
goto_priv(PRIV_S)

// 切换到User模式
goto_priv(PRIV_U)

// 重置系统状态
reset_state()
```

#### CSR操作API
```c
// CSR读取
uint64_t value = CSRR(CSR_MSTATUS);

// CSR写入
CSRW(CSR_MSTATUS, value);

// CSR位设置
CSRS(CSR_MSTATUS, (1ULL << 21));

// CSR位清除
CSRC(CSR_MSTATUS, (1ULL << 21));
```

#### 调试和信息输出
```c
// 基础信息输出
INFO("描述: %s", string);
INFO("数值: 0x%llx", value);

// CSR状态打印
INFO_PRINT_CSR(CSR_MSTATUS);

// 异常状态打印
INFO_PRINT_XCEPT();

// 变量值打印
INFO_PRINT(variable_name);
```

### 特权指令封装函数

#### 控制转移指令
```c
// Machine Return - 从M模式返回
mret_code()

// Supervisor Return - 从S模式返回  
sret_code()

// Environment Call - 环境调用
ecall_code()

// Environment Break - 断点
ebreak()
```

#### 内存管理指令
```c
// SFENCE.VMA - 虚拟内存屏障
sfence_vma()           // 全局刷新
sfence_va()            // 指定地址
sfence_vmid()          // 指定VMID
sfence_vma_vmid()      // 地址+VMID

// FENCE - 内存屏障
fence_iorw_iorw()      // I/O和内存屏障
```

#### 状态管理指令
```c
// WFI - 等待中断 (谨慎使用!)
wfi()                  // 可能导致卡死
```

## 🏷️ 重要数据结构

### 异常状态结构
```c
struct {
    bool triggered;      // 异常是否触发
    uint64_t cause;      // 异常原因
    uint64_t tval;       // 异常值
    uint64_t tval2;      // 第二异常值
    uint64_t tinst;      // 异常指令
    int priv;           // 异常发生的特权级
} excpt;
```

### 关键CSR寄存器
```c
// Machine模式CSR
#define CSR_MSTATUS    0x300    // Machine状态
#define CSR_MISA       0x301    // Machine ISA
#define CSR_MIE        0x304    // Machine中断使能
#define CSR_MTVEC      0x305    // Machine异常向量
#define CSR_MEPC       0x341    // Machine异常PC
#define CSR_MCAUSE     0x342    // Machine异常原因
#define CSR_MTVAL      0x343    // Machine异常值

// Supervisor模式CSR
#define CSR_SSTATUS    0x100    // Supervisor状态
#define CSR_SIE        0x104    // Supervisor中断使能
#define CSR_STVEC      0x105    // Supervisor异常向量
#define CSR_SEPC       0x141    // Supervisor异常PC
#define CSR_SCAUSE     0x142    // Supervisor异常原因
#define CSR_STVAL      0x143    // Supervisor异常值
```

### 异常原因码
```c
#define CAUSE_ECM           11    // M模式环境调用
#define CAUSE_ECS           9     // S模式环境调用  
#define CAUSE_ECU           8     // U模式环境调用
#define CAUSE_BREAKPOINT    3     // 断点异常
#define CAUSE_ILLEGAL_INST  2     // 非法指令
#define CAUSE_INST_FAULT    1     // 指令访问错误
```

## ⚡ 性能和优化

### 编译优化
```makefile
# 当前编译标志
CFLAGS = -march=rv64imacfd_zicsr_zicbom -mabi=lp64 -g3 -mcmodel=medany -O3

# 关键优化点:
-O3                    # 最高级别优化
-mcmodel=medany        # 中等内存模型
-g3                    # 完整调试信息
```

### 测试执行效率
- **总测试数**: 11个AI测试
- **执行时间**: < 10秒 (在spike上)
- **内存使用**: 最小化静态分配
- **无死循环**: WFI等危险指令已处理

### 调试级别控制
```c
// 日志级别定义
#define LOG_ERROR   0
#define LOG_WARN    1  
#define LOG_INFO    2
#define LOG_VERBOSE 3

// 当前级别: LOG_INFO
-D LOG_LEVEL=LOG_INFO
```

## 🧪 测试模式和策略

### 1. 单指令测试模式
- **目标**: 验证单个特权指令的基本功能
- **策略**: 正常执行路径 + 边界条件
- **覆盖**: MRET, SRET, SFENCE.VMA, WFI, ECALL, EBREAK

### 2. 组合测试模式  
- **目标**: 验证指令间的交互和状态一致性
- **策略**: 多指令序列 + 状态验证
- **覆盖**: CSR访问, 异常处理, 权限检查

### 3. 边界条件测试模式
- **目标**: 验证极端情况和错误处理
- **策略**: 无效参数 + 状态边界
- **覆盖**: MPP/SPP边界, CSR符号扩展

### 4. 符合性测试模式
- **目标**: 确保符合RISC-V特权手册
- **策略**: 规范要求验证
- **覆盖**: 所有规范定义的行为

## 🔍 问题诊断指南

### 编译问题
```bash
# 常见错误1: 平台未定义
make: *** Undefined platform
# 解决: 使用 make PLAT=spike

# 常见错误2: 头文件缺失
error: 'CSR_MSTATUS' undeclared
# 解决: 添加 #include <rvh_test.h>

# 常见错误3: 函数未定义
undefined reference to 'ai_test_xxx'
# 解决: 在Makefile中添加源文件
```

### 运行时问题
```bash
# 问题1: 测试卡死
# 可能原因: WFI指令实际执行
# 解决: 检查WFI测试实现

# 问题2: 异常未触发
# 可能原因: TEST_SETUP_EXCEPT()缺失
# 解决: 在测试前调用异常设置

# 问题3: CSR值不匹配
# 可能原因: 符号扩展或平台特定行为
# 解决: 检查是否需要处理64位扩展
```

### 测试失败分析
```c
// 添加详细调试
INFO("测试步骤: %d", step);
INFO("期望值: 0x%llx, 实际值: 0x%llx", expected, actual);
INFO_PRINT_CSR(CSR_MSTATUS);

// 检查异常状态
if (excpt.triggered) {
    INFO("异常触发 - cause: 0x%llx", excpt.cause);
} else {
    INFO("异常未触发");
}
```

## 📈 项目演进路线

### 已完成 ✅
- 核心特权指令测试实现
- H扩展清理和优化  
- 边界条件全面覆盖
- RISC-V规范符合性验证
- 完整的调试和错误处理

### 进行中 🔄
- 性能优化和测试精简
- 文档完善和知识传承
- 新模型快速上手流程

### 未来计划 🚀  
- 扩展到其他RISC-V平台
- 增加更多边界条件测试
- 自动化测试报告生成
- 集成到CI/CD流程

---

**技术要点总结**: 这是一个高质量的RISC-V特权指令测试框架，重点关注正确性、完整性和规范符合性。任何修改都应该保持这些核心原则。
