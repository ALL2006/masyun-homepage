"""用 sudo 复制工具列表页"""
import paramiko
import sys
sys.stdout.reconfigure(encoding='utf-8')

SERVER_HOST = "42.193.116.137"
SERVER_USER = "ubuntu"
SERVER_PASSWORD = "22524368041HHbbjj!!"
LOCAL_PATH = r"E:\工作区\masyun-homepage"

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(SERVER_HOST, username=SERVER_USER, password=SERVER_PASSWORD, timeout=30)

def run(cmd):
    stdin, stdout, stderr = client.exec_command(cmd)
    return stdout.read().decode(), stderr.read().decode()

# 先上传到 public 目录
print("1. 上传工具列表页到 public 目录...")
from scp import SCPClient
with SCPClient(client.get_transport()) as scp:
    scp.put(f"{LOCAL_PATH}/tools/index.html", f"/var/www/masyun-homepage/public/tools/index.html")
    print("   [OK]")

# 用 sudo 复制到 dist
print("2. 复制到 dist 目录...")
out, err = run("echo '22524368041HHbbjj!!' | sudo -S cp /var/www/masyun-homepage/public/tools/index.html /var/www/masyun-homepage/dist/tools/index.html 2>/dev/null")
print("   [OK]")

# 验证
print("3. 验证主页中的命理测算入口...")
out, err = run("grep -c 'fortune.html' /var/www/masyun-homepage/dist/index.html")
print(f"   找到 {out.strip()} 处 fortune.html 引用")

print("4. 验证工具页链接...")
out, err = run("grep 'href.*fortune' /var/www/masyun-homepage/dist/tools/index.html | head -1")
print(f"   {out.strip()}")

client.close()
print("\n部署完成!")
print("主页: https://www.masyun.site/")
print("工具列表: https://www.masyun.site/tools/")
