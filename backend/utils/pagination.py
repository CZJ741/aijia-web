# backend/utils/pagination.py
"""列表分页：统一解析 page/pageSize 并返回分页元信息。"""
from flask import request


def _int_arg(name, default):
    try:
        return int(request.args.get(name, default))
    except (TypeError, ValueError):
        return default


def parse_page_args(default_size=10, max_size=100):
    page = max(1, _int_arg('page', 1))
    page_size = max(1, _int_arg('pageSize', default_size))
    if max_size:
        page_size = min(max_size, page_size)
    return page, page_size


def paginate(query, *, default_size=10, max_size=100):
    """返回 (当页记录, {total/page/pageSize})。"""
    page, page_size = parse_page_args(default_size, max_size)
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return items, {'total': total, 'page': page, 'pageSize': page_size}
