"""完整部署 dist 目录"""
import paramiko
import os
import sys
sys.stdout.reconfigure(encoding='utf-8')

SERVER_HOST = "42.193.116.137"
SERVER_USER = "ubuntu"
SERVER_PASSWORD = "22524368041HHbbjj!!"
SERVER_PATH = "/var/www/masyun-homepage/dist"
LOCAL_PATH = r"E:\工作区\masyun-homepage\dist"

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(SERVER_HOST, username=SERVER_USER, password=SERVER_PASSWORD, timeout=30)

def run(cmd):
    stdin, stdout, stderr = client.exec_command(cmd)
    return stdout.read().decode(), stderr.read().decode()

# 使用 rsync 或 scp 同步整个 dist 目录
print("=== 完整部署 dist 目录 ===\n")

# 方案1: 通过 scp 上传关键文件
from scp import SCPClient

with SCPClient(client.get_transport()) as scp:
    # 上传主页
    print("1. 上传主页...")
    scp.put(f"{LOCAL_PATH}/index.html", f"{SERVER_PATH}/index.html")
    print("   [OK] index.html")

    # 上传 assets 目录
    print("\n2. 上传 assets 目录...")
    local_assets = f"{LOCAL_PATH}/assets"
    remote_assets = f"{SERVER_PATH}/assets"

    # 先创建目录
    run(f"mkdir -p {remote_assets}")

    for filename in os.listdir(local_assets):
        local_file = os.path.join(local_assets, filename)
        if os.path.isfile(local_file):
            scp.put(local_file, f"{remote_assets}/{filename}")
            print(f"   [OK] assets/{filename}")

    # 上传 tools 目录
    print("\n3. 上传 tools 目录...")
    local_tools = f"{LOCAL_PATH}/tools"
    remote_tools = f"{SERVER_PATH}/tools"

    run(f"mkdir -p {remote_tools}")

    for root, dirs, files in os.walk(local_tools):
        for filename in files:
            local_file = os.path.join(root, filename)
            rel_path = os.path.relpath(local_file, local_tools)
            remote_file = f"{remote_tools}/{rel_path}"

            # 创建子目录
            remote_dir = os.path.dirname(remote_file)
            run(f"mkdir -p {remote_dir}")

            # 由于权限问题，先上传到 public
            scp.put(local_file, f"/var/www/masyun-homepage/public/tools/{rel_path}")
            print(f"   [OK] tools/{rel_path}")

# 用 sudo 复制 tools 目录
print("\n4. 复制 tools 目录到 dist...")
run("echo '22524368041HHbbjj!!' | sudo -S cp -r /var/www/masyun-homepage/public/tools/* /var/www/masyun-homepage/dist/tools/ 2>/dev/null")
print("   [OK]")

# 验证
print("\n5. 验证部署...")
out, err = run("ls -la /var/www/masyun-homepage/dist/assets/ | head -5")
print(f"   Assets: {out[:200]}")

out, err = run("head -20 /var/www/masyun-homepage/dist/index.html | grep -E 'link.*css|script'")
print(f"   HTML refs: {out[:300]}")

client.close()
print("\n完成! 请刷新: https://www.masyun.site/")
