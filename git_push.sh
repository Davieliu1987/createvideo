#!/bin/bash

# VidLang Studio - Git推送辅助脚本

echo "🚀 VidLang Studio - GitHub推送"
echo ""

# 检查是否有未提交的更改
if ! git diff-index --quiet HEAD --; then
    echo "⚠️  发现未提交的更改"
    echo ""
    git status --short
    echo ""
    read -p "是否提交这些更改? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        read -p "输入提交信息: " commit_msg
        git add .
        git commit -m "$commit_msg"
        echo "✅ 已提交"
    else
        echo "❌ 取消推送"
        exit 1
    fi
fi

echo ""
echo "📤 准备推送到 GitHub..."
echo ""

# 推送
if git push -u origin main; then
    echo ""
    echo "═══════════════════════════════════════════"
    echo "🎉 推送成功！"
    echo "═══════════════════════════════════════════"
    echo ""
    echo "📌 访问你的仓库:"
    echo "   https://github.com/Davieliu1987/createvideo"
    echo ""
else
    echo ""
    echo "❌ 推送失败"
    echo ""
    echo "💡 可能需要配置GitHub身份验证："
    echo ""
    echo "方式1 - Personal Access Token:"
    echo "  1. 访问: https://github.com/settings/tokens"
    echo "  2. 生成新token并勾选'repo'权限"
    echo "  3. 再次运行此脚本，使用token作为密码"
    echo ""
    echo "方式2 - GitHub CLI (推荐):"
    echo "  brew install gh"
    echo "  gh auth login"
    echo "  git push -u origin main"
    echo ""
fi

