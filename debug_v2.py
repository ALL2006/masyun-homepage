"""使用 Python requests 测试 API"""
import paramiko
import sys
sys.stdout.reconfigure(encoding='utf-8')

SERVER_HOST = "42.193.116.137"
SERVER_USER = "ubuntu"
SERVER_PASSWORD = "22524368041HHbbjj!!"

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(SERVER_HOST, username=SERVER_USER, password=SERVER_PASSWORD, timeout=30)

def run(cmd):
    stdin, stdout, stderr = client.exec_command(cmd)
    return stdout.read().decode(), stderr.read().decode()

# 使用 Python 测试 API
print("=== 使用 Python 测试本地 API ===")
test_script = '''
python3 -c "
import urllib.request
import json

# 测试生肖运势
req = urllib.request.Request('http://127.0.0.1:9000/api/fortune/zodiac/龙')
with urllib.request.urlopen(req, timeout=30) as resp:
    data = json.loads(resp.read().decode())
    print('fortune_level:', data.get('fortune_level'))
    print('description keys:', list(data.get('description', {}).keys()) if data.get('description') else None)
    print('ai_insight:', data.get('ai_insight', 'N/A')[:50] if data.get('ai_insight') else 'N/A')
"
'''
out, err = run(test_script)
print(out)
if err:
    print(f"Error: {err}")

# 测试外部 API
print("\n=== 测试外部 API ===")
out, err = run("curl -s -H 'Host: masyun.site' 'http://127.0.0.1/api/fortune/zodiac/龙' | python3 -m json.tool 2>&1 | head -30")
print(out)

client.close()
