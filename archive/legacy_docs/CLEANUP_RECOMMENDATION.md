# 项目清理建议 - priv_selfcode目录整理

## 📊 当前状态分析

### 🎯 活跃使用的核心部分
- `tools/hyp_test_framework/` (471M) - **RISC-V特权指令测试框架** 
  - 所有最新开发工作集中在此
  - 包含AI生成的测试代码
  - 当前项目的核心价值所在

### 🗑️ 建议删除的冗余内容

#### 1. 早期AI训练项目遗留物 (可删除 ~5.2M)
```bash
# 这些是早期AI模型训练的实验代码，现在已经不使用
rm -rf src/                    # 1.3M - AI训练相关Python代码
rm -rf data/                   # 688K - 训练数据集
rm -rf results/evaluations/    # 评估结果
rm -rf results/models/         # 模型检查点
rm -rf results/logs/           # 训练日志
rm -rf configs/                # 176K - AI训练配置
rm -rf tests/                  # 152K - Python测试代码
```

#### 2. 项目重构文档 (可删除 ~50K)
```bash
# 这些是项目重构时的文档，重构已完成，文档已过时
rm PROJECT_RESTRUCTURE_PLAN.md
rm PROJECT_RESTRUCTURE_REPORT.md  
rm RESTRUCTURE_COMPLETION_REPORT.md
rm setup.py
rm requirements.txt
```

#### 3. 过时的测试文件 (可删除 ~30K)
```bash
# 这些是早期生成的测试文件，已被新版本替代
rm results/generated_hyp_tests.c
rm results/my_stateen_test.c
rm results/perfect_stateen_test.c
```

#### 4. 空目录和工具脚本 (可删除 ~80K)
```bash
# 通用工具脚本，对当前项目无价值
rm -rf scripts/                # 80K
rm -rf tools/scripts/
rm -rf tools/setup/
rm -rf tools/utils/
```

### ✅ 建议保留的内容

#### 核心工作目录
- `tools/hyp_test_framework/` - **必须保留**，当前项目核心
- `docs/` - 保留重要文档，但可以精简

#### 重要文档 (需要筛选保留)
- `docs/README.md` - 项目说明
- `docs/riscv-privileged.pdf` - RISC-V特权架构手册
- `docs/DEPLOYMENT_GUIDE.md` - 部署指南
- `docs/ROADMAP.md` - 项目路线图
- `tools/hyp_test_framework/CRITICAL_ISSUES_LOG.md` - 关键问题记录

## 🎯 清理后的目标结构

```
priv_selfcode/
├── docs/                              # 精简的文档目录
│   ├── README.md                      # 项目总览  
│   ├── ROADMAP.md                     # 路线图
│   ├── DEPLOYMENT_GUIDE.md           # 部署指南
│   └── riscv-privileged.pdf          # RISC-V手册
│
└── tools/                             # 工具目录
    └── hyp_test_framework/            # RISC-V测试框架 (核心)
        ├── *.c                        # 测试源文件
        ├── *.h                        # 头文件
        ├── Makefile                   # 构建配置
        ├── CRITICAL_ISSUES_LOG.md     # 问题记录
        └── build/                     # 构建输出
```

## 🚀 执行清理的步骤

### 步骤1: 备份核心内容 (可选)
```bash
cd /nfs/home/wuyuanlong
tar -czf priv_selfcode_backup_$(date +%Y%m%d).tar.gz priv_selfcode/tools/hyp_test_framework/
```

### 步骤2: 执行清理 (谨慎操作)
```bash
cd /nfs/home/wuyuanlong/priv_selfcode

# 删除AI训练相关内容
rm -rf src/ data/ configs/ tests/
rm -rf results/evaluations/ results/models/ results/logs/
rm -rf scripts/ tools/scripts/ tools/setup/ tools/utils/

# 删除重构文档
rm PROJECT_RESTRUCTURE_PLAN.md PROJECT_RESTRUCTURE_REPORT.md RESTRUCTURE_COMPLETION_REPORT.md
rm setup.py requirements.txt

# 删除过时测试文件
rm results/generated_hyp_tests.c results/my_stateen_test.c results/perfect_stateen_test.c

# 清理空目录
rmdir results/ 2>/dev/null || true
```

### 步骤3: 整理文档目录
```bash
# 进入docs目录，删除不需要的研究文档
cd docs/
rm -rf research/ architecture/ test_coverage_plan.md test-coverage-analysis.md
```

## 📈 清理收益

### 空间节省
- **删除内容**: ~5.5M (AI训练代码、配置、过时文档)
- **保留内容**: ~474M (核心测试框架 + 必要文档)
- **空间利用率**: 从混乱的多项目混合 → 专注的单一核心项目

### 项目清晰度提升
- ✅ 移除与当前目标无关的AI训练代码
- ✅ 消除混乱的项目重构遗留物
- ✅ 专注于RISC-V测试框架开发
- ✅ 简化项目结构，便于新开发者理解

### 维护负担减轻
- ✅ 不再需要维护多套代码体系
- ✅ 减少无关依赖和配置
- ✅ 集中精力于核心功能开发

## ⚠️ 注意事项

1. **先备份**: 删除前务必备份重要内容
2. **逐步清理**: 建议分批删除，每次验证无影响后再继续
3. **保留记录**: 保留CRITICAL_ISSUES_LOG.md等重要经验文档
4. **团队确认**: 如果是团队项目，删除前需要团队确认

## 🎯 最终目标

清理后的项目将成为一个**专注、干净、高效**的RISC-V特权指令测试框架项目，便于：
- 新AI模型快速上手
- 持续功能开发
- 问题调试和解决
- 项目文档维护

---

**创建时间**: 2025年9月5日  
**建议实施**: 立即执行
**风险等级**: 低 (主要删除无用内容)
