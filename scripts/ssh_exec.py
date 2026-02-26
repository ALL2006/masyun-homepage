#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""服务器命令执行脚本"""

import paramiko
import sys

sys.stdout.reconfigure(encoding='utf-8')

HOST = '42.193.116.137'
USER = 'ubuntu'
PASSWORD = '22524368041HHbbjj!!'

def run_ssh_command(cmd):
    """执行SSH命令并返回输出"""
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        ssh.connect(HOST, username=USER, password=PASSWORD, timeout=30)
        stdin, stdout, stderr = ssh.exec_command(cmd)
        output = stdout.read().decode('utf-8')
        error = stderr.read().decode('utf-8')
        ssh.close()
        return output, error
    except Exception as e:
        return "", str(e)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        cmd = " ".join(sys.argv[1:])
    else:
        cmd = input("输入命令: ")

    output, error = run_ssh_command(cmd)
    if output:
        print(output)
    if error:
        print(f"[错误] {error}")
