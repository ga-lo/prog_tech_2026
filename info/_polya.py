"""Мета-код: декоратор, навешивающий на функцию-специалиста объявление её полей."""

INT, REAL, TEXT = "INTEGER", "REAL", "TEXT"


def polya(**types):
    """@polya(width=INT, author=TEXT) -> f.types = {...}, f.attr = [имена полей]."""
    def decorator(func):
        func.types = dict(types)
        func.attr = list(types)
        return func
    return decorator


def iso(dt):
    """datetime -> 'YYYY-MM-DD HH:MM:SS' (или None)."""
    return dt.strftime("%Y-%m-%d %H:%M:%S") if dt else None
