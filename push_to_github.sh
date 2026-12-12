#!/bin/bash
# 把准备好的 dsh-Go 源码（含策略交换入口）推到你刚建的 GitHub 仓库
# 用法：bash push_to_github.sh <TOKEN> <用户名> <仓库名>
#   仓库必须已建好且为空（不要勾 README）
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
echo "开始推送（约 430MB，几分钟）…"
git push -u origin main
echo
echo "推送完成。去 https://github.com/${USER}/${REPO}/actions 点 Run workflow"
