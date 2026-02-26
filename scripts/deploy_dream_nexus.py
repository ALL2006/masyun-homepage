#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""梦境解析项目部署脚本"""

import paramiko
import os
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

HOST = '42.193.116.137'
USER = 'ubuntu'
PASSWORD = '22524368041HHbbjj!!'
REMOTE_PATH = '/var/www/dream-nexus'
LOCAL_PATH = Path(__file__).parent.parent.parent / 'dream-nexus'

# 需要排除的文件/目录
EXCLUDE = ['.next', '.git', '.venv', '.idea', '.trae', '.vercel',
           'node_modules', '.env.local', '*.log']

def should_exclude(name):
    """检查是否应该排除"""
    for pattern in EXCLUDE:
        if pattern.startswith('*'):
            if name.endswith(pattern[1:]):
                return True
        elif name == pattern:
            return True
    return False

def upload_directory(sftp, local_path, remote_path):
    """递归上传目录"""
    local_path = Path(local_path)

    # 创建远程目录
    try:
        sftp.mkdir(remote_path)
    except:
        pass

    for item in local_path.iterdir():
        if should_exclude(item.name):
            print(f"  跳过: {item.name}")
            continue

        remote_item = f"{remote_path}/{item.name}"

        if item.is_dir():
            print(f"  目录: {item.name}/")
            upload_directory(sftp, item, remote_item)
        else:
            print(f"  文件: {item.name}")
            sftp.put(str(item), remote_item)

def main():
    print("=" * 50)
    print("梦境解析项目 - 部署脚本")
    print("=" * 50)
    print(f"本地路径: {LOCAL_PATH}")
    print(f"远程路径: {REMOTE_PATH}")
    print()

    if not LOCAL_PATH.exists():
        print(f"错误: 本地路径不存在 {LOCAL_PATH}")
        return

    # 连接服务器
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        print("连接服务器...")
        ssh.connect(HOST, username=USER, password=PASSWORD, timeout=30)
        print("连接成功!\n")

        sftp = ssh.open_sftp()

        # 清空远程目录（保留.git）
        print("清空远程目录...")
        stdin, stdout, stderr = ssh.exec_command(f"cd {REMOTE_PATH} && rm -rf $(ls -A | grep -v '.git')")
        stdout.read()

        # 上传文件
        print("上传文件...")
        upload_directory(sftp, LOCAL_PATH, REMOTE_PATH)

        sftp.close()
        print("\n上传完成!")

        # 检查上传结果
        stdin, stdout, stderr = ssh.exec_command(f"ls -la {REMOTE_PATH}")
        print("\n远程目录内容:")
        print(stdout.read().decode('utf-8'))

        ssh.close()

    except Exception as e:
        print(f"错误: {e}")

if __name__ == "__main__":
    main()
