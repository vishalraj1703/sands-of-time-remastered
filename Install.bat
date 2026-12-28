@echo off
title Sands of Time Reborn - installer
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "installer\Install.ps1" %*
echo.
pause
