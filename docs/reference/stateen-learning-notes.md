# RISC-V Stateen Extension 学习笔记

## 关键发现

### 1. Stateen扩展概述
✅ **目的**：防止未知扩展状态在不同特权级别间形成隐蔽通道
✅ **机制**：通过控制位来限制低特权级别对扩展状态的访问
✅ **CSR**：mstateen*, hstateen*, sstateen* 寄存器

### 2. State Enable 0 寄存器 (mstateen0/hstateen0/sstateen0)
✅ **C位 (Bit 0)**：控制对任何和所有自定义状态(custom state)的访问
- mstateen0.C=1，sstateen0.C=0 时，HU模式访问自定义CSR会触发非法指令异常
- 这正是我们测试用例的场景！

### 3. 权限控制层次
✅ **M模式**：始终可以访问所有CSR
✅ **H模式**：受mstateen控制
✅ **S模式**：受mstateen和hstateen控制  
✅ **U模式**：受mstateen、hstateen和sstateen控制

### 4. 我们的测试用例分析
```c
bool ai_generated_hyp_test() {
    TEST_START();
    
    goto_priv(PRIV_M);
    CSRS(CSR_MSTATEEN0, MSTATEEN_C);  // 设置mstateen0.C=1
    CSRC(CSR_SSTATEEN0, MSTATEEN_C);  // 清除sstateen0.C=0

    goto_priv(PRIV_HU);
    TEST_SETUP_EXCEPT();
    CSRR(0x801);  // 尝试访问自定义CSR 0x801

    TEST_ASSERT("HU mode access Custom register cause to ILI when mstateen.c=1 sstateen.c=0",
        excpt.triggered == true &&
        excpt.cause == CAUSE_ILI
    ); 

    TEST_END();
}
```

**预期行为**：
- mstateen0.C=1：允许H级别及以上访问自定义状态
- sstateen0.C=0：禁止U级别访问自定义状态  
- 在HU模式访问0x801时应该触发非法指令异常

### 5. 问题诊断
❌ **当前问题**：spike运行时出现"untested exception"
⚠️ **可能原因**：
1. ISA字符串可能缺少stateen扩展支持
2. 自定义CSR 0x801可能未在spike中实现
3. 需要检查spike是否支持stateen扩展

### 6. 下一步行动
- [ ] 检查spike的ISA扩展支持
- [ ] 验证自定义CSR地址范围
- [ ] 确认stateen扩展在spike中的实现状态
