"""检查服务器 API 返回的实际数据"""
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

# 检查服务状态
print("=== 检查服务进程 ===")
out, err = run("ps aux | grep -E 'python.*9000|uvicorn.*9000' | grep -v grep")
print(out if out else "没有找到运行的服务")

# 检查服务日志
print("\n=== 服务日志 (最后20行) ===")
out, err = run("tail -20 /tmp/fortune-api.log")
print(out)

# 测试 API
print("\n=== 测试生肖运势 API ===")
out, err = run("curl -s 'http://127.0.0.1:9000/api/fortune/zodiac/龙' 2>&1")
print(f"返回数据: {out[:1500] if out else '无数据'}")

# 检查环境变量配置
print("\n=== 检查环境变量 ===")
out, err = run("cat /var/www/masyun-homepage/server/fortune-api/.env 2>/dev/null || echo 'No .env file'")
if 'DEEPSEEK_API_KEY' in out:
    print("API Key 已配置")
else:
    print("API Key 未配置")

client.close()
