# Pdf To Image CuongTQ

Công cụ gọn nhẹ thêm mục **Xuất PDF ra ảnh** vào menu chuột phải của tệp `.pdf` trên Windows. Cài đặt vào `HKEY_CURRENT_USER` nên không cần quyền Administrator.

## Cài đặt nhanh (khuyên dùng)
1. Tải về tệp `Pdf To Image CuongTQ.bat` (~83 KB) tại mục **[Releases](https://github.com/cuongtq95/pdf-to-image-cuongtq/releases/latest)**.
2. Nhấn đúp chuột để mở menu:
   - `[1]` Cài đặt / Cập nhật menu chuột phải (mặc định khi nhấn Enter).
   - `[2]` Gỡ bỏ menu chuột phải.
3. Script tự kiểm tra Python, tự cài `pymupdf` nếu chưa có, giải nén toàn bộ mã nguồn cùng 6 icon vào `%LOCALAPPDATA%\PdfToImageMenu` và đăng ký menu chuột phải.

## Các mục trong menu chuột phải
Khi click chuột phải vào một tệp `.pdf` (trên Windows 11, chọn **Show more options** hoặc nhấn `Shift + F10`):
1. **Trực tiếp tại đây (JPG)** — 200 DPI
2. **Trực tiếp tại đây (PNG)** — 200 DPI
3. **Vào thư mục mang tên file (JPG)** — 200 DPI
4. **Vào thư mục mang tên file (PNG)** — 200 DPI
5. **Vào thư mục mang tên file (PNG 300 DPI)** — độ nét cao

Sau khi xuất xong, hộp thoại thông báo số trang đã xuất và hỏi có mở thư mục chứa ảnh hay không.

## Cài từ mã nguồn
- Chạy `install.bat` để cài đặt hoặc `uninstall.bat` để gỡ bỏ.
- Chạy `python generate_icons.py` để tạo lại bộ icon (cần Pillow).
- Chạy `python build_single_installer.py` để đóng gói lại tệp `Pdf To Image CuongTQ.bat`.
- Chạy `python test_pdf_to_img.py` để kiểm thử xuất ảnh PNG/JPG.

## Yêu cầu
- Windows 10 hoặc Windows 11.
- Python 3.10 trở lên (có tùy chọn **Add Python to PATH**).
- Thư viện `pymupdf` (tự động cài khi chạy bộ cài đặt).
