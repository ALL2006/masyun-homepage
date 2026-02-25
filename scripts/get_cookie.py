#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
使用Playwright自动获取微信公众号Cookie
"""

import sys
import json
import time
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding='utf-8')

PROJECT_DIR = Path(__file__).parent.parent
COOKIE_FILE = PROJECT_DIR / "scripts" / "cookie.txt"
TOKEN = "963540401"


def get_wechat_cookies():
    """使用Playwright获取微信公众号Cookie"""
    print("正在启动Edge浏览器...")

    try:
        with sync_playwright() as p:
            # 启动Edge浏览器
            browser = p.chromium.launch(
                channel="msedge",
                headless=False,  # 显示浏览器窗口
                args=["--start-maximized"]
            )

            context = browser.new_context()
            page = context.new_page()

            # 访问微信公众号
            print("正在访问微信公众号...")
            page.goto("https://mp.weixin.qq.com")

            # 等待用户登录
            print("\n" + "=" * 50)
            print("请在浏览器中登录微信公众号")
            print("登录成功后，脚本会自动获取Cookie")
            print("=" * 50)

            # 等待登录成功（检测URL包含token）
            print("\n等待登录...")
            try:
                page.wait_for_url(lambda url: "token=" in url, timeout=300000)
                print("\n✓ 检测到登录成功！")
                time.sleep(2)  # 等待页面完全加载
            except Exception as e:
                print(f"\n等待超时: {e}")
                browser.close()
                return None

            # 获取所有Cookie
            all_cookies = context.cookies()

            # 筛选微信相关Cookie
            wechat_cookies = [
                c for c in all_cookies
                if 'weixin.qq.com' in c.get('domain', '')
            ]

            if not wechat_cookies:
                print("未获取到微信Cookie")
                browser.close()
                return None

            # 转换为字符串格式
            cookie_string = "; ".join([
                f"{c['name']}={c['value']}"
                for c in wechat_cookies
            ])

            print(f"\n✓ 成功获取 {len(wechat_cookies)} 个Cookie")

            # 保存到文件
            COOKIE_FILE.parent.mkdir(parents=True, exist_ok=True)
            with open(COOKIE_FILE, "w", encoding="utf-8") as f:
                f.write(cookie_string)
            print(f"✓ Cookie已保存")

            browser.close()
            return cookie_string

    except Exception as e:
        print(f"\n错误: {e}")
        print("\n如果提示找不到Edge，请确保已安装Edge浏览器")
        return None


def fetch_articles_test(cookie_string):
    """测试Cookie是否有效"""
    import requests

    print("\n测试Cookie有效性...")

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
            print(f"❌ Cookie无效: {data.get('base_resp', {}).get('err_msg', '未知错误')}")
            return False
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False


def main():
    print("=" * 50)
    print("微信公众号Cookie获取工具")
    print("=" * 50)
    print()

    # 获取Cookie
    cookie = get_wechat_cookies()

    if cookie:
        # 测试
        if fetch_articles_test(cookie):
            print("\n" + "=" * 50)
            print("🎉 设置完成！")
            print("现在可以运行 同步文章.bat 来同步文章了")
            print("=" * 50)


if __name__ == "__main__":
    main()
