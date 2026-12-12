#!/bin/bash
# 把准备好的 dsh-Go 源码（含策略交换入口）推到你刚建的 GitHub 仓库
# 用法：bash push_to_github.sh <TOKEN> <用户名> <仓库名>
set -e
TOKEN="$1"; USER="$2"; REPO="$3"
if [ -z "$TOKEN" ] || [ -z "$USER" ] || [ -z "$REPO" ]; then
  echo "用法: bash push_to_github.sh <TOKEN> <用户名> <仓库名>"
  exit 1
fi
cd /root/workspace/dshgo_push
git remote remove origin 2>/dev/null || true
git remote add origin "https://${TOKEN}@github.com/${USER}/${REPO}.git"
git branch -M main
echo "推送中（约 95MB）…"
# 远端已有 README 时会冲突，直接覆盖（我们本地已有 README）
git push -f -u origin main
echo
echo "完成：https://github.com/${USER}/${REPO}"
echo "下一步打开：https://github.com/${USER}/${REPO}/actions  → 点 Run workflow"
