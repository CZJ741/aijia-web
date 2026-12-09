# backend/services/view_counter.py
"""浏览量防刷：同一访客对同一启事在时间窗内只计一次。

纯内存实现，进程级生效，不做持久化；重启后计数窗口失效，可接受。
"""
import threading
import time

DEFAULT_WINDOW_SECONDS = 600

_seen = {}
_lock = threading.Lock()


def _prune(now, window):
    expired = [key for key, ts in _seen.items() if now - ts >= window]
    for key in expired:
        _seen.pop(key, None)


def should_count(notice_id, viewer_key, *, now=None, window=DEFAULT_WINDOW_SECONDS):
    """判断本次访问是否计入浏览量；同一 (启事, 访客) 在窗口内只返回一次 True。"""
    current = time.monotonic() if now is None else now
    key = f'{notice_id}:{viewer_key}'
    with _lock:
        _prune(current, window)
        last = _seen.get(key)
        if last is not None and current - last < window:
            return False
        _seen[key] = current
        return True


def reset():
    """清空计数窗口（测试用）。"""
    with _lock:
        _seen.clear()
