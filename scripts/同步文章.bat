@echo off
chcp 65001 >nul
title 码上云开工 - 文章同步工具

echo ================================================
echo   码上云开工 - 文章同步工具
echo ================================================
echo.

:: 检测并自动关闭Edge浏览器
tasklist /FI "IMAGENAME eq msedge.exe" 2>NUL | find /I /N "msedge.exe">NUL
if "%ERRORLEVEL%"=="0" (
    echo [1/2] 检测到Edge正在运行，正在关闭...
    taskkill /F /IM msedge.exe >nul 2>&1
    timeout /t 2 /nobreak >nul
    echo       Edge已关闭
    echo.
)

echo [2/2] 同步文章中...
echo.

cd /d "%~dp0"
python sync_articles.py

echo.
pause
