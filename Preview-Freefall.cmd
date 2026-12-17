@echo off
setlocal
cd /d "%~dp0"
"%ProgramFiles%\Freefall\brain\python\python.exe" -I -B "%~dp0preview_windows.py"
pause
endlocal
