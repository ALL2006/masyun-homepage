"""检查前端文件位置"""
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

# 检查 Nginx 根目录
print("=== Nginx 配置的根目录 ===")
out, err = run("grep -E 'root|alias' /etc/nginx/sites-enabled/masyun.conf | head -5")
print(out)

# 查找 fortune.html 的位置
print("\n=== 查找 fortune.html 文件 ===")
out, err = run("find /var/www/masyun-homepage -name 'fortune.html' 2>/dev/null")
print(out)

# 检查 dist 目录
print("\n=== 检查 dist 目录 ===")
out, err = run("ls -la /var/www/masyun-homepage/dist/tools/ 2>/dev/null || echo 'dist/tools not found'")
print(out)

# 检查 public 目录
print("\n=== 检查 public 目录 ===")
out, err = run("ls -la /var/www/masyun-homepage/public/tools/ 2>/dev/null || echo 'public/tools not found'")
print(out)

# 比较文件内容
print("\n=== 检查 dist/tools/fortune.html 中的 displayZodiacResult ===")
out, err = run("grep -A5 'fortune_level' /var/www/masyun-homepage/dist/tools/fortune.html 2>/dev/null | head -10 || echo 'not found'")
print(out)

client.close()
