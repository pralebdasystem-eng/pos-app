@echo off
echo Menghentikan aplikasi...
taskkill /F /IM python.exe /T 2>nul
taskkill /F /IM ssh.exe /T 2>nul
echo.
echo Aplikasi sudah berhenti.
pause
