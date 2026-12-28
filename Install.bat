@echo off
title Sands of Time Remastered - installer
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "installer\Install.ps1" %*
set CODE=%errorlevel%
findstr /r /c:" DONE$" /c:"STOPPED:" install-log.txt >nul 2>nul && goto end
echo CLOSED BY SOMETHING ELSE, code %CODE%>>install-log.txt
echo.
echo NOT FINISHED. Something closed the installer without a message, code %CODE%.
echo Often this is an antivirus. Look in its history to see which file it stopped.
echo Do not switch it off. Let it scan openjade-windows-x64.zip in PUT DOWNLOADS HERE.
echo If the scan is clean, start "Install - unpack openjade myself.bat" instead.
echo If it warns you, stop here.
echo.
echo The last steps of the installer were:
echo.
type install-log.txt
:end
echo.
pause
