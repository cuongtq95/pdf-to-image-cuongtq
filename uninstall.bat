@echo off
chcp 65001 >nul
setlocal

echo === Go bo menu chuot phai: Xuat PDF ra anh ===
echo.

where python >nul 2>nul
if errorlevel 1 (
    echo [LOI] Khong tim thay Python tren may.
    pause
    exit /b 1
)

python "%~dp0setup_menu.py" uninstall
echo.
pause
