@echo off
setlocal
cd /d "%~dp0"
py -m pip install --upgrade pip
py -m pip install -r requirements.txt
py -m PyInstaller --noconfirm --clean --windowed --onefile --name StudyMateAI src\main.py
echo.
echo Build complete. EXE location: dist\StudyMateAI.exe
pause
