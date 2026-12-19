# Claude Code — KERSTMENU

Dit bestand is het werkruimtebeleid van `kerstmenu`. 

## Begin van elke taak

1. Lees vóór elke taak in deze repository [de werkruimteconstitutie](CONSTITUTION.md).
2. De opdracht van de gebruiker is het mandaat. Is de reikwijdte of de juiste bron onduidelijk, benoem dan precies wat onduidelijk is.

## Bij elke prompt

1. Begin je antwoord met een samenvatting van de vraag of opdracht in één of twee zinnen, zodat de gebruiker ziet hoe je hem hebt begrepen.
2. Geef de chat of sessie een titel die past bij de laatste prompt. Gebruik daarvoor de beschikbare tool (in VS Code: `renameSession`). Kies een korte, beschrijvende Nederlandse titel. Is er geen tool om de titel te wijzigen, meld dat dan één keer.

De Entoli Constitutie geldt niet in deze werkruimte. Lees haar niet vóór een taak en gebruik haar hier niet als bron. Zij en de Canons staan in `entoli-canon`; wijzigingen daaraan gebeuren in die repository.

## Begrippen: menu, menukaart en menubalk

Het woord "menu" heeft hier twee betekenissen. Gebruik daarom steeds deze vaste termen, in documenten, agentdefinities, commitberichten en in je antwoorden:

| Term | Betekent | Waar je het ziet |
|---|---|---|
| **menu** (ook: **kerstmenu**) | De combinatie van gerechten die samen het diner vormen, per gang (voorgerecht, tussengerecht, hoofdgerecht, dessert). Dit is het domeinbegrip. | `artefacten/<jaar>/chef-kok/kerstmenu-*.md`, de `chef-kok`, de wijnen en boodschappen die bij het menu horen |
| **menukaart** | De gastvriendelijke tekst van het menu, zoals de gasten die aan tafel lezen. | `menukaart-*.md`, de `menukaart-schrijver` |
| **menubalk** (of **navigatie**) | De bladwijzers of links waarmee je op de site van pagina naar pagina gaat. Dit is een onderdeel van de site, geen gerecht. | `nav` in `mkdocs.yml`, `overrides/main.html`, de klassen `km-menu*` in `overrides/stylesheets/site.css` |

Deze begrippen staan ook in de constitutie (artikel 3, lid 6). Is er verschil, dan meld je dat aan de gebruiker.

Regels:

- Schrijf "menu" zonder voorvoegsel alleen voor de combinatie van gerechten. Bedoel je de site, schrijf dan "menubalk" of "navigatie", nooit alleen "menu".
- Is niet duidelijk welke van de twee de gebruiker bedoelt, benoem dan precies de twijfel en vraag het. Ga niet gokken.
- De CSS-klassen `km-menu*` en het label `aria-label="Menu"` zijn code-identifiers en blijven zoals ze zijn. In de uitleg ervan heet het onderdeel menubalk.
- Een pagina in de menubalk mag "Menu" heten, als zij het menu (de gerechten) toont. Dat is dan een paginatitel en geen onderdeel van de menubalk zelf.

## Werkmateriaal

Zet werkmateriaal, waaronder eenmalige en tijdelijke scripts, in `temp/` (niet in git). Materiaal in `temp/` heeft geen gezag.

## Nieuwe scripts

**Bindend voor alle scripts:** volg bij het schrijven of wijzigen van een script de instructies van [`script-schrijver`](.claude/agents/script-schrijver.md), ook voor tijdelijke hulpscripts, eenmalige controles en migraties.

Leg in de docstring of commentaarheader van elk nieuw script deze velden vast, met deze namen en in deze volgorde (een korte `<script>.meta.md` ernaast als het formaat geen commentaar kent): `Doel`, `Herkomst`, `Soort` (CLI, module of task), `Aanroep`, `Invoer`, `Uitvoer`, `Afhankelijkheden`, `Wijzigt` (bestanden of gegevens die het script kan wijzigen), `Levenscyclus` (herbruikbaar, eenmalig-lokaal of tijdelijk), `Opruimen na` (alleen tijdelijke scripts), `Aanroeppunten` (bekende aanroeppunten, zodra die bestaan). Een herbruikbaar script komt ook in het scriptregister `docs/registers/scripts.register.html`. Alleen `register-beheerder` vult `laatst aantoonbaar uitgevoerd` in, op basis van bestaand uitvoerbewijs.

Python: er is geen `.venv`; draai scripts met `python` (3.11 of hoger, met PyYAML en jsonschema).

## Instellingen voor de gedeelde agents

De agents in `.claude/agents/` staan via `~/.claude/agents/` ook in andere repositories ter beschikking. Ze lezen hun instellingen uit de `CLAUDE.md` van de repository waarin ze werken, onder deze vaste labels. Ontbreekt een label, dan gelden de waarden hieronder als standaard.

- Script register: `docs/registers/scripts.register.html`
- Agent register: `docs/registers/agents.register.html`
- Agent template: `templates/claude-agent.template.md`
- Tooling workspace: `.` (deze repository)
- Script metadata fields: zie "Nieuwe scripts".
- Kookgerei: `kookgerei/kookgerei.md` (de apparaten en het gereedschap waarmee `chef-kok` en `sous-chef` rekening houden). Bestaat het bestand niet, dan gaan ze uit van een gewone keuken en melden ze dat.

## Agentdefinities

Agents hebben een Nederlandse naam. Maak een nieuwe definitie vanuit `templates/claude-agent.template.md`.

## Oplevering

Meld de wijzigingen, de uitgevoerde controles en de open punten. Spreek de gebruiker aan in zijn of haar taal; gebruik in het Nederlands `je` en `jij`.
