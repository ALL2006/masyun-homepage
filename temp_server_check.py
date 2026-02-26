import paramiko
import sys

# 设置输出编码
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

# 密码直接写在变量中
password = '22524368041HHbbjj!!'

ssh.connect(
    hostname='42.193.116.137',
    username='ubuntu',
    password=password,
    port=22,
    timeout=30
)

print("=== Connection successful! ===\n")

commands = [
    'ls -la /etc/nginx/sites-enabled/',
    'sudo cat /etc/nginx/sites-enabled/default 2>/dev/null | head -100',
    'pm2 list 2>/dev/null || echo "pm2 not running"',
    'ls -la /var/www/shanxi-tourism/',
    'ls -la /var/www/tourism-finance/',
    'ls -la /var/www/dream-nexus/',
    'curl -I http://localhost 2>/dev/null | head -10',
]

for cmd in commands:
    print(f"\n=== {cmd} ===")
    stdin, stdout, stderr = ssh.exec_command(cmd)
    output = stdout.read().decode('utf-8', errors='replace')
    error = stderr.read().decode('utf-8', errors='replace')
    if output:
        print(output)
    if error:
        print(f"[stderr] {error}")

ssh.close()
print("\n=== Done ===")
