@echo off
title PDF Studio Pro v1.1.0
color 0B
echo ==========================================
echo      PDF Studio Pro v1.1.0 - Launcher
echo ==========================================
echo.

:: Switch to the folder where this .bat file is located
cd /d "%~dp0"

echo [1/2] Installing / verifying dependencies...
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo [ERROR] Failed to install dependencies. Please make sure Python is installed and added to PATH.
    pause
    exit /b 1
)

echo.
echo [2/2] Launching PDF Studio Pro v1.1.0...
python main.py

if errorlevel 1 (
    echo.
    echo [ERROR] Application exited with an error.
    pause
)
