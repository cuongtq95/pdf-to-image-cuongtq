from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

import pymupdf

SCRIPT = Path(__file__).resolve().with_name("pdf_to_img.py")


def create_sample_pdf(path: Path, pages: int = 3) -> None:
    doc = pymupdf.open()
    for i in range(1, pages + 1):
        page = doc.new_page(width=400, height=300)
        page.insert_text((40, 80), f"Trang so {i}", fontsize=28)
    doc.save(str(path))
    doc.close()


def run_cli(*args: str) -> None:
    result = subprocess.run(
        [sys.executable, str(SCRIPT), *args, "--silent"],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if result.returncode != 0:
        raise AssertionError(f"CLI failed ({result.returncode}): {result.stderr}")


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        pdf_path = tmp_dir / "Tài liệu mẫu 2026.pdf"
        create_sample_pdf(pdf_path, pages=3)

        # 1. Xuất vào thư mục mang tên file (PNG)
        run_cli(str(pdf_path), "--mode", "folder", "--format", "png", "--dpi", "150")
        out_folder = tmp_dir / "Tài liệu mẫu 2026"
        pngs = sorted(out_folder.glob("*.png"))
        assert len(pngs) == 3, f"Expected 3 PNGs in folder, got {pngs}"

        # 2. Xuất trực tiếp tại thư mục hiện tại (JPG)
        run_cli(str(pdf_path), "--mode", "here", "--format", "jpg", "--dpi", "150")
        jpgs = sorted(tmp_dir.glob("Tài liệu mẫu 2026_*.jpg"))
        assert len(jpgs) == 3, f"Expected 3 JPGs in parent dir, got {jpgs}"

        # 3. Kiểm tra lỗi file không tồn tại
        bad = subprocess.run(
            [sys.executable, str(SCRIPT), str(tmp_dir / "missing.pdf"), "--silent"],
            capture_output=True,
            text=True,
        )
        assert bad.returncode == 1, "Expected exit code 1 for missing file"

    print("ALL TESTS PASSED")


if __name__ == "__main__":
    main()
