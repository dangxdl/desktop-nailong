@echo off
cd /d "%~dp0"
echo Bikin DesktopNailong.exe, tunggu bentar...
python -m pip install pyinstaller
python -m PyInstaller --onefile --windowed --name DesktopNailong --add-data "assets;assets" main.py
echo.
echo Beres, exe-nya ada di folder dist
pause
