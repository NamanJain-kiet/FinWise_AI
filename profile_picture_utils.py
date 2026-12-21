"""Resize and save user profile pictures (JPEG). Used by app profile POST handler."""

from __future__ import annotations

import os
import secrets
from io import BytesIO

from PIL import Image

ALLOWED_EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp")
MAX_BYTES = 2 * 1024 * 1024
MAX_EDGE = 512


def _allowed_ext(filename: str) -> str | None:
    lower = (filename or "").lower()
    for ext in ALLOWED_EXTENSIONS:
        if lower.endswith(ext):
            return ext
    return None


def process_profile_upload(file_storage, user_id: int, upload_dir: str) -> tuple[str | None, str | None]:
    """
    Read uploaded image, square-crop center, resize, save as JPEG.
    Returns (stored_filename, error_message). stored_filename is basename only (u{id}_{hex}.jpg).
    """
    if not file_storage or not getattr(file_storage, "filename", None):
        return None, None
    if not _allowed_ext(file_storage.filename):
        return None, "Please upload a JPG, PNG, or WebP image."
    try:
        file_storage.seek(0, os.SEEK_END)
        size = file_storage.tell()
        file_storage.seek(0)
    except Exception:
        return None, "Could not read the uploaded file."
    if size > MAX_BYTES:
        return None, "Image must be 2MB or smaller."
    try:
        raw = file_storage.read()
        im = Image.open(BytesIO(raw))
        im = im.convert("RGB")
        w, h = im.size
        side = min(w, h)
        left = (w - side) // 2
        top = (h - side) // 2
        im = im.crop((left, top, left + side, top + side))
        if side > MAX_EDGE:
            im.thumbnail((MAX_EDGE, MAX_EDGE), Image.Resampling.LANCZOS)
        os.makedirs(upload_dir, exist_ok=True)
        fname = f"u{user_id}_{secrets.token_hex(10)}.jpg"
        dest = os.path.join(upload_dir, fname)
        im.save(dest, "JPEG", quality=88, optimize=True)
        return fname, None
    except Exception:
        return None, "Could not process that image. Try another JPG or PNG."


def delete_stored_profile_file(user_id: int, basename: str | None, upload_dir: str) -> None:
    """Remove a file previously stored for this user (basename must match u{user_id}_ prefix)."""
    if not basename or not str(basename).startswith(f"u{user_id}_"):
        return
    safe = os.path.basename(str(basename))
    path = os.path.join(upload_dir, safe)
    if os.path.isfile(path):
        try:
            os.remove(path)
        except OSError:
            pass
