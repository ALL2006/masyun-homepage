"""检查和修复工具页面链接"""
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

# 检查 tools/index.html 中的命理测算链接
print("=== 检查 tools/index.html 中的命理测算链接 ===")
out, err = run("grep -n 'fortune' /var/www/masyun-homepage/dist/tools/index.html")
print(out)

# 检查主页中的工具区域
print("\n=== 检查主页中的工具链接 ===")
out, err = run("grep -n 'tools/' /var/www/masyun-homepage/dist/index.html | head -10")
print(out)

client.close()
