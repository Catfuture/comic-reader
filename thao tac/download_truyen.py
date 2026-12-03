
import os
import time
import requests
from tqdm import tqdm

# =====================================
# 1. CAU HINH
# =====================================

TEN_TRUYEN = "hau-tuoc-maron"

BASE_URL = "https://imgx.online"

SAVE_FOLDER = "data"

MAX_PAGES = 200

DELAY = 1

session = requests.Session()


# =====================================
# 2. HAM TAI HINH ANH
# =====================================

def tai_anh(chuong, trang, thu_muc):

    url = (
        f"{BASE_URL}/{TEN_TRUYEN}/"
        f"{chuong}/page_{trang}.jpg"
    )

    ten_file = f"page_{trang:03d}.jpg"

    file_path = os.path.join(thu_muc, ten_file)

    # Bo qua anh da tai
    if os.path.exists(file_path):
        if os.path.getsize(file_path) > 0:
            return "EXISTS"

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

            # Kiem tra HTTP status
            response.raise_for_status()

            # Kiem tra dinh dang hinh anh
            content_type = response.headers.get(
                "Content-Type", ""
            )

            if not content_type.startswith("image/"):
                return "ERROR"

            # Luu anh vao file tam
            temp_path = file_path + ".part"

            with open(temp_path, "wb") as file:
                for chunk in response.iter_content(8192):
                    if chunk:
                        file.write(chunk)

            # Doi ten sau khi tai hoan tat
            os.replace(temp_path, file_path)

        return "SUCCESS"

    except (requests.RequestException, OSError) as e:
        tqdm.write(f"Loi: {e}")
        return "ERROR"


# =====================================
# 3. HAM TAI MOT CHUONG
# =====================================

def tai_chuong(chuong):

    thu_muc = os.path.join(
        SAVE_FOLDER,
        TEN_TRUYEN,
        f"Chapter_{chuong:03d}"
    )

    os.makedirs(thu_muc, exist_ok=True)

    thanh_cong = 0
    bo_qua = 0

    print(f"\nDang tai chuong {chuong}...")

    with tqdm(
        desc=f"Chapter {chuong}",
        unit="anh"
    ) as progress:

        for trang in range(1, MAX_PAGES + 1):

            ket_qua = tai_anh(
                chuong,
                trang,
                thu_muc
            )

            if ket_qua == "SUCCESS":

                thanh_cong += 1
                progress.update(1)

            elif ket_qua == "EXISTS":

                bo_qua += 1
                progress.update(1)

            elif ket_qua == "NOT_FOUND":

                tqdm.write(
                    f"Khong tim thay trang {trang}"
                )
                break

            elif ket_qua == "BLOCKED":

                print("\nMay chu tu choi truy cap.")
                return thanh_cong, bo_qua, False

            else:

                print(f"\nLoi tai trang {trang}.")
                return thanh_cong, bo_qua, False

            time.sleep(DELAY)

    print(f"Chuong {chuong}:")
    print(f"  Anh moi: {thanh_cong}")
    print(f"  Da ton tai: {bo_qua}")

    return thanh_cong, bo_qua, True


# =====================================
# 4. CHUONG TRINH CHINH
# =====================================

def main():

    print("=" * 50)
    print("       DOWNLOAD TRUYEN TU IMGX.ONLINE")
    print("=" * 50)

    try:

        chuong_bat_dau = int(
            input("Nhap chuong bat dau: ")
        )

        chuong_ket_thuc = int(
            input("Nhap chuong ket thuc: ")
        )

    except ValueError:
        print("Vui long nhap so nguyen!")
        return

    if (
        chuong_bat_dau < 1
        or chuong_ket_thuc < chuong_bat_dau
    ):
        print("So chuong khong hop le!")
        return

    tong_anh = 0
    tong_bo_qua = 0

    for chuong in range(
        chuong_bat_dau,
        chuong_ket_thuc + 1
    ):

        so_anh, bo_qua, tiep_tuc = tai_chuong(chuong)

        tong_anh += so_anh
        tong_bo_qua += bo_qua

        if not tiep_tuc:
            print("Dung chuong trinh do gap loi.")
            break

        time.sleep(2)

    print("\n" + "=" * 50)
    print("KET QUA DOWNLOAD")
    print("=" * 50)

    print(f"Ten truyen: {TEN_TRUYEN}")
    print(f"Tong anh da tai: {tong_anh}")
    print(f"Tong anh bo qua: {tong_bo_qua}")

    print(
        "Thu muc luu:",
        os.path.abspath(SAVE_FOLDER)
    )


if __name__ == "__main__":
    main()
