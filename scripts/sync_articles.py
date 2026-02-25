#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=====================================================
码上云开工 - 文章同步脚本
功能：从Edge浏览器自动读取Cookie，抓取微信公众号文章
使用：python sync_articles.py
=====================================================
"""

import os
import sys
import json
import time
import sqlite3
import shutil
import base64
import requests
from datetime import datetime
from pathlib import Path
from Crypto.Cipher import AES
import win32crypt

# ==================== 配置 ====================
PROJECT_DIR = Path(__file__).parent.parent
DATA_FILE = PROJECT_DIR / "src" / "data" / "articles.json"
TOKEN = "963540401"

# Edge浏览器Cookie路径
EDGE_COOKIE_PATH = Path(os.environ['LOCALAPPDATA']) / "Microsoft/Edge/User Data/Default/Network/Cookies"
EDGE_LOCAL_STATE = Path(os.environ['LOCALAPPDATA']) / "Microsoft/Edge/User Data/Local State"
# ==============================================

def get_edge_encryption_key():
    """获取Edge浏览器的加密密钥"""
    with open(EDGE_LOCAL_STATE, 'r', encoding='utf-8') as f:
        local_state = json.load(f)

    encrypted_key = base64.b64decode(local_state['os_crypt']['encrypted_key'])
    # 去除DPAPI前缀
    encrypted_key = encrypted_key[5:]
    # 使用Windows DPAPI解密
    decrypted_key = win32crypt.CryptUnprotectData(encrypted_key, None, None, None, 0)
    return decrypted_key

def decrypt_cookie_value(encrypted_value, key):
    """解密Cookie值"""
    try:
        # Chrome/Edge的新加密方式 (v10或v11前缀)
        if encrypted_value[:3] in [b'v10', b'v11']:
            # 提取nonce (12字节), ciphertext, tag
            nonce = encrypted_value[3:15]
            ciphertext = encrypted_value[15:-16]
            tag = encrypted_value[-16:]

            cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
            decrypted = cipher.decrypt_and_verify(ciphertext, tag)
            return decrypted.decode('utf-8')
        else:
            # 旧版加密方式（直接使用DPAPI）
            decrypted = win32crypt.CryptUnprotectData(encrypted_value, None, None, None, 0)
            return decrypted[1].decode('utf-8')
    except Exception as e:
        return ""

def get_wechat_cookies_from_edge():
    """从Edge浏览器获取微信公众号的Cookie"""
    print("[1/4] 正在读取Edge浏览器Cookie...")

    # 复制Cookie数据库（避免锁定）
    temp_cookie_path = Path("temp_cookies.db")

    # 检查Edge是否在运行
    import subprocess
    result = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq msedge.exe'], capture_output=True, text=True)
    if 'msedge.exe' in result.stdout:
        print("\n⚠️ 检测到Edge浏览器正在运行！")
        print("请先关闭Edge浏览器后重试（Cookie文件被锁定）")
        print("\n或者你可以：")
        print("1. 关闭Edge浏览器")
        print("2. 重新运行此脚本")
        return None

    try:
        shutil.copy2(EDGE_COOKIE_PATH, temp_cookie_path)
    except PermissionError:
        print("\n❌ 无法读取Cookie文件，请确保Edge浏览器已完全关闭")
        return None

    try:
        # 获取加密密钥
        key = get_edge_encryption_key()

        # 读取Cookie
        conn = sqlite3.connect(temp_cookie_path)
        cursor = conn.cursor()

        # 查询微信公众号相关Cookie
        cursor.execute("""
            SELECT name, encrypted_value, host_key
            FROM cookies
            WHERE host_key LIKE '%weixin.qq.com%'
        """)

        cookies = {}
        for name, encrypted_value, host in cursor.fetchall():
            decrypted = decrypt_cookie_value(encrypted_value, key)
            if decrypted:
                cookies[name] = decrypted

        conn.close()

        if not cookies:
            print("❌ 未找到微信Cookie，请确保已在Edge浏览器登录微信公众平台")
            return None

        print(f"✅ 成功获取 {len(cookies)} 个Cookie")
        return cookies

    finally:
        # 清理临时文件
        if temp_cookie_path.exists():
            temp_cookie_path.unlink()

def cookies_to_string(cookies):
    """将Cookie字典转换为字符串格式"""
    return "; ".join([f"{k}={v}" for k, v in cookies.items()])

def fetch_articles(cookie_string, begin=0, count=10):
    """抓取文章列表"""
    url = "https://mp.weixin.qq.com/cgi-bin/appmsgpublish"

    params = {
        "sub": "list",
        "begin": begin,
        "count": count,
        "query": "",
        "type": "101_1_102_103",
        "show_type": "",
        "free_publish_type": "1_102_103",
        "sub_action": "list_ex",
        "search_card": 0,
        "fingerprint": "1a8374f95e0a76561e10f22e2fd44e12",
        "token": TOKEN,
        "lang": "zh_CN",
        "f": "json",
        "ajax": 1
    }

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36 Edg/145.0.0.0",
        "Referer": f"https://mp.weixin.qq.com/cgi-bin/home?t=home/index&token={TOKEN}&lang=zh_CN",
        "Cookie": cookie_string
    }

    response = requests.get(url, params=params, headers=headers, timeout=30)
    return response.json()

def parse_articles(data):
    """解析文章数据"""
    articles = []

    try:
        publish_page = data.get("publish_page", {})
        if isinstance(publish_page, str):
            publish_page = json.loads(publish_page)

        publish_list = publish_page.get("publish_list", [])
        total = publish_page.get("total_count", 0)

        for item in publish_list:
            publish_info = item.get("publish_info", {})
            if isinstance(publish_info, str):
                publish_info = json.loads(publish_info)

            appmsgex = publish_info.get("appmsgex", [])
            for article in appmsgex:
                title = article.get("title", "")
                link = article.get("link", "")
                if title and link:
                    articles.append({
                        "title": title,
                        "link": link,
                        "author": article.get("author_name", ""),
                        "create_time": article.get("create_time", 0),
                        "digest": article.get("digest", ""),
                        "cover": article.get("cover", "")
                    })

        return articles, total
    except Exception as e:
        print(f"解析错误: {e}")
        return [], 0

def fetch_all_articles(cookie_string):
    """抓取所有文章"""
    print("[2/4] 正在抓取文章列表...")

    all_articles = []
    begin = 0
    count = 10

    while True:
        data = fetch_articles(cookie_string, begin=begin, count=count)

        if data.get("base_resp", {}).get("ret") != 0:
            print(f"❌ 请求失败: {data.get('base_resp', {}).get('err_msg', '未知错误')}")
            break

        articles, total = parse_articles(data)
        if not articles:
            break

        all_articles.extend(articles)
        print(f"  已获取 {len(all_articles)}/{total} 篇...")

        if len(all_articles) >= total:
            break

        begin += count
        time.sleep(0.5)

    return all_articles

def save_articles(articles):
    """保存文章数据"""
    print(f"[3/4] 保存 {len(articles)} 篇文章...")

    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(articles, f, ensure_ascii=False, indent=2)

    print(f"✅ 已保存到: {DATA_FILE}")

def git_push():
    """提交并推送到Git"""
    print("[4/4] 推送到Git仓库...")

    os.chdir(PROJECT_DIR)

    # 检查是否有变更
    import subprocess

    result = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True)
    if not result.stdout.strip():
        print("  无变更需要提交")
        return False

    # 添加、提交、推送
    subprocess.run(["git", "add", "src/data/articles.json"], check=True)
    subprocess.run(["git", "commit", "-m", f"chore: 同步文章数据 ({datetime.now().strftime('%Y-%m-%d')})"], check=True)
    subprocess.run(["git", "push", "origin", "master"], check=True)

    print("✅ 已推送到Gitee")
    return True

def main():
    print("=" * 50)
    print("码上云开工 - 文章同步工具")
    print("=" * 50)
    print()

    # 1. 获取Cookie
    cookies = get_wechat_cookies_from_edge()
    if not cookies:
        print("\n请在Edge浏览器中登录微信公众平台后重试")
        input("按回车键退出...")
        return

    cookie_string = cookies_to_string(cookies)

    # 2. 抓取文章
    articles = fetch_all_articles(cookie_string)
    if not articles:
        print("❌ 未获取到文章")
        input("按回车键退出...")
        return

    # 3. 保存
    save_articles(articles)

    # 4. Git推送
    pushed = git_push()

    print()
    print("=" * 50)
    if pushed:
        print("✅ 同步完成！服务器将在几分钟内自动更新")
        print("   网站地址: https://www.masyun.site/blog/")
    else:
        print("✅ 文章已是最新，无需更新")
    print("=" * 50)

    input("\n按回车键退出...")

if __name__ == "__main__":
    main()
