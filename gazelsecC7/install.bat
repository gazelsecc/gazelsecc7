@echo off
title BLACKOUT OSINT - Installer
color 0A

echo.
echo  ██████╗ ██╗      █████╗  ██████╗██╗  ██╗ ██████╗ ██╗   ██╗████████╗
echo  ██╔══██╗██║     ██╔══██╗██╔════╝██║ ██╔╝██╔═══██╗██║   ██║╚══██╔══╝
echo  ██████╔╝██║     ███████║██║     █████╔╝ ██║   ██║██║   ██║   ██║
echo  ██╔══██╗██║     ██╔══██║██║     ██╔═██╗ ██║   ██║██║   ██║   ██║
echo  ██████╔╝███████╗██║  ██║╚██████╗██║  ██╗╚██████╔╝╚██████╔╝   ██║
echo  ╚═════╝ ╚══════╝╚═╝  ╚═╝ ╚═════╝╚═╝  ╚═╝ ╚═════╝  ╚═════╝    ╚═╝
echo.
echo  [*] Installing BLACKOUT OSINT dependencies...
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo  [ERROR] Python not found! Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

pip install -r requirements.txt
if errorlevel 1 (
    echo  [ERROR] Failed to install dependencies!
    pause
    exit /b 1
)

echo.
echo  [+] Installation complete!
echo  [+] Run: python main.py
echo.
pause
