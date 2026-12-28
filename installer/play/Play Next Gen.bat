@echo off
rem Best picture at 1080p.
chcp 65001 >nul
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "modes\settings.ps1" 1920 1080 native_aa gtao high
if not exist "reshade\ReShade64.dll" goto start
copy /y "modes\Beautiful.ini" "ReShadePreset.ini" >nul
> reshade\ReShadeApps.ini echo Apps=%~dp0openjade.exe
set "VK_LAYER_PATH=.\reshade"
set "VK_ADD_LAYER_PATH=.\reshade"
set "VK_INSTANCE_LAYERS=VK_LAYER_reshade"
:start
start "" "%~dp0openjade.exe" %*
