@echo off
cls
echo ==========================================
echo  Aplikasi POS - Akses Publik (Wangsakum)
echo ==========================================
echo.
echo  Sedang membuat link pendek: https://wangsakum.serveo.net
echo  (Jangan tutup window ini selama ingin diakses dari luar)
echo.
ssh -o StrictHostKeyChecking=no -i pos_key -R wangsakum:80:127.0.0.1:5000 serveo.net
pause
