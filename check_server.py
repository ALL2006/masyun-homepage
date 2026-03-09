"""检查服务器状态"""
import paramiko
import sys
sys.stdout.reconfigure(encoding='utf-8')

SERVER_HOST = "42.193.116.137"
SERVER_USER = "ubuntu"
SERVER_PASSWORD = "22524368041HHbbjj!!"
SERVER_PATH = "/var/www/masyun-homepage"

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(SERVER_HOST, username=SERVER_USER, password=SERVER_PASSWORD)

# 检查服务状态
print("=== 检查服务状态 ===")
stdin, stdout, stderr = client.exec_command("ps aux | grep python")
print(stdout.read().decode())

# 检查端口
print("=== 检查端口 9000 ===")
stdin, stdout, stderr = client.exec_command("netstat -tlnp | grep 9000")
print(stdout.read().decode())

# 检查日志
print("=== 检查服务日志 ===")
stdin, stdout, stderr = client.exec_command("tail -20 /tmp/fortune-api.log")
print(stdout.read().decode())

# 检查 Nginx 配置
print("=== 检查 Nginx 配置 ===")
stdin, stdout, stderr = client.exec_command("cat /etc/nginx/sites-enabled/masyun* 2>/dev/null || cat /etc/nginx/conf.d/*.conf 2>/dev/null | head -50")
print(stdout.read().decode())

client.close()
