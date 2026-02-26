import paramiko

def connect_and_execute(commands):
    """连接服务器并执行命令"""
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        ssh.connect(
            hostname='42.193.116.137',
            username='ubuntu',
            password='22524368041HHbbjj!!',
            port=22,
            timeout=30
        )
        print("✅ 连接成功！\n")

        for cmd in commands:
            print(f"=== {cmd} ===")
            stdin, stdout, stderr = ssh.exec_command(cmd)
            output = stdout.read().decode()
            error = stderr.read().decode()
            if output:
                print(output)
            if error:
                print(f"[错误] {error}")
            print()

    except Exception as e:
        print(f"❌ 连接失败: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    # 要执行的命令列表
    commands = [
        "uname -a",
        "docker ps -a",
        "ls -la /home/ubuntu/",
        "cat /etc/nginx/sites-enabled/* 2>/dev/null || cat /etc/nginx/conf.d/*.conf 2>/dev/null || echo 'checking nginx...'",
    ]

    connect_and_execute(commands)
