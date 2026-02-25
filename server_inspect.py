import paramiko
import sys

sys.stdout.reconfigure(encoding='utf-8')

HOST = "42.193.116.137"
USER = "ubuntu"
PASSWORD = "22524368041HHbbjj!!"

def run_command(ssh, cmd):
    stdin, stdout, stderr = ssh.exec_command(cmd)
    return stdout.read().decode('utf-8'), stderr.read().decode('utf-8')

def main():
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        ssh.connect(HOST, username=USER, password=PASSWORD, timeout=10)

        # 检查项目目录结构
        print("=== /var/www/masyun-homepage Structure ===")
        out, _ = run_command(ssh, "ls -la /var/www/masyun-homepage/")
        print(out)

        # 检查dist目录
        print("\n=== dist Directory ===")
        out, _ = run_command(ssh, "ls -la /var/www/masyun-homepage/dist/")
        print(out)

        # 检查Nginx配置
        print("\n=== Nginx Config ===")
        out, _ = run_command(ssh, "cat /var/www/masyun-homepage/server/nginx/masyun.conf")
        print(out)

        # 检查已启用的Nginx配置
        print("\n=== Enabled Nginx Sites ===")
        out, _ = run_command(ssh, "ls -la /etc/nginx/sites-enabled/ && echo '---' && cat /etc/nginx/sites-enabled/masyun 2>/dev/null || cat /etc/nginx/sites-enabled/default 2>/dev/null | head -50")
        print(out)

        # 检查Git状态
        print("\n=== Git Status ===")
        out, _ = run_command(ssh, "cd /var/www/masyun-homepage && git status && echo '---' && git log --oneline -5")
        print(out)

        # 检查remote
        print("\n=== Git Remote ===")
        out, _ = run_command(ssh, "cd /var/www/masyun-homepage && git remote -v")
        print(out)

    except Exception as e:
        print(f"[ERROR] {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()
