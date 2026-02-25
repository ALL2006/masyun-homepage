#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
码上云开工 - Cookie获取工具
等待用户在浏览器中登录后自动获取Cookie
"""

import sys
import json
import time
import os
from pathlib import Path
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8')

PROJECT_DIR = Path(__file__).parent.parent
COOKIE_FILE = PROJECT_DIR / "scripts" / "cookie.txt"
TOKEN = "963540401"


def get_cookie_with_browser():
    """启动浏览器等待用户登录并获取Cookie"""
    from playwright.sync_api import sync_playwright

    print("\n" + "=" * 50)
    print("即将启动Edge浏览器")
    print("=" * 50)
    print("\n请在浏览器中完成以下操作：")
    print("  1. 扫码登录微信公众号")
    print("  2. 登录成功后脚本会自动获取Cookie")
    print("\n提示：脚本会等待最多5分钟")
    print("=" * 50)
    print()

    # 自动启动浏览器（不需要按键）
    print("\n[启动中] 3秒后自动启动浏览器...")
    time.sleep(3)

    with sync_playwright() as p:
        print("\n[启动中] 正在启动Edge浏览器...")

        browser = p.chromium.launch(
            channel="msedge",
            headless=False,
            args=["--start-maximized"]
        )

        context = browser.new_context()
        page = context.new_page()

        # 访问微信公众号
        print("[访问中] 正在打开微信公众平台...")
        page.goto("https://mp.weixin.qq.com")

        print("\n" + "=" * 50)
        print("⏳ 等待登录...")
        print("   （请在浏览器中扫码登录）")
        print("=" * 50)

        # 等待登录成功（最多5分钟）
        try:
            # 检测URL包含token
            page.wait_for_url(lambda url: "token=" in url, timeout=300000)
            print("\n✅ 检测到登录成功！")

            # 提取token
            current_url = page.url
            import re
            token_match = re.search(r'token=(\d+)', current_url)
            if token_match:
                token = token_match.group(1)
                token_file = COOKIE_FILE.parent / "token.txt"
                with open(token_file, "w") as f:
                    f.write(token)
                print(f"✅ Token已保存: {token}")

            # 等待页面完全加载
            time.sleep(3)

        except Exception as e:
            print(f"\n❌ 等待超时（5分钟）")
            browser.close()
            return None

        # 获取所有Cookie
        print("\n[获取中] 正在获取Cookie...")
        all_cookies = context.cookies()

        # 筛选微信相关Cookie
        wechat_cookies = [
            c for c in all_cookies
            if 'weixin.qq.com' in c.get('domain', '')
        ]

        if not wechat_cookies:
            print("❌ 未获取到微信Cookie")
            browser.close()
            return None

        # 转换为字符串格式
        cookie_string = "; ".join([
            f"{c['name']}={c['value']}"
            for c in wechat_cookies
        ])

        print(f"✅ 成功获取 {len(wechat_cookies)} 个Cookie")

        # 保存到文件
        COOKIE_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(COOKIE_FILE, "w", encoding="utf-8") as f:
            f.write(cookie_string)
        print(f"✅ Cookie已保存到 cookie.txt")

        browser.close()
        return cookie_string


def test_cookie(cookie_string):
    """测试Cookie是否有效"""
    import requests

    print("\n[测试中] 验证Cookie有效性...")

    url = "https://mp.weixin.qq.com/cgi-bin/appmsgpublish"
    params = {
        "sub": "list", "begin": 0, "count": 5,
        "token": TOKEN, "lang": "zh_CN", "f": "json", "ajax": 1
    }
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Cookie": cookie_string
    }

    try:
        resp = requests.get(url, params=params, headers=headers, timeout=30)
        data = resp.json()

        if data.get("base_resp", {}).get("ret") == 0:
            publish_page = data.get("publish_page", {})
            if isinstance(publish_page, str):
                publish_page = json.loads(publish_page)
            total = publish_page.get("total_count", 0)
            print(f"✅ Cookie有效！共有 {total} 篇文章")
            return True
        else:
            print(f"❌ Cookie无效")
            return False
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False


def main():
    print("=" * 50)
    print("码上云开工 - Cookie获取工具")
    print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 50)

    # 获取Cookie
    cookie = get_cookie_with_browser()

    if cookie:
        # 测试
        if test_cookie(cookie):
            print("\n" + "=" * 50)
            print("🎉 Cookie获取成功！")
            print("现在可以运行「同步文章.bat」来同步文章了")
            print("=" * 50)
        else:
            print("\n⚠️ Cookie测试失败，但Cookie已保存到文件")
            print("   可能原因：")
            print("   1. 刚登录，Cookie需要几秒钟生效")
            print("   2. 请稍后运行「同步文章.bat」重试")

    input("\n按回车键退出...")


if __name__ == "__main__":
    main()
