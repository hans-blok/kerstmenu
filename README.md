# Kerstmenu-2025

Document repository workspace: kerstmenu-2025

## Structuur

```
kerstmenu-2025/
├── docs/                    # Documentatie, inclusief recepten
│   └── menu/                # Alle recepten voor het kerstmenu
├── governance/              # Governance documenten
│   ├── gedragscode.md
│   ├── workspace-standaard.md
│   ├── agent-standaard.md
│   ├── beleid.md           # Workspace-specifiek beleid
│   └── rolbeschrijvingen/  # Agent rolbeschrijvingen
├── templates/               # Templates
├── scripts/                 # Scripts en runners
├── .claude/
│   └── agents/             # Claude Code-agents
└── temp/                    # Tijdelijke context (niet in git)
```

## Agents

De agents zijn Claude Code-agents in `.claude/agents/`. Elke agent schrijft zijn resultaten in `artefacten/<jaar>/<rol>/`, het jaar van het kerstfeest en de map van zijn rol (`chef-kok`, `sous-chef`, `inkoper` of `dranken`).

- [`chef-kok`](.claude/agents/chef-kok.md) – ontwerpt het menu en de gerechten (idee, componenten, standaardtechniek).
- [`sous-chef`](.claude/agents/sous-chef.md) – werkt een ontwerp uit tot een recept met hoeveelheden en stappen.
- [`inkoop-planner`](.claude/agents/inkoop-planner.md) – maakt boodschappenlijsten (vooraf en vers) uit de recepten.
- [`wine-pairing-curator`](.claude/agents/wine-pairing-curator.md) – geeft wijnadvies per gang.
- [`menukaart-schrijver`](.claude/agents/menukaart-schrijver.md) – schrijft de menukaart voor de gasten.

Nieuwe agents maak of wijzig je met de gedeelde agent `agent-smid`.

## Menu en Recepten

De uitgewerkte recepten van de sous-chef zijn te vinden in:

- [docs/resultaten/sous-chef/voorgerecht-spitskool-3-pers.md](docs/resultaten/sous-chef/voorgerecht-spitskool-3-pers.md) – voorgerecht: wasabi-spitskool voor 3 personen
- [docs/resultaten/sous-chef/hoofdgerecht-mahshi.md](docs/resultaten/sous-chef/hoofdgerecht-mahshi.md) – hoofdgerecht: mahshi met saffraanrijst (voor 6 personen)
- [docs/resultaten/sous-chef/dessert-pistache-framboos.md](docs/resultaten/sous-chef/dessert-pistache-framboos.md) – dessert: pistache–frambozen roomtaart

## Nieuwe Agent Toevoegen

Vraag in Claude Code aan de agent `agent-smid` om een agent te maken of aan te passen, bijvoorbeeld:
"maak een agent die de tafelschikking voorbereidt". De agent-smid schrijft de definitie in
`.claude/agents/<naam>.md` volgens het agenttemplate en zet de agent in de lijst hierboven.

## Governance

Deze workspace volgt de governance standaarden uit Genesis:
- **Gedragscode**: B1 Nederlands, fatsoenlijk, testbaar
- **Workspace-standaard**: Folders, naamgeving, markdown
- **Agent-standaard**: 3 componenten (rolbeschrijving, prompt, runner)

Zie `governance/beleid.md` voor workspace-specifiek beleid en scope.

---

**Versie**: 1.0  
**Aangemaakt**: 10 January 2026  
**Geïnitialiseerd met**: Genesis init-workspace.py
