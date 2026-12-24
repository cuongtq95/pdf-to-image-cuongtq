from __future__ import annotations

import argparse
import ctypes
import os
import sys
from pathlib import Path


def show_message(title: str, text: str, flags: int = 0x40, timeout_ms: int = 0) -> int:
    """Hiển thị hộp thoại thông báo gốc của Windows (hỗ trợ tự đóng sau timeout_ms)."""
    if sys.platform != "win32":
        print(f"[{title}] {text}")
        return 0
    user32 = ctypes.windll.user32
    if timeout_ms > 0 and hasattr(user32, "MessageBoxTimeoutW"):
        return int(user32.MessageBoxTimeoutW(0, text, title, flags, 0, timeout_ms))
    return int(user32.MessageBoxW(0, text, title, flags))


def export_pdf(
    pdf_path: Path,
    mode: str = "folder",
    fmt: str = "png",
    dpi: int = 200,
    jpg_quality: int = 92,
) -> tuple[Path, list[Path]]:
    """Chuyển toàn bộ các trang PDF thành ảnh và trả về (thư mục xuất, danh sách file ảnh)."""
    try:
        import pymupdf
    except ImportError as exc:
        raise RuntimeError(
            "Chưa cài đặt thư viện PyMuPDF. Hãy chạy lại install.bat hoặc lệnh: pip install pymupdf"
        ) from exc

    pdf_path = pdf_path.resolve()
    if not pdf_path.is_file():
        raise FileNotFoundError(f"Không tìm thấy tệp PDF:\n{pdf_path}")

    fmt = fmt.lower().lstrip(".")
    if fmt in {"jpeg", "jpg"}:
        fmt = "jpg"
    elif fmt != "png":
        raise ValueError(f"Định dạng ảnh không hỗ trợ: {fmt}")

    if dpi < 36 or dpi > 600:
        raise ValueError(f"DPI phải nằm trong khoảng 36–600 (nhận {dpi}).")

    if mode == "folder":
        out_dir = pdf_path.parent / pdf_path.stem
        out_dir.mkdir(parents=True, exist_ok=True)
    elif mode == "here":
        out_dir = pdf_path.parent
    else:
        raise ValueError(f"Chế độ xuất không hợp lệ: {mode}")

    doc = pymupdf.open(str(pdf_path))
    try:
        if doc.needs_pass:
            raise RuntimeError(f"Tệp PDF đang được đặt mật khẩu:\n{pdf_path.name}")

        total = len(doc)
        if total == 0:
            raise RuntimeError(f"Tệp PDF không có trang nào:\n{pdf_path.name}")

        pad = max(2, len(str(total)))
        scale = dpi / 72.0
        matrix = pymupdf.Matrix(scale, scale)
        created: list[Path] = []

        for idx, page in enumerate(doc, start=1):
            pix = page.get_pixmap(matrix=matrix, alpha=False)
            out_file = out_dir / f"{pdf_path.stem}_{idx:0{pad}d}.{fmt}"
            if fmt == "jpg":
                pix.save(str(out_file), jpg_quality=jpg_quality)
            else:
                pix.save(str(out_file))
            created.append(out_file)

        return out_dir, created
    finally:
        doc.close()


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Xuất tệp PDF ra hình ảnh (PNG/JPG).")
    parser.add_argument("pdf", help="Đường dẫn tới tệp PDF")
    parser.add_argument(
        "--mode",
        choices=("folder", "here"),
        default="folder",
        help="folder: xuất vào thư mục mang tên file; here: xuất trực tiếp cùng thư mục với PDF",
    )
    parser.add_argument(
        "--format",
        dest="fmt",
        choices=("png", "jpg"),
        default="png",
        help="Định dạng ảnh đầu ra",
    )
    parser.add_argument("--dpi", type=int, default=200, help="Độ phân giải (mặc định 200 DPI)")
    parser.add_argument(
        "--silent",
        action="store_true",
        help="Không hiển thị hộp thoại Windows (dùng khi chạy tự động/kiểm thử)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        out_dir, files = export_pdf(
            Path(args.pdf),
            mode=args.mode,
            fmt=args.fmt,
            dpi=args.dpi,
        )
    except Exception as exc:
        if not args.silent:
            show_message("Xuất PDF ra ảnh — Lỗi", str(exc), flags=0x10)
        else:
            print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    if not args.silent:
        mb_yesno = 0x04
        mb_icon_info = 0x40
        id_yes = 6
        where = f'thư mục "{out_dir.name}"' if args.mode == "folder" else "tại đây"
        msg = (
            f"Đã xuất {len(files)} trang ({args.fmt.upper()}, {args.dpi} DPI) → {where}.\n"
            "Mở thư mục? (tự tắt sau 5s)"
        )
        res = show_message("Xuất PDF ra ảnh", msg, flags=mb_yesno | mb_icon_info, timeout_ms=5000)
        if res == id_yes and sys.platform == "win32":
            os.startfile(str(out_dir))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
