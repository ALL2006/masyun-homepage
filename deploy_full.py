"""完整部署 dist 目录到服务器（修复 404 错误）"""
import paramiko
from scp import SCPClient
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

print("=== 完整部署 dist 目录 ===\n")

with SCPClient(client.get_transport()) as scp:
    # 1. 上传主页
    print("1. 上传主页...")
    scp.put(f"{LOCAL_PATH}/index.html", f"{SERVER_PATH}/index.html")
    print("   [OK] index.html")

    # 2. 上传 assets 目录
    print("\n2. 上传 assets 目录...")
    local_assets = f"{LOCAL_PATH}/assets"
    remote_assets = f"{SERVER_PATH}/assets"
    run(f"mkdir -p {remote_assets}")

    asset_count = 0
    for filename in os.listdir(local_assets):
        local_file = os.path.join(local_assets, filename)
        if os.path.isfile(local_file):
            scp.put(local_file, f"{remote_assets}/{filename}")
            asset_count += 1
    print(f"   [OK] {asset_count} 个资源文件")

    # 3. 上传 tools 目录文件到 public
    print("\n3. 上传 tools 目录...")
    local_tools = f"{LOCAL_PATH}/tools"

    tool_count = 0
    for root, dirs, files in os.walk(local_tools):
        for filename in files:
            local_file = os.path.join(root, filename)
            rel_path = os.path.relpath(local_file, local_tools)

            # 创建远程目录
            if '/' in rel_path or '\\' in rel_path:
                rel_path = rel_path.replace('\\', '/')
                sub_dir = os.path.dirname(rel_path)
                run(f"mkdir -p /var/www/masyun-homepage/public/tools/{sub_dir}")
                run(f"mkdir -p {SERVER_PATH}/tools/{sub_dir}")
            else:
                run(f"mkdir -p /var/www/masyun-homepage/public/tools")
                run(f"mkdir -p {SERVER_PATH}/tools")

            # 上传到 public
            scp.put(local_file, f"/var/www/masyun-homepage/public/tools/{rel_path}")
            tool_count += 1
    print(f"   [OK] {tool_count} 个工具文件")

# 4. 用 sudo 复制 tools 到 dist
print("\n4. 复制 tools 到 dist...")
run("echo '22524368041HHbbjj!!' | sudo -S cp -r /var/www/masyun-homepage/public/tools/* /var/www/masyun-homepage/dist/tools/ 2>/dev/null")
print("   [OK]")

# 5. 验证
print("\n5. 验证部署...")
out, err = run("ls /var/www/masyun-homepage/dist/assets/ | wc -l")
print(f"   assets 文件数: {out.strip()}")

out, err = run("ls /var/www/masyun-homepage/dist/tools/*.html 2>/dev/null | wc -l")
print(f"   tools html 文件数: {out.strip()}")

client.close()
print("\n完成! 请刷新页面测试")
print("主页: https://www.masyun.site/")
print("命理测算: https://www.masyun.site/tools/fortune.html")
