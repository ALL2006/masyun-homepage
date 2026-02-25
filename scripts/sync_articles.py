#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
码上云开工 - 文章同步脚本 v3
支持手动Cookie或自动读取
"""

import os
import sys
import json
import time
import requests
import subprocess
from datetime import datetime
from pathlib import Path

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

PROJECT_DIR = Path(__file__).parent.parent
DATA_FILE = PROJECT_DIR / "src" / "data" / "articles.json"

# Cookie和Token文件路径
COOKIE_FILE = PROJECT_DIR / "scripts" / "cookie.txt"
TOKEN_FILE = PROJECT_DIR / "scripts" / "token.txt"

# 默认Token
DEFAULT_TOKEN = "963540401"


def get_token():
    """读取保存的Token"""
    if TOKEN_FILE.exists():
        with open(TOKEN_FILE, "r") as f:
            return f.read().strip()
    return DEFAULT_TOKEN


TOKEN = get_token()


def get_cookie_from_file():
    """从文件读取Cookie"""
    if COOKIE_FILE.exists():
        with open(COOKIE_FILE, "r", encoding="utf-8") as f:
            cookie = f.read().strip()
            if cookie:
                print("[1/4] 使用保存的Cookie文件")
                return cookie
    return None


def get_cookie_from_clipboard():
    """尝试从剪贴板读取Cookie"""
    try:
        import pyperclip
        clipboard = pyperclip.paste()
        if 'slave_user' in clipboard and 'slave_sid' in clipboard:
            return clipboard.strip()
    except:
        pass
    return None


def input_cookie():
    """让用户输入Cookie"""
    print("\n" + "=" * 50)
    print("请按以下步骤获取Cookie：")
    print("=" * 50)
    print("\n1. 打开Edge浏览器")
    print("2. 访问 mp.weixin.qq.com 并登录")
    print("3. 按 F12 打开开发者工具")
    print("4. 切换到 Network 标签")
    print("5. 刷新页面")
    print("6. 点击任意一个请求")
    print("7. 在 Headers 中找到 Cookie")
    print("8. 复制 Cookie 值")
    print("\n然后粘贴到下面：")
    print("-" * 50)

    cookie = input("Cookie: ").strip()

    if cookie:
        # 保存到文件
        with open(COOKIE_FILE, "w", encoding="utf-8") as f:
            f.write(cookie)
        print("\n[OK] Cookie已保存，下次无需重新输入")

    return cookie


def fetch_articles(cookie_string, begin=0, count=10):
    url = "https://mp.weixin.qq.com/cgi-bin/appmsgpublish"
    params = {
        "sub": "list", "begin": begin, "count": count,
        "type": "101_1_102_103", "free_publish_type": "1_102_103",
        "sub_action": "list_ex", "token": TOKEN,
        "lang": "zh_CN", "f": "json", "ajax": 1
    }
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Cookie": cookie_string
    }
    return requests.get(url, params=params, headers=headers, timeout=30).json()


def parse_articles(data):
    articles = []
    publish_page = data.get("publish_page", {})
    if isinstance(publish_page, str):
        publish_page = json.loads(publish_page)
    total = publish_page.get("total_count", 0)

    for item in publish_page.get("publish_list", []):
        info = item.get("publish_info", {})
        if isinstance(info, str):
            info = json.loads(info)
        for a in info.get("appmsgex", []):
            if a.get("title") and a.get("link"):
                articles.append({
                    "title": a["title"], "link": a["link"],
                    "author": a.get("author_name", ""),
                    "create_time": a.get("create_time", 0),
                    "digest": a.get("digest", ""),
                    "cover": a.get("cover", "")
                })
    return articles, total


def fetch_all_articles(cookie_string):
    print("[2/4] 正在抓取文章列表...")
    all_articles = []
    begin = 0

    while True:
        data = fetch_articles(cookie_string, begin=begin, count=10)
        if data.get("base_resp", {}).get("ret") != 0:
            print(f"  [错误] Cookie已过期或无效")
            return None
        articles, total = parse_articles(data)
        if not articles:
            break
        all_articles.extend(articles)
        print(f"  已获取 {len(all_articles)}/{total} 篇...")
        if len(all_articles) >= total:
            break
        begin += 10
        time.sleep(0.5)

    return all_articles


def save_articles(articles):
    print(f"[3/4] 保存 {len(articles)} 篇文章...")
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(articles, f, ensure_ascii=False, indent=2)
    print(f"  [OK] 已保存")


def git_push():
    print("[4/4] 推送到Git仓库...")
    os.chdir(PROJECT_DIR)

    # 检查articles.json是否有变化
    result = subprocess.run(
        ["git", "diff", "--quiet", "src/data/articles.json"],
        capture_output=True
    )

    if result.returncode == 0:
        print("  文章无变化，无需提交")
        return False

    subprocess.run(["git", "add", "src/data/articles.json"], check=True)
    subprocess.run(["git", "commit", "-m",
                   f"sync: 文章同步 ({datetime.now().strftime('%Y-%m-%d %H:%M')}"],
                  check=True)
    subprocess.run(["git", "push", "origin", "master"], check=True)
    print("  [OK] 已推送到Gitee")
    return True


def main():
    print("=" * 50)
    print("码上云开工 - 文章同步工具 v3")
    print("=" * 50)
    print()

    # 获取Cookie
    cookie = get_cookie_from_file()
    if not cookie:
        cookie = get_cookie_from_clipboard()
    if not cookie:
        cookie = input_cookie()

    if not cookie:
        print("\n[错误] 未获取到Cookie")
        input("\n按回车键退出...")
        return

    # 抓取文章
    articles = fetch_all_articles(cookie)
    if not articles:
        # Cookie可能过期，删除并重新获取
        if COOKIE_FILE.exists():
            COOKIE_FILE.unlink()
        print("\nCookie可能已过期，请重新获取")
        input("\n按回车键退出...")
        return

    # 保存
    save_articles(articles)

    # Git推送
    pushed = git_push()

    print()
    print("=" * 50)
    if pushed:
        print("[OK] 同步完成！")
        print("     服务器将在1分钟内自动更新")
        print("     https://www.masyun.site/blog/")
    else:
        print("[OK] 文章已是最新")
    print("=" * 50)

    input("\n按回车键退出...")


if __name__ == "__main__":
    main()
