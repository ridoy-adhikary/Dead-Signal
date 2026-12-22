@echo off
REM Double-click to play. Requires Python with pygame installed.
cd /d "%~dp0"
where python >nul 2>nul
if errorlevel 1 (
    echo Python was not found. Install Python 3.11 or 3.12, then try again.
    pause
    exit /b 1
)
python -c "import pygame" >nul 2>nul
if errorlevel 1 (
    echo Installing dependencies...
    python -m pip install --upgrade pip
    python -m pip install -r requirements.txt
)
python game.py
if errorlevel 1 pause
