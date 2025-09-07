# GCOV 覆盖率文件说明

## 📊 GCOV 文件类型解释

### spike_coverage_data 目录下的文件类型：

#### 1. 源文件 (.cc, .h)
```bash
add.cc                    # Spike中ADD指令的源代码
ecall.cc                  # ECALL指令的源代码
```
- **作用**: 原始的C++源代码文件
- **变化**: 这些文件不会因为运行测试而改变

#### 2. 编译时生成的文件 (.gcno)
```bash
add.gcno                  # ADD指令的编译时覆盖率信息
```
- **作用**: 包含编译时的图形信息，记录代码块结构
- **变化**: 只在重新编译时才会改变
- **内容**: 代码块边界、分支信息等

#### 3. 运行时生成的文件 (.gcda)
```bash
add.gcda                  # ADD指令的运行时覆盖率数据
```
- **作用**: 记录实际执行的计数信息
- **变化**: ⚠️ **每次运行都会更新！**
- **内容**: 每个代码块的执行次数

#### 4. 人类可读的报告 (.gcov)
```bash
add.cc.gcov               # 人类可读的覆盖率报告
```
- **作用**: 显示每行代码的执行次数
- **变化**: 通过gcov工具从.gcno和.gcda生成
- **格式**: 
  ```
  -:    行号:代码内容        # 未执行的代码
  5:    行号:代码内容        # 执行了5次的代码
  #####: 行号:代码内容       # 可执行但未执行的代码
  ```

## 🔄 每次运行Spike时的变化

### 当你运行: `spike build/spike/rvh_test.elf`

1. **Spike启动**: 读取ELF文件，开始模拟执行
2. **执行追踪**: 每当执行一条指令时，对应的.gcda文件会更新计数
3. **累积统计**: 如果指令被执行多次，计数会累加
4. **文件更新**: .gcda文件的时间戳会更新到运行时间

### 示例说明
```bash
# 第一次运行测试
$ spike build/spike/rvh_test.elf
# add.gcda 中的ADD指令计数: 0 -> 150

# 第二次运行相同测试  
$ spike build/spike/rvh_test.elf
# add.gcda 中的ADD指令计数: 150 -> 300 (累加)
```

## 📈 覆盖率分析流程

### 1. 查看当前覆盖率
```bash
# 生成最新的gcov报告
gcov add.cc

# 查看特定指令的覆盖率
head -20 add.cc.gcov
```

### 2. 重置覆盖率计数
```bash
# 清除之前的运行数据
rm *.gcda

# 重新运行测试，获得干净的覆盖率数据
spike build/spike/rvh_test.elf
```

### 3. 增量覆盖率分析
```bash
# 保存当前覆盖率状态
cp -r spike_coverage_data coverage_baseline

# 运行新测试
spike new_test.elf

# 比较覆盖率变化
diff coverage_baseline spike_coverage_data
```

## 🎯 你的项目中的应用

在你的测试中，gcov文件显示：
- **Runs: 11** - 表示Spike运行了11次
- **时间戳**: 16:57 - 最后一次更新时间
- **覆盖率**: 5.48%的函数被执行

每次运行`spike build/spike/rvh_test.elf`都会：
1. 更新所有相关指令的执行计数
2. 修改.gcda文件的时间戳
3. 累加执行次数（而不是重置）

这就是为什么我们能看到详细的覆盖率统计！
