#!/bin/bash
# =====================================================
# 码上云开工 - 服务器初始化脚本
# 用途: 新服务器首次配置
# 用法: sudo bash init-server.sh
# =====================================================

set -e

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

log_info() { echo -e "${BLUE}[INFO]${NC} $1"; }
log_success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
log_warning() { echo -e "${YELLOW}[WARNING]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

echo "=========================================="
echo "    码上云开工 - 服务器初始化"
echo "=========================================="
echo ""

# 检查是否为 root
if [ "$EUID" -ne 0 ]; then
    log_error "请使用 sudo 运行此脚本"
    exit 1
fi

# 步骤1: 更新系统
log_info "更新系统软件包..."
apt update && apt upgrade -y
log_success "系统更新完成"

# 步骤2: 安装必要软件
log_info "安装必要软件..."
apt install -y \
    curl \
    wget \
    git \
    vim \
    htop \
    nginx \
    python3 \
    python3-pip \
    python3-venv \
    certbot \
    python3-certbot-nginx

log_success "基础软件安装完成"

# 步骤3: 安装 Node.js 20
log_info "安装 Node.js 20..."
if ! command -v node &> /dev/null; then
    curl -fsSL https://deb.nodesource.com/setup_20.x | bash -
    apt install -y nodejs
fi
log_success "Node.js $(node -v) 安装完成"

# 步骤4: 安装 pnpm
log_info "安装 pnpm..."
if ! command -v pnpm &> /dev/null; then
    npm install -g pnpm
fi
log_success "pnpm $(pnpm -v) 安装完成"

# 步骤5: 创建目录结构
log_info "创建目录结构..."
MASYUN_DIR="/opt/masyun"
mkdir -p "$MASYUN_DIR/www"
mkdir -p "$MASYUN_DIR/tools"
mkdir -p "$MASYUN_DIR/api"
mkdir -p "$MASYUN_DIR/nginx/conf.d"
mkdir -p "$MASYUN_DIR/logs/nginx"
mkdir -p "$MASYUN_DIR/logs/api"
mkdir -p "$MASYUN_DIR/scripts"

# 设置权限
chown -R $SUDO_USER:$SUDO_USER "$MASYUN_DIR"
log_success "目录结构创建完成"

# 步骤6: 配置防火墙
log_info "配置防火墙..."
if command -v ufw &> /dev/null; then
    ufw allow 22/tcp    # SSH
    ufw allow 80/tcp    # HTTP
    ufw allow 443/tcp   # HTTPS
    ufw --force enable
    log_success "防火墙配置完成"
else
    log_warning "未检测到 ufw，跳过防火墙配置"
fi

# 步骤7: 配置 Nginx
log_info "配置 Nginx..."
# 移除默认站点
rm -f /etc/nginx/sites-enabled/default

# 创建日志目录
mkdir -p /var/log/nginx

# 测试配置
nginx -t
systemctl enable nginx
systemctl restart nginx
log_success "Nginx 配置完成"

# 步骤8: 配置 Python 虚拟环境 (用于 API)
log_info "配置 Python 环境..."
API_DIR="$MASYUN_DIR/api/shanxi-tourism"
if [ -d "$API_DIR" ]; then
    cd "$API_DIR"
    python3 -m venv venv
    if [ -f "requirements.txt" ]; then
        ./venv/bin/pip install -r requirements.txt
    fi
    log_success "Python 环境配置完成"
fi

# 步骤9: 生成 SSH 密钥（可选）
log_info "检查 SSH 配置..."
if [ ! -f "$HOME/.ssh/id_rsa" ]; then
    log_warning "未检测到 SSH 密钥，建议手动生成:"
    echo "  ssh-keygen -t rsa -b 4096"
fi

# 完成
echo ""
log_success "=========================================="
log_success "    服务器初始化完成！"
log_success "=========================================="
echo ""
echo "下一步操作:"
echo ""
echo "1. 上传网站文件到服务器:"
echo "   scp -r dist/* user@server:/opt/masyun/www/dist/"
echo ""
echo "2. 复制 Nginx 配置:"
echo "   sudo cp server/nginx/masyun.conf /etc/nginx/conf.d/"
echo "   sudo nginx -t && sudo nginx -s reload"
echo ""
echo "3. 申请 SSL 证书:"
echo "   sudo certbot certonly --nginx -d www.masyun.site -d masyun.site -d tools.masyun.site -d api.masyun.site"
echo ""
echo "4. 配置域名 DNS 解析到服务器 IP"
echo ""
echo "5. 运行部署脚本:"
echo "   bash /opt/masyun/scripts/deploy.sh"
echo ""
