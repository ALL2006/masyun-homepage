#!/bin/bash
# =====================================================
# 码上云开工 - 服务器部署脚本
# 用法: bash deploy.sh
# =====================================================

set -e

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 日志函数
log_info() { echo -e "${BLUE}[INFO]${NC} $1"; }
log_success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
log_warning() { echo -e "${YELLOW}[WARNING]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

# 配置
MASYUN_DIR="/opt/masyun"
WWW_DIR="$MASYUN_DIR/www"
TOOLS_DIR="$MASYUN_DIR/tools"
API_DIR="$MASYUN_DIR/api"
LOGS_DIR="$MASYUN_DIR/logs"

echo "=========================================="
echo "    码上云开工 - 服务器部署脚本"
echo "=========================================="
echo ""

# 步骤1: 检查必要的目录
log_info "检查目录结构..."
mkdir -p "$WWW_DIR"
mkdir -p "$TOOLS_DIR"
mkdir -p "$API_DIR"
mkdir -p "$LOGS_DIR/nginx"
mkdir -p "$LOGS_DIR/api"

log_success "目录结构检查完成"

# 步骤2: 部署主站
log_info "部署主站..."

if [ -d "$WWW_DIR/dist" ]; then
    log_info "备份旧版本..."
    rm -rf "$WWW_DIR/dist.bak"
    mv "$WWW_DIR/dist" "$WWW_DIR/dist.bak"
fi

# 假设 dist 目录已经上传到服务器
# 或者在这里执行构建
if [ -d "./dist" ]; then
    cp -r ./dist "$WWW_DIR/"
    log_success "主站部署完成"
else
    log_warning "未找到 dist 目录，请先构建项目"
    log_info "运行: pnpm build"
fi

# 步骤3: 部署工具站
log_info "部署工具站..."

# 复制工具导航页
cp -r ./tools/* "$TOOLS_DIR/" 2>/dev/null || true

log_success "工具站部署完成"

# 步骤4: 配置 Nginx
log_info "配置 Nginx..."

# 检查 Nginx 配置
if [ -f "./server/nginx/masyun.conf" ]; then
    sudo cp ./server/nginx/masyun.conf /etc/nginx/conf.d/
    log_info "测试 Nginx 配置..."
    sudo nginx -t && sudo nginx -s reload
    log_success "Nginx 配置完成"
else
    log_warning "未找到 Nginx 配置文件"
fi

# 步骤5: SSL 证书检查
log_info "检查 SSL 证书..."

if [ ! -f "/etc/letsencrypt/live/masyun.site/fullchain.pem" ]; then
    log_warning "SSL 证书不存在，请运行以下命令申请证书:"
    echo ""
    echo "  sudo certbot certonly --nginx -d www.masyun.site -d masyun.site -d tools.masyun.site -d api.masyun.site"
    echo ""
fi

# 步骤6: 完成
echo ""
log_success "=========================================="
log_success "    部署完成！"
log_success "=========================================="
echo ""
echo "访问地址:"
echo "  主站:     https://www.masyun.site"
echo "  工具站:   https://tools.masyun.site"
echo "  API:      https://api.masyun.site"
echo ""
