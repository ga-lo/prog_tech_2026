from pymediainfo import MediaInfo

from ._polya import polya, INT, REAL, TEXT

FIELDS = dict(duration=REAL, width=INT, height=INT, fps=REAL, video_codec=TEXT, audio_codec=TEXT,
              bitrate=INT, created=TEXT, has_audio=INT)


def _num(v, cast=float):
    try:
        return cast(v)
    except (TypeError, ValueError):
        return None


def _video(path):
    mi = MediaInfo.parse(str(path))
    general = mi.general_tracks[0] if mi.general_tracks else None
    video = mi.video_tracks[0] if mi.video_tracks else None
    audio = mi.audio_tracks[0] if mi.audio_tracks else None
    if not (general or video):
        raise ValueError("не удалось прочитать как видео")
    ms = _num(getattr(general, "duration", None)) or _num(getattr(video, "duration", None))
    created = getattr(general, "encoded_date", None) or getattr(general, "tagged_date", None)
    return {
        "duration": ms / 1000 if ms else None,
        "width": getattr(video, "width", None), "height": getattr(video, "height", None),
        "fps": _num(getattr(video, "frame_rate", None)),
        "video_codec": getattr(video, "format", None),
        "audio_codec": getattr(audio, "format", None),
        "bitrate": _num(getattr(general, "overall_bit_rate", None), int),
        "created": created.replace(" UTC", "") if created else None,
        "has_audio": int(audio is not None),
    }


@polya(**FIELDS)
def get_mp4(path):
    return _video(path)


@polya(**FIELDS)
def get_mkv(path):
    return _video(path)


@polya(**FIELDS)
def get_mov(path):
    return _video(path)


@polya(**FIELDS)
def get_avi(path):
    return _video(path)


@polya(**FIELDS)
def get_webm(path):
    return _video(path)
