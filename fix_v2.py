"""直接修复 Nginx 和重启服务"""
import paramiko
import time
import sys
sys.stdout.reconfigure(encoding='utf-8')

SERVER_HOST = "42.193.116.137"
SERVER_USER = "ubuntu"
SERVER_PASSWORD = "22524368041HHbbjj!!"

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(SERVER_HOST, username=SERVER_USER, password=SERVER_PASSWORD)

def run(cmd):
    stdin, stdout, stderr = client.exec_command(cmd)
    out = stdout.read().decode()
    err = stderr.read().decode()
    return out, err

# 1. 停止所有 fortune-api 进程
print("1. 停止旧进程...")
run("pkill -f 'fortune-api' || true")
run("pkill -f 'uvicorn main:app.*9000' || true")
time.sleep(2)

# 2. 检查 Nginx 配置文件
print("2. 检查 Nginx 配置...")
out, err = run("cat /etc/nginx/sites-enabled/masyun.conf | grep -A5 '/api/fortune' || echo 'not found'")
print(f"当前 /api/fortune 配置: {out}")

# 3. 如果没有配置，添加配置
if 'not found' in out or not out.strip():
    print("3. 添加 /api/fortune 配置...")
    # 使用 sed 在 /api/v1/ 之前插入配置
    sed_cmd = '''sudo sed -i '/# 山西文旅后端 API/i\\    # 命理测算 API (端口9000)\\n    location ^~ /api/fortune {\\n        proxy_pass http://127.0.0.1:9000;\\n        proxy_set_header Host $host;\\n        proxy_set_header X-Real-IP $remote_addr;\\n        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;\\n        proxy_set_header X-Forwarded-Proto $scheme;\\n        proxy_read_timeout 120s;\\n    }\\n' /etc/nginx/sites-enabled/masyun.conf'''
    out, err = run(sed_cmd)
    if err:
        print(f"sed error: {err}")

    # 测试并重载 Nginx
    out, err = run("sudo nginx -t 2>&1")
    print(f"Nginx test: {out} {err}")

    out, err = run("sudo systemctl reload nginx")
    if err:
        print(f"reload error: {err}")
    else:
        print("Nginx 重载成功")

# 4. 启动服务
print("4. 启动 fortune-api 服务...")
run("cd /var/www/masyun-homepage/server/fortune-api && nohup python3 -m uvicorn main:app --host 127.0.0.1 --port 9000 > /tmp/fortune-api.log 2>&1 &")
time.sleep(4)

# 5. 验证
print("5. 验证服务...")
out, err = run("curl -s http://127.0.0.1:9000/health")
print(f"健康检查: {out}")

out, err = run("curl -s http://127.0.0.1:9000/api/fortune/zodiac/龙 | head -c 300")
print(f"API 测试: {out}...")

# 6. 检查日志
print("6. 检查日志...")
out, err = run("tail -5 /tmp/fortune-api.log")
print(f"日志: {out}")

client.close()
print("\n完成!")
