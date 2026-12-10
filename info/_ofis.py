"""общее для офисных форматов (docx/xlsx/pptx - эт zip с docProps/*.xml)."""
import re
import zipfile

from ._polya import iso, TEXT

CORE = dict(author=TEXT, title=TEXT, keywords=TEXT, created=TEXT, modified=TEXT)


def _s(v):
    return (v.strip() or None) if isinstance(v, str) else None


def core(p):
    """Св-ва документа (docProps/core.xml) -> словарь полей. p: core_properties/properties."""
    get = lambda *names: next((getattr(p, n) for n in names if getattr(p, n, None)), None)
    return {
        "author": _s(get("author", "creator")), "title": _s(p.title), "keywords": _s(p.keywords),
        "created": iso(p.created), "modified": iso(p.modified),
    }


def app_xml(path):
    """Из docProps/app.xml: программа-создатель и число страниц (в docx его больше нигде нет)."""
    out = {}
    with zipfile.ZipFile(path) as z:
        if "docProps/app.xml" not in z.namelist():
            return out
        xml = z.read("docProps/app.xml").decode("utf-8", "replace")
    for key in ("Application", "Pages"):
        m = re.search(rf"<{key}>([^<]*)</{key}>", xml)
        if m:
            out[key.lower()] = int(m.group(1)) if m.group(1).isdigit() else m.group(1) or None
    return out
