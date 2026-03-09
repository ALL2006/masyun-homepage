"""部署修复后的前端文件"""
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

print("正在上传修复后的前端文件...")

with SCPClient(client.get_transport()) as scp:
    # 上传前端文件
    local_file = f"{LOCAL_PATH}/public/tools/fortune.html"
    remote_file = f"{SERVER_PATH}/public/tools/fortune.html"
    scp.put(local_file, remote_file)
    print("[OK] fortune.html 已更新")

print("\n部署完成!")
print("请刷新页面测试: https://www.masyun.site/tools/fortune.html")

client.close()
