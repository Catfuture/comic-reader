
import os
import time
import requests

# =====================================
# 1. CAU HINH
# =====================================

BASE_URL = "https://imgx.online"
TEN_TRUYEN = "hau-tuoc-maron"
SAVE_FOLDER = "data"

DELAY = 1
TIMEOUT = 30

session = requests.Session()


# =====================================
# 2. HAM TAI ANH CUA MOT CHUONG
# =====================================

def tai_anh(chuong):

    # URL hinh anh
    url = f"{BASE_URL}/{TEN_TRUYEN}/{chuong}/page_0.jpg"

    # Tao thu muc luu tru
    thu_muc = os.path.join(
        SAVE_FOLDER,
        TEN_TRUYEN,
        str(chuong)
    )

    # Duong dan file
    file_path = os.path.join(
        thu_muc,
        "page_000.jpg"
    )

    temp_path = file_path + ".part"

    # Bo qua neu anh da ton tai
    if os.path.isfile(file_path):
        if os.path.getsize(file_path) > 0:
            print(f"[SKIP] Chuong {chuong}: Anh da ton tai")
            return "EXISTS"

    try:

        with session.get(
            url,
            timeout=TIMEOUT,
            stream=True
        ) as response:

            # Anh khong ton tai
            if response.status_code in (404, 410):
                print(f"[NOT FOUND] Chuong {chuong}")
                return "NOT_FOUND"

            # May chu tu choi truy cap
            if response.status_code in (401, 403, 429):
                print(f"[BLOCKED] HTTP {response.status_code}")
                return "BLOCKED"

            response.raise_for_status()

            # Kiem tra dinh dang anh
            content_type = response.headers.get(
                "Content-Type", ""
            ).lower()

            if not content_type.startswith("image/"):
                print(f"[ERROR] Chuong {chuong}: Khong phai anh")
                return "ERROR"

            # Tao thu muc
            os.makedirs(thu_muc, exist_ok=True)

            # Luu anh vao file tam
            with open(temp_path, "wb") as file:
                for chunk in response.iter_content(8192):
                    if chunk:
                        file.write(chunk)

            # Kiem tra file rong
            if os.path.getsize(temp_path) == 0:
                return "ERROR"

            # Doi ten file sau khi tai xong
            os.replace(temp_path, file_path)

            print(f"[OK] Chuong {chuong}: {file_path}")

            return "SUCCESS"

    except (requests.RequestException, OSError) as e:

        print(f"[ERROR] Chuong {chuong}: {e}")

        return "ERROR"

    finally:

        if os.path.exists(temp_path):
            os.remove(temp_path)


# =====================================
# 3. CHUONG TRINH CHINH
# =====================================

def main():

    print("=" * 50)
    print("       DOWNLOAD PAGE 000 - HAU TUOC MARON")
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

    if chuong_bat_dau < 1 or chuong_ket_thuc < chuong_bat_dau:

        print("Khoang chuong khong hop le!")
        return

    thanh_cong = 0
    bo_qua = 0
    that_bai = 0

    print("\nBat dau tai anh...\n")

    for chuong in range(
        chuong_bat_dau,
        chuong_ket_thuc + 1
    ):

        ket_qua = tai_anh(chuong)

        if ket_qua == "SUCCESS":
            thanh_cong += 1

        elif ket_qua == "EXISTS":
            bo_qua += 1

        elif ket_qua == "BLOCKED":
            that_bai += 1
            print("Dung do may chu tu choi truy cap.")
            break

        else:
            that_bai += 1

        time.sleep(DELAY)

    print("\n" + "=" * 50)
    print("KET QUA DOWNLOAD")
    print("=" * 50)

    print(f"Tai thanh cong: {thanh_cong}")
    print(f"Bo qua: {bo_qua}")
    print(f"That bai: {that_bai}")
    print(f"Thu muc: {os.path.abspath(SAVE_FOLDER)}")


if __name__ == "__main__":
    main()
