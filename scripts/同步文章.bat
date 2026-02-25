@echo off
chcp 65001 >nul
title 码上云开工 - 文章同步工具

cd /d "%~dp0"

:: 检查Cookie文件是否存在
if not exist "cookie.txt" (
    echo ================================================
    echo   首次使用，需要获取Cookie
    echo ================================================
    echo.
    echo 正在启动浏览器...
    echo 请在弹出的浏览器中登录微信公众号
    echo.
    python get_cookie.py
    if errorlevel 1 (
        echo.
        echo 获取Cookie失败，请重试
        pause
        exit /b
    )
    echo.
)

echo ================================================
echo   码上云开工 - 文章同步工具
echo ================================================
echo.

:: 运行同步脚本
python sync_articles.py

echo.
pause
