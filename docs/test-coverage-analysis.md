# 现有HYP_TEST用例覆盖分析报告

## 1. 已实现的测试模块分析

### 1.1 Stateen扩展测试 (stateen_test.c) - 15个测试
```
✅ stateen_C_test_1-7:     Custom State (C位) 访问控制测试
✅ stateen_ENVCFG_test_1-3: Environment Configuration 访问控制测试  
✅ stateen_SE0_test_1-4:   State Enable 0 访问控制测试
✅ stateen_test_1:         Stateen CSR位设置测试
```

### 1.2 地址转换测试 (translation_tests.c)
```
✅ 二阶段地址转换 (Two-stage translation)
✅ 第二阶段地址转换 (Second stage only)
✅ M/HS模式使用VS访问
✅ Guest页面错误测试
✅ TLB无效化测试
```

### 1.3 中断测试 (external_interrupt.c)
```
✅ VS-mode软件中断 (vssi)
✅ 中断委托测试
✅ SIP寄存器测试 (VS视角)
✅ HVIP寄存器测试
```

### 1.4 虚拟指令异常测试 (illegal_except.c)
```
✅ VS-mode执行虚拟化指令 (hfence.vvma, hfence.gvma, hlvd)
✅ VS-mode执行sret当vtsr设置时
✅ VS-mode访问satp当vtsr设置时  
✅ VS-mode执行wfi当vtsr设置时
✅ VS-mode访问时间相关CSR
```

### 1.5 WFI异常测试 (wfi_tests.c)
```
✅ 不同特权级别的WFI指令测试
✅ mstatus.tw和hstatus.vtw控制测试
```

### 1.6 CSR测试 (csr_tests.c) - 多个测试
```
✅ timecmp_test_1-5:      时间比较器测试
✅ mstatus_csr_tests_1-5: 机器状态寄存器测试
✅ hedeleg_csr_tests_1:   异常委托测试
✅ mhpmevent_csr_tests_1: 性能计数器事件测试
✅ tselect_csr_tests_1:   触发器选择测试
```

### 1.7 地址错误测试 (access_fault.c, page_fault.c, addr_unaligned.c)
```
✅ PMP粒度测试 (pmp_granularity_test)
✅ PMA CSR测试 (pma_csr_test)
✅ 页面错误处理
✅ 地址未对齐异常
```

### 1.8 指令测试 (instruction.c, mix_instruction.c)
```
✅ 指令执行测试
✅ 混合指令测试
```

### 1.9 其他专项测试
```
✅ ebreak_tests.c:        断点指令测试
✅ tinst_tests.c:         TINST寄存器测试
✅ xtvec_test.c:          异常向量表测试
✅ sxpm_test.c:          指针掩码测试 (ssnpm_test_1-2)
✅ Zicntr_test.c:        计数器扩展测试
✅ priv_change.c:        特权级别切换测试
✅ svpbmt_test.c:        页面内存类型测试
```

## 2. 缺失的测试覆盖分析

基于RISC-V特权架构手册分析，以下领域需要补充：

### 2.1 Machine Level CSRs (第3章)
```
❌ misa寄存器测试 (扩展启用/禁用)
❌ mvendorid/marchid/mimpid寄存器测试
❌ mhartid寄存器测试
❌ mtvec寄存器测试 (向量模式/直接模式)
❌ medeleg/mideleg详细测试
❌ mip/mie寄存器详细测试
❌ mcounteren寄存器测试
❌ mcountinhibit寄存器测试
❌ mscratch寄存器测试
❌ mepc寄存器测试
❌ mcause寄存器测试
❌ mtval寄存器测试
❌ menvcfg寄存器测试
❌ mseccfg寄存器测试
```

### 2.2 Supervisor Level CSRs (第5章)
```
❌ sstatus寄存器详细测试
❌ sedeleg/sideleg寄存器测试
❌ sip/sie寄存器测试
❌ scounteren寄存器测试
❌ sscratch寄存器测试
❌ sepc寄存器测试
❌ scause寄存器测试
❌ stval寄存器测试
❌ satp寄存器测试 (页表基址和模式)
❌ senvcfg寄存器测试
```

### 2.3 Hypervisor Extension (第21章)
```
❌ hstatus寄存器详细测试
❌ hedeleg/hideleg寄存器测试
❌ hvip/hip/hie寄存器测试
❌ hgeip/hgeie寄存器测试
❌ henvcfg寄存器测试
❌ hcounteren寄存器测试
❌ htimedelta寄存器测试
❌ htval寄存器测试
❌ htinst寄存器测试
❌ hgatp寄存器测试
```

### 2.4 扩展测试覆盖
```
❌ 完整的Stateen扩展位测试 (JVT, CTR, AIA, IMSIC, CONTEXT, P1P13, SRMCFG)
❌ 浮点扩展状态测试
❌ 向量扩展状态测试 (如果支持)
❌ 加密扩展测试
❌ 位操作扩展测试
```

### 2.5 异常和中断处理
```
❌ 完整的异常码覆盖测试
❌ 异常嵌套测试
❌ 中断优先级测试
❌ 异常返回指令测试 (mret, sret)
❌ 双重异常测试
```

### 2.6 内存管理
```
❌ SFENCE.VMA指令测试
❌ HFENCE.VVMA/HFENCE.GVMA指令测试
❌ 页表权限位详细测试
❌ TLB一致性测试
❌ 物理内存保护 (PMP) 详细测试
```

## 3. 推荐的扩展计划

### 阶段1: 核心CSR覆盖
- 补充Machine/Supervisor/Hypervisor级别的核心CSR测试

### 阶段2: 异常和中断
- 完善异常处理和中断管理测试

### 阶段3: 内存管理
- 扩展地址转换和内存保护测试

### 阶段4: 扩展特性
- 补充各种RISC-V扩展的测试覆盖

## 4. 建议的实施策略

1. **避免重复**: 基于现有测试结构扩展，不重写已有功能
2. **模块化**: 按特权级别和功能域组织测试
3. **渐进式**: 优先实现核心功能测试，再扩展到边缘情况
4. **符合规范**: 严格按照RISC-V特权架构手册要求实现
