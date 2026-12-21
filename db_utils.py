"""
Strict scoped_session lifecycle: commit/rollback/remove on outermost context only.

Nesting is supported (depth counter) so inner ``with db_safe_session()`` blocks
do not commit/remove early — only the outermost block does.
"""
from __future__ import annotations

import threading
from contextlib import contextmanager

from database import db_session

_tls = threading.local()


@contextmanager
def db_safe_session():
    """Yield the scoped session; commit on success, rollback on error, always remove at outer scope."""
    depth = getattr(_tls, "depth", 0) + 1
    _tls.depth = depth
    try:
        yield db_session
        if depth == 1:
            db_session.commit()
    except Exception:
        if depth == 1:
            db_session.rollback()
        raise
    finally:
        if depth == 1:
            db_session.remove()
        _tls.depth = depth - 1
