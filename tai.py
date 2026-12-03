
import os
import time
import uuid
import requests

from io import BytesIO
from PIL import Image
from tqdm import tqdm


# ==========================================
# 1. CAU HINH
# ==========================================

BASE_URL = (
    "https://media.luacomic.org/"
    "file/V4IKlhs/uploads/series"
)

TEN_TRUYEN = "starting-the-villainess-life-with-0-gold"

SAVE_FOLDER = "data"

START_PAGE = 1
MAX_PAGES = 300

DELAY = 1
TIMEOUT = 30

JPEG_QUALITY = 95

session = requests.Session()


# ==========================================
# 2. KIEM TRA MA CHUONG
# ==========================================

def kiem_tra_ma_chuong(ma_chuong):

    try:
        uuid.UUID(ma_chuong)
        return True

    except ValueError:
        return False


# ==========================================
# 3. KIEM TRA ANH DA TON TAI
# ==========================================

def kiem_tra_anh(file_path):

    if not os.path.exists(file_path):
        return False

    try:

        with Image.open(file_path) as img:
            img.verify()

            return img.format == "JPEG"

    except Exception:
        return False


# ==========================================
# 4. HAM TAI HINH ANH
# ==========================================

def tai_anh(ma_chuong, trang, thu_muc):

    # URL nguon: 0001.webp, 0002.webp...
    url = (
        f"{BASE_URL}/{TEN_TRUYEN}/"
        f"{ma_chuong}/{trang:04d}.webp"
    )

    # Ten file luu: page_001.jpg...
    ten_file = f"page_{trang:03d}.jpg"

    file_path = os.path.join(thu_muc, ten_file)

    temp_path = file_path + ".part"

    # Bo qua anh da ton tai va hop le
    if kiem_tra_anh(file_path):
        return "EXISTS"

    try:

        response = session.get(
            url,
            timeout=TIMEOUT
        )

        # Khong tim thay trang
        if response.status_code in (404, 410):
            return "NOT_FOUND"

        # May chu tu choi truy cap
        if response.status_code in (401, 403, 429):

            tqdm.write(
                f"[BLOCKED] HTTP {response.status_code}"
            )

            return "BLOCKED"

        response.raise_for_status()

        # Kiem tra dinh dang du lieu
        content_type = response.headers.get(
            "Content-Type", ""
        ).lower()

        if not content_type.startswith("image/"):

            tqdm.write(
                f"[ERROR] Khong phai hinh anh: {url}"
            )

            return "ERROR"

        # Chuyen WEBP sang JPG
        with Image.open(
            BytesIO(response.content)
        ) as img:

            # Xu ly anh co nen trong suot
            if (
                img.mode in ("RGBA", "LA")
                or "transparency" in img.info
            ):

                img = img.convert("RGBA")

                background = Image.new(
                    "RGB",
                    img.size,
                    (255, 255, 255)
                )

                background.paste(
                    img,
                    mask=img.getchannel("A")
                )

                img = background

            else:
                img = img.convert("RGB")

            # Luu anh JPG
            img.save(
                temp_path,
                format="JPEG",
                quality=JPEG_QUALITY,
                subsampling=0
            )

        # Doi ten sau khi tai hoan tat
        os.replace(temp_path, file_path)

        return "SUCCESS"

    except Exception as e:

        tqdm.write(f"[ERROR] {e}")

        return "ERROR"

    finally:

        if os.path.exists(temp_path):
            os.remove(temp_path)


# ==========================================
# 5. HAM TAI MOT CHUONG
# ==========================================

def tai_chuong(so_chuong, ma_chuong):

    thu_muc = os.path.join(
        SAVE_FOLDER,
        TEN_TRUYEN,
        str(so_chuong)
    )

    os.makedirs(thu_muc, exist_ok=True)

    thanh_cong = 0
    bo_qua = 0
    that_bai = 0

    trang_thai = "MAX_PAGES"

    print("\n" + "=" * 55)
    print(f"DANG TAI CHUONG {so_chuong}")
    print(f"Ma chuong: {ma_chuong}")
    print("=" * 55)

    with tqdm(
        desc=f"Chapter {so_chuong}",
        unit="anh"
    ) as progress:

        for trang in range(
            START_PAGE,
            MAX_PAGES + 1
        ):

            ket_qua = tai_anh(
                ma_chuong,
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

                if thanh_cong + bo_qua == 0:

                    trang_thai = "NOT_FOUND"
                    that_bai += 1

                else:

                    trang_thai = "END_PAGE"

                tqdm.write(
                    f"Khong tim thay trang {trang:04d}"
                )

                break

            elif ket_qua == "BLOCKED":

                that_bai += 1
                trang_thai = "BLOCKED"

                break

            else:

                that_bai += 1
                trang_thai = "ERROR"

                break

            time.sleep(DELAY)

    # Ket qua cua chuong
    print(f"\nKet qua chuong {so_chuong}:")
    print(f"Anh moi: {thanh_cong}")
    print(f"Anh bo qua: {bo_qua}")
    print(f"Anh that bai: {that_bai}")
    print(f"Trang thai: {trang_thai}")

    return {
        "chuong": so_chuong,
        "ma_chuong": ma_chuong,
        "thanh_cong": thanh_cong,
        "bo_qua": bo_qua,
        "that_bai": that_bai,
        "trang_thai": trang_thai
    }


# ==========================================
# 6. NHAP DANH SACH CHUONG
# ==========================================

def nhap_danh_sach_chuong():

    danh_sach = []

    while True:

        try:

            so_luong = int(
                input("Nhap so luong chuong: ")
            )

            chuong_bat_dau = int(
                input("Nhap so chuong bat dau: ")
            )

            if so_luong <= 0 or chuong_bat_dau < 0:

                print("Du lieu khong hop le!")
                continue

            break

        except ValueError:

            print("Vui long nhap so nguyen!")

    print("\nNHAP DANH SACH MA CHUONG")
    print("-" * 55)

    for i in range(so_luong):

        so_chuong = chuong_bat_dau + i

        while True:

            ma_chuong = input(
                f"Ma chuong {so_chuong}: "
            ).strip()

            if not kiem_tra_ma_chuong(ma_chuong):

                print("Ma chuong UUID khong hop le!")
                continue

            ma_chuong = str(uuid.UUID(ma_chuong))

            if any(
                item["ma_chuong"] == ma_chuong
                for item in danh_sach
            ):

                print("Ma chuong da bi trung!")
                continue

            danh_sach.append({
                "so_chuong": so_chuong,
                "ma_chuong": ma_chuong
            })

            break

    return danh_sach


# ==========================================
# 7. HIEN THI DANH SACH CHUONG
# ==========================================

def hien_thi_danh_sach(danh_sach):

    print("\n" + "=" * 55)
    print("DANH SACH CHUONG CAN TAI")
    print("=" * 55)

    for item in danh_sach:

        print(
            f"Chuong {item['so_chuong']}: "
            f"{item['ma_chuong']}"
        )

    print(f"\nTong so chuong: {len(danh_sach)}")


# ==========================================
# 8. THONG KE KET QUA
# ==========================================

def thong_ke(danh_sach_ket_qua):

    tong_thanh_cong = 0
    tong_bo_qua = 0
    tong_that_bai = 0

    print("\n" + "=" * 65)
    print("TONG KET DOWNLOAD")
    print("=" * 65)

    print(
        f"{'Chuong':<10}"
        f"{'Anh moi':<12}"
        f"{'Bo qua':<12}"
        f"{'That bai':<12}"
        f"{'Trang thai':<15}"
    )

    print("-" * 65)

    for item in danh_sach_ket_qua:

        tong_thanh_cong += item["thanh_cong"]
        tong_bo_qua += item["bo_qua"]
        tong_that_bai += item["that_bai"]

        print(
            f"{item['chuong']:<10}"
            f"{item['thanh_cong']:<12}"
            f"{item['bo_qua']:<12}"
            f"{item['that_bai']:<12}"
            f"{item['trang_thai']:<15}"
        )

    print("-" * 65)

    print(f"So chuong da xu ly: {len(danh_sach_ket_qua)}")
    print(f"Tong anh moi: {tong_thanh_cong}")
    print(f"Tong anh bo qua: {tong_bo_qua}")
    print(f"Tong loi: {tong_that_bai}")

    print(
        "Thu muc luu:",
        os.path.abspath(
            os.path.join(SAVE_FOLDER, TEN_TRUYEN)
        )
    )


# ==========================================
# 9. CHUONG TRINH CHINH
# ==========================================

def main():

    print("=" * 55)
    print("      LUACOMIC IMAGE DOWNLOADER")
    print("=" * 55)

    # Nhap danh sach chuong
    danh_sach = nhap_danh_sach_chuong()

    # Hien thi danh sach truoc khi tai
    hien_thi_danh_sach(danh_sach)

    danh_sach_ket_qua = []

    # Tai lan luot tung chuong
    for index, item in enumerate(danh_sach):

        print(
            f"\nTien do: "
            f"{index + 1}/{len(danh_sach)} chuong"
        )

        ket_qua = tai_chuong(
            item["so_chuong"],
            item["ma_chuong"]
        )

        danh_sach_ket_qua.append(ket_qua)

        # Dung toan bo neu may chu tu choi
        if ket_qua["trang_thai"] == "BLOCKED":

            print("Dung download do may chu tu choi.")
            break

        time.sleep(2)

    # Thong ke sau khi tai
    thong_ke(danh_sach_ket_qua)

    print("\nKET THUC CHUONG TRINH!")


if __name__ == "__main__":
    main()
