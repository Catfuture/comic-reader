
import os
import time
import requests
from tqdm import tqdm

# =====================================
# 1. CAU HINH
# =====================================

TEN_TRUYEN = "merry-guide-to-a-bad-ending"

BASE_URL = "https://media.lustoon.com/file/LTEemj/serie"

CHAPTER_ID = "74404b71-1ba0-4c05-9ecb-33d4d3590dd2"

SAVE_FOLDER = "data"

START_PAGE = 0
MAX_PAGES = 300

DELAY = 1

session = requests.Session()


# =====================================
# 2. HAM TAI HINH ANH
# =====================================

def tai_anh(chapter_id, trang, thu_muc):

    # Tao URL hinh anh: 00.jpg, 01.jpg...
    url = (
        f"{BASE_URL}/{TEN_TRUYEN}/"
        f"{chapter_id}/{trang:02d}.jpg"
    )

    # Ten file luu: page_00.jpg...
    ten_file = f"page_{trang:02d}.jpg"

    file_path = os.path.join(thu_muc, ten_file)

    # Bo qua anh da ton tai
    if os.path.exists(file_path):
        if os.path.getsize(file_path) > 0:
            return "EXISTS"

    temp_path = file_path + ".part"

    try:

        with session.get(
            url,
            timeout=30,
            stream=True
        ) as response:

            # Anh khong ton tai
            if response.status_code in (404, 410):
                return "NOT_FOUND"

            # May chu tu choi truy cap
            if response.status_code in (401, 403, 429):
                return "BLOCKED"

            response.raise_for_status()

            # Kiem tra noi dung la hinh anh
            content_type = response.headers.get(
                "Content-Type", ""
            ).lower()

            if not content_type.startswith("image/"):
                return "ERROR"

            # Tai anh
            with open(temp_path, "wb") as file:

                for chunk in response.iter_content(8192):

                    if chunk:
                        file.write(chunk)

            if os.path.getsize(temp_path) == 0:
                os.remove(temp_path)
                return "ERROR"

            # Doi ten file sau khi tai xong
            os.replace(temp_path, file_path)

        return "SUCCESS"

    except (requests.RequestException, OSError) as e:

        tqdm.write(f"Loi: {e}")

        return "ERROR"

    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)


# =====================================
# 3. HAM TAI MOT CHUONG
# =====================================

def tai_chuong(chapter_id, so_chuong):

    thu_muc = os.path.join(
        SAVE_FOLDER,
        TEN_TRUYEN,
        str(so_chuong)
    )

    os.makedirs(thu_muc, exist_ok=True)

    thanh_cong = 0
    bo_qua = 0

    print(f"\nDang tai chuong {so_chuong}...")
    print(f"Chapter ID: {chapter_id}")

    with tqdm(
        desc=f"Chapter {so_chuong}",
        unit="anh"
    ) as progress:

        for trang in range(START_PAGE, MAX_PAGES + 1):

            ket_qua = tai_anh(
                chapter_id,
                trang,
                thu_muc
            )

            if ket_qua == "SUCCESS":

                thanh_cong += 1

                tqdm.write(
                    f"Da tai: page_{trang:02d}.jpg"
                )

                progress.update(1)

            elif ket_qua == "EXISTS":

                bo_qua += 1
                progress.update(1)

            elif ket_qua == "NOT_FOUND":

                # Neu khong co trang 00, thu trang 01
                if trang == 0:
                    time.sleep(DELAY)
                    continue

                tqdm.write(
                    f"Khong tim thay trang {trang:02d}"
                )

                break

            elif ket_qua == "BLOCKED":

                tqdm.write(
                    "May chu tu choi truy cap."
                )

                break

            else:

                tqdm.write(
                    f"Loi tai trang {trang:02d}"
                )

                break

            time.sleep(DELAY)

    print("\n" + "=" * 50)
    print("KET QUA DOWNLOAD")
    print("=" * 50)

    print(f"Ten truyen: {TEN_TRUYEN}")
    print(f"Chuong: {so_chuong}")
    print(f"Anh tai thanh cong: {thanh_cong}")
    print(f"Anh da ton tai: {bo_qua}")
    print(f"Thu muc: {os.path.abspath(thu_muc)}")


# =====================================
# 4. CHUONG TRINH CHINH
# =====================================

def main():

    print("=" * 50)
    print("       LUSTOON IMAGE DOWNLOADER")
    print("=" * 50)

    so_chuong = input(
        "Nhap so chuong: "
    ).strip()

    if not so_chuong.isdigit():
        print("So chuong khong hop le!")
        return

    tai_chuong(
        CHAPTER_ID,
        so_chuong
    )


if __name__ == "__main__":
    main()
# python download_truyen19.py