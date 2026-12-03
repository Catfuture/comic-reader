
"""Generate Manhwa Reader V4.2 metadata without modifying images."""

import argparse
import json
import re
from datetime import datetime
from pathlib import Path

COMIC = re.compile(r'[a-zA-Z0-9_-]+')
CHAPTER = re.compile(r'[a-zA-Z0-9_-]+(?:\.[0-9]+)?')

# Chap nhan page_000.jpg, page_001.jpg, page_1.jpg...
PAGE = re.compile(r'page_([0-9]+)\.jpg')


def natural(value):
    return tuple(
        (0, int(x)) if x.isdigit() else (1, x.lower())
        for x in re.split(r'(\d+)', value)
    )


def read_json(path, default, kind):
    if not path.exists():
        return default

    value = json.loads(
        path.read_text(encoding='utf-8-sig')
    )

    if not isinstance(value, kind):
        raise ValueError(f'Invalid JSON structure: {path}')

    return value


def write_json(path, value):
    tmp = path.with_suffix('.json.tmp')

    tmp.write_text(
        json.dumps(value, ensure_ascii=False, indent=2) + '\n',
        encoding='utf-8'
    )

    tmp.replace(path)


def generate(root, dry_run=False):

    if not root.is_dir():
        raise ValueError(f'Data folder not found: {root}')

    old = read_json(root / 'comics.json', [], list)

    previous = {c['id']: c for c in old}

    catalog, pending, warnings = [], [], []

    # Quet danh sach truyen
    for folder in sorted(
        root.iterdir(),
        key=lambda p: natural(p.name)
    ):

        if not folder.is_dir() or folder.is_symlink():
            continue

        cid = folder.name

        if not COMIC.fullmatch(cid):
            warnings.append(
                f'Skipped invalid comic ID: {cid}'
            )
            continue

        info = read_json(folder / 'info.json', {}, dict)

        old_chapters = {
            str(c['id']): c
            for c in info.get('chapters', [])
        }

        chapters = []

        # Quet danh sach chuong
        for chapter in sorted(
            folder.iterdir(),
            key=lambda p: natural(p.name)
        ):

            if not chapter.is_dir() or chapter.is_symlink():
                continue

            label = f'{cid}/{chapter.name}'

            if not CHAPTER.fullmatch(chapter.name):
                warnings.append(
                    f'Skipped invalid chapter ID: {label}'
                )
                continue

            nums, bad, filenames = [], [], []

            # Quet danh sach anh
            for file in chapter.iterdir():

                if not file.is_file() or file.is_symlink():
                    continue

                match = PAGE.fullmatch(file.name)

                if match:
                    page_number = int(match[1])

                    nums.append(page_number)

                    filenames.append(
                        (page_number, file.name)
                    )

                elif file.suffix.lower() in {
                    '.jpg', '.jpeg', '.png', '.webp', '.gif'
                }:
                    bad.append(file.name)

            # Kiem tra ten anh khong hop le
            if bad:
                warnings.append(
                    f'{label}: unsupported names: '
                    f'{", ".join(sorted(bad))}'
                )

            # ==========================================
            # LOGIC MOI: CHAP NHAN PAGE BAT DAU TU 0 HOAC 1
            # ==========================================

            if not nums:
                warnings.append(
                    f'Skipped {label}: no valid images'
                )
                continue

            if len(nums) > 10000:
                warnings.append(
                    f'Skipped {label}: exceeds 10000 pages'
                )
                continue

            # Sap xep so trang
            sorted_nums = sorted(nums)

            # Xac dinh trang bat dau
            start_page = sorted_nums[0]

            # Chi chap nhan bat dau tu 0 hoac 1
            if start_page not in (0, 1):
                warnings.append(
                    f'Skipped {label}: '
                    f'first page must be 0 or 1'
                )
                continue

            # Kiem tra trung so trang
            if len(nums) != len(set(nums)):
                warnings.append(
                    f'Skipped {label}: duplicate page numbers'
                )
                continue

            # Tao danh sach so trang mong doi
            expected = list(
                range(start_page, start_page + len(nums))
            )

            # Kiem tra tinh lien tuc
            if sorted_nums != expected:
                missing = sorted(
                    set(expected) - set(nums)
                )

                warnings.append(
                    f'Skipped {label}: missing or '
                    f'non-consecutive pages: {missing}'
                )
                continue

            if bad:
                warnings.append(
                    f'Skipped {label}: unsupported image names'
                )
                continue

            # ==========================================
            # TAO METADATA CHUONG
            # ==========================================

            entry = dict(
                old_chapters.get(chapter.name, {})
            )

            entry.update(
                id=chapter.name,
                title=entry.get('title', ''),
                pageCount=len(nums),
                pages=[
                    name for _, name in sorted(filenames)
                ]
            )

            chapters.append(entry)

        # Tao metadata truyen
        item = dict(previous.get(cid, {}))

        cover = folder / 'cover.jpg'

        if not cover.is_file():
            warnings.append(
                f'{cid}: missing cover.jpg'
            )

        updated = (
            chapters != info.get('chapters', [])
            or cid not in previous
            or item.get('chapterCount') != len(chapters)
        )

        today = datetime.now().date().isoformat()

        item.update(
            id=cid,
            title=item.get(
                'title',
                cid.replace('-', ' ')
                   .replace('_', ' ')
                   .title()
            ),
            cover=f'data/{cid}/cover.jpg',
            genres=item.get('genres', []),
            status=item.get('status', 'Đang cập nhật'),
            chapterCount=len(chapters),
            updatedAt=(
                today if updated
                else item.get('updatedAt', today)
            )
        )

        info.setdefault(
            'description',
            'Chưa có giới thiệu.'
        )

        info['chapters'] = chapters

        pending.append(
            (folder / 'info.json', info)
        )

        catalog.append(item)

    # Kiem tra truyen da bi xoa
    for cid in previous.keys() - {
        c['id'] for c in catalog
    }:
        warnings.append(
            f'Comic removed from catalog '
            f'(folder absent or invalid): {cid}'
        )

    pending.append(
        (root / 'comics.json', catalog)
    )

    # Ghi file JSON
    for path, value in pending:
        if not dry_run:
            write_json(path, value)

    # Hien thi bao cao
    for c in catalog:
        print(
            f"{c['id']}: {c['chapterCount']} chapters"
        )

    for warning in warnings:
        print('WARNING:', warning)

    print(
        f'{"DRY RUN" if dry_run else "UPDATED"}: '
        f'{len(catalog)} comics, '
        f'{sum(c["chapterCount"] for c in catalog)} chapters, '
        f'{len(warnings)} warnings'
    )

    return catalog, warnings


if __name__ == '__main__':

    parser = argparse.ArgumentParser(
        description=__doc__
    )

    parser.add_argument(
        '--data',
        type=Path,
        default=Path(__file__).resolve().parent / 'data'
    )

    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Preview without writing JSON'
    )

    args = parser.parse_args()

    try:
        generate(args.data, args.dry_run)

    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f'ERROR: {exc}\n')
