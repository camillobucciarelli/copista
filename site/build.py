#!/usr/bin/env python3
"""Compila il sito in una cartella di file statici. Solo libreria standard.

Uso: python3 site/build.py [cartella]   (predefinita: build/site)

Lo stesso file sta in Postino e in Copista (Custode ha il suo, con la stessa struttura di pagine): ciò che cambia da
un'app all'altra è in site.json (lingue, testi comuni, titoli, elenco delle guide), layout.html, content/ e nel CSS.
Le regole per scrivere i frammenti sono in README.md.

R2 non serve l'indice di una cartella: ogni link interno è relativo e nomina il suo file .html.
"""
import html
import json
import re
import shutil
import sys
from pathlib import Path

SITE = Path(__file__).resolve().parent
SOURCES = {"build.py", "site.json", "layout.html", "content", "README.md"}  # tutto il resto si pubblica com'è


def fill(template, values):
    return re.sub(r"\{\{(\w+)\}\}", lambda m: values[m.group(1)], template)


def ui_labels(config, lang):
    """Le etichette dell'app nella lingua data, o None se site.json non dice dove sono."""
    pattern = config.get("ui")
    if not pattern:
        return None
    text = (SITE.parent / pattern.replace("{}", config["langs"][lang].get("ui", lang))).read_text(encoding="utf-8")
    if not pattern.endswith(".json"):  # .strings di Apple
        return dict(re.findall(r'^"([^"]+)" = "(.*)";$', text.replace('\\"', "″"), re.M))

    def flat(tree, prefix=""):
        for key, value in tree.items():
            yield from flat(value, f"{prefix}{key}.") if isinstance(value, dict) else [(prefix + key, value)]
    return dict(flat(json.loads(text)))


def main(out):
    config = json.loads((SITE / "site.json").read_text(encoding="utf-8"))
    layout = (SITE / "layout.html").read_text(encoding="utf-8")
    langs, root_lang, base = config["langs"], config["root"], config["base"]
    folder = {lang: "" if lang == root_lang else f"{lang}/" for lang in langs}
    guides = [guide for group in config["guides"] for guide in group["guides"]]
    slugs = {guide["slug"] for guide in guides}

    # Non cancella una cartella che non sia un sito già compilato.
    if out.exists() and any(out.iterdir()) and not (out / "index.html").exists():
        sys.exit(f"{out} esiste e non è un sito compilato: non la sovrascrivo")
    shutil.rmtree(out, ignore_errors=True)
    shutil.copytree(SITE, out, ignore=lambda d, names: [n for n in names if n.startswith((".", "__pycache__"))
                                                        or (Path(d) == SITE and n in SOURCES)])

    def fragment(lang, name):
        return (SITE / "content" / lang / f"{name}.html").read_text(encoding="utf-8")

    for lang in langs:
        t, labels = config["text"][lang], ui_labels(config, lang)

        def write(path, title, description, body, current, noindex=False):
            """Una pagina; `path` parte dalla cartella della lingua, `current` è la voce della testata."""
            home = "../" * path.count("/")                   # la cartella della lingua
            root = "../" * (folder[lang] + path).count("/")  # la radice del sito
            url = lambda l: base + folder[l] + path

            def guide_link(match):
                if match.group(1) not in slugs:
                    sys.exit(f"{lang}/{path}: la guida {match.group(1)} non è in site.json")
                return f"{home}guides/{match.group(1)}.html"

            def label(match):
                if labels is None or match.group(1) not in labels:
                    sys.exit(f"{lang}/{path}: l'etichetta {match.group(1)} non è fra quelle dell'app")
                return f'<span class="chip">{html.escape(labels[match.group(1)].rstrip(" …"))}</span>'

            body = re.sub(r"@guide:([a-z0-9-]+)", guide_link, body)
            body = re.sub(r"@ui:([A-Za-z0-9.]+\w)", label, body)
            values = {
                **{k: v for k, v in t.items() if isinstance(v, str)},
                "lang": lang, "lang_name": langs[lang]["name"], "home": home, "root": root,
                "title": html.escape(title), "description": html.escape(description), "url": url(lang),
                "robots": '<meta name="robots" content="noindex">\n' if noindex else "",
                "alternates": "\n".join(f'<link rel="alternate" hreflang="{code}" href="{url(l)}">'
                                        for code, l in [*((l, l) for l in langs), ("x-default", root_lang)]),
                # Per site.js: le lingue fuori dalla radice e la pagina, solo dove serve (le pagine della radice).
                "data": f' data-langs="{" ".join(l for l in langs if l != root_lang)}" data-page="{path}"'
                        if lang == root_lang else "",
                "lang_links": "\n".join(
                    f'<li><a href="{root}{folder[l]}{path}" lang="{l}" hreflang="{l}"'
                    f'{" aria-current=" + chr(34) + "true" + chr(34) if l == lang else ""}>{langs[l]["name"]}</a></li>'
                    for l in langs),
                **{f"current_{name}": (' aria-current="page"' if path == f"{name}.html" or path == f"{name}/index.html"
                                       else ' aria-current="true"') if current == name else ""
                   for name in ("index", "guides", "privacy", "support", "download")},
            }
            text = fill(layout.replace("{{body}}", body), values).replace('"@/', '"' + home).replace('"~/', '"' + root)
            target = out / folder[lang] / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")

        def doc(here, crumb, title, article):
            """Indice laterale e articolo: guide, supporto e privacy."""
            item = lambda path, text: (f'<a href="@/{path}"{" aria-current=" + chr(34) + "page" + chr(34) if path == here else ""}>'
                                       f'{text}</a>')
            index = "".join(f'<div><p>{group[lang]}</p>' + "".join(
                item(f"guides/{guide['slug']}.html", guide[lang][-1] if len(guide[lang]) > 2 else guide[lang][0])
                for guide in group["guides"]) + "</div>\n" for group in config["guides"])
            index += f'<div><p>{t["help"]}</p>{item("support.html", t["support"])}{item("privacy.html", t["privacy_policy"])}</div>'
            return (f'<div class="wrap guide">\n<nav class="guide-index" aria-label="{t["guides"]}">\n{index}\n</nav>\n'
                    f'<article class="guide-article">\n<p class="small">{crumb}</p>\n<h1>{title}</h1>\n{article}</article>\n</div>')

        for name, page in config["pages"].items():
            title, description, *heading = page[lang]
            body = fragment(lang, name)
            if heading:
                crumb = (f'<a href="@/guides/index.html">{t["guides"]}</a> · {t["help"]}' if name in ("support", "privacy")
                         else f'<a href="@/index.html">{config["name"]}</a> · {t["download"]}')
                body = doc(f"{name}.html", crumb, heading[0], body)
            write(f"{name}.html", title, description, body, name, noindex=name.startswith("beta/"))

        listing = "".join(f'<h2>{group[lang]}</h2>\n<ul class="link-list">\n' + "".join(
            f'<li><a href="{guide["slug"]}.html"><strong>{guide[lang][0]}</strong><span>{guide[lang][1]}</span></a></li>\n'
            for guide in group["guides"]) + "</ul>\n" for group in config["guides"])
        write("guides/index.html", f'{t["guides"]} · {config["name"]}', t["guides_lead"],
              doc("guides/index.html", f'<a href="@/index.html">{config["name"]}</a>', t["guides"],
                  f'<p class="lead">{t["guides_lead"]}</p>\n{listing}'), "guides")
        for group in config["guides"]:
            for guide in group["guides"]:
                at = guides.index(guide)
                near = "".join(f'<a class="{side}" href="{guides[i]["slug"]}.html"><span>{t[side]}</span><strong>{guides[i][lang][0]}</strong></a>'
                               for side, i in (("prev", at - 1), ("next", at + 1)) if 0 <= i < len(guides))
                title, summary = guide[lang][:2]
                article = fragment(lang, f"guides/{guide['slug']}") + f'<nav class="prev-next" aria-label="{t["prev_next"]}">{near}</nav>\n'
                write(f"guides/{guide['slug']}.html", f'{title} · {config["name"]}', summary,
                      doc(f"guides/{guide['slug']}.html", f'<a href="index.html">{t["guides"]}</a> · {group[lang]}', title, article), "guides")

    print(f"{sum(1 for _ in out.rglob('*.html'))} pagine, {len(guides)} guide, {len(langs)} lingue in {out}")


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else SITE.parent / "build" / "site"))
