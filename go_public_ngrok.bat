@echo off
cls
echo ======================================================
echo  Aplikasi POS - Akses Publik (Ngrok)
echo ======================================================
echo.
echo  PENTING:
echo  1. Kamu harus punya file 'ngrok.exe' di dalam folder ini.
echo     (Atau sudah terinstall di laptop).
echo.
echo  2. Jika baru pertama kali, kamu harus memasukkan token dulu:
echo     Ketik: ngrok config add-authtoken <TOKEN_DARI_WEBSITE>
echo.
echo  Menjalankan Ngrok ke Port 5000...
echo.
ngrok http 5000
echo.
echo  Jika muncul pesan error 'command not found', berarti ngrok belum ada.
echo  Silakan download di https://ngrok.com/download
pause
