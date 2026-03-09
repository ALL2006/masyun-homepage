"""部署构建后的文件"""
import paramiko
from scp import SCPClient
import sys
sys.stdout.reconfigure(encoding='utf-8')

SERVER_HOST = "42.193.116.137"
SERVER_USER = "ubuntu"
SERVER_PASSWORD = "22524368041HHbbjj!!"
SERVER_PATH = "/var/www/masyun-homepage"
LOCAL_PATH = r"E:\工作区\masyun-homepage"

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(SERVER_HOST, username=SERVER_USER, password=SERVER_PASSWORD, timeout=30)

def run(cmd):
    stdin, stdout, stderr = client.exec_command(cmd)
    return stdout.read().decode(), stderr.read().decode()

with SCPClient(client.get_transport()) as scp:
    # 上传主页
    print("1. 上传主页...")
    scp.put(f"{LOCAL_PATH}/dist/index.html", f"{SERVER_PATH}/dist/index.html")
    print("   [OK] index.html")

    # 上传工具列表页
    print("2. 上传工具列表页...")
    scp.put(f"{LOCAL_PATH}/tools/index.html", f"{SERVER_PATH}/dist/tools/index.html")
    print("   [OK] tools/index.html")

# 验证主页中是否包含命理测算
print("\n3. 验证主页中的命理测算入口...")
out, err = run("grep -c 'fortune.html' /var/www/masyun-homepage/dist/index.html")
if out.strip().isdigit() and int(out.strip()) > 0:
    print("   [OK] 主页包含命理测算入口")
else:
    print("   [WARN] 主页未找到命理测算入口")

# 验证工具页链接
print("4. 验证工具页链接...")
out, err = run("grep 'href.*fortune.html' /var/www/masyun-homepage/dist/tools/index.html")
if '/tools/fortune.html' in out:
    print("   [OK] 工具页链接正确 (/tools/fortune.html)")
else:
    print(f"   [WARN] 链接可能不正确: {out[:100]}")

client.close()
print("\n部署完成!")
print("请访问主页测试: https://www.masyun.site/")
