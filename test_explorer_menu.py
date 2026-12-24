"""Exercise real Explorer registration in a unique HKCU namespace on Windows."""
import subprocess
import tempfile
import uuid
import winreg
from pathlib import Path

import pymupdf
import setup_menu as menu
from test_pdf_to_img import create_sample_pdf


def missing(key):
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key):
            return False
    except FileNotFoundError:
        return True


def run():
    suffix = uuid.uuid4().hex
    menu.PDF_SHELL_KEY += suffix
    menu.SUBMENU_CLASS += suffix
    menu.SUBMENU_KEY += suffix
    with tempfile.TemporaryDirectory() as root:
        menu.INSTALL_DIR = Path(root) / "install"
        menu.ICONS_INSTALL_DIR = menu.INSTALL_DIR / "icons"
        assert missing(menu.PDF_SHELL_KEY) and missing(menu.SUBMENU_KEY)
        try:
            menu.install()
            with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, menu.PDF_SHELL_KEY.split("Classes\\", 1)[1]) as key:
                assert winreg.QueryValueEx(key, "ExtendedSubCommandsKey")[0] == menu.SUBMENU_CLASS
            for name, label, flags, icon in menu.MENU_ITEMS:
                folder = Path(root) / name
                folder.mkdir()
                source = folder / "Tài liệu mẫu.pdf"
                create_sample_pdf(source, 2)
                path = menu.SUBMENU_KEY + "\\shell\\" + name
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, path) as item:
                    assert winreg.QueryValueEx(item, "MUIVerb")[0] == label
                    assert Path(winreg.QueryValueEx(item, "Icon")[0]).is_file()
                cmd = winreg.QueryValue(winreg.HKEY_CURRENT_USER, path + "\\command")
                assert flags in cmd and '"%1"' in cmd
                subprocess.run(cmd.replace("%1", str(source)) + " --silent", check=True, timeout=40)
                target = folder / source.stem if "Folder" in name else folder
                images = list(target.glob("*.jpg" if "Jpg" in name else "*.png"))
                assert len(images) == 2, name
                dpi = 300 if "300" in name else 200
                for image in images:
                    pix = pymupdf.Pixmap(str(image))
                    assert abs(pix.width - 400*dpi/72) < 1 and abs(pix.height - 300*dpi/72) < 1
                print(name, "OK")
        finally:
            menu.uninstall()
        assert missing(menu.PDF_SHELL_KEY) and missing(menu.SUBMENU_KEY)
        assert not menu.INSTALL_DIR.exists()


if __name__ == "__main__":
    run()
