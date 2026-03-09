"""修复 Nginx 配置 - 添加 /api/fortune 路由"""
import paramiko
import sys
sys.stdout.reconfigure(encoding='utf-8')

SERVER_HOST = "42.193.116.137"
SERVER_USER = "ubuntu"
SERVER_PASSWORD = "22524368041HHbbjj!!"

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(SERVER_HOST, username=SERVER_USER, password=SERVER_PASSWORD, timeout=30)

def run(cmd):
    stdin, stdout, stderr = client.exec_command(cmd)
    return stdout.read().decode(), stderr.read().decode()

# 1. 备份当前配置
print("1. 备份 Nginx 配置...")
run("sudo cp /etc/nginx/sites-enabled/masyun.conf /etc/nginx/sites-enabled/masyun.conf.bak")

# 2. 创建新的配置内容
print("2. 更新 Nginx 配置...")
new_config = '''# =====================================================
# MasYun - Personal Workspace
# =====================================================

server {
    listen 80;
    server_name masyun.site www.masyun.site;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl http2;
    server_name masyun.site www.masyun.site;

    ssl_certificate /etc/letsencrypt/live/masyun.site/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/masyun.site/privkey.pem;
    include /etc/letsencrypt/options-ssl-nginx.conf;
    ssl_dhparam /etc/letsencrypt/ssl-dhparams.pem;

    gzip on;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml;

    root /var/www/masyun-homepage/dist;
    index index.html;

    # 梦境解析平台 (dream-nexus - 端口3000)
    location ^~ /dream {
        proxy_pass http://127.0.0.1:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
        proxy_read_timeout 300s;
    }

    # 命理测算 API (端口9000) - 必须在 /api 之前
    location ^~ /api/fortune {
        proxy_pass http://127.0.0.1:9000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 120s;
    }

    # 山西文旅后端 API (端口8001) - 暂未启用
    location /api/v1/ {
        proxy_pass http://127.0.0.1:8001;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 120s;
    }

    # 文旅财经 API (端口8000)
    location ^~ /api {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 60s;
    }

    # Tourism Finance SPA
    location ^~ /tourism/ {
        alias /var/www/tourism-finance/文旅财报智能体/frontend/dist/;
        try_files $uri $uri/ /tourism/index.html;
    }

    location = /tourism {
        return 301 /tourism/;
    }

    # HTML no cache
    location ~* \\.html$ {
        add_header Cache-Control "no-cache, no-store, must-revalidate";
    }

    # Static assets cache
    location ~* \\.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2)$ {
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    location / {
        try_files $uri $uri/ $uri.html /index.html;
    }
}
'''

# 使用 heredoc 写入新配置
cmd = f'''cat << 'NGINX_EOF' | sudo tee /etc/nginx/sites-enabled/masyun.conf
{new_config}
NGINX_EOF'''

out, err = run(cmd)
if err and 'NGINX_EOF' not in err:
    print(f"写入错误: {err}")
else:
    print("配置文件已更新")

# 3. 测试 Nginx 配置
print("3. 测试 Nginx 配置...")
out, err = run("sudo nginx -t 2>&1")
print(f"测试结果: {out} {err}")

# 4. 重载 Nginx
print("4. 重载 Nginx...")
out, err = run("sudo systemctl reload nginx")
if err:
    print(f"重载错误: {err}")
else:
    print("Nginx 重载成功")

# 5. 测试 API
print("5. 测试 API...")
out, err = run("curl -s http://127.0.0.1:9000/api/fortune/zodiac/龙 | head -c 200")
print(f"本地测试: {out}...")

client.close()
print("\n配置完成!")
