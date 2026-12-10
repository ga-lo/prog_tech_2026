import docx
from docx.oxml.ns import qn
from pypdf import PdfReader

from ._ofis import CORE, core, app_xml
from ._polya import polya, iso, INT, TEXT


@polya(**CORE, lang=TEXT, creator=TEXT, pages=INT, words=INT, images_count=INT)
def get_docx(path):
    d = docx.Document(str(path))
    res = core(d.core_properties)
    res["lang"] = d.core_properties.language or None
    app = app_xml(path)
    # все абзацы документа, включая абзацы внутри таблиц
    text_words = sum(len("".join(t.text or "" for t in p.iter(qn("w:t"))).split())
                     for p in d.element.body.iter(qn("w:p")))
    res.update(creator=app.get("application"), pages=app.get("pages"),
               words=text_words,
               images_count=sum("image" in r.reltype for r in d.part.rels.values()))
    return res


@polya(author=TEXT, title=TEXT, keywords=TEXT, creator=TEXT, producer=TEXT,
       created=TEXT, modified=TEXT, pages=INT, has_text=INT)
def get_pdf(path):
    r = PdfReader(str(path))
    res = {}
    if r.is_encrypted and not r.decrypt(""):
        return res  # без пароля дальше не заглянуть
    res["pages"] = len(r.pages)
    m = r.metadata
    if m:
        clean = lambda v: (str(v).strip() or None) if v else None
        res.update(author=clean(m.author), title=clean(m.title),
                   keywords=clean(m.get("/Keywords")), creator=clean(m.creator), producer=clean(m.producer))
        for key, attr in (("created", "creation_date"), ("modified", "modification_date")):
            try:
                res[key] = iso(getattr(m, attr))
            except Exception:  # даты в PDF часто записаны криво
                pass
    # есть ли текстовый слой - смотрим первые страницы (скан без текста даст пустоту)
    res["has_text"] = int(any((p.extract_text() or "").strip() for p in r.pages[:3]))
    return res
