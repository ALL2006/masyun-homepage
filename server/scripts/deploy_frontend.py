# -*- coding: utf-8 -*-
"""
部署前端静态文件
"""
import paramiko
import os
import sys

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

SERVER_HOST = "42.193.116.137"
SERVER_USER = "ubuntu"
SERVER_PASSWORD = "22524368041HHbbjj!!"

# 本地文件
LOCAL_FORTUNE_HTML = "E:/工作区/masyun-homepage/public/tools/fortune.html"
LOCAL_TOOLS_INDEX = "E:/工作区/masyun-homepage/tools/index.html"

# 服务器目标
REMOTE_TOOLS_DIR = "/var/www/masyun-homepage/dist/tools"

def deploy_frontend():
    print("\n[DEPLOY] Uploading frontend files...")

    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(SERVER_HOST, username=SERVER_USER, password=SERVER_PASSWORD)
    sftp = client.open_sftp()

    try:
        # 确保目录存在
        stdin, stdout, stderr = client.exec_command(f"sudo mkdir -p {REMOTE_TOOLS_DIR}")
        stdout.channel.recv_exit_status()

        # 上传 fortune.html
        print(f"  [UPLOAD] fortune.html -> {REMOTE_TOOLS_DIR}/fortune.html")
        sftp.put(LOCAL_FORTUNE_HTML, f"{REMOTE_TOOLS_DIR}/fortune.html")

        # 上传 tools/index.html
        print(f"  [UPLOAD] index.html -> {REMOTE_TOOLS_DIR}/index.html")
        sftp.put(LOCAL_TOOLS_INDEX, f"{REMOTE_TOOLS_DIR}/index.html")

        # 设置权限
        client.exec_command(f"sudo chown -R www-data:www-data {REMOTE_TOOLS_DIR}")

        print("\n[SUCCESS] Frontend files deployed!")
        print(f"Fortune Tool: https://www.masyun.site/tools/fortune.html")

    finally:
        sftp.close()
        client.close()

if __name__ == "__main__":
    deploy_frontend()
