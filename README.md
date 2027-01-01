# tablewright

![tablewright banner](.github/images/banner.jpg)

Tabletop RPG table work, as an agent plugin, for Pathfinder 2e, Starfinder 2e and D&D 5e (2024). It checks a planned fight against the encounter budget, runs initiative and hit points at the table, turns a character into a one-page sheet, looks over what a game master prepares, and routes character builds, battle maps and printable miniatures to the tools that make them.

## What it does

- **Encounters**: `tt.py encounter --system pf2e --party 4 --level 3 --foe 5 --foe 2` gives total XP, the threat band and what the next band needs. `tt.py budget --system 5e --party 4 --level 5 --threat high` gives the XP to spend and sample foe counts.
- **Tracker**: `tt.py tracker init "Hero:17:20" "Goblin:12:6"`, then `next`, `hit`, `heal`, `cond`, `add`, `show`. Downed combatants are skipped.
- **Sheets**: `tt.py check char.json` and `tt.py sheet char.json --out sheet.md` from a simple common character schema.
- **Foes**: `tt.py tactics foes.json` reads 5e stat blocks and says how each foe opens, whom it attacks and when it leaves. `tt.py mob` and `tt.py morale` run a crowd as one.
- **Checks for everything you prepare**: you write a short card, and the command says what is missing. `tt.py prep session.md` finds a session with two leads instead of three, `tt.py rooms --keys rooms.json` a door whose key is behind it, `tt.py mystery case.json` a mystery that stalls on one missed roll. `error:` lines exit 1; `warn:` lines are for you to judge.
- **Answers without preparation**: `tt.py odds "Is the duke home?" --likely`, `tt.py reaction --approach friendly`, `tt.py building --district docks`, `tt.py weather --days 7`.

There are 177 commands. The wiki has them by what you want to do, with examples:

| You want to | Commands, for example |
|---|---|
| [prepare a session](https://github.com/m4bwav/tablewright/wiki/Prepare-A-Session) | `prep`, `threads`, `table`, `cadence`, `safety`, `session-log` |
| [plan and run fights](https://github.com/m4bwav/tablewright/wiki/Fights) | `encounter`, `budget`, `resize`, `tactics`, `mob`, `morale` |
| [keep the table moving](https://github.com/m4bwav/tablewright/wiki/At-The-Table) | `tracker`, `groupcheck`, `odds`, `improvise`, `combat-log` |
| [write clues and talks](https://github.com/m4bwav/tablewright/wiki/Clues-And-Talk) | `mystery`, `rumors`, `negotiate`, `favor`, `trial` |
| [build adventures and dungeons](https://github.com/m4bwav/tablewright/wiki/Adventures-And-Dungeons) | `rooms`, `trap`, `puzzle`, `chase`, `fiveroom`, `deckcrawl` |
| [plan a campaign](https://github.com/m4bwav/tablewright/wiki/Campaigns-And-Stories) | `campaign`, `villain`, `twist`, `hooks`, `calendar` |
| [look after characters](https://github.com/m4bwav/tablewright/wiki/Characters-And-Rewards) | `check`, `sheet`, `party`, `xp`, `downtime`, `npcs` |
| [hand out loot, trade and craft](https://github.com/m4bwav/tablewright/wiki/Loot-Prices-And-Crafting) | `loot`, `hoard`, `market`, `haggle`, `craft`, `poison` |
| [travel](https://github.com/m4bwav/tablewright/wiki/Travel-And-Wilds) | `travel`, `weather`, `wander`, `rest`, `survey` |
| [fill towns and realms](https://github.com/m4bwav/tablewright/wiki/Towns-And-Realms) | `settlement`, `tavern`, `street`, `heat`, `realm`, `pantheon` |
| [fight a war](https://github.com/m4bwav/tablewright/wiki/War) | `battle`, `march`, `supply`, `siege` |
| [use Starfinder 2e subsystems](https://github.com/m4bwav/tablewright/wiki/Starfinder-Subsystems) | `vp`, `influence`, `research`, `infiltration`, `starship` |

`tt.py about` lists all commands by task, and `tt.py about NAME` prints what one of them reads.

Licences: tablewright ships numbers only: PF2e and SF2e encounter tables from Pathfinder GM Core and Starfinder GM Core (subsystem numbers from Starfinder 2e GM Core, Paizo) under the [ORC License](https://paizo.com/orclicense), D&D 2024 tables from [SRD 5.2.1](https://www.dndbeyond.com/srd) under CC-BY-4.0, with the required attribution in `tt.py licence` (checked 2026-11-25).

Your characters and campaign notes live in `TABLEWRIGHT_HOME` (default `~/.tablewright`), outside the plugin. Needs only [Python 3.9+](https://github.com/m4bwav/tablewright/wiki/Install-Python).

## Install

New to this? Start with [Getting started](https://github.com/m4bwav/tablewright/wiki/Getting-Started): it walks through installing Python and the plugin, step by step per OS.

```
/plugin marketplace add m4bwav/tablewright
/plugin install tablewright
```

Google Antigravity: `agy plugin install https://github.com/m4bwav/tablewright`.

## Develop

`python -m pytest -q`. Rules: [AGENTS.md](AGENTS.md).

## Licence

MIT for the code. Rules tables: see `tt.py licence`.
