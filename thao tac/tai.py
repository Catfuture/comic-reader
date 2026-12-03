
import os
import time
import requests
from tqdm import tqdm

# =====================================
# 1. CAU HINH
# =====================================

BASE_URL = "https://dmd-image-content-sng-1.imggo.net/books"

TEN_TRUYEN = "19-cam-nang-danh-cho-merry-bad-ending"

SAVE_FOLDER = "data"

START_PAGE = 1
MAX_PAGES = 300

DELAY = 1
TIMEOUT = 30

session = requests.Session()


# =====================================
# 2. HAM TAI HINH ANH
# =====================================

def tai_anh(so_chuong, dau_so_page, trang, thu_muc):

    # Tao URL hinh anh
    url = (
        f"{BASE_URL}/{TEN_TRUYEN}/"
        f"{so_chuong}/{dau_so_page}_{trang:03d}.webp"
    )

    # Tao ten file luu
    ten_file = f"page_{trang:03d}.jpg"

    file_path = os.path.join(thu_muc, ten_file)
    temp_path = file_path + ".part"

    # Bo qua anh da ton tai
    if os.path.exists(file_path):
        if os.path.getsize(file_path) > 0:
            return "EXISTS"

    try:

        with session.get(
            url,
            timeout=TIMEOUT,
            stream=True
        ) as response:

            # Khong tim thay anh
            if response.status_code in (404, 410):
                return "NOT_FOUND"

            # May chu tu choi truy cap
            if response.status_code in (401, 403, 429):

                tqdm.write(
                    f"HTTP {response.status_code}: "
                    "May chu tu choi truy cap"
                )

                return "BLOCKED"

            # Kiem tra loi HTTP
            response.raise_for_status()

            # Kiem tra dinh dang hinh anh
            content_type = response.headers.get(
                "Content-Type", ""
            ).lower()

            if not content_type.startswith("image/"):

                tqdm.write(f"Noi dung khong phai anh: {url}")

                return "ERROR"

            # Luu hinh anh
            with open(temp_path, "wb") as file:

                for chunk in response.iter_content(8192):

                    if chunk:
                        file.write(chunk)

            # Kiem tra file rong
            if os.path.getsize(temp_path) == 0:
                return "ERROR"

            # Doi ten file sau khi tai hoan tat
            os.replace(temp_path, file_path)

        return "SUCCESS"

    except (requests.RequestException, OSError) as e:

        tqdm.write(f"Loi: {e}")
        return "ERROR"

    finally:

        # Xoa file tam neu tai that bai
        if os.path.exists(temp_path):
            os.remove(temp_path)


# =====================================
# 3. HAM TAI MOT CHUONG
# =====================================

def tai_chuong(so_chuong, dau_so_page):

    thu_muc = os.path.join(
        SAVE_FOLDER,
        TEN_TRUYEN,
        str(so_chuong)
    )

    os.makedirs(thu_muc, exist_ok=True)

    thanh_cong = 0
    bo_qua = 0
    that_bai = 0

    trang_thai = "Da dat gioi han so trang"

    print("\n" + "=" * 55)
    print(f"Ten truyen: {TEN_TRUYEN}")
    print(f"Chuong: {so_chuong}")
    print(f"Dau so page: {dau_so_page}")
    print("=" * 55)

    with tqdm(
        desc=f"Chuong {so_chuong}",
        unit="anh"
    ) as progress:

        for trang in range(START_PAGE, MAX_PAGES + 1):

            ket_qua = tai_anh(
                so_chuong,
                dau_so_page,
                trang,
                thu_muc
            )

            if ket_qua == "SUCCESS":

                thanh_cong += 1

                tqdm.write(
                    f"[OK] page_{trang:03d}.jpg"
                )

                progress.update(1)

            elif ket_qua == "EXISTS":

                bo_qua += 1

                tqdm.write(
                    f"[SKIP] page_{trang:03d}.jpg"
                )

                progress.update(1)

            elif ket_qua == "NOT_FOUND":

                # Neu khong co trang 001, thu trang 002
                if trang == START_PAGE:

                    tqdm.write(
                        f"Khong co trang {trang:03d}, "
                        "thu trang tiep theo."
                    )

                    time.sleep(DELAY)
                    continue

                tqdm.write(
                    f"Khong tim thay trang {trang:03d}"
                )

                trang_thai = "Dung do khong tim thay trang tiep theo"
                break

            elif ket_qua == "BLOCKED":

                that_bai += 1
                trang_thai = "May chu tu choi truy cap"
                break

            else:

                that_bai += 1
                trang_thai = f"Loi tai trang {trang:03d}"
                break

            time.sleep(DELAY)

    # Hien thi ket qua
    print("\n" + "=" * 55)
    print("KET QUA DOWNLOAD")
    print("=" * 55)

    print(f"Chuong: {so_chuong}")
    print(f"Dau so page: {dau_so_page}")
    print(f"Anh tai thanh cong: {thanh_cong}")
    print(f"Anh da ton tai: {bo_qua}")
    print(f"Anh tai that bai: {that_bai}")
    print(f"Tong so anh: {thanh_cong + bo_qua}")
    print(f"Trang thai: {trang_thai}")

    print(
        f"Thu muc luu: {os.path.abspath(thu_muc)}"
    )

    print("=" * 55)


# =====================================
# 4. CHUONG TRINH CHINH
# =====================================

def main():

    print("=" * 55)
    print("        IMGGO IMAGE DOWNLOADER")
    print("=" * 55)

    # Nhap so chuong
    so_chuong = input(
        "Nhap so chuong: "
    ).strip()

    # Nhap dau so page
    dau_so_page = input(
        "Nhap dau so page: "
    ).strip()

    # Kiem tra du lieu dau vao
    if not so_chuong.isdigit():

        print("So chuong khong hop le!")
        return

    if not dau_so_page.isdigit():

        print("Dau so page khong hop le!")
        return

    # Tai duy nhat mot chuong
    tai_chuong(
        so_chuong,
        dau_so_page
    )


if __name__ == "__main__":
    main()
# python tai.py