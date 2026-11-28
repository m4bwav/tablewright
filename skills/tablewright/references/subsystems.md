# Subsystems, high-level foes and dungeon checks (0.44.0)

Loaded on demand from SKILL.md. Inputs are JSON unless noted. Degrees of success are `cs`, `s`, `f`, `cf`.

## Starfinder 2e subsystems (numbers: Starfinder 2e GM Core, Paizo, ORC License)
- `tt.py vp --duration quick|long|session|sideline|forefront [--mode accumulate|diminish] [--end N] [--name hull] [--rolls cs,s,f]`: suggested end point and thresholds, then a running tally (cs +2, s +1, f 0, cf -1; diminish counts down from the end).
- `tt.py influence npc.json [--rolls influence:s,discover:cf]`: card {`name`, `perception`, `will`, `discovery` {skill: dc}, `skills` {skill: dc} lowest first, `thresholds` [{`points`, `concession`}], `resistances`, `weaknesses`, `rounds`, `phases`}. A crit-failed Discover prints FALSE INFO.
- `tt.py research lib.json [--rolls archive:s,vault:cs]`: {`topic`, `thresholds` [{`rp`, `reveal`, `backstory`}], `locations` [{`name`, `max_rp`, `checks` [{`skill`, `dc`}]}], `clock` or `rival`, `events` [{`at`, `text`}]}. Errors when caps sum below the top threshold; warns on no low-DC entry, backstory in high tiers, no clock or rival. Each roll is one time unit.
- `tt.py infiltration plan.json [--round s,f --round cf]`: {`objectives` [{`name`, `needed`, `obstacles` [{`name`, `points`}]}], `awareness`}. +1 a round, +1 per f, +2 per cf; every 5 raise DCs or add a complication; fails at twice the points needed. Warns when obstacles offered do not exceed those needed.
- `tt.py infiltration plan.json --prep`: `prep` {`days_cap`, `activities_cap`, `days` [{`activity`, `result`}]}: edge per day (cs 2, else 1; f is secretly a dud, cf secretly poisoned), awareness thresholds every 5, one sooner per 3 edge (our scaling).
- `tt.py starship scene.json [--party-level N]`: {`roles` (4+), `victory`, `ending`, `threats` [{`name`, `routine`}], `level`, `party_level`}; scene XP by offset -4..+4: 10, 15, 20, 30, 40, 60, 80, 100, 120.
- `tt.py subsystem --party party.json --skills diplomacy,society [--checks ana:diplomacy,bo:society]`: every PC has a listed skill; back-to-back repeats warn.

## High-level campaigns (ideas from DM's Option: High-Level Campaigns; numbers ours)
- `tt.py defeat --motive coerced|compelled|home|loot|pride [--mercy-rep low|mid|high] --seed N`: surrender, feigned surrender, flee, reversal or fight on.
- `tt.py foeprep foe.json`: `weaknesses` [{`what`, `shield`, `why`}], `strengths` [{`what`, `use`, `why`}].
- `adventure a.json --kinds [--level N]`: `scenes` [{`kind`, `hinders`}] over combat, deception, delay, dilemma, event, guardian, interaction, obstacle, puzzle, skirmish, surprise, trap.
- `tt.py threats plan.json`: `threats` [{`name`, `source`}] from 2+ sources, a `partial_failure`.
- `villain v.md --proxies`: each `## Name` needs `proxy:` or `remote:`, `target:`, `diversion:`, `edge:`.
- `tt.py worldhop w.json`: `time`, `magic`, `technology`, `ecology` rated against home, `quirk`, `powers_changed`.

## Dungeon checks (ideas from Dungeonscape; numbers ours)
- `fightcard f.json --template`: `fights` [{`name`, `template` {`focus`, `entry_side`, `start_spots`, `supports` [{`role`, `counters`}]}, `keyed_to_pcs`, `scouted`}].
- `rooms r.json --showcase`: rooms with `features`, `terrain`, `fights` [{`name`, `threat`, `climax`}].
- `site s.json --signs`: `factions` [{`name`, `rooms`, `signs` [{`where`, `what`}]}].
- `npcs --cast [--roll 2] --seed N`, or `npcs cast.json --cast` with `cast` [{`name`, `hostile`, `if_never`}].
- `prep card.json --secret`: `pcs` [{`name`, `ac`, `fort`, `ref`, `will`, `perception`, `search`}], `traps` [{`name`, `dc`, `reason`}]; prints the party take-10 search.
