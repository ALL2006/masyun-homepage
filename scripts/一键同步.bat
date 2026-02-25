@echo off
chcp 65001 >nul
title 码上云开工 - 一键同步

cd /d "%~dp0"

echo ================================================
echo   码上云开工 - 一键同步工具
echo ================================================
echo.

:: 步骤1: 获取Cookie（会启动浏览器等待登录）
echo [步骤1/3] 获取Cookie
echo.
python get_cookie.py

:: 检查Cookie是否获取成功
if not exist "cookie.txt" (
    echo.
    echo Cookie获取失败，请重试
    pause
    exit /b
)

echo.
echo ================================================
echo [步骤2/3] 同步文章
echo ================================================
echo.

:: 步骤2: 同步文章
python sync_articles.py

echo.
echo ================================================
echo [步骤3/3] 等待服务器更新（约1分钟）
echo ================================================
echo.
echo 服务器地址: https://www.masyun.site/blog/
echo.
pause
