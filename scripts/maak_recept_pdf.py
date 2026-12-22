"""Maakt één pdf van een receptmap van de sous-chef.

Doel: de bestanden van een receptmap (index.md en de onderdeelbestanden) samenvoegen tot één afdrukbare pdf voor in de keuken, in de opmaak van de site (Open Sans, petrol). Elke pagina heeft een koptekst met het type gerecht en de naam ("Hoofdgerecht – Bloemkoolsteak au poivre met zijdezachte puree") en een voettekst met het paginanummer ("pagina 2 van 4").
Herkomst: nieuw, 2026-12-22, op verzoek van de gebruiker (pdf van "oefenen bietjes" in docs/recepten), eerst als werkmateriaal in temp/, daarna verplaatst naar scripts/. Het bestaande scripts/convert_to_pdf.py is niet bruikbaar voor recepten: het staat vast op één ander bestand en vraagt weasyprint, dat hier niet is geïnstalleerd.
Soort: CLI
Aanroep: python scripts/maak_recept_pdf.py <receptmap> <uitvoer.pdf> [onderdeel.md ...] [--nieuwe-pagina onderdeel.md ...] [--eigen-pagina]
    python scripts/maak_recept_pdf.py --alle [--eigen-pagina] <sous-chef-map> <uitvoermap>
    Zonder onderdelen gebruikt het script alle andere .md-bestanden in de map, in de volgorde van de links in index.md (wat daar niet in staat, komt alfabetisch erachter).
    Een onderdeel achter --nieuwe-pagina begint op een nieuwe pagina (de optie mag vaker voorkomen). De andere onderdelen lopen door. Met --eigen-pagina begint elk onderdeel op een nieuwe pagina.
    Het afsluitende hoofdstuk "Opmaken en serveren" (het deel van index.md na de eerste `---`) wordt nooit gesplitst: past het niet meer, dan begint het op de volgende pagina.
    Met --alle maakt het script van elke map met een index.md in <sous-chef-map> één pdf, met de mapnaam als bestandsnaam in <uitvoermap>. Bestaande pdf's met dezelfde naam worden overschreven.
    Voorbeeld (oefenversie van de bietjes): python scripts/maak_recept_pdf.py artefacten/2026/sous-chef/bijgerecht-bietjes-granaatappel-2-pers docs/recepten/oefenen-bietjes-granaatappel-2-pers.pdf geglaceerde-bietjes.md granaatappel-en-waterkers.md --nieuwe-pagina geglaceerde-bietjes.md --nieuwe-pagina granaatappel-en-waterkers.md
    Voorbeeld (alles): python scripts/maak_recept_pdf.py --alle --eigen-pagina artefacten/2026/sous-chef docs/recepten
Invoer: een map met index.md en onderdeelbestanden (genummerde hoofdstukken, momenten als `??? note "..."`-blokken); overrides/assets/fonts/ voor Open Sans. Het type gerecht komt uit het eerste woord van de mapnaam (voorgerecht, tussengerecht, hoofdgerecht, bijgerecht, dessert), de naam uit de eerste kop (# ...) van index.md zonder het deel tussen haakjes aan het eind.
Uitvoer: een pdf, of met --alle een pdf per receptmap (de uitvoermap wordt zo nodig aangemaakt).
Afhankelijkheden: Python 3.11+, het pakket markdown, Microsoft Edge of Google Chrome (headless afdrukken naar pdf).
Wijzigt: alleen de uitvoerbestanden (bestaande pdf's met dezelfde naam worden overschreven) en een tijdelijk HTML-bestand met browserprofiel in de tijdelijke map van het systeem (wordt opgeruimd).
Levenscyclus: herbruikbaar
Aanroeppunten: .vscode/tasks.json, task "Recepten sous-chef naar pdf" (niet in git: .vscode/ staat in .gitignore)
"""

import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import markdown

REPO = Path(__file__).resolve().parent.parent
BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]

CSS = """
@font-face { font-family: "Open Sans"; font-weight: 300 800; font-style: normal;
  src: url("{fonts}/open-sans-latin-wght-normal.woff2") format("woff2"); }
@font-face { font-family: "Open Sans"; font-weight: 300 800; font-style: normal;
  unicode-range: U+0100-02AF, U+1E00-1EFF, U+20A0-20CF, U+2C60-2C7F, U+A720-A7FF;
  src: url("{fonts}/open-sans-latin-ext-wght-normal.woff2") format("woff2"); }
@font-face { font-family: "Open Sans"; font-weight: 300 800; font-style: italic;
  src: url("{fonts}/open-sans-latin-wght-italic.woff2") format("woff2"); }
@page { size: A4; margin: 24mm 18mm 22mm 18mm; }
html { font-family: "Open Sans", Arial, sans-serif; color: #1b1c1e; font-size: 11pt; line-height: 1.5; }
h1 { color: #0e4a55; font-size: 20pt; margin: 0 0 0.4em; border-bottom: 2px solid #0e4a55; padding-bottom: 0.2em; }
h2 { color: #0e4a55; font-size: 14pt; margin: 1.3em 0 0.4em; break-after: avoid; }
h3 { font-size: 11.5pt; margin: 1.1em 0 0.3em; break-after: avoid; }
p { margin: 0.5em 0; }
ol, ul { margin: 0.4em 0; padding-left: 1.6em; }
li { margin: 0.35em 0; break-inside: avoid; }
table { border-collapse: collapse; width: 100%; margin: 0.8em 0; break-inside: avoid; }
th, td { border: 1px solid #c2c8c8; padding: 6px 9px; text-align: left; vertical-align: top; }
th { background: #eef2f2; }
code { font-family: inherit; background: #eef2f2; padding: 0 3px; }
hr { border: 0; border-top: 1px solid #c2c8c8; margin: 1.2em 0; }
.deel { margin-top: 1.8em; }
.deel:first-child { margin-top: 0; }
.nieuwe-pagina { break-before: page; margin-top: 0; }
.slot { break-inside: avoid; }
h1 { break-after: avoid; }
"""


def zoek_browser() -> str:
    for pad in BROWSERS:
        if Path(pad).exists():
            return pad
    sys.exit("Geen Edge of Chrome gevonden om af te drukken.")


def schoon(tekst: str) -> str:
    """Zet de site-opmaak om naar gewone Markdown voor papier."""
    # Links naar andere pagina's werken niet op papier: houd alleen de tekst.
    tekst = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", tekst)
    tekst = tekst.replace("Op deze pagina", "In dit document")
    # `??? note "2. Vandaag"` + ingesprongen inhoud wordt een gewoon hoofdstuk.
    regels, uit, in_blok = tekst.split("\n"), [], False
    for regel in regels:
        blok = re.match(r'\?\?\?\s+\w+\s+"(.+)"\s*$', regel)
        if blok:
            uit += [f"## {blok.group(1)}", ""]
            in_blok = True
        elif in_blok and (regel.startswith("    ") or not regel.strip()):
            uit.append(regel[4:] if regel.startswith("    ") else "")
        else:
            in_blok = False
            uit.append(regel)
    return "\n".join(uit)


def naar_html(tekst: str) -> str:
    return markdown.markdown(schoon(tekst), extensions=["tables", "sane_lists"])


def volgorde_uit_index(map_: Path) -> list[str]:
    """Onderdelen in de volgorde van de links in index.md; niet genoemde bestanden komen alfabetisch erachter."""
    tekst = (map_ / "index.md").read_text(encoding="utf-8")
    uit: list[str] = []
    # Alleen links naar bestanden in dezelfde map (zonder `/`); verwijzingen naar andere mappen tellen niet.
    for naam in re.findall(r"\]\(([^)/]+\.md)\)", tekst):
        if naam != "index.md" and naam not in uit and (map_ / naam).exists():
            uit.append(naam)
    rest = sorted(p.name for p in map_.glob("*.md") if p.name != "index.md" and p.name not in uit)
    return uit + rest


GANGEN = ("voorgerecht", "tussengerecht", "hoofdgerecht", "bijgerecht", "dessert")


def koptekst(map_: Path, index_tekst: str) -> str:
    """Geeft "Type – Naam van het gerecht" voor de koptekst van elke pagina."""
    eerste = map_.name.split("-")[0].lower()
    if eerste in GANGEN:
        gang = eerste.capitalize()
    else:  # geen gang in de mapnaam: neem de eerste kolom van de tabel "Type gerecht"
        m = re.search(r"\|\s*Type gerecht\s*\|[^\n]*\n\|[-| ]+\|\n\|\s*([^|]+?)\s*\|", index_tekst)
        gang = m.group(1) if m else ""
    kop = re.search(r"^#\s+(.+?)\s*$", index_tekst, re.M)
    naam = re.sub(r"\s*\([^)]*\)\s*$", "", kop.group(1)) if kop else map_.name
    return f"{gang} – {naam}" if gang else naam


def css_kop_voet(kop: str) -> str:
    """CSS voor de paginamarges: koptekst met type en naam, voettekst met paginanummer."""
    kop = kop.replace("\\", "\\\\").replace('"', '\\"')
    boxstijl = 'font-family: "Open Sans", Arial, sans-serif; font-size: 9pt; color: #3f4248;'
    return (
        f'@page {{ @top-center {{ content: "{kop}"; {boxstijl} font-weight: 600; '
        f'border-bottom: 1px solid #c2c8c8; padding-bottom: 3mm; width: 100%; }} '
        f'@bottom-center {{ content: "pagina " counter(page) " van " counter(pages); {boxstijl} }} }}'
    )


def maak_pdf(map_: Path, uitvoer: Path, namen: list[str], nieuwe_pagina: list[str]) -> None:
    index = map_ / "index.md"
    if not index.exists():
        sys.exit(f"Geen index.md in {map_}")
    onderdelen = [(map_ / n) for n in namen]
    for p in onderdelen:
        if not p.exists():
            sys.exit(f"Onderdeel ontbreekt: {p}")
    onbekend = [n for n in nieuwe_pagina if n not in namen]
    if onbekend:
        sys.exit(f"--nieuwe-pagina noemt een onderdeel dat niet in de pdf zit: {', '.join(onbekend)}")

    # index.md: alles vóór de eerste `---` komt voorop (overzicht), de rest (opmaken) komt als laatste.
    index_tekst = index.read_text(encoding="utf-8")
    kop, _, staart = index_tekst.partition("\n---\n")
    delen = [(kop, "deel")]
    for p in onderdelen:
        klasse = "deel nieuwe-pagina" if p.name in nieuwe_pagina else "deel"
        delen.append((p.read_text(encoding="utf-8"), klasse))
    if staart.strip():
        delen.append(("# Opmaken en serveren\n\n" + staart.strip(), "deel slot"))
    body = "\n".join(f'<section class="{k}">{naar_html(d)}</section>' for d, k in delen)

    fonts = (REPO / "overrides" / "assets" / "fonts").as_uri()
    html = f'<!DOCTYPE html><html lang="nl"><head><meta charset="utf-8"><title>{map_.name}</title><style>{CSS.replace("{fonts}", fonts)}{css_kop_voet(koptekst(map_, index_tekst))}</style></head><body>{body}</body></html>'

    uitvoer.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        bron = Path(tmp) / "recept.html"
        bron.write_text(html, encoding="utf-8")
        profiel = Path(tmp) / "profiel"
        cmd = [
            zoek_browser(), "--headless", "--disable-gpu", "--no-pdf-header-footer",
            f"--user-data-dir={profiel}", f"--print-to-pdf={uitvoer.resolve()}", bron.as_uri(),
        ]
        subprocess.run(cmd, check=True, capture_output=True, timeout=120)
    print(f"Geschreven: {uitvoer} ({uitvoer.stat().st_size // 1024} kB)")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("map", type=Path, help="receptmap, of met --alle de sous-chef-map met receptmappen")
    ap.add_argument("uitvoer", type=Path, help="uitvoer.pdf, of met --alle de uitvoermap")
    ap.add_argument("onderdelen", nargs="*", help="onderdeelbestanden in de gewenste volgorde")
    ap.add_argument(
        "--nieuwe-pagina", action="append", default=[], metavar="ONDERDEEL.md",
        help="onderdeelbestand dat op een nieuwe pagina begint (mag vaker)",
    )
    ap.add_argument("--eigen-pagina", action="store_true", help="elk onderdeel begint op een nieuwe pagina")
    ap.add_argument("--alle", action="store_true", help="maak een pdf van elke receptmap in <map>")
    a = ap.parse_args()

    if not a.alle:
        namen = a.onderdelen or volgorde_uit_index(a.map)
        maak_pdf(a.map, a.uitvoer, namen, namen if a.eigen_pagina else a.nieuwe_pagina)
        return

    if a.onderdelen or a.nieuwe_pagina:
        sys.exit("Met --alle kun je geen onderdelen of --nieuwe-pagina opgeven; gebruik --eigen-pagina.")
    mappen = sorted(p for p in a.map.iterdir() if p.is_dir() and (p / "index.md").exists())
    if not mappen:
        sys.exit(f"Geen receptmappen (met index.md) gevonden in {a.map}")
    for m in mappen:
        namen = volgorde_uit_index(m)
        maak_pdf(m, a.uitvoer / f"{m.name}.pdf", namen, namen if a.eigen_pagina else [])
    print(f"Klaar: {len(mappen)} pdf's in {a.uitvoer}")


if __name__ == "__main__":
    main()
