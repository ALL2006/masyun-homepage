"""检查服务器错误日志"""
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

# 检查服务日志
print("=== 服务日志 (最后30行) ===")
out, err = run("tail -30 /tmp/fortune-api.log")
print(out)

# 测试 API
print("\n=== 测试生肖运势 API ===")
out, err = run("curl -s http://127.0.0.1:9000/api/fortune/zodiac/龙")
print(out[:1000] if out else "No output")

client.close()
