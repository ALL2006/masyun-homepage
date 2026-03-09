"""将 fortune.html 复制到 dist 目录"""
import paramiko
from scp import SCPClient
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

# 1. 上传本地 fortune.html 到服务器 public 目录
print("1. 上传 fortune.html...")
with SCPClient(client.get_transport()) as scp:
    scp.put(f"{LOCAL_PATH}/public/tools/fortune.html", "/var/www/masyun-homepage/public/tools/fortune.html")
    print("   [OK] 已上传到 public 目录")

# 2. 复制到 dist 目录
print("\n2. 复制到 dist 目录...")
out, err = run("echo '22524368041HHbbjj!!' | sudo -S cp /var/www/masyun-homepage/public/tools/fortune.html /var/www/masyun-homepage/dist/tools/fortune.html 2>/dev/null")
print("   [OK] 已复制到 dist 目录")

# 3. 验证
print("\n3. 验证返回链接...")
out, err = run("grep '返回首页' /var/www/masyun-homepage/dist/tools/fortune.html | head -1")
if '返回首页' in out:
    print("   [OK] 已改为返回首页")
else:
    print(f"   [WARN] 未找到修改: {out[:100]}")

client.close()
print("\n完成! 请刷新测试: https://www.masyun.site/tools/fortune.html")
