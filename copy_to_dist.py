"""将 fortune.html 复制到 dist 目录"""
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

# 复制文件到 dist 目录
print("复制 fortune.html 到 dist 目录...")
out, err = run("cp /var/www/masyun-homepage/public/tools/fortune.html /var/www/masyun-homepage/dist/tools/fortune.html")
if err:
    print(f"Error: {err}")
else:
    print("[OK] 文件已复制")

# 验证文件大小
print("\n验证文件大小:")
out, err = run("ls -la /var/www/masyun-homepage/dist/tools/fortune.html")
print(out)

# 验证文件内容
print("验证 displayZodiacResult 函数:")
out, err = run("grep -c 'fortune_level ||' /var/www/masyun-homepage/dist/tools/fortune.html && echo '已包含空值检查' || echo '未包含空值检查'")
print(out)

client.close()
print("\n完成! 请刷新页面测试")
