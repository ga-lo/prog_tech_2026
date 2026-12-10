import mimetypes
import os
from datetime import datetime

from ._polya import polya, INT, TEXT, iso


@polya(path=TEXT, name=TEXT, ext=TEXT, size=INT, mime=TEXT,
       mtime=TEXT, ctime=TEXT, atime=TEXT)
def get_default(path):
    """Дефолтолог: поля, которые есть у КАЖДОГО файла."""
    st = os.stat(path)
    return {
        "path": str(path),
        "name": os.path.basename(path),
        "ext": os.path.splitext(path)[1].lstrip(".").lower(),
        "size": st.st_size,
        "mime": mimetypes.guess_type(str(path))[0],
        "mtime": iso(datetime.fromtimestamp(st.st_mtime)),
        "ctime": iso(datetime.fromtimestamp(st.st_ctime)),
        "atime": iso(datetime.fromtimestamp(st.st_atime)),
    }
