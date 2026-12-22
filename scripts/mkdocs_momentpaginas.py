"""MkDocs-hook: maakt van elk receptonderdeel van de sous-chef een pagina per moment, en zet de pdf's op de site.

Doel: de site toont de recepten per onderdeel én per moment van bereiden. De ingeklapte blokken (`??? note "..."`) in de bestanden van de sous-chef worden bij het bouwen losse pagina's, zoals "Pepersaus: een paar dagen ervoor". Verder krijgen de onderdeelpagina's en de gerechtpagina's links naar die momentpagina's, en komen de pdf's uit docs/recepten als downloads op de site.
Herkomst: nieuw, 2026-12-22, op verzoek van de gebruiker, uitgewerkt volgens het akkoord op het plan in temp/claude-plans/publiceren-recepten-per-moment.md. Staat los van scripts/maak_recept_pdf.py, dat de pdf's maakt.
Soort: module (MkDocs-hook)
Aanroep: via `hooks:` in mkdocs.yml (`- scripts/mkdocs_momentpaginas.py`); wordt uitgevoerd door `python -m mkdocs build --strict` en `python -m mkdocs serve`. Is niet los aan te roepen.
Invoer: de bestanden `sous-chef/<gerecht>/<onderdeel>.md` in docs_dir (met genummerde hoofdstukken en momenten als `??? note "..."`-blokken), en de pdf's `docs/recepten/<gerecht>.pdf` (alleen de pdf's van een map die op de site staat; de oefenversies vallen af omdat hun map met exclude_docs is uitgesloten).
Uitvoer: virtuele pagina's `<onderdeel>--<moment>.md` naast het bronbestand (er komt niets in artefacten/ te staan), en de pdf's op `<jaar>/sous-chef/pdf/<gerecht>.pdf`. Het bestand index.md van een gerecht geeft de momentpagina's met de naam `opmaken--<moment>`.
Afhankelijkheden: Python 3.11+, mkdocs 1.6.
Wijzigt: geen bestanden op schijf. Alleen de gebouwde site (site/) krijgt extra pagina's, en de tekst van de onderdeel- en gerechtpagina's krijgt bij het bouwen een regel of tabel met links (de bronbestanden blijven gelijk).
Levenscyclus: herbruikbaar
Aanroeppunten: mkdocs.yml (hooks), .github/workflows/pages.yml (via mkdocs build)
"""

import re
from pathlib import Path

from mkdocs.config.defaults import MkDocsConfig
from mkdocs.structure.files import File, Files
from mkdocs.structure.pages import Page

MOMENTEN = [
    ("Een paar dagen ervoor", "een-paar-dagen-ervoor"),
    ("De dag ervoor", "de-dag-ervoor"),
    ("Op de dag zelf", "op-de-dag-zelf"),
    ("Vlak voor het eten", "vlak-voor-het-eten"),
]
# Beginnen van een bloktitel (kleine letters, zonder nummer) -> index in MOMENTEN.
HERKENNING = [
    ("een paar dagen ervoor", 0),
    ("de dag ervoor", 1),
    ("op de dag zelf", 2),
    ("in de middag", 2),
    ("op de ochtend", 2),
    ("vlak voor het eten", 3),
    ("op de avond", 3),
]
RECEPT_PAD = re.compile(r"^(?P<voor>(?:.*/)?sous-chef)/(?P<map>[^/]+)/(?P<stem>[^/]+)\.md$")
BLOK_START = re.compile(r'^\?\?\? note "(?P<titel>[^"]+)"\s*$')
LINK_MD = re.compile(r"\]\((?P<pad>[^)#\s]+\.md)(?P<anker>#[^)\s]*)?\)")
REPO = Path(__file__).resolve().parent.parent

# Gevuld in on_files. Sleutel: src_uri van het bronbestand.
ONDERDELEN: dict[str, dict] = {}


def _moment_van(titel: str) -> int:
    schoon = re.sub(r"^\d+\.\s*", "", titel).strip().lower()
    for begin, nummer in HERKENNING:
        if schoon.startswith(begin):
            return nummer
    raise ValueError(
        f'Momentpagina\'s: kan het moment van het blok "{titel}" niet bepalen. '
        f"Pas HERKENNING in scripts/mkdocs_momentpaginas.py aan of de bloktitel."
    )


def _knip_blokken(tekst: str, bron: str) -> list[dict]:
    regels = tekst.splitlines()
    blokken: list[dict] = []
    i = 0
    while i < len(regels):
        m = BLOK_START.match(regels[i])
        if not m:
            i += 1
            continue
        i += 1
        body: list[str] = []
        while i < len(regels) and (regels[i].startswith("    ") or not regels[i].strip()):
            body.append(regels[i][4:] if regels[i].startswith("    ") else "")
            i += 1
        while body and not body[-1].strip():
            body.pop()
        titel = re.sub(r"^\d+\.\s*", "", m["titel"]).strip()
        blokken.append({"titel": titel, "moment": _moment_van(titel), "body": body})
    nummers = [b["moment"] for b in blokken]
    if len(nummers) != len(set(nummers)):
        raise ValueError(f"Momentpagina's: {bron} heeft twee blokken voor hetzelfde moment.")
    return blokken


def _kop(tekst: str) -> str:
    m = re.search(r"^# (.+)$", tekst, re.M)
    naam = m.group(1) if m else "Recept"
    naam = re.sub(r"\s*\{[^}]*\}\s*$", "", naam)
    return re.sub(r"\s*\([^)]*\)\s*$", "", naam).strip()


def _slug(info: dict, moment: int) -> str:
    return f"{info['naam']}--{MOMENTEN[moment][1]}"


def _herschrijf_links(body: str, info: dict, moment: int) -> str:
    """Link naar een ander onderdeel wordt een link naar hetzelfde moment van dat onderdeel, als dat bestaat."""
    map_uri = info["src_uri"].rsplit("/", 1)[0]

    def vervang(m: re.Match) -> str:
        pad = m["pad"]
        if "://" in pad:
            return m[0]
        doel = _normaliseer(f"{map_uri}/{pad}")
        andere = ONDERDELEN.get(doel)
        if not andere or moment not in andere["momenten"]:
            return m[0]
        nieuw = pad[: -len(".md")].rsplit("/", 1)
        stem = "opmaken" if andere["stem"] == "index" else andere["stem"]
        nieuw_pad = (nieuw[0] + "/" if len(nieuw) == 2 else "") + f"{stem}--{MOMENTEN[moment][1]}.md"
        return f"]({nieuw_pad}{m['anker'] or ''})"

    return LINK_MD.sub(vervang, body)


def _normaliseer(uri: str) -> str:
    delen: list[str] = []
    for deel in uri.split("/"):
        if deel == "..":
            delen.pop()
        elif deel not in ("", "."):
            delen.append(deel)
    return "/".join(delen)


def _pagina(info: dict, moment: int) -> str:
    blok = info["momenten"][moment]
    gerecht = info["gerecht"]
    onderdeel = info["titel"]
    vol = f"{info['stem']}.md"
    titel = f"{onderdeel}: {blok['titel'][0].lower()}{blok['titel'][1:]}"
    kruimel = f"[Bereiden](../index.md) › [{gerecht['soort']}: {gerecht['naam']}](index.md)"
    if info["stem"] != "index":
        kruimel += f" › [{onderdeel}]({vol})"
    regels = [
        "---",
        f"title: {_yaml(titel)}",
        "hide:",
        "  - navigation",
        "  - toc",
        "---",
        "",
        f"# {onderdeel}",
        "",
        f"{kruimel}",
        "",
        f"**{blok['titel']}**",
        "",
    ]
    for regel in blok["body"]:
        kop = re.match(r"^###\s+\d+\.\d+\s+(.*)$", regel)
        regels.append(f"## {kop.group(1)}" if kop else regel)
    body = _herschrijf_links("\n".join(regels), info, moment)

    nummers = sorted(info["momenten"])
    positie = nummers.index(moment)
    pijlen = []
    if positie > 0:
        vorig = nummers[positie - 1]
        pijlen.append(f"← Vorig moment: [{MOMENTEN[vorig][0]}]({_slug(info, vorig)}.md)")
    if positie < len(nummers) - 1:
        volgend = nummers[positie + 1]
        pijlen.append(f"Volgend moment: [{MOMENTEN[volgend][0]}]({_slug(info, volgend)}.md) →")
    voet = ["", "---", ""]
    if pijlen:
        voet += [" · ".join(pijlen), ""]
    zelfde = [
        f"[{o['titel']}]({_slug(o, moment)}.md)"
        for o in gerecht["onderdelen"]
        if o is not info and moment in o["momenten"]
    ]
    if zelfde:
        voet += [f"**Ook bij dit moment:** " + " · ".join(zelfde), ""]
    voet += [f"[Het hele recept van {onderdeel.lower() if info['stem'] != 'index' else gerecht['naam']}]({vol})", ""]
    return body + "\n" + "\n".join(voet)


def _yaml(tekst: str) -> str:
    return '"' + tekst.replace("\\", "\\\\").replace('"', '\\"') + '"'


def on_files(files: Files, config: MkDocsConfig) -> Files:
    ONDERDELEN.clear()
    gerechten: dict[str, dict] = {}
    pdf_map = REPO / "docs" / "recepten"

    for f in list(files):
        m = RECEPT_PAD.match(f.src_uri)
        if not m or "--" in m["stem"] or f.inclusion.is_excluded():
            continue
        tekst = f.content_string
        blokken = _knip_blokken(tekst, f.src_uri)
        if not blokken:
            continue
        gerecht = gerechten.setdefault(
            f"{m['voor']}/{m['map']}",
            {"map": m["map"], "voor": m["voor"], "onderdelen": [], "soort": m["map"].split("-")[0].capitalize()},
        )
        info = {
            "src_uri": f.src_uri,
            "stem": m["stem"],
            "naam": "opmaken" if m["stem"] == "index" else m["stem"],
            "titel": "Opmaken en serveren" if m["stem"] == "index" else _kop(tekst),
            "momenten": {b["moment"]: b for b in blokken},
            "gerecht": gerecht,
            "tekst": tekst,
        }
        ONDERDELEN[f.src_uri] = info
        gerecht["onderdelen"].append(info)

    for gerecht in gerechten.values():
        index = ONDERDELEN.get(f"{gerecht['voor']}/{gerecht['map']}/index.md")
        gerecht["naam"] = _kop(index["tekst"]) if index else gerecht["map"]
        volgorde = index["tekst"] if index else ""

        def sorteer(o: dict) -> tuple:
            if o["stem"] == "index":
                return (2, 0, "")
            pos = volgorde.find(f"({o['stem']}.md)")
            return (0, pos, "") if pos >= 0 else (1, 0, o["stem"])

        gerecht["onderdelen"].sort(key=sorteer)

    for info in ONDERDELEN.values():
        map_uri = info["src_uri"].rsplit("/", 1)[0]
        for moment in info["momenten"]:
            files.append(
                File.generated(config, f"{map_uri}/{_slug(info, moment)}.md", content=_pagina(info, moment))
            )

    for gerecht in gerechten.values():
        pdf = pdf_map / f"{gerecht['map']}.pdf"
        if pdf.is_file():
            gerecht["pdf"] = f"{gerecht['voor']}/pdf/{gerecht['map']}.pdf"
            files.append(File.generated(config, gerecht["pdf"], abs_src_path=str(pdf)))
    return files


def on_page_markdown(markdown: str, page: Page, config: MkDocsConfig, files: Files) -> str:
    info = ONDERDELEN.get(page.file.src_uri)
    if not info:
        return markdown
    # De hele-receptpagina's laten we uit de zoekindex: de momentpagina's staan er al in.
    page.meta["search"] = {"exclude": True}
    if info["stem"] != "index":
        links = " · ".join(
            f"[{MOMENTEN[m][0]}]({_slug(info, m)}.md)" for m in sorted(info["momenten"])
        )
        regel = f"\n\n**Per moment:** {links}\n"
        return re.sub(r"^(# .+)$", lambda m: m[1] + regel, markdown, count=1, flags=re.M)

    gerecht = info["gerecht"]
    kop = "| Onderdeel | " + " | ".join(m[0] for m in MOMENTEN) + " |"
    streep = "|---|" + "---|" * len(MOMENTEN)
    rijen = []
    for o in gerecht["onderdelen"]:
        cellen = [
            f"[Bekijk]({_slug(o, m)}.md)" if m in o["momenten"] else "" for m in range(len(MOMENTEN))
        ]
        naam = o["titel"] if o["stem"] == "index" else f"[{o['titel']}]({o['stem']}.md)"
        rijen.append(f"| {naam} | " + " | ".join(cellen) + " |")
    blok = ["", "**Per onderdeel en moment:**", "", kop, streep, *rijen, ""]
    if "pdf" in gerecht:
        blok += [f"Wil je het afdrukken? Download het [hele recept als pdf](../pdf/{gerecht['map']}.pdf).", ""]
    tekst = "\n".join(blok)
    # Zet het blok onderaan de inleiding, vóór de eerste scheidingslijn.
    if re.search(r"^---$", markdown, re.M):
        return re.sub(r"^---$", tekst + "\n---", markdown, count=1, flags=re.M)
    return markdown + "\n" + tekst
