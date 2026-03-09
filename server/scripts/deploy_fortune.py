# -*- coding: utf-8 -*-
"""
命理测算API部署脚本
使用 paramiko 连接服务器并部署 fortune-api 服务
"""
import paramiko
import os
import time
import sys

# 设置标准输出编码
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 服务器连接信息
SERVER_HOST = "42.193.116.137"
SERVER_USER = "ubuntu"
SERVER_PASSWORD = "22524368041HHbbjj!!"

# 本地项目路径
LOCAL_PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOCAL_FORTUNE_API = os.path.join(LOCAL_PROJECT, "fortune-api")
LOCAL_NGINX_CONF = os.path.join(LOCAL_PROJECT, "nginx", "masyun.conf")

# 服务器目标路径
REMOTE_FORTUNE_API = "/opt/masyun/fortune-api"


def create_ssh_client():
    """创建SSH连接"""
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(SERVER_HOST, username=SERVER_USER, password=SERVER_PASSWORD)
    print(f"[OK] Connected to {SERVER_HOST}")
    return client


def run_command(client, command, show_output=True):
    """执行远程命令"""
    stdin, stdout, stderr = client.exec_command(command)
    exit_code = stdout.channel.recv_exit_status()
    output = stdout.read().decode('utf-8')
    error = stderr.read().decode('utf-8')

    if show_output and output:
        print(output)
    if exit_code != 0 and error:
        print(f"[ERROR] {error}")
    return exit_code, output, error


def upload_directory(sftp, local_dir, remote_dir):
    """上传整个目录"""
    try:
        sftp.stat(remote_dir)
    except FileNotFoundError:
        sftp.mkdir(remote_dir)

    for item in os.listdir(local_dir):
        local_path = os.path.join(local_dir, item)
        remote_path = f"{remote_dir}/{item}"

        if os.path.isfile(local_path):
            print(f"  [UPLOAD] {item}")
            sftp.put(local_path, remote_path)
        elif os.path.isdir(local_path):
            upload_directory(sftp, local_path, remote_path)


def deploy_fortune_api():
    """部署命理测算API"""
    print("\n" + "="*50)
    print("[DEPLOY] Fortune API Deployment Started")
    print("="*50)

    client = create_ssh_client()
    sftp = client.open_sftp()

    try:
        # 1. 创建远程目录
        print("\n[STEP 1] Creating remote directory...")
        run_command(client, f"sudo mkdir -p {REMOTE_FORTUNE_API}")
        run_command(client, f"sudo chown {SERVER_USER}:{SERVER_USER} {REMOTE_FORTUNE_API}")

        # 2. 上传 fortune-api 文件
        print("\n[STEP 2] Uploading fortune-api files...")
        upload_directory(sftp, LOCAL_FORTUNE_API, REMOTE_FORTUNE_API)

        # 3. 安装Python依赖
        print("\n[STEP 3] Installing Python dependencies...")
        run_command(client, f"cd {REMOTE_FORTUNE_API} && pip3 install -r requirements.txt")

        # 4. 创建 systemd 服务文件
        print("\n[STEP 4] Creating systemd service...")
        service_content = """[Unit]
Description=Fortune API Service
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/opt/masyun/fortune-api
ExecStart=/usr/bin/python3 -m uvicorn main:app --host 127.0.0.1 --port 9000
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
"""
        with sftp.file('/tmp/fortune-api.service', 'w') as f:
            f.write(service_content)
        run_command(client, "sudo mv /tmp/fortune-api.service /etc/systemd/system/")
        run_command(client, "sudo systemctl daemon-reload")

        # 5. 更新 Nginx 配置
        print("\n[STEP 5] Updating Nginx config...")
        sftp.put(LOCAL_NGINX_CONF, '/tmp/masyun.conf')
        run_command(client, "sudo mv /tmp/masyun.conf /etc/nginx/conf.d/")
        run_command(client, "sudo nginx -t")

        # 6. 启动服务
        print("\n[STEP 6] Starting services...")
        run_command(client, "sudo systemctl enable fortune-api")
        run_command(client, "sudo systemctl restart fortune-api")
        run_command(client, "sudo systemctl reload nginx")

        # 7. 检查服务状态
        print("\n[STEP 7] Checking service status...")
        time.sleep(2)
        run_command(client, "sudo systemctl status fortune-api --no-pager -l")

        # 8. 测试API
        print("\n[STEP 8] Testing API...")
        run_command(client, "curl -s http://127.0.0.1:9000/")

        print("\n" + "="*50)
        print("[SUCCESS] Deployment Complete!")
        print(f"API URL: https://www.masyun.site/api/fortune")
        print(f"API Docs: https://www.masyun.site/api/fortune/docs")
        print("="*50)

    except Exception as e:
        print(f"\n[FAILED] Deployment failed: {e}")
        raise
    finally:
        sftp.close()
        client.close()


if __name__ == "__main__":
    deploy_fortune_api()
