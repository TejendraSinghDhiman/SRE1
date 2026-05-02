@echo off
title SRE Pulse — News Updater

:: Move to the folder where this .bat file lives
cd /d "%~dp0"

echo.
echo ============================================
echo   SRE Pulse — News Aggregator
echo ============================================
echo.

:: Step 1: Install / update dependencies
echo [1/3] Installing Python dependencies...
pip install -r requirements.txt --quiet
if %errorlevel% neq 0 (
    echo.
    echo ERROR: pip install failed.
    echo Make sure Python is installed and added to PATH.
    echo Download Python from: https://www.python.org/downloads/
    echo Tick "Add Python to PATH" during installation.
    echo.
    pause
    exit /b 1
)
echo       Done.
echo.

:: Step 2: Run the news fetcher
echo [2/3] Fetching latest SRE news...
echo.
python fetch_news.py
if %errorlevel% neq 0 (
    echo.
    echo ERROR: fetch_news.py failed. See error above.
    echo.
    pause
    exit /b 1
)
echo.

:: Step 3: Open the website in the default browser
echo [3/3] Opening website in your browser...
start index.html

echo.
echo ============================================
echo   All done! The site is open in your browser.
echo   To refresh news: double-click run.bat again.
echo ============================================
echo.
pause
