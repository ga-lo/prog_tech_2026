"""Пакет «специалистов». Все get_* из всех модулей собираются в одном пространстве имён,
чтобы Летописец находил их динамически: dir(info) / getattr(info, f"get_{ext}")."""
from .defoltolog import *   # noqa
from .kartinochnik import *   # noqa
from .videoved import *   # noqa
from .dokumentoved import *   # noqa
from .tablicholog import *   # noqa
from .prezentoved import *   # noqa
from .tekstoved import *   # noqa
from .verstalnik import *   # noqa

# Синонимы расширений: get_jpeg - тот же специалист, что get_jpg.
ALIASES = {"jpeg": "jpg", "htm": "html"}
for _alias, _ext in ALIASES.items():
    globals()[f"get_{_alias}"] = globals()[f"get_{_ext}"]
