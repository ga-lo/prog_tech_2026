from bs4 import BeautifulSoup

from ._polya import polya, INT, TEXT


@polya(encoding=TEXT, title=TEXT, lang=TEXT, description=TEXT, keywords=TEXT, author=TEXT,
       links=INT, images_count=INT, words=INT)
def get_html(path):
    with open(path, "rb") as f:
        soup = BeautifulSoup(f.read(), "lxml")
    meta = lambda name: next((m.get("content", "").strip() or None
                              for m in soup.find_all("meta", attrs={"name": name}) if m.get("content")), None)
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    title = soup.title.get_text(strip=True) if soup.title else None
    html = soup.find("html")
    return {
        "encoding": soup.original_encoding, "title": title or None,
        "lang": (html.get("lang") or None) if html else None,
        "description": meta("description"), "keywords": meta("keywords"), "author": meta("author"),
        "links": len(soup.find_all("a", href=True)), "images_count": len(soup.find_all("img")),
        "words": len(soup.get_text(" ").split()),
    }
