import os
import re

from charset_normalizer import from_bytes
from striprtf.striprtf import rtf_to_text

import settings
from ._polya import polya, INT, TEXT


def _counts(text):
    return {"lines": len(text.splitlines()), "words": len(text.split()),
            "preview": " ".join(text.split())[:200] or None}


@polya(encoding=TEXT, lines=INT, words=INT, preview=TEXT)
def get_txt(path):
    """Кодировку определяем по содержимому (utf-8, cp1251, utf-16 ...)."""
    big = os.path.getsize(path) > settings.MAX_TEXT_BYTES
    with open(path, "rb") as f:
        raw = f.read(1024 * 1024 if big else -1)
    if not raw:
        return {"lines": 0, "words": 0}
    best = from_bytes(raw).best()
    if best is None:
        raise ValueError("кодировку определить не удалось")
    res = {"encoding": best.encoding}
    if not big:  # у огромных файлов счётчики были бы неполными -> оставляем NULL
        res.update(_counts(str(best)))
    return res


@polya(encoding=TEXT, title=TEXT, author=TEXT, lines=INT, words=INT, preview=TEXT)
def get_rtf(path):
    with open(path, "rb") as f:
        raw = f.read(settings.MAX_TEXT_BYTES).decode("latin-1")
    cp = re.search(r"\\ansicpg(\d+)", raw)
    enc = f"cp{cp.group(1)}" if cp else "cp1252"
    def info_field(key):
        m = re.search(r"\{\\" + key + r"\s+([^}]*)\}", raw)
        if not m:
            return None
        v = re.sub(r"\\'([0-9a-fA-F]{2})", lambda h: chr(int(h.group(1), 16)), m.group(1))  # \'e0 -> байт
        try:
            v = v.encode("latin-1").decode(enc)
        except (UnicodeError, LookupError):
            pass
        return v.strip() or None
    try:
        text = rtf_to_text(raw, encoding=enc, errors="replace")
    except LookupError:
        text, enc = rtf_to_text(raw, errors="replace"), "cp1252"
    return {"encoding": enc, "title": info_field("title"), "author": info_field("author"), **_counts(text)}
