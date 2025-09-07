#!/bin/bash

# 新AI模型学习验证脚本
# 用于验证新模型是否正确掌握了项目

echo "🤖 新AI模型学习验证脚本"
echo "==============================="

# 设置颜色
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 项目目录
PROJECT_DIR="/nfs/home/wuyuanlong/priv_selfcode/tools/hyp_test_framework"

echo -e "${YELLOW}📍 项目位置: ${PROJECT_DIR}${NC}"
echo ""

# 验证1: 项目编译
echo "🔨 验证1: 项目编译测试"
echo "------------------------"
cd "${PROJECT_DIR}"

if make PLAT=spike -j > /dev/null 2>&1; then
    echo -e "${GREEN}✅ 项目编译成功${NC}"
else
    echo -e "${RED}❌ 项目编译失败${NC}"
    echo "请检查编译环境和依赖"
    exit 1
fi

# 验证2: 测试运行
echo ""
echo "🧪 验证2: 测试执行验证"
echo "------------------------"

# 运行测试并获取结果
TEST_OUTPUT=$(spike build/spike/rvh_test.elf 2>/dev/null)
AI_TEST_COUNT=$(echo "$TEST_OUTPUT" | grep -c "ai_test_")
PASSED_COUNT=$(echo "$TEST_OUTPUT" | grep -c "PASSED")

echo "AI测试数量: ${AI_TEST_COUNT}"
echo "通过测试数量: ${PASSED_COUNT}"

if [ "$AI_TEST_COUNT" -eq 11 ]; then
    echo -e "${GREEN}✅ AI测试数量正确 (11个)${NC}"
else
    echo -e "${RED}❌ AI测试数量不正确 (期望11个，实际${AI_TEST_COUNT}个)${NC}"
fi

if [ "$PASSED_COUNT" -ge 11 ]; then
    echo -e "${GREEN}✅ 所有测试通过${NC}"
else
    echo -e "${RED}❌ 部分测试失败${NC}"
fi

# 验证3: 文档完整性
echo ""
echo "📚 验证3: 学习文档完整性"
echo "------------------------"

DOCS_DIR="${PROJECT_DIR}/new_model_onboarding"
REQUIRED_DOCS=(
    "README.md"
    "01_quick_start.md"
    "02_project_overview.md"
    "03_technical_specs.md"
    "04_code_examples.md"
    "05_project_status.md"
)

for doc in "${REQUIRED_DOCS[@]}"; do
    if [ -f "${DOCS_DIR}/${doc}" ]; then
        echo -e "${GREEN}✅ ${doc}${NC}"
    else
        echo -e "${RED}❌ ${doc} 缺失${NC}"
    fi
done

# 验证4: 关键源文件
echo ""
echo "📁 验证4: 关键源文件检查"
echo "------------------------"

REQUIRED_FILES=(
    "ai_privileged_instruction_tests.c"
    "ai_privileged_combinations.c"
    "test_register.c"
    "Makefile"
)

for file in "${REQUIRED_FILES[@]}"; do
    if [ -f "${PROJECT_DIR}/${file}" ]; then
        echo -e "${GREEN}✅ ${file}${NC}"
    else
        echo -e "${RED}❌ ${file} 缺失${NC}"
    fi
done

# 验证5: H扩展清理检查
echo ""
echo "🚫 验证5: 主要AI测试文件H扩展清理检查"
echo "------------------------"

# 只检查主要的AI测试文件（排除备份）
MAIN_AI_FILES=("${PROJECT_DIR}/ai_privileged_instruction_tests.c" "${PROJECT_DIR}/ai_privileged_combinations.c" "${PROJECT_DIR}/test_register.c")
H_EXTENSION_FOUND=0

for file in "${MAIN_AI_FILES[@]}"; do
    if [ -f "$file" ]; then
        count=$(grep -c "hfence_gvma\|hfence_vvma\|hlv_\|hsv_\|hlvx_" "$file" 2>/dev/null || echo 0)
        H_EXTENSION_FOUND=$((H_EXTENSION_FOUND + count))
    fi
done

if [ "$H_EXTENSION_FOUND" -eq 0 ]; then
    echo -e "${GREEN}✅ 主要AI测试文件中H扩展已完全清理${NC}"
else
    echo -e "${RED}❌ 主要AI测试文件中发现H扩展相关代码${NC}"
    for file in "${MAIN_AI_FILES[@]}"; do
        if [ -f "$file" ]; then
            grep -n "hfence_gvma\|hfence_vvma\|hlv_\|hsv_\|hlvx_" "$file" 2>/dev/null
        fi
    done
fi

# 生成学习指引
echo ""
echo "🎓 新模型学习指引"
echo "=================="
echo "请新的AI模型按以下顺序学习："
echo ""
echo "1. 📖 阅读 ${DOCS_DIR}/README.md"
echo "2. 🚀 按照01-05顺序阅读所有文档"
echo "3. 🧪 运行本验证脚本确认理解"
echo "4. 💻 尝试修改和编译项目"
echo ""

# 生成验证问题
echo "🤔 验证理解的关键问题："
echo "========================"
echo "Q1: 这个项目支持哪些RISC-V扩展？"
echo "A1: RV64IMAFDC_smstateen_zicntr_sstc_svpbmt"
echo ""
echo "Q2: 为什么不支持H扩展？"
echo "A2: 平台不支持且会产生冗余输出，已完全删除"
echo ""
echo "Q3: WFI指令为什么特殊处理？"
echo "A3: 实际执行会导致卡死，只测试权限控制"
echo ""
echo "Q4: 当前有多少个AI测试？"
echo "A4: 11个测试，全部通过"
echo ""

# 总结
echo "📊 验证总结"
echo "============"
if [ "$AI_TEST_COUNT" -eq 11 ] && [ "$PASSED_COUNT" -ge 11 ] && [ "$H_EXTENSION_FOUND" -eq 0 ]; then
    echo -e "${GREEN}🎉 项目状态完美！新模型可以开始学习！${NC}"
    echo ""
    echo "📋 新模型需要做的事情："
    echo "1. 进入 ${DOCS_DIR}/"
    echo "2. 按README.md的指引学习"
    echo "3. 完成所有验证步骤"
    echo "4. 确认理解所有技术约束"
else
    echo -e "${RED}⚠️  项目状态需要检查，请先修复问题${NC}"
fi

echo ""
echo "🔗 有用的命令："
echo "编译: make PLAT=spike -j"
echo "运行: spike build/spike/rvh_test.elf"
echo "查看AI测试: spike build/spike/rvh_test.elf | grep 'ai_test_'"
