# RISC-V特权架构学习文档 - 用于HYP_TEST用例开发

## 1. 特权级别基础

### 1.1 RISC-V特权级别
```
Level  Encoding  Name              Abbreviation
0      00        User/Application  U
1      01        Supervisor        S  
2      10        Reserved          -
3      11        Machine           M
```

### 1.2 虚拟化扩展下的特权级别
- **HS模式**: Hypervisor-extended Supervisor mode
- **HU模式**: Hypervisor-extended User mode  
- **VS模式**: Virtual Supervisor mode
- **VU模式**: Virtual User mode

## 2. Stateen扩展详解

### 2.1 扩展概述
- **Smstateen**: Machine级别的状态使能扩展
- **Ssstateen**: Supervisor级别的状态使能扩展
- **目的**: 控制对扩展状态的访问，防止covert channels

### 2.2 CSR寄存器
```
Machine级别:   mstateen0-3 (0x30C-0x30F)
Supervisor级别: sstateen0-3 (0x10C-0x10F)  
Hypervisor级别: hstateen0-3 (0x60C-0x60F)
```

### 2.3 mstateen0/sstateen0/hstateen0 位定义
```
Bit 63: SE0     - 控制对stateen CSR的访问
Bit 62: ENVCFG  - 控制对环境配置CSR的访问
Bit 60: CSRIND  - 控制对CSR间接访问的状态
Bit 59: AIA     - 控制对高级中断架构状态的访问
Bit 58: IMSIC   - 控制对IMSIC状态的访问  
Bit 57: CONTEXT - 控制对调试触发器上下文的访问
Bit 56: P1P13   - 控制对特权规范1.13特性的访问
Bit 55: SRMCFG  - 控制对QoS配置的访问
Bit 54: CTR     - 控制对计数器的访问
Bit 2:  JVT     - 控制对跳转向量表的访问
Bit 1:  FCSR    - 控制对浮点控制状态的访问  
Bit 0:  C       - 控制对所有自定义状态的访问
```

### 2.4 C位(Custom State Control)
- **功能**: 控制对任何和所有自定义状态(custom state)的访问
- **重要**: C位本身不是自定义状态，它是标准CSR的标准字段
- **访问控制逻辑**:
  - 当mstateen0.C=0: HS/HU/VS/VU模式访问自定义CSR触发非法指令异常
  - 当mstateen0.C=1, sstateen0.C=0: HU/VU模式访问自定义CSR触发非法指令异常
  - 当mstateen0.C=1, sstateen0.C=1: HU/VU模式可正常访问自定义CSR

## 3. CSR访问控制机制

### 3.1 CSR地址约定
- **高4位(csr[11:8])**: 编码读写权限和最低访问特权级别
- **csr[11:10]**: 00/01/10=读写, 11=只读
- **csr[9:8]**: 编码最低访问特权级别

### 3.2 异常处理
- **非法指令异常**: 访问不存在或权限不足的CSR时触发
- **虚拟指令异常**: 在VS/VU模式下，某些情况下触发虚拟指令异常而非非法指令异常

## 4. HYP_TEST用例开发指南

### 4.1 测试结构模板
```c
bool test_function_name() {
    TEST_START();
    
    // 设置初始特权级别和CSR状态
    goto_priv(PRIV_M);
    CSRS/CSRC(CSR_MSTATEEN0, MSTATEEN_bits);
    CSRS/CSRC(CSR_SSTATEEN0, MSTATEEN_bits);
    
    // 切换到目标特权级别
    goto_priv(target_priv);
    
    // 准备异常捕获
    TEST_SETUP_EXCEPT();
    
    // 执行可能触发异常的指令
    CSRR/CSRW(target_csr);
    
    // 验证结果
    TEST_ASSERT("描述信息",
        expected_condition
    );
    
    TEST_END();
}
```

### 4.2 Stateen测试场景
1. **C位控制测试**:
   - mstateen.C=0时各级别访问自定义CSR
   - mstateen.C=1, sstateen.C=0时的访问控制
   - mstateen.C=1, sstateen.C=1时的正常访问

2. **其他位控制测试**:
   - ENVCFG位控制环境配置CSR访问
   - SE0位控制stateen CSR本身的访问
   - 各扩展特定位的访问控制

### 4.3 常用CSR定义
```c
#define CSR_MSTATEEN0  0x30C
#define CSR_SSTATEEN0  0x10C  
#define CSR_HSTATEEN0  0x60C

#define MSTATEEN_C     (1ULL << 0)
#define MSTATEEN_FCSR  (1ULL << 1)
#define MSTATEEN_JVT   (1ULL << 2)
#define MSTATEEN_ENVCFG (1ULL << 62)
#define MSTATEEN_SE0   (1ULL << 63)
```

### 4.4 异常码定义
```c
#define CAUSE_ILI      2    // Illegal Instruction
#define CAUSE_VIRT_INST 22  // Virtual Instruction
```

## 5. 编写用例时的注意事项

1. **异常准备**: 必须在可能触发异常的指令前调用`TEST_SETUP_EXCEPT()`
2. **特权级别切换**: 使用`goto_priv()`正确切换特权级别
3. **CSR存在性检查**: 确保访问的CSR在目标平台上存在
4. **ISA扩展依赖**: 确保测试环境支持相关扩展(如smstateen)
5. **复位状态**: 了解各CSR的复位初始值

## 6. 调试和验证

1. **Spike模拟器**: 使用正确的ISA字符串，包含所需扩展
2. **调试模式**: 使用`-d`标志进行单步调试
3. **日志级别**: 适当设置LOG_LEVEL获取详细信息

## 7. 示例测试用例

参考stateen_C_test_2的实现，这是一个标准的Stateen C位测试用例，展示了正确的测试结构和异常处理。
