from PIL import Image

from ._polya import polya, INT, REAL, TEXT

FIELDS = dict(width=INT, height=INT, img_format=TEXT, animated=INT, duration=REAL,
              exif_make=TEXT, exif_model=TEXT, exif_datetime=TEXT, exif_iso=INT, gps_lat=REAL, gps_lon=REAL)


def _text(v):
    return (v.strip("\x00 ").strip() or None) if isinstance(v, str) else None


def _gps(coord, ref):
    """((град, мин, сек), 'N'/'S'/'E'/'W') -> десятичные градусы."""
    try:
        d, m, s = (float(x) for x in coord)
    except (TypeError, ValueError):
        return None
    return (d + m / 60 + s / 3600) * (-1 if ref in ("S", "W") else 1)


def _exif(im):
    ex = im.getexif()
    sub, gps = ex.get_ifd(0x8769), ex.get_ifd(0x8825)
    iso = sub.get(0x8827)
    return {
        "exif_make": _text(ex.get(0x010F)), "exif_model": _text(ex.get(0x0110)),
        "exif_datetime": _text(sub.get(0x9003)) or _text(ex.get(0x0132)),
        "exif_iso": iso if isinstance(iso, int) else None,
        "gps_lat": _gps(gps.get(2), gps.get(1)) if gps else None,
        "gps_lon": _gps(gps.get(4), gps.get(3)) if gps else None,
    }


def _kartinka(path):
    with Image.open(path) as im:
        res = {"width": im.width, "height": im.height, "img_format": im.format,
               "animated": int(getattr(im, "is_animated", False))}
        if res["animated"]:  # суммарная длительность анимации, сек
            total = 0
            for i in range(im.n_frames):
                im.seek(i)
                im.load()  # у webp длительность кадра появляется только после загрузки
                total += im.info.get("duration", 0)
            res["duration"] = total / 1000
            im.seek(0)
        try:
            res.update(_exif(im))
        except Exception:  # битый EXIF не отменяет остальные поля
            pass
    return res


@polya(**FIELDS)
def get_jpg(path):
    return _kartinka(path)


@polya(**FIELDS)
def get_png(path):
    return _kartinka(path)


@polya(**FIELDS)
def get_gif(path):
    return _kartinka(path)


@polya(**FIELDS)
def get_webp(path):
    return _kartinka(path)
