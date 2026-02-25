@echo off
chcp 65001 >nul
title 码上云开工 - 文章同步工具
cd /d "%~dp0"
python sync_articles.py
