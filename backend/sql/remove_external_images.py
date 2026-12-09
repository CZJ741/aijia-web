# backend/sql/remove_external_images.py
"""
清理数据库启事照片中的外链图片。

默认只做「试运行」：打印将改动多少条、剔除多少个外链，不写库。
加 --apply 才真正落库，落库前可用 --backup 输出原始数据备份。

判断规则：
  - http:// 或 https:// 开头的地址视为外链，剔除
  - /uploads/ 开头的本地图片保留
  - 剔除后为空则写回 '[]'

用法：
  python sql/remove_external_images.py                    # 试运行
  python sql/remove_external_images.py --apply            # 落库
  python sql/remove_external_images.py --apply --backup backup_images.json
"""
import argparse
import json
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Windows 下管道输出默认走 GBK，中文会乱码，这里统一按 UTF-8 输出
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

from app import create_app
from models import db, Notice, PendingNotice

EXTERNAL_PREFIXES = ('http://', 'https://')


def is_external(url):
    """判断单张照片是否为外链。"""
    return isinstance(url, str) and url.strip().lower().startswith(EXTERNAL_PREFIXES)


def parse_images(raw):
    """把数据库里的 images 字段解析成列表，解析失败按空列表处理。"""
    if not raw:
        return []
    if isinstance(raw, list):
        return raw
    try:
        parsed = json.loads(raw)
    except (TypeError, ValueError):
        return []
    return parsed if isinstance(parsed, list) else []


def split_images(raw):
    """返回 (本次改动后的图片列表, 被剔除的外链列表, 原始列表)。"""
    original = parse_images(raw)
    kept = [url for url in original if not is_external(url)]
    removed = [url for url in original if is_external(url)]
    return kept, removed, original


def scan(model, label):
    """扫描一张表，返回待处理记录和统计信息。"""
    rows = []
    removed_counter = Counter()
    for record in model.query.all():
        kept, removed, original = split_images(record.images)
        if not removed:
            continue
        rows.append({
            'record': record,
            'kept': kept,
            'removed': removed,
            'original': original,
        })
        removed_counter.update(removed)

    stats = {
        'label': label,
        'total': model.query.count(),
        'affected': len(rows),
        'removed_count': sum(len(r['removed']) for r in rows),
        'kept_count': sum(len(r['kept']) for r in rows),
        'hosts': Counter(url.split('/')[2] for r in rows for url in r['removed'] if url.count('/') >= 2),
    }
    return rows, stats


def print_stats(stats):
    print(f"[{stats['label']}] 共 {stats['total']} 条，需改动 {stats['affected']} 条，"
          f"剔除外链 {stats['removed_count']} 张，保留本地图 {stats['kept_count']} 张")
    for host, count in stats['hosts'].most_common():
        print(f"    - {host}: {count} 张")


def write_backup(path, payload):
    """落库前备份原始数据，便于回滚。"""
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    print(f"已备份原始数据到 {path}")


def apply_changes(rows):
    """把清理后的图片列表写回记录并提交。"""
    for row in rows:
        row['record'].images = json.dumps(row['kept'], ensure_ascii=False)
    db.session.commit()


def main():
    parser = argparse.ArgumentParser(description='清理启事照片中的外链图片')
    parser.add_argument('--apply', action='store_true', help='真正写库；不加则为试运行')
    parser.add_argument('--backup', metavar='PATH', help='落库前把原始数据备份到指定 JSON 文件')
    args = parser.parse_args()

    app = create_app()
    with app.app_context():
        targets = [(Notice, 'notices'), (PendingNotice, 'pending_notices')]
        all_rows = []
        payload = {}

        for model, label in targets:
            rows, stats = scan(model, label)
            print_stats(stats)
            all_rows.extend(rows)
            payload[label] = [
                {'id': row['record'].id, 'images': row['original']} for row in rows
            ]

        if not all_rows:
            print('\n没有需要清理的外链图片，无需改动。')
            return

        if not args.apply:
            print('\n试运行结束，数据库未改动。确认无误后加 --apply 执行。')
            return

        if args.backup:
            write_backup(args.backup, payload)

        apply_changes(all_rows)
        print(f'\n已完成，共改动 {len(all_rows)} 条记录。')


if __name__ == '__main__':
    main()
