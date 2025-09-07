#!/bin/bash

# RISCV_PRIV_SELFCODE GitHub 仓库上传脚本
# 这个脚本将帮助你将项目上传到GitHub

echo "🚀 RISCV_PRIV_SELFCODE GitHub 上传准备"
echo "========================================="

# 1. 检查Git状态
echo "📋 1. 检查Git状态..."
git status

# 2. 显示提交信息
echo ""
echo "📝 2. 最近的提交信息:"
git log --oneline -1

# 3. 准备远程仓库信息
echo ""
echo "🔗 3. 设置GitHub远程仓库"
echo "请按照以下步骤在GitHub上创建仓库:"
echo ""
echo "   a) 访问 https://github.com/new"
echo "   b) 仓库名称: RISCV_PRIV_SELFCODE"
echo "   c) 描述: AI-driven RISC-V privileged architecture testing framework"
echo "   d) 设置为公开仓库 (推荐)"
echo "   e) 不要初始化README、.gitignore或LICENSE (我们已经有了)"
echo ""
echo "创建完成后，复制仓库URL (例如: https://github.com/yourusername/RISCV_PRIV_SELFCODE.git)"

# 4. 等待用户输入
echo ""
read -p "📥 请输入GitHub仓库URL: " REPO_URL

if [ -z "$REPO_URL" ]; then
    echo "❌ 错误: 仓库URL不能为空"
    exit 1
fi

# 5. 添加远程仓库
echo ""
echo "🔗 5. 添加远程仓库..."
git remote add origin "$REPO_URL"

# 6. 推送到GitHub
echo ""
echo "📤 6. 推送代码到GitHub..."
echo "正在推送主分支..."

# 推送主分支
git push -u origin master

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ 成功! 项目已上传到GitHub"
    echo "🌐 访问你的仓库: $REPO_URL"
    echo ""
    echo "📊 项目统计:"
    echo "   - 总文件数: $(find . -type f | wc -l)"
    echo "   - 代码行数: $(find . -name "*.py" -o -name "*.c" -o -name "*.h" | xargs wc -l 2>/dev/null | tail -1 | awk '{print $1}')"
    echo "   - 覆盖率基线: 5.48% (609/11,110 functions)"
    echo "   - AI测试函数: 22个"
    echo ""
    echo "🎯 下一步推荐:"
    echo "   1. 在GitHub上完善仓库描述"
    echo "   2. 添加topics: risc-v, testing, ai, coverage-analysis"
    echo "   3. 创建Release标签"
    echo "   4. 设置GitHub Pages (如果需要)"
else
    echo ""
    echo "❌ 推送失败，请检查:"
    echo "   1. 网络连接"
    echo "   2. GitHub访问权限"
    echo "   3. 仓库URL是否正确"
    echo ""
    echo "🔧 解决方案:"
    echo "   - 检查Git凭据: git config --list"
    echo "   - 重新添加远程仓库: git remote set-url origin <新URL>"
    echo "   - 手动推送: git push -u origin master"
fi

echo ""
echo "🎉 RISCV_PRIV_SELFCODE 项目准备完成!"
