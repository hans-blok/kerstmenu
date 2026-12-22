"""Kopieert de recept-pdf's uit docs/recepten naar een andere map, standaard c:\\.

Doel: de pdf's van de recepten voor zes personen (de pdf's op de pagina "Pdf's" van de site) met één opdracht in c:\\ zetten, om af te drukken of mee te nemen. Een webpagina kan dat niet zelf bepalen, de browser kiest de downloadmap.
Herkomst: nieuw, 2026-12-22, op verzoek van de gebruiker, naar aanleiding van de pagina artefacten/2026/pdfs.md.
Soort: CLI
Aanroep: python scripts/kopieer_pdfs.py [doelmap] [--patroon PATROON] [--bron BRONMAP] [--droog]
    Zonder argumenten: kopieert docs/recepten/*-6-pers.pdf naar C:\\. Met --patroon "*.pdf" neem je ook de oefenversies mee. Met --droog laat het script alleen zien wat het zou kopiëren.
    Voorbeeld: python scripts/kopieer_pdfs.py C:\\recepten
Invoer: de pdf's in docs/recepten (of de map van --bron) die bij het patroon passen (standaard *-6-pers.pdf).
Uitvoer: kopieën met dezelfde bestandsnaam in de doelmap (die wordt zo nodig aangemaakt); een regel per bestand en een samenvatting.
Afhankelijkheden: Python 3.11+ (alleen de standaardbibliotheek).
Wijzigt: alleen de doelmap: bestaande bestanden met dezelfde naam worden overschreven. De bronbestanden blijven ongemoeid.
Levenscyclus: herbruikbaar
Aanroeppunten: geen bekend (handmatig aanroepen).
"""

import argparse
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def main() -> int:
    ouder = argparse.ArgumentParser(description="Kopieert recept-pdf's naar een andere map.")
    ouder.add_argument("doelmap", nargs="?", default="C:\\", help="map waarin de pdf's komen (standaard C:\\)")
    ouder.add_argument("--patroon", default="*-6-pers.pdf", help='bestandspatroon (standaard "*-6-pers.pdf")')
    ouder.add_argument("--bron", default=str(REPO / "docs" / "recepten"), help="map met de pdf's (standaard docs/recepten)")
    ouder.add_argument("--droog", action="store_true", help="alleen tonen wat er gekopieerd wordt")
    args = ouder.parse_args()

    bron = Path(args.bron)
    doel = Path(args.doelmap)
    if not bron.is_dir():
        print(f"Bronmap bestaat niet: {bron}", file=sys.stderr)
        return 1
    bestanden = sorted(bron.glob(args.patroon))
    if not bestanden:
        print(f"Geen pdf's gevonden in {bron} met patroon {args.patroon}", file=sys.stderr)
        return 1

    if not args.droog:
        doel.mkdir(parents=True, exist_ok=True)
    for pdf in bestanden:
        print(f"{'Zou kopiëren' if args.droog else 'Kopieer'}: {pdf.name} -> {doel / pdf.name}")
        if not args.droog:
            shutil.copy2(pdf, doel / pdf.name)
    print(f"{len(bestanden)} bestand(en) {'gevonden' if args.droog else 'gekopieerd'}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
