"""Generate a bilingual static tree. Never deploy or fetch assets."""

import json
import shutil
from html import escape

from core.runtime import BASE

SITE = BASE / "site"
OUT = BASE / "dist/site"
REPO = "https://github.com/Snowyy777/MilkLinux"
TAG = "v0.1.0-alpha"
INSTALL = f"""pkg install git python proot curl gpgv tar gzip
git clone --branch {TAG} {REPO}.git
cd MilkLinux
python3 -m builder.build && python3 -m scripts.check_image && ./milk install
./milk login --name full"""


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    for path in (SITE / "main.js", SITE / "main.css", BASE / "branding/milk.svg"):
        shutil.copyfile(path, OUT / path.name)
    shot = BASE / "dist/control-center.png"
    if shot.is_file():
        shutil.copyfile(shot, OUT / shot.name)
    editions = json.loads((BASE / "configs/editions.json").read_text())
    for lang, page, other in [
        ("en", "index.html", "pt-BR.html"),
        ("pt-BR", "pt-BR.html", "index.html"),
    ]:
        raw = json.loads((SITE / f"{lang}.json").read_text())
        t = {k: escape(v) for k, v in raw.items() if isinstance(v, str)}
        hero = t["hero"].replace("\n", "<br>")
        grid = "".join(
            f"<article><b>{n.title()}</b><p>{escape(label)}</p><small>{', '.join(editions[n]['profiles'])}</small></article>"
            for n, label in zip(editions, raw["editionsText"], strict=True)
        )
        docs = [
            "docs/INSTALLATION.md",
            "docs/COMMANDS.md",
            "docs/COMPATIBILITY.md",
            "docs/ROADMAP.md",
            "CHANGELOG.md",
            "CONTRIBUTING.md",
            "docs/SECURITY.md",
            "docs/REDISTRIBUTION.md",
        ]
        links = "".join(
            f'<a href="{REPO}/blob/main/{path}">{escape(label)}</a>'
            for path, label in zip(docs, raw["links"], strict=True)
        )
        faq = "".join(
            f"<details><summary>{escape(q)}</summary><p>{escape(a)}</p></details>"
            for q, a in raw["faq"]
        )
        preview = (
            f"""<section><h2>{t["preview"]}</h2><figure><img src="control-center.png" alt="MilkLinux Control Center" loading="lazy"><figcaption>{t["caption"]}</figcaption></figure></section>"""
            if shot.is_file()
            else ""
        )
        (OUT / page).write_text(f"""<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>MilkLinux · {t["tag"]}</title><meta name="description" content="{t["intro"]}">
<link rel="stylesheet" href="main.css"><link rel="icon" href="milk.svg"><script defer src="main.js"></script></head><body>
<header><strong><img src="milk.svg" alt="" width="29">MilkLinux</strong><nav><a href="#docs">{t["docs"]}</a><a href="{REPO}">GitHub ↗</a><a href="{other}">{t["other"]}</a><button id="theme" aria-label="{t["theme"]}">◐</button></nav></header>
<main><section class="hero"><div><small>{t["tag"]}</small><h1>{hero}</h1><p>{t["intro"]}</p><div class="links"><a class="cta" href="#install">{t["install"]} ↓</a><a href="{REPO}/releases/tag/{TAG}">{t["download"]} ↗</a></div></div><img class="art" src="milk.svg" alt=""></section>
<section id="install"><small>{TAG}</small><div class="row"><h2>{t["install"]}</h2><button id="copy" data-done="{t["copied"]}">{t["copy"]}</button></div><p>{t["requirements"]}</p><pre><code>{escape(INSTALL)}</code></pre></section>
{preview}<section><h2>{t["editions"]}</h2><p>{t["editionIntro"]}</p><div class="grid">{grid}</div></section>
<section><h2>{t["matrix"]}</h2><p>{t["matrixText"]}</p><a href="{REPO}/blob/main/docs/COMPATIBILITY.md">{escape(raw["links"][2])} ↗</a></section>
<section id="docs"><h2>{t["docs"]}</h2><div class="links">{links}</div></section><section><h2>FAQ</h2>{faq}</section></main>
<footer>{t["footer"]}<a href="{REPO}/blob/main/LICENSE">MIT</a></footer></body></html>""")


if __name__ == "__main__":
    build()
