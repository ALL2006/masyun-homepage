#!/bin/bash
# =====================================================
# 码上云开工 - 服务器自动部署脚本
# 每分钟检查Git更新，有更新则自动构建
# =====================================================

PROJECT_DIR="/var/www/masyun-homepage"
LOG_FILE="/var/log/masyun/deploy.log"

mkdir -p "$(dirname "$LOG_FILE")"

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" >> "$LOG_FILE"
}

cd "$PROJECT_DIR" || exit 1

# 获取当前commit
BEFORE=$(git rev-parse HEAD)

# 拉取更新（静默模式）
git fetch origin master --quiet
git reset --hard origin/master --quiet 2>/dev/null

AFTER=$(git rev-parse HEAD)

# 检查是否有更新
if [ "$BEFORE" != "$AFTER" ]; then
    log "检测到更新，开始构建..."

    # 安装依赖
    npm install --quiet >> "$LOG_FILE" 2>&1

    # 构建
    npm run build >> "$LOG_FILE" 2>&1

    log "构建完成！"
else
    # 无更新，不输出日志（节省磁盘）
    :
fi
