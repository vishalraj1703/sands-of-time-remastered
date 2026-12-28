@echo off
rem Close the game first, then double-click.
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "outfits\wear.ps1" Purple
timeout /t 4 >nul
