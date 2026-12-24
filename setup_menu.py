from __future__ import annotations

import shutil
import sys
import winreg
from pathlib import Path

APP_DIR_NAME = "PdfToImageMenu"
INSTALL_DIR = Path.home() / "AppData" / "Local" / APP_DIR_NAME
ICONS_INSTALL_DIR = INSTALL_DIR / "icons"
PDF_SHELL_KEY = r"Software\Classes\SystemFileAssociations\.pdf\shell\PdfToImage"
SUBMENU_CLASS = "PdfToImage.Menu"
SUBMENU_KEY = rf"Software\Classes\{SUBMENU_CLASS}"
PARENT_ICON = "pdf_to_img.ico"

MENU_ITEMS = [
    ("01_HereJpg", "Trực tiếp tại đây (JPG)", "--mode here --format jpg --dpi 200", "here_jpg.ico"),
    ("02_HerePng", "Trực tiếp tại đây (PNG)", "--mode here --format png --dpi 200", "here_png.ico"),
    ("03_FolderJpg", "Vào thư mục mang tên file (JPG)", "--mode folder --format jpg --dpi 200", "folder_jpg.ico"),
    ("04_FolderPng", "Vào thư mục mang tên file (PNG)", "--mode folder --format png --dpi 200", "folder_png.ico"),
    ("05_FolderPng300", "Vào thư mục mang tên file (PNG 300 DPI)", "--mode folder --format png --dpi 300", "folder_png300.ico"),
]


def find_pythonw() -> Path:
    exe = Path(sys.executable)
    candidate = exe.with_name("pythonw.exe")
    if candidate.is_file():
        return candidate
    return exe


def delete_reg_tree(root: int, subkey: str) -> None:
    try:
        with winreg.OpenKey(root, subkey, 0, winreg.KEY_READ | winreg.KEY_WRITE) as key:
            while True:
                try:
                    child = winreg.EnumKey(key, 0)
                except OSError:
                    break
                delete_reg_tree(root, f"{subkey}\\{child}")
        winreg.DeleteKey(root, subkey)
    except FileNotFoundError:
        return


def install() -> None:
    src_script = Path(__file__).resolve().with_name("pdf_to_img.py")
    if not src_script.is_file():
        raise FileNotFoundError(f"Không tìm thấy {src_script}")

    src_icons_dir = Path(__file__).resolve().with_name("icons")
    if not src_icons_dir.is_dir():
        raise FileNotFoundError(f"Không tìm thấy thư mục icon {src_icons_dir}")

    INSTALL_DIR.mkdir(parents=True, exist_ok=True)
    ICONS_INSTALL_DIR.mkdir(parents=True, exist_ok=True)
    dst_script = INSTALL_DIR / "pdf_to_img.py"
    if src_script.resolve() != dst_script.resolve():
        shutil.copy2(src_script, dst_script)
    for ico_file in src_icons_dir.glob("*.ico"):
        dst_ico = ICONS_INSTALL_DIR / ico_file.name
        if ico_file.resolve() != dst_ico.resolve():
            shutil.copy2(ico_file, dst_ico)

    pythonw = find_pythonw()

    # Xóa cấu hình cũ nếu có để tránh menu rác
    delete_reg_tree(winreg.HKEY_CURRENT_USER, PDF_SHELL_KEY)
    delete_reg_tree(winreg.HKEY_CURRENT_USER, SUBMENU_KEY)

    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, PDF_SHELL_KEY) as key:
        winreg.SetValueEx(key, "MUIVerb", 0, winreg.REG_SZ, "Xuất PDF ra ảnh")
        winreg.SetValueEx(key, "Icon", 0, winreg.REG_SZ, str(ICONS_INSTALL_DIR / PARENT_ICON))
        winreg.SetValueEx(key, "ExtendedSubCommandsKey", 0, winreg.REG_SZ, SUBMENU_CLASS)

    for key_name, label, flags, icon_name in MENU_ITEMS:
        item_key_path = rf"{SUBMENU_KEY}\shell\{key_name}"
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, item_key_path) as item_key:
            winreg.SetValueEx(item_key, "MUIVerb", 0, winreg.REG_SZ, label)
            winreg.SetValueEx(item_key, "Icon", 0, winreg.REG_SZ, str(ICONS_INSTALL_DIR / icon_name))
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, rf"{item_key_path}\command") as cmd_key:
            cmd = f'"{pythonw}" "{dst_script}" "%1" {flags}'
            winreg.SetValueEx(cmd_key, "", 0, winreg.REG_SZ, cmd)

    print("Da cai dat thanh cong.")
    print(f"Thu muc chuong trinh: {INSTALL_DIR}")
    print(f"Python su dung: {pythonw}")


def uninstall() -> None:
    delete_reg_tree(winreg.HKEY_CURRENT_USER, PDF_SHELL_KEY)
    delete_reg_tree(winreg.HKEY_CURRENT_USER, SUBMENU_KEY)
    if INSTALL_DIR.exists():
        shutil.rmtree(INSTALL_DIR, ignore_errors=True)
    print("Da go bo menu chuot phai va xoa thu muc chuong trinh.")


def main() -> int:
    action = sys.argv[1].lower() if len(sys.argv) > 1 else ""
    if action == "install":
        install()
        return 0
    if action == "uninstall":
        uninstall()
        return 0
    print("Cach dung: python setup_menu.py [install|uninstall]")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
