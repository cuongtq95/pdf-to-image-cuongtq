@echo off
chcp 65001 >nul
setlocal

echo === Cai dat menu chuot phai: Xuat PDF ra anh ===
echo.

where python >nul 2>nul
if errorlevel 1 (
    echo [LOI] Khong tim thay Python tren may. Vui long cai Python 3.10+ va tich "Add Python to PATH".
    pause
    exit /b 1
)

python -c "import pymupdf" >nul 2>nul
if errorlevel 1 (
    echo Dang cai dat thu vien PyMuPDF...
    python -m pip install --upgrade pymupdf
    if errorlevel 1 (
        echo [LOI] Khong the cai dat PyMuPDF. Kiem tra ket noi mang.
        pause
        exit /b 1
    )
)

python "%~dp0setup_menu.py" install
if errorlevel 1 (
    echo [LOI] Cai dat that bai.
    pause
    exit /b 1
)

echo.
echo Hoan tat! Click chuot phai vao bat ky tep PDF nao de su dung.
echo (Tren Windows 11, chon "Show more options" hoac nhan Shift+F10.)
pause
