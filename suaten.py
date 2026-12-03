from pathlib import Path


def doi_ten_hinh_anh(duong_dan_thu_muc):
    """Xóa 4 ký tự đầu trong tên của các file hình ảnh."""

    thu_muc = Path(duong_dan_thu_muc)

    if not thu_muc.is_dir():
        print(f"Không tìm thấy thư mục: {thu_muc}")
        return

    duoi_hinh_anh = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp"}

    for file in thu_muc.iterdir():
        # Chỉ xử lý file hình ảnh, không xử lý thư mục con
        if not file.is_file() or file.suffix.lower() not in duoi_hinh_anh:
            continue

        # Kiểm tra phần tên không bao gồm đuôi file
        if len(file.stem) <= 4:
            print(f"Bỏ qua '{file.name}': tên quá ngắn.")
            continue

        ten_moi = file.name[4:]
        duong_dan_moi = file.with_name(ten_moi)

        if duong_dan_moi.exists():
            print(f"Bỏ qua '{file.name}': '{ten_moi}' đã tồn tại.")
            continue

        try:
            file.rename(duong_dan_moi)
            print(f"Đã đổi: {file.name} → {ten_moi}")
        except OSError as loi:
            print(f"Không thể đổi '{file.name}': {loi}")


# Thay bằng đường dẫn thư mục hình ảnh trên máy của bạn
duong_dan = r"C:\Users\lanan\Downloads\manhwa-reader-v6\c22"

doi_ten_hinh_anh(duong_dan)