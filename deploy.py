"""部署脚本 - 将命理测算代码同步到服务器"""
import paramiko
from scp import SCPClient
import os
import sys
from pathlib import Path

# 设置输出编码
sys.stdout.reconfigure(encoding='utf-8')

# 服务器配置
SERVER_HOST = "42.193.116.137"
SERVER_USER = "ubuntu"
SERVER_PASSWORD = "22524368041HHbbjj!!"
SERVER_PATH = "/var/www/masyun-homepage"

# 本地路径
LOCAL_PATH = Path(r"E:\工作区\masyun-homepage")

def create_ssh_client():
    """创建 SSH 客户端"""
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(SERVER_HOST, username=SERVER_USER, password=SERVER_PASSWORD)
    print(f"[OK] 已连接到服务器 {SERVER_HOST}")
    return client

def sync_files(client):
    """同步文件到服务器"""
    with SCPClient(client.get_transport()) as scp:

        # 同步后端服务
        print("正在同步后端服务...")
        local_server = LOCAL_PATH / "server" / "fortune-api"
        remote_server = f"{SERVER_PATH}/server/fortune-api"

        # 创建远程目录
        stdin, stdout, stderr = client.exec_command(f"mkdir -p {remote_server}/core {remote_server}/utils {remote_server}/services {remote_server}/routers")
        stdout.read()

        # 上传核心文件
        files_to_upload = [
            ("core/__init__.py", "core/__init__.py"),
            ("core/config.py", "core/config.py"),
            ("utils/__init__.py", "utils/__init__.py"),
            ("utils/cache.py", "utils/cache.py"),
            ("services/__init__.py", "services/__init__.py"),
            ("services/ai_service.py", "services/ai_service.py"),
            ("services/bazi_service.py", "services/bazi_service.py"),
            ("services/zodiac_service.py", "services/zodiac_service.py"),
            ("services/constellation_service.py", "services/constellation_service.py"),
            ("routers/__init__.py", "routers/__init__.py"),
            ("routers/bazi.py", "routers/bazi.py"),
            ("routers/zodiac.py", "routers/zodiac.py"),
            ("routers/constellation.py", "routers/constellation.py"),
            ("main.py", "main.py"),
            ("requirements.txt", "requirements.txt"),
            (".env", ".env"),
        ]

        for local_file, remote_file in files_to_upload:
            local_path = local_server / local_file
            if local_path.exists():
                remote_full_path = f"{remote_server}/{remote_file}"
                scp.put(str(local_path), remote_full_path)
                print(f"  [OK] {local_file}")
            else:
                print(f"  [SKIP] {local_file} 不存在")

        # 同步前端文件
        print("\n正在同步前端文件...")
        local_frontend = LOCAL_PATH / "public" / "tools" / "fortune.html"
        remote_frontend = f"{SERVER_PATH}/public/tools/fortune.html"

        stdin, stdout, stderr = client.exec_command(f"mkdir -p {SERVER_PATH}/public/tools")
        stdout.read()

        if local_frontend.exists():
            scp.put(str(local_frontend), remote_frontend)
            print(f"  [OK] fortune.html")
        else:
            print(f"  [SKIP] fortune.html 不存在")

def restart_service(client):
    """重启服务器上的服务"""
    print("\n正在重启服务...")

    # 安装依赖
    print("安装依赖...")
    stdin, stdout, stderr = client.exec_command(f"cd {SERVER_PATH}/server/fortune-api && pip3 install -r requirements.txt")
    stdout.read()
    print("  [OK] 依赖安装完成")

    # 重启服务
    print("重启服务...")
    commands = [
        f"pkill -f 'python.*fortune-api' 2>/dev/null || true",
        f"cd {SERVER_PATH}/server/fortune-api && nohup python3 main.py > /tmp/fortune-api.log 2>&1 &",
    ]

    for cmd in commands:
        stdin, stdout, stderr = client.exec_command(cmd)
        stdout.read()

    print("  [OK] 服务已重启")

def main():
    print("=" * 50)
    print("命理测算 AI 功能部署脚本")
    print("=" * 50)

    try:
        client = create_ssh_client()
        sync_files(client)
        restart_service(client)

        print("\n" + "=" * 50)
        print("[SUCCESS] 部署完成!")
        print(f"访问地址: https://www.masyun.site/tools/fortune.html")
        print("=" * 50)

    except Exception as e:
        print(f"[ERROR] 部署失败: {e}")
        raise
    finally:
        if 'client' in locals():
            client.close()

if __name__ == "__main__":
    main()
