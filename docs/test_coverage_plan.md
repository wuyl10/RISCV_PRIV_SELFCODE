# RISC-V特权架构测试覆盖计划

## 总体目标
基于RISC-V特权架构手册，系统性地为所有可测试的特权特性编写HYP_TEST用例

## 模块划分

### 1. 基础特权级别测试 (basic_privilege)
- **特权级别切换测试**
  - M -> S -> U 级别切换
  - 虚拟化模式: HS, HU, VS, VU
  - 非法特权级别切换异常

- **特权指令访问控制**
  - 每个特权级别下的指令执行权限
  - 跨级别指令执行异常测试

### 2. CSR访问控制测试 (csr_access_control)
- **基础CSR访问权限**
  - Machine级CSR (0x3xx): mstatus, mie, mip, mepc, mcause等
  - Supervisor级CSR (0x1xx): sstatus, sie, sip, sepc, scause等
  - User级CSR (0x0xx, 0x8xx): cycle, time, instret等
  - Hypervisor级CSR (0x6xx): hstatus, hedeleg, hideleg等

- **CSR访问异常测试**
  - 低特权级别访问高特权级别CSR
  - 访问不存在的CSR
  - 只读CSR的写访问

### 3. Stateen扩展测试 (stateen_extension)
- **mstateen0-3寄存器测试**
  - C位控制自定义状态访问
  - FCSR位控制浮点状态访问  
  - JVT位控制跳转向量表访问
  - ENVCFG位控制环境配置访问
  - SE0位控制stateen寄存器访问

- **多级Stateen控制测试**
  - mstateen -> sstateen -> 用户级访问链
  - mstateen -> hstateen -> 虚拟机访问链
  - 不同位组合的访问控制逻辑

### 4. 异常和中断处理测试 (exception_interrupt)
- **异常类型测试**
  - 指令地址未对齐异常
  - 指令访问故障异常  
  - 非法指令异常
  - 断点异常
  - 加载地址未对齐异常
  - 加载访问故障异常
  - 存储地址未对齐异常
  - 存储访问故障异常
  - 环境调用异常 (U/S/M模式)
  - 指令页面故障异常
  - 加载页面故障异常
  - 存储页面故障异常

- **中断处理测试**
  - 软件中断 (MSI, SSI, USI)
  - 定时器中断 (MTI, STI, UTI)  
  - 外部中断 (MEI, SEI, UEI)
  - 中断委托测试
  - 中断优先级测试

### 5. 内存管理测试 (memory_management)
- **页表转换测试**
  - Sv39, Sv48, Sv57页表格式
  - 虚拟地址转换
  - 页表权限检查 (R/W/X/U)
  - TLB刷新指令测试

- **内存保护测试**
  - PMP (Physical Memory Protection)
  - 内存访问权限违规
  - 地址范围保护

### 6. 虚拟化扩展测试 (hypervisor_extension)
- **H扩展基础功能**
  - 客户机物理地址转换
  - 两阶段地址转换
  - 虚拟化异常委托
  - Guest中断处理

- **虚拟化CSR测试**
  - hstatus, hedeleg, hideleg
  - htval, htinst, hgatp
  - 虚拟化环境配置

### 7. 计数器和性能监控 (counters_performance)
- **基础计数器**
  - cycle, time, instret计数器
  - 计数器使能控制 (mcounteren, scounteren)
  - 计数器抑制 (mcountinhibit)

- **性能计数器**
  - HPM计数器 (mhpmcounter3-31)
  - 事件选择器 (mhpmevent3-31)
  - 性能监控权限控制

### 8. 环境配置测试 (environment_config)
- **menvcfg寄存器测试**
  - STCE位 (Supervisor Timer Counter Enable)
  - PBMTE位 (Page-Based Memory Types Enable)
  - CDE位 (Counter Delegation Enable)

- **senvcfg寄存器测试**
  - 环境配置继承和覆盖
  - 配置位的访问控制

### 9. 原子操作和同步测试 (atomic_sync)
- **A扩展原子指令**
  - AMO指令权限测试
  - 原子操作的内存访问检查
  - Load-Reserved/Store-Conditional

### 10. 自定义扩展测试 (custom_extensions)
- **自定义CSR访问**
  - 用户自定义CSR (0x800-0x8FF)
  - 监管自定义CSR (0x5C0-0x5FF)
  - 机器自定义CSR (0xFC0-0xFFF)
  - 管理程序自定义CSR (0xE00-0xEFF)

- **自定义指令测试**
  - 自定义指令的特权级别控制
  - Stateen.C位对自定义扩展的控制

## 实施策略

### 阶段1: 核心模块 (Week 1-2)
1. basic_privilege - 基础特权级别测试
2. csr_access_control - CSR访问控制  
3. stateen_extension - Stateen扩展完整测试

### 阶段2: 异常处理 (Week 3)
4. exception_interrupt - 异常和中断处理

### 阶段3: 内存管理 (Week 4)
5. memory_management - 内存管理和保护

### 阶段4: 高级特性 (Week 5-6)
6. hypervisor_extension - 虚拟化扩展
7. counters_performance - 计数器和性能监控
8. environment_config - 环境配置

### 阶段5: 扩展支持 (Week 7)
9. atomic_sync - 原子操作
10. custom_extensions - 自定义扩展

## 代码组织结构
```
priv_selfcode/
├── src/
│   ├── test_modules/
│   │   ├── basic_privilege/
│   │   ├── csr_access_control/
│   │   ├── stateen_extension/
│   │   ├── exception_interrupt/
│   │   ├── memory_management/
│   │   ├── hypervisor_extension/
│   │   ├── counters_performance/
│   │   ├── environment_config/
│   │   ├── atomic_sync/
│   │   └── custom_extensions/
│   └── generators/
│       └── module_specific_generators/
└── tools/
    └── hyp_test_framework/
        └── generated_tests/
```

## 质量保证
- 每个模块至少100个测试用例
- 覆盖正常路径和异常路径
- 自动化验证和回归测试
- 与RISC-V特权规范完全对齐
