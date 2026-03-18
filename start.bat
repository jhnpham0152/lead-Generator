@echo off
set PYTHONUTF8=1
echo Starte GMB Lead Finder...
"%LOCALAPPDATA%\Programs\Python\Python312\python.exe" main.py %1 %2
pause
