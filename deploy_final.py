"""直接通过 SSH 修复配置"""
import paramiko
import sys
sys.stdout.reconfigure(encoding='utf-8')

SERVER_HOST = "42.193.116.137"
SERVER_USER = "ubuntu"
SERVER_PASSWORD = "22524368041HHbbjj!!"

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(SERVER_HOST, username=SERVER_USER, password=SERVER_PASSWORD, timeout=30)

channel = client.invoke_shell()
channel.settimeout(30)

def send_cmd(cmd):
    channel.send(cmd + "\n")
    import time
    time.sleep(1)
    output = ""
    while channel.recv_ready():
        output += channel.recv(1024).decode('utf-8', errors='ignore')
    return output

# 1. 停止旧进程
print("1. 停止旧进程...")
output = send_cmd("pkill -f 'fortune-api' || true")
output = send_cmd("pkill -f 'uvicorn main:app' || true")

# 2. 检查并更新 Nginx 配置
print("2. 检查 Nginx 配置...")
output = send_cmd("grep '/api/fortune' /etc/nginx/sites-enabled/masyun.conf || echo 'NOT_FOUND'")
print(f"检查结果: {output}")

if 'NOT_FOUND' in output:
    print("3. 添加 Nginx 配置...")
    # 使用 tee 命令直接写入
    nginx_snippet = '''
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
    # 直接写入到配置文件开头
    cmd = f"echo '{nginx_snippet}' | sudo tee -a /etc/nginx/sites-enabled/masyun.conf"
    send_cmd(cmd)

    # 测试并重载
    output = send_cmd("sudo nginx -t && sudo systemctl reload nginx")
    print(f"Nginx 重载: {output}")

# 3. 启动服务
print("4. 启动服务...")
send_cmd("cd /var/www/masyun-homepage/server/fortune-api && nohup python3 -m uvicorn main:app --host 127.0.0.1 --port 9000 > /tmp/fortune-api.log 2>&1 &")
import time
time.sleep(3)

# 4. 验证
print("5. 验证...")
output = send_cmd("curl -s http://127.0.0.1:9000/health")
print(f"健康检查: {output}")

channel.close()
client.close()
print("完成!")
