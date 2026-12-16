@echo off
setlocal
cd /d "%~dp0"
py -m pip install -e ".[build]" || exit /b 1
if "%~1"=="" (
    py scripts\build.py --msi || exit /b 1
) else (
    py scripts\build.py --msi --tag "%~1" || exit /b 1
)
echo Built dist\WDAutoJoin.msi and dist\WDAutoJoin.exe
