from __future__ import annotations

import base64
import io
import zipfile
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent
OUT_FILE = SRC_DIR / "Pdf To Image CuongTQ.bat"

INCLUDE_FILES = [
    "pdf_to_img.py",
    "setup_menu.py",
    "uninstall.bat",
]


def build_payload_b64() -> str:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for rel in INCLUDE_FILES:
            path = SRC_DIR / rel
            if not path.is_file():
                raise FileNotFoundError(f"Missing {path}")
            zf.write(path, arcname=rel)
        icons_dir = SRC_DIR / "icons"
        for ico in sorted(icons_dir.glob("*.ico")):
            zf.write(ico, arcname=f"icons/{ico.name}")
    raw = base64.b64encode(buf.getvalue()).decode("ascii")
    return "\n".join(raw[i : i + 76] for i in range(0, len(raw), 76))


def main() -> None:
    payload = build_payload_b64()
    bat_content = f"""@echo off
chcp 65001 >nul
setlocal EnableExtensions

title Cai dat Xuat PDF ra anh - CuongTQ

echo ==================================================
echo    XUAT PDF RA ANH (Menu chuot phai Windows)
echo                  CuongTQ Edition
echo ==================================================
echo.
echo   [1] Cai dat / Cap nhat menu chuot phai
echo   [2] Go bo menu chuot phai
echo   [0] Thoat
echo.
set "CHOICE=1"
set /p "CHOICE=Chon tac vu [Mac dinh 1]: "

if "%CHOICE%"=="0" exit /b 0
if "%CHOICE%"=="2" goto UNINSTALL
goto INSTALL

:CHECK_PYTHON
where python >nul 2>nul
if errorlevel 1 (
    echo.
    echo [LOI] Khong tim thay Python tren may.
    echo Vui long cai Python 3.10+ tu python.org va tich chon "Add Python to PATH".
    pause
    exit /b 1
)
exit /b 0

:INSTALL
call :CHECK_PYTHON || exit /b 1

python -c "import pymupdf" >nul 2>nul
if errorlevel 1 (
    echo.
    echo Dang cai dat thu vien PyMuPDF...
    python -m pip install --upgrade pymupdf
    if errorlevel 1 (
        echo [LOI] Khong the cai dat PyMuPDF. Kiem tra ket noi mang.
        pause
        exit /b 1
    )
)

echo.
echo Dang giai nen va dang ky menu chuot phai...
set "SELF=%~f0"
python -c "import base64, io, os, pathlib, zipfile; self_path = pathlib.Path(os.environ['SELF']); lines = self_path.read_text(encoding='utf-8').splitlines(); i = lines.index('::PAYLOAD_BEGIN') + 1; j = lines.index('::PAYLOAD_END'); data = base64.b64decode(''.join(lines[i:j])); dst = pathlib.Path(os.environ['LOCALAPPDATA']) / 'PdfToImageMenu'; dst.mkdir(parents=True, exist_ok=True); zipfile.ZipFile(io.BytesIO(data)).extractall(dst)"
if errorlevel 1 (
    echo [LOI] Khong the giai nen goi cai dat.
    pause
    exit /b 1
)

python "%LOCALAPPDATA%\\PdfToImageMenu\\setup_menu.py" install
if errorlevel 1 (
    echo [LOI] Dang ky menu chuot phai that bai.
    pause
    exit /b 1
)

echo.
echo Hoan tat! Click chuot phai vao bat ky tep PDF nao de su dung.
echo (Tren Windows 11, chon "Show more options" hoac nhan Shift+F10.)
echo.
pause
exit /b 0

:UNINSTALL
call :CHECK_PYTHON || exit /b 1
if exist "%LOCALAPPDATA%\\PdfToImageMenu\\setup_menu.py" (
    python "%LOCALAPPDATA%\\PdfToImageMenu\\setup_menu.py" uninstall
) else (
    reg delete "HKCU\\Software\\Classes\\SystemFileAssociations\\.pdf\\shell\\PdfToImage" /f >nul 2>nul
    reg delete "HKCU\\Software\\Classes\\PdfToImage.Menu" /f >nul 2>nul
    echo Da go bo menu chuot phai.
)
echo.
pause
exit /b 0

::PAYLOAD_BEGIN
{payload}
::PAYLOAD_END
"""
    # Use CRLF for Windows .bat compatibility
    OUT_FILE.write_bytes(bat_content.replace("\n", "\r\n").encode("utf-8"))
    size_kb = OUT_FILE.stat().st_size / 1024
    print(f"Built: {OUT_FILE} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
