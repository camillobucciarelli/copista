#!/usr/bin/env python3
"""Controlla il sito compilato: link interni, lingue, risorse esterne, download. Uso: site_check.py <cartella>"""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

OUT = Path(sys.argv[1]).resolve()
# File che stanno su R2 ma non nel sito: li carica la release.
PUBLISHED = re.compile(r"(macos|ios|android|windows|linux|chrome)/")
errors = []


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids, self.links, self.loads, self.alternates, self.lang = set(), [], [], set(), None
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang")
        if "id" in a:
            if a["id"] in self.ids:
                errors.append(f"id doppio: {a['id']}")
            self.ids.add(a["id"])
        if tag == "a":
            self.links.append(a.get("href", ""))
        elif tag == "link" and a.get("rel") == "alternate":
            self.alternates.add(a["hreflang"])
        elif tag == "link" and a.get("rel") != "canonical":
            self.loads.append(a["href"])
        for name in ("src", "srcset"):
            if name in a:
                self.loads += [part.split()[0] for part in a[name].split(",")]
        if tag == "img" and "alt" not in a:
            errors.append(f"immagine senza alt: {a.get('src')}")


pages = {path: Page(path) for path in sorted(OUT.rglob("*.html"))}
for path, page in pages.items():
    here = path.relative_to(OUT)
    text = path.read_text(encoding="utf-8")
    for problem in re.findall(r'"[@~]/|\{\{\w+\}\}|@(?:ui|guide):', text):
        errors.append(f"{here}: segnaposto non risolto {problem}")
    languages = page.alternates - {"x-default"}
    if page.lang not in languages:
        errors.append(f"{here}: hreflang non nomina la lingua della pagina")
    for url in page.loads:
        if urlsplit(url).scheme:
            errors.append(f"{here}: risorsa da un altro sito {url}")
    for url in page.loads + page.links:
        parts = urlsplit(url)
        if parts.scheme or parts.netloc:
            if re.search(r"github\.com/.*/releases", url):
                errors.append(f"{here}: il download non deve passare da GitHub: {url}")
            continue
        target = (path.parent / unquote(parts.path)).resolve() if parts.path else path
        if OUT not in target.parents:
            errors.append(f"{here}: link fuori dal sito {url}")
        elif PUBLISHED.match(target.relative_to(OUT).as_posix()):
            continue
        elif not target.is_file():
            errors.append(f"{here}: link rotto {url}")
        elif parts.fragment and target in pages and parts.fragment not in pages[target].ids:
            errors.append(f"{here}: {url} punta a un id che non c'è")

print(*(f"ERRORE {error}" for error in errors), sep="\n", end="\n" if errors else "")
print(f"{len(pages)} pagine controllate, {len(errors)} errori")
sys.exit(bool(errors))
