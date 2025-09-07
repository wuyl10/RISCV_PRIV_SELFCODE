# 🚀 新AI模型快速接手方案

## 📋 60分钟快速上手计划

### 阶段1: 项目理解 (15分钟)
```bash
# 1. 进入项目目录
cd /nfs/home/wuyuanlong/priv_selfcode/tools/hyp_test_framework

# 2. 快速编译和运行，感受项目
make PLAT=spike -j
spike build/spike/rvh_test.elf | grep "ai_test_"

# 3. 阅读核心概念
cat PROJECT_ONBOARDING_GUIDE.md | head -50
```

**关键理解点**:
- 这是一个RISC-V特权指令测试框架
- ISA: RV64IMAFDC_smstateen_zicntr_sstc_svpbmt  
- **重要**: 不支持H扩展!
- 当前有11个AI测试全部通过

### 阶段2: 技术掌握 (20分钟)
```bash
# 1. 理解测试结构
ls -la ai_*.c
wc -l ai_*.c

# 2. 查看核心API
grep -n "TEST_\|CSRR\|CSRW" inc/rvh_test.h | head -20

# 3. 分析一个完整的测试函数
grep -A 20 "ai_test_mret_instruction" ai_privileged_instruction_tests.c
```

**技术要点**:
- TEST_START() / TEST_END("名称") 是必须的
- goto_priv(PRIV_M) 切换特权级
- CSRR/CSRW 操作CSR寄存器
- TEST_ASSERT("描述", 条件) 验证结果

### 阶段3: 代码实践 (20分钟)  
```bash
# 1. 创建一个简单的测试函数
cat > test_practice.c << 'EOF'
#include <rvh_test.h>

bool ai_test_practice() {
    TEST_START();
    
    INFO("这是一个练习测试");
    goto_priv(PRIV_M);
    TEST_SETUP_EXCEPT();
    
    uint64_t mstatus = CSRR(CSR_MSTATUS);
    INFO("MSTATUS: 0x%llx", mstatus);
    
    TEST_ASSERT("练习测试", mstatus != 0);
    
    TEST_END("练习测试");
}
EOF

# 2. 添加到测试注册 (练习用)
echo "TEST_REGISTER(ai_test_practice);" >> test_register.c

# 3. 编译测试
make PLAT=spike -j
```

### 阶段4: 问题解决 (5分钟)
```bash
# 如果编译失败，常见解决方案:

# 1. 删除练习代码
rm test_practice.c
git checkout test_register.c  # 恢复原文件

# 2. 重新编译
make clean
make PLAT=spike -j

# 3. 验证所有测试通过
spike build/spike/rvh_test.elf | tail -20
```

## 🔧 关键文件速查表

### 必读文件 (按优先级)
1. **PROJECT_ONBOARDING_GUIDE.md** - 项目概述和快速上手 ⭐⭐⭐
2. **ai_privileged_instruction_tests.c** - 核心测试实现 ⭐⭐⭐  
3. **TECHNICAL_SPECIFICATION.md** - 技术规范详情 ⭐⭐
4. **AI_TEST_EXAMPLES.md** - 代码示例和最佳实践 ⭐⭐
5. **test_register.c** - 测试注册管理 ⭐

### 配置文件
- **Makefile** - 构建配置
- **inc/rvh_test.h** - 框架API定义
- **inc/csrs.h** - CSR寄存器定义

## 🎯 立即可用的代码模板

### 新测试函数模板
```c
bool ai_test_new_feature() {
    TEST_START();
    
    INFO("Testing new feature - description");
    
    // 1. 设置环境
    goto_priv(PRIV_M);
    TEST_SETUP_EXCEPT();
    
    // 2. 保存状态
    uint64_t orig_state = CSRR(CSR_MSTATUS);
    
    // 3. 执行测试
    // ... 你的测试逻辑 ...
    
    // 4. 验证结果
    TEST_ASSERT("测试描述", your_condition);
    
    // 5. 恢复状态
    CSRW(CSR_MSTATUS, orig_state);
    reset_state();
    
    TEST_END("新功能测试");
}
```

### 调试信息模板
```c
// 详细调试
INFO("步骤X: 描述");
INFO("寄存器值: 0x%llx", value);
INFO_PRINT_CSR(CSR_MSTATUS);

// 异常检查
if (excpt.triggered) {
    INFO("异常触发: cause=0x%llx", excpt.cause);
    INFO_PRINT_XCEPT();
}
```

## ⚠️ 立即需要知道的约束

### 绝对禁止 ❌
```c
// 1. 不要使用H扩展指令
hfence_gvma();     // ❌ 不支持!
hlv_w();           // ❌ 不支持!

// 2. 不要实际执行WFI
wfi();             // ❌ 可能卡死!

// 3. 不要忘记状态恢复
CSRW(CSR_MSTATUS, new_val);
// ... 测试代码 ...
// ❌ 忘记恢复状态!
```

### 必须执行 ✅
```c
// 1. 总是使用正确的测试框架
TEST_START();
// ... 测试代码 ...
TEST_END("测试名称");  // ✅ 必须有参数!

// 2. 总是保存和恢复状态
uint64_t orig = CSRR(CSR_MSTATUS);  // ✅ 保存
// ... 修改状态 ...
CSRW(CSR_MSTATUS, orig);            // ✅ 恢复

// 3. 处理CSR符号扩展
bool valid = (read_val == 0x80000000) || 
             (read_val == 0xffffffff80000000);  // ✅ 处理扩展
```

## 🚨 应急问题解决

### 编译失败
```bash
# 清理重建
make clean
make PLAT=spike -j

# 检查语法
grep -n "TEST_END()" *.c  # 应该有参数
grep -n "#include" *.c    # 检查头文件
```

### 测试失败
```bash
# 添加调试信息
INFO("调试点: 步骤X");
INFO("当前值: 0x%llx", variable);

# 检查异常状态
INFO_PRINT_XCEPT();

# 查看详细输出
spike build/spike/rvh_test.elf | grep -A 10 "FAILED"
```

### 运行卡死
```bash
# 检查WFI使用
grep -n "wfi()" *.c

# 检查死循环
grep -n "while.*true\|for.*;;)" *.c
```

## 📞 快速联系和支持

### 当前项目状态确认
```bash
# 验证所有测试通过
spike build/spike/rvh_test.elf | grep -c "PASSED"  # 应该显示11

# 检查AI测试数量
spike build/spike/rvh_test.elf | grep "ai_test_" | wc -l  # 应该显示11
```

### 获取帮助的最佳方式
1. **查阅文档**: 先查看4份MD文档
2. **定位问题**: 使用调试信息精确定位
3. **保持测试完整性**: 不要为了通过而简化测试
4. **遵循约束**: 记住H扩展和WFI的限制

## 🎖️ 成功标准

### 完全理解项目 ✅
- [ ] 能解释ISA配置和H扩展限制
- [ ] 能编写符合框架的测试函数
- [ ] 能调试和解决常见问题
- [ ] 能维护现有测试的质量

### 技术熟练度 ✅  
- [ ] 熟练使用测试框架API
- [ ] 理解RISC-V特权架构基础
- [ ] 掌握CSR操作和异常处理
- [ ] 能够添加新的测试用例

**🎯 目标**: 60分钟内达到能够独立维护和扩展项目的水平!
