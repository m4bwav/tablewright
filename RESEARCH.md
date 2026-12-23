# Research

Related: [CHANGELOG.md](CHANGELOG.md), [LEARNINGS.md](LEARNINGS.md), [TESTS.md](TESTS.md).

## Search plan

Four tracks; every refresh runs at least one query on each, limited to the time since the last check (`<year>` is the current one).

Subject (rules and errata):

- Pathfinder and Starfinder: `https://paizo.com/pathfinder/faq` and the encounter pages of `https://2e.aonprd.com/`
- D&D: the System Reference Document at `https://www.dndbeyond.com/srd`; `D&D 2024 errata encounter building <year>`

Tooling (calculators, table software, servers):

- `https://foundryvtt.com/releases/`; `https://registry.modelcontextprotocol.io/v0/servers?search=pathfinder` (and `search=dnd`)
- `path:SKILL.md "initiative"` and `path:SKILL.md dungeon master` on GitHub code search

Practice (people who run games):

- `encounter too easy OR too hard 2024 rules game master <year>`; `running combat faster at the table <year>`

Testing (is a number right):

- `tt.py encounter` against each worked example in the rules it cites; `D&D encounter difficulty simulation <year>`

## 2026-11-25: first pass
- PF2e and SF2e encounter budgets (40/60/80/120/160 for four, adjust 10/20/20/30/40 per player) and creature XP by level difference: Archives of Nethys encounter design pages. Checked.
- D&D 2024 XP budget per character (Low, Moderate, High, levels 1 to 20), no group multiplier: 2024 Basic Rules and SRD 5.2. Checked.
- Licences (checked 2026-11-25): PF2e and SF2e encounter budgets come from Pathfinder GM Core p. 75 and Starfinder GM Core (not Player Core), released under the ORC License (https://paizo.com/orclicense; text https://azoralaw.com/wp-content/uploads/2023/09/ORC-License.FINAL_.pdf), which needs an attribution notice naming the Licensed Material. Current D&D SRD is 5.2.1 (2025-05-01), CC-BY-4.0, with a set attribution statement (https://www.dndbeyond.com/srd); its Combat Encounters section has the XP Budget per Character table. Archives of Nethys and Demiurge data are linked, never bundled. tablewright bundles numbers only.
- Prior art: encounter calculators (pf2calc, monsterbrew, dungeonledger); MCP servers pf2e-mcp, mcp-rpg-tool, a PF1e server, dice servers. None joins sheets, encounters and minis.
- Local: a Starfinder project's sf2e-character (Node rules engine, document set, ComfyUI pictures) and sf2e-miniature (Hunyuan3D mesh, 32 mm pawn, continuity checks). Starfinder-only; routed to, not copied.
