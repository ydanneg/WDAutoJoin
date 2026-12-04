@echo off
setlocal
cd /d "%~dp0"
py -m pip install -r requirements.txt || exit /b 1
if "%~1"=="" (
    py scripts\build.py || exit /b 1
) else (
    py scripts\build.py --tag "%~1" || exit /b 1
)
echo Built dist\WardogsClicker.exe
