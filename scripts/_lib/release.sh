#!/usr/bin/env bash
set -e

BASE_DIR="/home/dalidong/financial_analysis"
DEV_DIR="/home/dalidong/financial_analysis-dev"

echo "=========================================="
echo "      FA-Analyzer 一键发布流程"
echo "=========================================="
echo ""

# 0. Switch to base directory
cd "$BASE_DIR" || exit 1

# 1. Stop all services
echo "[1/8] 停止双服务..."
./scripts/_lib/stop-all.sh
echo ""

# 2. Checkout main
echo "[2/8] 切换到 main 分支..."
git checkout main
git pull origin main 2>/dev/null || echo "  (无需拉取，已是最新)"
echo ""

# 3. Merge modify_temp -> main
echo "[3/8] 合并 modify_temp → main..."
git merge modify_temp -m "release: merge modify_temp into main" || {
    echo "合并失败，请手动解决冲突后重试"
    exit 1
}
echo ""

# 4. Push to GitHub
echo "[4/8] 推送到 GitHub..."
git push origin main
echo "  ✓ 推送完成"
echo ""

# 5. Clean up old worktree and branch
echo "[5/8] 清理旧工作区..."
if [ -d "$DEV_DIR" ]; then
    git worktree remove "$DEV_DIR" --force 2>/dev/null || rm -rf "$DEV_DIR"
fi
git branch -D modify_temp 2>/dev/null || true
echo "  ✓ 已清理"
echo ""

# 6. Recreate modify_temp branch based on latest main
echo "[6/8] 重建 modify_temp 分支..."
git checkout -b modify_temp
git push -u origin modify_temp -f
echo "  ✓ 分支已重建"
echo ""

# 7. Create new worktree
echo "[7/8] 创建开发工作区..."
git worktree add "$DEV_DIR" modify_temp
echo "8502-dev" > "$DEV_DIR/_PORT_MARKER"
echo "  ✓ 工作区已创建: $DEV_DIR"
echo ""

# 8. Restart both services
echo "[8/8] 重启双服务..."
./scripts/_lib/start-stable.sh
./scripts/_lib/start-dev.sh

echo ""
echo "=========================================="
echo "      发布完成！"
echo "=========================================="
echo "  稳定版: http://localhost:8501"
echo "  开发版: http://localhost:8502"
echo ""
echo "请切换到开发目录继续工作:"
echo "  cd $DEV_DIR"
echo ""
