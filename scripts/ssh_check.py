#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""服务器状态检查脚本"""

import paramiko
import sys

sys.stdout.reconfigure(encoding='utf-8')

# 服务器配置
HOST = '42.193.116.137'
USER = 'ubuntu'
PASSWORD = '22524368041HHbbjj!!'

def main():
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        print(f"正在连接服务器 {HOST}...")
        ssh.connect(HOST, username=USER, password=PASSWORD, timeout=30)
        print("连接成功!\n")

        commands = [
            ('系统信息', 'uname -a && uptime'),
            ('磁盘使用', 'df -h'),
            ('内存使用', 'free -h'),
            ('网站目录', 'ls -la /var/www/'),
            ('Nginx状态', 'systemctl status nginx --no-pager | head -10'),
            ('Docker容器', 'docker ps -a 2>/dev/null || echo "Docker未安装"'),
            ('运行端口', 'ss -tlnp | grep -E "80|443|8000|8001"'),
            ('主站文件', 'ls -la /var/www/masyun-homepage/dist/ 2>/dev/null | head -20'),
        ]

        for name, cmd in commands:
            print(f"\n{'='*50}")
            print(f" {name}")
            print('='*50)
            stdin, stdout, stderr = ssh.exec_command(cmd)
            output = stdout.read().decode('utf-8')
            error = stderr.read().decode('utf-8')
            if output:
                print(output)
            if error and 'warning' not in error.lower():
                print(f"[错误] {error}")

        ssh.close()
        print("\n连接已关闭")

    except paramiko.AuthenticationException:
        print("认证失败: 用户名或密码错误")
    except paramiko.SSHException as e:
        print(f"SSH错误: {e}")
    except Exception as e:
        print(f"连接失败: {e}")

if __name__ == "__main__":
    main()
