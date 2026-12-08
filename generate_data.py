"""Generate Manhwa Reader V4.2 metadata without modifying images."""
import argparse
import json
import re
from datetime import datetime
from pathlib import Path

COMIC = re.compile(r'[a-zA-Z0-9_-]+')
CHAPTER = re.compile(r'[a-zA-Z0-9_-]+(?:\.[0-9]+)?')
PAGE = re.compile(r'page_([0-9]+)\.jpg')


def natural(value):
    return tuple((0, int(x)) if x.isdigit() else (1, x.lower())
                 for x in re.split(r'(\d+)', value))


def read_json(path, default, kind):
    if not path.exists():
        return default
    value = json.loads(path.read_text(encoding='utf-8-sig'))
    if not isinstance(value, kind):
        raise ValueError(f'Invalid JSON structure: {path}')
    return value


def write_json(path, value):
    tmp = path.with_suffix('.json.tmp')
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    tmp.replace(path)


def generate(root, dry_run=False):
    if not root.is_dir():
        raise ValueError(f'Data folder not found: {root}')
    old = read_json(root/'comics.json', [], list)
    previous = {c['id']: c for c in old}
    catalog, pending, warnings = [], [], []
    for folder in sorted(root.iterdir(), key=lambda p: natural(p.name)):
        if not folder.is_dir() or folder.is_symlink():
            continue
        cid = folder.name
        if not COMIC.fullmatch(cid):
            warnings.append(f'Skipped invalid comic ID: {cid}')
            continue
        info = read_json(folder/'info.json', {}, dict)
        old_chapters = {str(c['id']): c for c in info.get('chapters', [])}
        chapters = []
        for chapter in sorted(folder.iterdir(), key=lambda p: natural(p.name)):
            if not chapter.is_dir() or chapter.is_symlink():
                continue
            label = f'{cid}/{chapter.name}'
            if not CHAPTER.fullmatch(chapter.name):
                warnings.append(f'Skipped invalid chapter ID: {label}')
                continue
            nums, bad, filenames = [], [], []
            for file in chapter.iterdir():
                if not file.is_file() or file.is_symlink():
                    continue
                match = PAGE.fullmatch(file.name)
                if match:
                    nums.append(int(match[1]))
                    filenames.append((int(match[1]), file.name))
                elif file.suffix.lower() in {'.jpg','.jpeg','.png','.webp','.gif'}:
                    bad.append(file.name)
            if bad:
                warnings.append(f'{label}: unsupported names: {", ".join(sorted(bad))}')
            if not nums or len(nums)>10000 or min(nums) not in (0, 1) or sorted(nums)!=list(range(min(nums),min(nums)+len(nums))) or bad:
                warnings.append(f'Skipped {label}: expected consecutive page numbers starting at 0 or 1 (leading zeros allowed) (1–10000 pages)')
                continue
            entry = dict(old_chapters.get(chapter.name, {}))
            entry.update(id=chapter.name, title=entry.get('title',''), pageCount=len(nums),
                         pages=[name for _, name in sorted(filenames)])
            chapters.append(entry)
        item = dict(previous.get(cid, {}))
        cover = folder/'cover.jpg'
        if not cover.is_file():
            warnings.append(f'{cid}: missing cover.jpg')
        updated = (chapters != info.get('chapters', []) or cid not in previous or item.get('chapterCount')!=len(chapters))
        item.update(id=cid, title=item.get('title',cid.replace('-',' ').replace('_',' ').title()),
                    cover=f'data/{cid}/cover.jpg', genres=item.get('genres',[]),
                    status=item.get('status','Đang cập nhật'), chapterCount=len(chapters),
                    updatedAt=datetime.now().date().isoformat() if updated else item.get('updatedAt',datetime.now().date().isoformat()))
        info.setdefault('description','Chưa có giới thiệu.')
        info['chapters']=chapters
        pending.append((folder/'info.json',info))
        catalog.append(item)
    for cid in previous.keys()-{c['id'] for c in catalog}:
        warnings.append(f'Comic removed from catalog (folder absent or invalid): {cid}')
    pending.append((root/'comics.json',catalog))
    for path,value in pending:
        if not dry_run:
            write_json(path,value)
    for c in catalog:
        print(f"{c['id']}: {c['chapterCount']} chapters")
    for warning in warnings:
        print('WARNING:',warning)
    print(f'{"DRY RUN" if dry_run else "UPDATED"}: {len(catalog)} comics, {sum(c["chapterCount"] for c in catalog)} chapters, {len(warnings)} warnings')
    return catalog, warnings


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data',type=Path,default=Path(__file__).resolve().parent/'data')
    parser.add_argument('--dry-run',action='store_true',help='Preview without writing JSON')
    args=parser.parse_args()
    try:
        generate(args.data,args.dry_run)
    except (OSError,ValueError,KeyError,TypeError) as exc:
        parser.exit(1,f'ERROR: {exc}\n')
