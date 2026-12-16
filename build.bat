@echo off
setlocal
cd /d "%~dp0"
if "%~1"=="" (
    powershell -NoProfile -ExecutionPolicy Bypass -File scripts\build.ps1 -Msi || exit /b 1
) else (
    powershell -NoProfile -ExecutionPolicy Bypass -File scripts\build.ps1 -Msi -Tag "%~1" || exit /b 1
)
echo Built dist\WardogsSlotSpot.msi and dist\WardogsSlotSpot.exe
