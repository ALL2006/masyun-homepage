#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=====================================================
码上云开工 - 文章自动抓取脚本
用途：从微信公众号后台抓取最新文章数据
位置：部署到服务器 /opt/masyun/scripts/
=====================================================
"""

import requests
import json
import time
import os
import sys
from datetime import datetime

# 配置
TOKEN = "963540401"
COOKIE = """appmsglist_action_3946759214=card; wxuin=65107841022058; mm_lang=zh_CN; slave_user=gh_dfdcc919b890; slave_sid=UWpmZjNpM1B5MzJHS3lWRkxBMjhNYnJUeVM0WU9MdHo0V25BcHdyY0dtNXJnOTdhUndJRWwxcmpKUWc4dE0ydEdMMXUwa2RYcDdsMnFzMkZLSHJERXBoUjg1TVFDZU9wTFBXU25GU3BOdjdIOTF3N3llZWhnRkdBSVlEVzVHMXZLSmdJU1lMTE9vRHlXN0U1; slave_bizuin=3946759214; data_bizuin=3946759214; bizuin=3946759214; data_ticket=fdg12jopZL2aH6M5ML20ULzDwh4yJsxlj/Npggt/Lc5lr2Htb4ISM6WTCHEhRxeo"""

PROJECT_DIR = "/var/www/masyun-homepage"
DATA_FILE = f"{PROJECT_DIR}/src/data/articles.json"
LOG_FILE = "/var/log/masyun/fetch.log"

def log(msg):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] {msg}"
    print(line)
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")

def fetch_articles(begin=0, count=10):
    """获取文章列表"""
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
        "token": TOKEN,
        "lang": "zh_CN",
        "f": "json",
        "ajax": 1
    }

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Referer": f"https://mp.weixin.qq.com/cgi-bin/home?t=home/index&token={TOKEN}",
        "Cookie": COOKIE
    }

    try:
        resp = requests.get(url, params=params, headers=headers, timeout=30)
        return resp.json()
    except Exception as e:
        log(f"请求失败: {e}")
        return None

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
        log(f"解析失败: {e}")
        return [], 0

def fetch_all():
    """获取所有文章"""
    all_articles = []
    begin = 0
    count = 10

    log("开始获取文章列表...")

    while True:
        data = fetch_articles(begin=begin, count=count)
        if not data or data.get("base_resp", {}).get("ret") != 0:
            log("获取失败或Cookie已过期")
            break

        articles, total = parse_articles(data)
        if not articles:
            break

        all_articles.extend(articles)
        log(f"已获取 {len(all_articles)}/{total} 篇")

        if len(all_articles) >= total:
            break

        begin += count
        time.sleep(0.5)

    return all_articles

def main():
    log("=" * 50)
    log("开始同步文章...")

    # 获取新数据
    new_articles = fetch_all()

    if not new_articles:
        log("未获取到文章，退出")
        return

    # 读取旧数据
    old_articles = []
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            old_articles = json.load(f)

    # 比较是否有更新
    new_links = {a["link"] for a in new_articles}
    old_links = {a["link"] for a in old_articles}

    added = new_links - old_links
    removed = old_links - new_links

    if not added and not removed and len(new_articles) == len(old_articles):
        log("无新文章，无需更新")
        return

    log(f"检测到变化: +{len(added)} 篇, -{len(removed)} 篇")

    # 保存新数据
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(new_articles, f, ensure_ascii=False, indent=2)

    log(f"已保存 {len(new_articles)} 篇文章到 {DATA_FILE}")

    # 提交到Git
    os.chdir(PROJECT_DIR)
    os.system("git add src/data/articles.json")
    os.system(f'git commit -m "chore: 同步文章数据 ({len(new_articles)}篇)"')
    os.system("git push origin master")

    log("已提交到Git仓库")

    # 触发构建
    log("触发网站构建...")
    os.system("npm run build")
    log("构建完成")

    log("=" * 50)

if __name__ == "__main__":
    main()
