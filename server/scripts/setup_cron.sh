#!/bin/bash
# =====================================================
# 码上云开工 - 服务器自动部署配置脚本
# 运行一次即可，设置定时任务每分钟检查更新
# =====================================================

echo "=========================================="
echo "码上云开工 - 服务器自动部署配置"
echo "=========================================="

# 检查是否root
if [ "$EUID" -ne 0 ]; then
    echo "请使用 sudo 运行此脚本"
    exit 1
fi

# 创建日志目录
mkdir -p /var/log/masyun

# 复制自动部署脚本
cp server/scripts/auto_deploy.sh /opt/masyun/
chmod +x /opt/masyun/auto_deploy.sh

# 添加定时任务
(crontab -l 2>/dev/null | grep -v "auto_deploy.sh"; echo "* * * * * /opt/masyun/auto_deploy.sh") | crontab -

echo ""
echo "✅ 配置完成！"
echo ""
echo "定时任务已添加："
echo "  - 每分钟检查Git更新"
echo "  - 有更新时自动构建"
echo ""
echo "日志文件："
echo "  - /var/log/masyun/deploy.log"
echo ""
echo "查看日志："
echo "  tail -f /var/log/masyun/deploy.log"
echo ""
