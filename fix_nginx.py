"""修复 Nginx 配置并重启服务"""
import paramiko
import sys
sys.stdout.reconfigure(encoding='utf-8')

SERVER_HOST = "42.193.116.137"
SERVER_USER = "ubuntu"
SERVER_PASSWORD = "22524368041HHbbjj!!"

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(SERVER_HOST, username=SERVER_USER, password=SERVER_PASSWORD)

# 添加 /api/fortune 的 Nginx 配置
print("=== 更新 Nginx 配置 ===")

nginx_config = '''
    # 命理测算 API (端口9000)
    location ^~ /api/fortune {
        proxy_pass http://127.0.0.1:9000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 120s;
    }
'''

# 先杀掉旧的服务进程，只保留一个
print("停止旧的服务进程...")
stdin, stdout, stderr = client.exec_command("pkill -f 'uvicorn main:app' || true")
stdout.read()

# 在 /api/v1/ 之前添加 /api/fortune 配置
cmd = f'''
sudo sed -i '/location \\/api\\/v1\\//i\\    # 命理测算 API (端口9000)\\n    location ^~ /api/fortune {{\\n        proxy_pass http://127.0.0.1:9000;\\n        proxy_set_header Host $host;\\n        proxy_set_header X-Real-IP $remote_addr;\\n        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;\\n        proxy_set_header X-Forwarded-Proto $scheme;\\n        proxy_read_timeout 120s;\\n    }}\\n' /etc/nginx/sites-enabled/masyun.conf
'''
stdin, stdout, stderr = client.exec_command(cmd)
err = stderr.read().decode()
if err:
    print(f"Warning: {err}")

# 测试 Nginx 配置
print("测试 Nginx 配置...")
stdin, stdout, stderr = client.exec_command("sudo nginx -t")
output = stdout.read().decode()
err = stderr.read().decode()
print(f"Output: {output}")
print(f"Error: {err}")

# 重启 Nginx
print("重启 Nginx...")
stdin, stdout, stderr = client.exec_command("sudo systemctl reload nginx")
stdout.read()
print("[OK] Nginx 已重启")

# 重新启动 fortune-api 服务
print("重新启动 fortune-api 服务...")
cmd = "cd /var/www/masyun-homepage/server/fortune-api && nohup python3 -m uvicorn main:app --host 127.0.0.1 --port 9000 > /tmp/fortune-api.log 2>&1 &"
stdin, stdout, stderr = client.exec_command(cmd)
stdout.read()

import time
time.sleep(3)

# 验证服务
print("\n=== 验证服务 ===")
stdin, stdout, stderr = client.exec_command("curl -s http://127.0.0.1:9000/health")
result = stdout.read().decode()
print(f"健康检查: {result}")

stdin, stdout, stderr = client.exec_command("curl -s http://127.0.0.1:9000/api/fortune/zodiac/龙 | head -c 500")
result = stdout.read().decode()
print(f"API 测试: {result[:200]}...")

client.close()
print("\n[SUCCESS] 配置完成!")
