#!/bin/bash
# =====================================================
# 码上云开工 - 文章同步脚本
# 定时从微信公众号后台抓取最新文章并自动构建
# =====================================================

set -e

# 配置
PROJECT_DIR="/var/www/masyun-homepage"
LOG_FILE="/var/log/masyun/sync.log"
COOKIE_FILE="/opt/masyun/cookie.txt"

# 日志函数
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" >> "$LOG_FILE"
}

log "=========================================="
log "开始同步文章..."

# 进入项目目录
cd "$PROJECT_DIR"

# 检查是否有更新
BEFORE_COMMIT=$(git rev-parse HEAD)

# 拉取最新代码
git pull origin master >> "$LOG_FILE" 2>&1

AFTER_COMMIT=$(git rev-parse HEAD)

if [ "$BEFORE_COMMIT" != "$AFTER_COMMIT" ]; then
    log "检测到代码更新，开始构建..."

    # 安装依赖（如果有变化）
    npm install --quiet >> "$LOG_FILE" 2>&1

    # 构建
    npm run build >> "$LOG_FILE" 2>&1

    log "构建完成！"
else
    log "无代码更新"
fi

log "同步完成"
