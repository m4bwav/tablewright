# Changelog

Related: [RESEARCH.md](RESEARCH.md), [LEARNINGS.md](LEARNINGS.md).

## 0.48.1 (2026-12-23)
- `rooms --keys` (also `--pieces`, `--routes`, `--schedule`, `--muffle`, `--teleport`, `--hooks`, `--shift`) no longer reports every missing timer, threat, treat, stake and wonder when no room has any of them. A file made for the key check alone always failed, with 15 lines about pacing around the two that mattered; now it passes when its keys are fine. Why: a test run had to tell the reader which lines to ignore.
- 3 new tests.

## 0.48.0 (2026-12-22)
- SKILL.md went from 58 KB to 8 KB. It names all commands in one table by task; what each one reads moved, unchanged, to [references/commands.md](skills/tablewright/references/commands.md), one section per command instead of one paragraph per release. Why: the file is loaded on every use (about 15,000 tokens), and Codex reads only about 10,000 tokens of a file, so it never saw the last third.
- `tt.py about NAME [NAME...]`: a new command that prints the notes of the named commands only; without a name the list by task. A wrong name gets the closest ones.
- `tt.py --help` is 13 KB, was 23 KB: the commands were listed twice. `encounter` and `budget` have a line, and the line of `cadence` no longer prints a Python dict (a bare percent sign).
- Notes for `riot`, `spree` and the nine modes of 0.46.0, which SKILL.md only named.
- Tests: every command has a help line, notes and one place in the table; SKILL.md stays under 12,000 bytes; links in the notes exist.

## 0.47.0 (2026-12-20)
- `tactics FILE.json [--json]`: a new command; a 5e tactics card per foe from ability scores, HP, AC, speeds, skills and flags: role (brute, shock attacker, sniper, skirmisher, artillery caster, support caster, parley-first, avoider), planning level from Int, target rule from Wis, opening move (ambush, hit and run, pack), retreat point (cautious 30% HP lost, aggressive 60%, fanatic or mindless never, shock attacker after 3 rounds without a kill) and retreat style (Dash, Dodge, another movement mode, Disengage). A typed `role` that disagrees with the scores warns. Why: foe roles were typed by hand and nothing set when a foe runs. Thresholds labelled book rule, unverified. Method from Keith Ammann, The Monsters Know What They're Doing (chapter "Why These Tactics?") and MOAR! (chapter "How to Analyze a Stat Block"); words and code ours.
- `references/encounters.md`: a "Read the stat block" checklist, routed from SKILL.md. Same source.
- 5 new tests.

## 0.46.0 (2026-11-28)
- `rumors --pacts N`: unconfirmed alliance and pact rumours between factions as hooks. Idea inspired by the Guide to the World of Greyhawk; lists ours.
- `calendar --reckonings`: older calendar reckonings with offsets and a dated clue that needs converting. Idea inspired by the Guide to the World of Greyhawk.
- `talk --address`: a forms-of-address ladder by rank; too low costs rapport, too high reads as flattery. Idea inspired by the Guide to the World of Greyhawk.
- `citychange --festival`, `citychange --yearly`: festival cards and a yearly regional event draw. Ideas inspired by JG157 and the World Builder's Guidebook.
- `upkeep --tithe`: a yearly tithe convoy as an escort job card. Idea inspired by the World Builder's Guidebook.
- `item --look`: an unknown item's look, limit and use hint. Idea inspired by DM's Option: High-Level Campaigns.
- `lore --seeds saga|myth`: heroic saga or divine myth quest seeds. Idea inspired by the World Tamer's Handbook.
- `twist --briefing`: the mission briefing is wrong. Idea inspired by Starfinder 2e GM Core.
- `settlement --law [--power --code-age --enforce --honest --blind 0-4] [--outlawry]`, `riot`, `spree`: justice fairness with carry and spell levels, riots as component mobs, crime sprees with root cause and patch. Ideas inspired by Cityscape (3.5e); axes, numbers and words ours.
- Already present, skipped: sandbox starting-kit lint (0.41.0), `contest --preset joust|archery`. 3 new tests.

## 0.45.0 (2026-11-28)
- `approach --start world|history|society|site|character|situation`, `premise --clash 2|3`, `pantheon [--deities N]`: new commands and a flag; build order with skippable steps, mixed world hooks, a seeded pantheon. Ideas inspired by the World Builder's Guidebook; lists ours.
- `survey --hex H --care fast|normal|careful [--repeat N]`, `colony --turn FILE` and `colony --unrest [LEVEL]`, `uplift --teams N [--tour]`: new commands; a GM truth with a possibly wrong player report, a monthly sector turn with an unrest ladder, field teams per site. Ideas inspired by the World Tamer's Handbook; numbers ours.
- `loot --compose GP [--magic-first a,b] [--tolerance P]`, `loot FILE --lint`, `loot FILE --fit lair`, `hooks --from-loot FILE`: hoard budget bundles, hoard entry lint, lair states with a coin swap, provenance hooks. Ideas inspired by The Mother of All Treasure Tables; tiers and lists ours.
- `deckcrawl --seed N [--rooms N]`, `deckcrawl --stack plan.json`, `objective FILE --fallback`: a GM-less match-or-retry crawl over three tiered decks, pre-stacked decks, a single-goal warning. Ideas inspired by the Cardmaster Adventure Design Deck.
- Inputs in `references/worlds-loot.md`. 4 new tests.

## 0.44.0 (2026-11-28)
- `vp --duration quick|long|session|sideline|forefront [--mode accumulate|diminish] [--rolls ...]`: a new command; end point and thresholds by duration, then a degree-of-success tally on a named track. Numbers from Starfinder 2e GM Core, Paizo, ORC License.
- `influence FILE [--rolls ...]`: a new command; lints an influence NPC card and runs Influence and Discover rounds, a crit-failed Discover flagged as false info. From Starfinder 2e GM Core (ORC).
- `research FILE [--rolls ...]`: a new command; location caps against the top threshold, a low-DC way in, backstory in low tiers, a clock or rival; tracks RP and timed events. From Starfinder 2e GM Core (ORC).
- `infiltration FILE [--round ...] [--prep]`: a new command; awareness track (DC bump or complication every 5, failure at twice the points needed) and a heist prep ledger with secretly dud or poisoned edge. From Starfinder 2e GM Core (ORC); the edge-to-threshold scaling is ours.
- `starship FILE`: a new command; cinematic starship scene card and scene XP by level offset. From Starfinder 2e GM Core (ORC).
- `subsystem --party P --skills ...`: a new command; every PC has a listed skill, back-to-back repeat checks warn. Idea inspired by Starfinder 2e GM Core.
- `defeat --motive ... [--mercy-rep ...]`, `foeprep FILE`, `threats FILE`, `worldhop FILE`: new commands; `adventure --kinds [--level N]` and `villain --proxies`. Ideas inspired by DM's Option: High-Level Campaigns; weights and words ours.
- `fightcard --template`, `rooms --showcase`, `site --signs`, `npcs --cast [--roll N]`, `prep --secret`: dungeon checks. Ideas inspired by Dungeonscape; tables and words ours.
- Command inputs in `references/subsystems.md`. 19 new tests.

## 0.43.0 (2026-11-27)
- `adventure --false-patron`: lints a patron secretly behind the problem: real motive, what they know, a betrayal trigger and an escape route (errors), go-betweens and a tell (warnings). Idea inspired by Greyhawk Adventures.
- `site --bluffs N [--guardian G]`: N layered deterrents, all fake but one real guard hidden among them, then a guardian layer that breaks after a third of it falls. Idea inspired by Greyhawk Adventures.
- `npcs --whereabouts morning|day|evening|night`: where a key NPC is by time of day (home, out, disguised in the crowd), with a d100 roll; the card is now optional with this flag. Idea inspired by Greyhawk Adventures.
- `venues --den [--cap N]`: a gambling den night: crowd size, the house's nightly payout cap, three simple dice games and two floor encounters in no fixed order; `--population` is no longer required with it. Idea inspired by Greyhawk Adventures.
- `odds --shown safe|risky|deadly`: pairs the true chance with the level the GM describes; warns when the shown level is safer than the real odds. Idea inspired by Greyhawk Adventures.
- `travel --carry [--hex-miles 6]`: day-by-day hexes with the part-hex carried over, and a push-on note when the goal sits in the current hex. Idea inspired by the Forgotten Realms Campaign Set.
- `travel --transition FROM-TO [--left M]`: rest-of-day miles x0.5 into harder terrain (x0.25 at four times as hard), x1.5 out of it (x2). Idea inspired by the Forgotten Realms Campaign Set.
- `wander --per-hex --status civilized|border|wild` (or `--city-miles`, `--town-miles`): one check per hex entered, 1 in 12, 8 or 6; civilized within 18 miles of a city or 6 of a town, border to double that; `--mixed` picks the harder terrain's table. Idea inspired by the Forgotten Realms Campaign Set.
- `wander --build dX+dY`: a bell-shaped table from two different dice summed, each total's chance and band; a common slot may hold two rares. Idea inspired by the Forgotten Realms Campaign Set.
- `rumors --calendar FILE`: news month by month with its lag, updates to earlier items, dead-end marks and items cancelled by PC action; hearing news before it happens or updating a later item fails. Idea inspired by the Forgotten Realms Campaign Set.
- All merged into existing commands. All tables, numbers and words are ours. 10 new tests.

## 0.42.0 (2026-11-27)
- `reaction --asked N --best-case L --worst-case L`: asking the same NPC again costs -1 per earlier ask, -2 each from the third; a per-NPC ceiling and floor clamp the band. Idea inspired by GURPS 4e Campaigns.
- `odds "Q" --likely|--even|--unlikely`: a new command; a yes/no oracle for facts the GM has not decided, d100 against 75, 50 or 25, with "and" or "but" near the edges. Kept apart from `improvise --gut`, which sets a DC, not a fact. Idea inspired by GURPS 4e Campaigns.
- `trap --rooms N`: warns when traps pass about 1 in 4 rooms. Idea inspired by GURPS 4e Campaigns.
- `rooms --surrender`: an occupied room wants `schedule` and `surrender` or `flee`. Idea inspired by GURPS 4e Campaigns.
- `cuts FILE`: a new command; a split-party cut plan ({pcs, knowledge_rule, cuts: [{group, tag, ends}]}): untagged cuts, a PC off stage past `--max-off` cuts, all cliffhangers, no knowledge rule. Idea inspired by DMGR5 Creative Campaigning.
- `contest --a N --b N [--preset joust|archery]`: a new command; rounds of die plus bonus, a joust unhorses on a margin of 10, archery totals three ends; the loser becomes a hook. Idea inspired by DMGR5 Creative Campaigning (presets from DMGR2 Castle Guide).
- `rumors --retold N [--event TEXT --size N]`: a true event's scale grows by half each retelling and each teller adds a bias. Idea inspired by DMGR1 Campaign Sourcebook and Catacomb Guide.
- `tpk --reprieve`: a cheat-death return paired with its price. Idea inspired by DMGR1 Campaign Sourcebook and Catacomb Guide.
- `attendance --leaves [--combat]`: a player leaving mid-session: ranked options and warnings; `--present` is no longer required with it. Idea inspired by DMGR1 Campaign Sourcebook and Catacomb Guide.
- `rooms --readaloud`: lints `read_aloud` for exact feet and words that tell players what they think. Idea inspired by DMGR1 Campaign Sourcebook and Catacomb Guide.
- `war FILE [--peace --weeks N]`: a new command; a war plan needs cause, goals and stop; a weekly sue-for-peace roll that rises with time, goals met and losses. Idea inspired by DMGR2 Castle Guide.
- `siege --phases`: assault waves from `assault` {attackers, defenders, waves, walls}: losses, morale shifts, and the walls fall, the defenders surrender or the assault is called off. Idea inspired by DMGR2 Castle Guide.
- `morale --recover N [--day D]`: a morale penalty comes back a point a day; prints the day back to base. Idea inspired by DMGR2 Castle Guide.
- `calendar --holidays [--months N]`: about one holiday every two months, weighted religious, farming, political, private. Idea inspired by DMGR2 Castle Guide.
- `villain --org`, `--interview`, `--key`: organisation cards (delivers, resources, hierarchy or network, edge, change, conformity, 3+ audiences, procedures for a hierarchy, a committee of N takes Nd6 days); villain interview fields with one twist, one excess and a weakness traced `from:` a low score; the key that beats the weakness is not kept in the lair. Idea inspired by DMGR6 Complete Book of Villains.
- `adventure --matrix linear|space|time|power`: time events need a date, space events a place, power wants a villain scene in the first third; an event with 3+ readings warns. Idea inspired by DMGR6 Complete Book of Villains.
- `campaign --epic`: epic PCs with a borrowed identity and cover risk, observer or controller jobs, a hidden superior on the first job, a ranked goal ladder, a named judge. Idea inspired by the DM's Guide to Immortals.
- Nothing was already built; all merged into existing commands except `odds`, `cuts`, `contest` and `war`. All tables, numbers and words are ours. 17 new tests.

## 0.41.0 (2026-11-27)
- `trial --crime minor|serious|grave --advocate N --witnesses N --against N --evidence none|weak|strong --rank-gap N --rank R [--purse P --wage W]`: a new command; an opposed 2d6 court roll, days held before trial (halved when the accused outranks the accuser), a fine scaled by rank with a month to pay, then the sentence or debt servitude for what stays unpaid. Idea inspired by Lankhmar, City of Adventure.
- `blaze FILE --start B [--brigade N] [--hours H]`: a new command; fire spreads hour by hour over a building adjacency list, oil-stored buildings catch more easily, every two bucket crews cut the spread target, buildings gut after 3 hours. Idea inspired by Lankhmar, City of Adventure.
- `haggle --base N [--foreign --wealthy --vital --unaware] [--stalls N] [--offer X]`: a new command; a hidden vendor floor (d6, 70% to 95% of base) raised by each modifier; shopping a district is one best-of roll over the stalls. `negotiate` (attitude), `sell` (selling loot) and `vendors` (tier reach) do not set a floor, so this is new. Idea inspired by Lankhmar, City of Adventure.
- `negotiate --ask --wealth W --danger 0-3 --exposure 0-3 --urgency 0-3 [--rival BID] [--bribe X]`: the bribe price, merged into `negotiate` next to the 0.38.0 `--bribe` offer bands so one NPC wealth anchor drives both; a rival bid turns it into an auction; an offer at the price closes the deal, below it falls back to the offer bands. Idea inspired by Lankhmar, City of Adventure.
- `populate --hexes N [--seed S]` and `populate --migrate --season S [--cleared 3,5]`: a new command; d6 lairs per hex, half at home, splinter groups, rival kinds in neighbouring hexes clash as pre-play history; a season brings newcomers at the outer edge and drift into cleared hexes. Idea inspired by JG37 The First Fantasy Campaign.
- `invest --kind road|bridge|canal|inn|farm|tourism --gp N [--years Y] [--no-upkeep]`: a new command; man-days, yearly upkeep (or decay when unpaid), yearly yield, settler groups to escort for farms, compounding tourism. Idea inspired by JG37 The First Fantasy Campaign.
- `realm FILE --turn` and `realm FILE --food [--months N]`: a monthly regime turn (class goodwill deficits and uproar cut Control, high corruption drains it, under 30% the regime falls) and a food ledger (units per 1,000 people a month, spoilage, a 2d6 harvest, yearly growth, starvation). Idea inspired by the Book of Strongholds & Dynasties.
- `tax --collect OWED --control PCT --kind land|trade|head|toll|tithe` and `trade --route MONTHS --mods road,war,escort,privateers,fort,stops`: collected tax by Control with a goodwill cost to one class; a monthly shipment-loss check by route modifiers. Idea inspired by the Book of Strongholds & Dynasties.
- `plague FILE --start S [--months N] [--quarantine]` with `--mode fire|abandon`: a new command; spread between settlements within 20 miles, a third lost each infected month; a town fire with sparks to near neighbours; abandonment of towns that lost over half. Idea inspired by the Book of Strongholds & Dynasties.
- `session-log --roster Name:bonus,...` and `session-log --sheet [--width N]`: numbered characters as the key for marching order, lights and victim rolls with hidden-check odds; a play sheet with a marching grid by corridor width, lights with turn lit, numbered foes tied to treasure, treasure found and unusual events. Idea inspired by the DM's Adventure Logs.
- `reaction --rank-gap N`: up to +/-2 by rank gap, and a chance the watch looks away from a high-status PC; `sandbox` warns when `start.kit` spans more than one hex and its 6 neighbours. Idea inspired by Lankhmar, City of Adventure and JG37 The First Fantasy Campaign.
- Skipped `hexmap`: mapwright covers it. All tables, numbers and words are ours. 11 new tests.

## 0.40.0 (2026-11-27)
- `realm --check`: header fields (ruler title, capital, population, main_population, minorities, exports, militia_arms, standing_force, backers or threats); minority bands many (25%), some (15%), few (5%) with a share ceiling; an undefined band is an error. Idea inspired by the Guide to the World of Greyhawk.
- `realm`: a `patron` must name `pays` and `if_stops`. Idea inspired by the Guide to the World of Greyhawk.
- `habitation --terrain fertile|rough|harsh --area N`: a new command; about one holding per 100 sq leagues of fertile land, half that in rough and a quarter in harsh, where a share of them are robber forts. Idea inspired by the Guide to the World of Greyhawk.
- `table`: route or water rows (where/terrain or trader, raider, ship kinds) with no `origin` warn. Idea inspired by the Guide to the World of Greyhawk.
- `site`: a castle (`castle: true` or kind castle, keep, fort) wants `castle_kind` (ruler seat, vassal seat, border fort, bandit hold). Idea inspired by the Guide to the World of Greyhawk.
- `villain --scheme`: motive as emotion plus the event behind it, a non-evil `side_goal`, 3+ `step:` lines each with `interrupt:`, `if_wins:`, 2+ `stop:`; a lumped `followers:` warns to split into hireling, henchman, lackey. Idea inspired by the Villain Design Handbook.
- `street --district D --time T [--season S] [--seed N]`: a new command; d4 adjusted by time, season and district, then one roll takes a run of rows; night-only rows sit last and appear only at dusk or night. Idea inspired by the FR City System.
- `pockets --who OCC --district rich|common|rough [--seed N]`: a new command; 1 to 6 items by district wealth, mostly mundane, a few valuables, one red-herring note row and one anti-thief trap row. Idea inspired by the FR City System.
- `building --district D [--seed N] [--promote WHY --ledger F]`: a new command; class by district weight, then storeys, then use; `--promote` gives it the next number in a side ledger. Idea inspired by the FR City System.
- `district`: recurring `street_bits` (city or district level), 3 to 6 per city, each with `hidden` and `if_harmed`. Idea inspired by the FR City System.
- Nothing in the list was already built. All tables, numbers and words are ours. 10 new tests.

## 0.39.0 (2026-11-27)
- `rulings [add|list] [--revisit] [--find TERM]`: a new command; append-only ruling log in TABLEWRIGHT_HOME (date, question, call, source, revisit flag). Idea inspired by the Slayer's Guide to Rules Lawyers.
- `attendance --roles [--session N]`: a rules marshal (initiative, conditions, encumbrance) plus table jobs that rotate one seat each session. Idea inspired by the Slayer's Guide to Rules Lawyers.
- `check CHAR --open-choices`: warns on fields left "decide later", TBD or "?". Idea inspired by the Slayer's Guide to Rules Lawyers.
- `houserules` accepts {rules, dice_norms}; warns when rules exist with no dice_norms (in_view, cocked, ambiguous) or one is missing; `safety` checks dice_norms when present. Idea inspired by the Slayer's Guide to Rules Lawyers.
- `rumors --venue eatery|inn|tavern --hours N [--seed S]`: rumours heard each hour (about 0.5, 1 and 3), each about half true. Idea inspired by the JG Guidebook to the City.
- `talk --rapport --acts a,b`: four steps up from stranger, each earned by a concrete act in order, mapped to a `negotiate --start` attitude so the two ladders stay one system. Idea inspired by the JG Guidebook to the City.
- `district`: a card with a watch and no `patrol_style` (heavy-handed, biased, hands-off, eccentric) warns. Idea inspired by the JG Guidebook to the City.
- `npcs`: `kind: official` wants `controls:` (permit or levy) and `skim:` or `aim:`. Idea inspired by the JG Guidebook to the City.
- `settlement --justice`: `courts` [{case, judge, speed, predictability, tip}] court cards; justice with no courts warns. Idea inspired by the JG Guidebook to the City.

## 0.38.0 (2026-11-27)
- `adventure --day [--cap 12]`: fight load per day between long rests (easy 1 to deadly 4), warns over the cap, under a third of it, and on three hard or deadly fights in a row. Idea inspired by the D&D 5e prerelease DM Guidelines.
- `explore FILE --tasks`: a new command; per-turn task roster (watch, map, navigate, sneak, forage); fast pace allows none, two tasks give disadvantage, sneaking needs slow, no watch misses hidden things, mapping cuts the lost DC. Idea inspired by the D&D 5e prerelease DM Guidelines.
- `stash`: a new command; seeded hiding place for a keeper's valuables (room, spot, object part, container), a chance of a ward and a 1 in N special find. Our own word lists. Idea inspired by the JG Guidebook to Shops.
- `shop FILE --check`: a new command; quarter, keepers with roles, a customer range, a price line (minimum order, lead time, trade-ins, buy-back), one quirk and one hook. Idea inspired by the JG Guidebook to Shops.
- `check --haste/--caution --dc N --bonus B [--time M]`: half the time at a higher DC or double the time at a lower one, with d20 odds against the normal try. Idea inspired by the MegaTraveller Referee's Manual.
- `clues FILE --tiers`: a new command; each clue is known, cheap, costly (needs a cost) or never; a core fact needs a known or cheap clue. Idea inspired by the MegaTraveller Referee's Manual.
- `negotiate --bribe X --wealth W [--honest]`: the asked-for `social --bribe`, merged into `negotiate`; the offer as a share of a month's take: an insult steps down, larger shares add to the first exchange, too much raises suspicion. The asked-for `social --ladder` is the existing `negotiate`. Idea inspired by the MegaTraveller Referee's Manual.
- `repair --stack minor,major,destroyed`: a new command; a diagnosis roll first (a miss makes the first repair harder), worst damage first, destroyed parts need replacing. Idea inspired by the MegaTraveller Referee's Manual and the Traveller 2300 Referee's Manual.
- `trade --week N [--upkeep U]`: a 2d6 market swing each week held, net of upkeep, and the best week to sell. `--price`/`--hexes` are now checked in code so `--week` can run alone. Idea inspired by the MegaTraveller Referee's Manual.
- `hire --rate LEVEL [--danger] [--days N]`: a new command; day, week and long-hire month wages by skill level. Idea inspired by the MegaTraveller Referee's Manual.
- `rooms --force DOOR [--pick]`: forcing (or picking) a door from its `force`/`lock` block, minutes per try and a wandering roll each try, more likely when loud. Idea inspired by If Looks Could Kill and Out for Blood.
- `rooms --eras present,past,future`: per-era room contents in visit order; loot taken in one era is gone in later ones; each visited era needs a portal arrival room. Idea inspired by Time & Time Again.
- `site --edge` and `site --ward`: a fall-safety item before the first lethal edge; a warded area needs a non-magical route in. Idea inspired by Silver Linings.
- `act FILE --quests`: a new command; each gate quest's `min_level` must be reachable from the other quests' XP (pf2e 1000 a level, or the 5e SRD thresholds). Idea inspired by Holdenshire Act 1.
- `carry --resources --hp-lost P --slots-spent N --xp X`: a fled group keeps its lost HP and spent slots into the rematch; XP scales with what is left. Idea inspired by An Axe to Grind.
- `pcs FILE [--drift]`: a new command; a per-PC file (secrets, plot devices, owed tasks, write-out) and level drift from the party median at 2 and 4. Idea inspired by the Campaign Creation Guide.
- `world --magic`: a `## Magic` block with abundance, cost per use, a controller for finite magic and 1 to 3 feel levers. Idea inspired by the Kobold Guide to Magic.
- All numbers are ours and settable; no book text or tables copied. 17 new tests.

## 0.37.0 (2026-11-27)
- `threads --spotlight`: every PC owns a thread, no PC over 40% of threads, conflict threads name what they oppose. Idea inspired by Beyond Role and Play.
- `party --check-stakes`: each PC has a goal, a stake, an exit blocker and 2+ threads. Idea inspired by Beyond Role and Play.
- `campaign --pacing`: every session advances the plot, a stake raise before the finale, non-plot scenes under 50%, sessions end on a hook, a deadly scene needs an earlier warning, combat under 70%. Idea inspired by the Complete Kobold Guide to Game Design.
- `prep --players FILE`: players' wanted payoffs against scenes' `serves:`; warns for a player no scene serves and a low-engagement player given a lead. Idea inspired by Robin's Laws of Good Game Mastering.
- `prep --finale`: each earlier `conflict:` needs a finale beat, a duel with an opponent per PC, beats in mayhem, duel, resolution order. Idea inspired by DM Design Kit I.
- `villain --clues FILE` and `stimuli:`/`weakness:` lint: each needs a planted clue; counts villain-pointing clues. Merged the asked-for `clues --villain` into `villain`. Idea inspired by DM Design Kit I and If Looks Could Kill.
- `rooms --skip DOOR`: rooms, XP and awards cut off when a shortcut door opens first. Idea inspired by If Looks Could Kill.
- `escort FILE NAME --route A,B,C`: a new command; flee-and-rejoin per foe room, a patience count for lingering, survival XP. Idea inspired by If Looks Could Kill.
- `rooms --rally FOE`: fleeing foes join a named ally's finale force; min and max. Idea inspired by Something Wicked.
- `tracker curse` and `tracker rest`: a dose-step affliction (save on the first dose only, last step permanent until a clear flag), an upkeep save per interval that voids a rest on failure. Built beside `tracker poison`. Idea inspired by Something Wicked.
- `encounter --phase TERRAIN [--summons]`: terrain changes on the boss's first action, ends at her death, stranded summons removed; warns against also counting it as `--hazard` XP. Idea inspired by That Sinking Feeling.
- `twist --prophecy`: if/when tag, a PC-side goal for a when prophecy, a referent and a 2+ hint ladder per symbol. Idea inspired by the Ravenloft Dungeon Master's Guide.
- `check --lint` (2+ stacked modifiers, a safe/hazardous/fateful fail tag) and `check --uncertain` (hidden GM roll, full/partial/false, our odds). Idea inspired by the MegaTraveller Referee's Manual.
- `table roll [--columns]` and d1000 as a standard die: three d10s, each column on its own roll. Idea inspired by Plot Twists.
- All numbers are ours and settable; no book text or tables copied. 13 new tests.

## 0.36.0 (2026-11-26)
- `weather --days N [--band ..] [--view gm|player]`: one step of daily drift at most inside a region and season band; each extra day stuck at an edge pushes harder back toward the middle; a gust peak, then half that wind the rest of the day; the player view hides rolls and numbers. Merged into `weather` (its file is optional with `--days`). Idea inspired by the Wilderness Survival Guide.
- `travel --navigate N --navigators K`: merged into the existing `--navigate`; a secret roll per navigator a day, a failure veers 90 degrees, the worst roll failed by 5+ reverses, and differing calls print a disagreement for the players to settle. Moon and dark light make it harder. Idea inspired by the Wilderness Survival Guide.
- `travel --light day|moon|dark --obscure fog|snow|blizzard|dust [--push]`: a speed fraction applied last; pushing doubles it at most and costs an obstacle check an hour. Idea inspired by the Wilderness Survival Guide.
- `forage --spoil`: a second roll per find (poisonous, spoiled, filler, good); skill adds safety, not finds. Idea inspired by the Wilderness Survival Guide.
- `rest --sleep-log h1,h2,..`: no penalty until the second short night running, the run's average sets it, one full night clears it. Idea inspired by the Wilderness Survival Guide.
- `air`: a new command; a sealed space's air pool drained per breather by effort and per fire, four vent bands, saves that wear HP once it runs out, and the smoke layer's turns to head height. Idea inspired by the Dungeoneer's Survival Guide.
- `collapse`: a new command; a cave-in cascade over an adjacency JSON with a falling chance per step (flat with `--rotten`), and `--daily` placing a rare collapse by direction so it reroutes rather than kills. Idea inspired by the Dungeoneer's Survival Guide.
- `site --lint`, `--upkeep`, `--threats`: stronghold defence-as-design hooks (water, food, fire load, army-only defences, known secret exits, outposts, lone watchers, untended traps); a staff roster led by the steward with special-room staff and upkeep and income bands from build value; neighbour reactions and why nobody built here before. Idea inspired by the Stronghold Builder's Guidebook.
- `wander --risk low|medium|high|extreme`: distance from authority adds to each group's count. Idea inspired by Borderland Provinces.
- `travel --road-segment [FILE]`: per watch none, mundane or dangerous, then that band's table for each road segment. Idea inspired by Borderland Provinces.
- `settlement --purchase-limit [--purchase-base 50]`: the monthly cap on what the place buys from the party, doubling per size class of the existing size bands. Idea inspired by Borderland Provinces.
- `realm --changing-times`: realm template completeness, a tension clock with a sign to watch, and jurisdiction for roads, courts, cities and villages. Idea inspired by Borderland Provinces.
- `encounter --cascade FILE --context wilds|road|city|dungeon --terrain T`: master table by context to a category, a dash in a terrain column means never, "twice" rolls twice more on the smaller die, check interval by context. Idea inspired by the Mother of All Encounter Tables.
- `adventure --twists N`, `--epilogue`, `--hook`: typed rival twists (lint, or roll the types to write), an epilogue that follows from the win, and a hook lint (patron's selfish motive, a non-combat route, a PC backstory slot). Idea inspired by 100 Fantasy Adventure Seeds.
- All numbers are ours and settable; no book text or tables copied. 15 new tests.

## 0.35.0 (2026-11-26)
- `encounter --card`: each encounter has a `type` (combat, roleplay, puzzle), one or more `function` tags (hook, obstacle, prospect) and a `point` (endpoint, turning, intermediate); no function warns, an arc with no endpoint warns, a random fight tagged hook with nothing that `outlives` it warns. Idea inspired by Gygax's Insidiae.
- `npcs --roles`: `role:` patron, ally, neutral, hinderer, competitor, enemy or wild card with an `activates:` condition; no role warns, a hinderer with no `tell:` warns, `central: yes` (more central than the PCs) warns. A new `role:` field; the older free-form `roles:` job list is unchanged. Idea inspired by Gygax's Insidiae.
- `triggers`: a new command for IF/THEN lines marked `bound` or unbound, optionally `offstage`; a THEN with no `visible` result for the PCs warns. Idea inspired by Gygax's Insidiae.
- `rumors --spread BLOCKS [--edge BLOCKS] [--rate 1]`: hours for hot news to reach the district and city edge (one block an hour, ours). Merged into the existing `rumors` command; its file is now optional with `--spread`. Idea inspired by Living Fantasy.
- `settlement --news`: news channels and law officers wanted by size band (our tiers); a small city or bigger with no crier or no constable warns. Idea inspired by Living Fantasy.
- `settlement --temples`: `temples` [{`name`, `kind`, `faithful`}] tiered shrine, chapel, temple, cathedral by faithful (our bands); a kind that does not fit its faithful, or more faithful than people, warns. Idea inspired by Living Fantasy.
- `site --stronghold`: `stronghold` {`purpose`, `builder`, `age`, `condition` ruin|poor|worn|sound|pristine}; keyed areas are checked against the purpose (reusing `--purpose`), a retired-adventurer builder with no `traps` or `odd_guards` warns. Idea inspired by Engineering Castles.
- `site --access secret|controlled|fluctuating|public`: a secret or controlled hall with an open door and no entry `test` warns; controlled access wants `test_at`. Idea inspired by Engineering Castles.
- `rumors --truth [--max-true 0.25]`: in the {quests, rumors} form, true rumours over the share warn and no `true: partial` warns; `partial` is now a valid value. Idea inspired by Engineering Castles.
- `guild`: a new quest-board card lint (location, distance, contact who knows more, proof trophy|item|witness, a no-proof fallback, a voucher paid by a different NPC than the poster, ranks gating access). Idea inspired by Haven Cross: The Adventurers Guild.
- `settlement --justice`: `justice` [{`offence`, `sentence`}]; an offence with no sentence warns, guards with no sentences warn. Idea inspired by Haven Cross: The Adventurers Guild.
- `rooms --shift`: `day` and `night` occupants per room; one shift only warns, `stairs_rank` with no `guard` warns. Idea inspired by Haven Cross: The Adventurers Guild.
- `encounter` no longer needs `--system`, `--level` and `--foe` when `--card` is given; without `--card` a missing one still exits 2.
- All numbers are ours and settable; no book text or tables copied. 12 new tests.

## 0.34.0 (2026-11-26)
- `battle --caster`: the plan's `caster` {`area_spells`, `per_spell`} against `enemy_size` (or the `count` of the second side's units); an enemy under 3x the caster's area output (`--absorb`) warns and suggests a size. Idea inspired by the Castles & Crusades Castle Keeper's Guide, p. 174.
- `site --food`: `creatures` [{`name`, `diet` predator|prey|guardian, `count`, `food`, `hoard_origin`}]; more predators than the prey feeds (4 each, `--prey-per`) warns, so does a guardian with no food and no hoard origin. Idea inspired by the Castle Keeper's Guide, pp. 127, 190.
- `site --purpose defensive|residential|storage|temple`: keyed `areas` [{`name`, `kind`}] are checked for the purpose's kit (our lists). Idea inspired by the Castle Keeper's Guide, p. 130.
- `site --water`: each of `settlements` and `camps` names `water` {`source`, `flow` trickle|well|spring|stream|river|lake}; a head count over our cap for the flow warns. Idea inspired by Gygax's World Builder, p. 74.
- `market --availability abundant|common|rare`: a flat 10% down or up before the ceiling check (`--step`). Idea inspired by the Castle Keeper's Guide, p. 152.
- `npcs --recurring [--pcs Ana,Bo]`: NPCs marked `recurring: yes` want `reacts: Ana=.. | Bo=..` (one per PC), `danger:`, `questions:` and `survival:`; a first name used twice warns. Idea inspired by the Castle Keeper's Guide, p. 64.
- `settlement --farmland ACRES [--per-acre 0.5]`: a population over farmland times the per-acre figure plus `food_imports` warns. Idea inspired by Gygax's World Builder, p. 72.
- `realm --government`: `government` {`type`, `gained`, `titles` [{`title`, `rank`}]}; a rank gap fails, the ruler's title should top the ladder. Idea inspired by Gygax's World Builder, pp. 140-141.
- `realm --grant`: `grants` [{`land`, `owner`, `yield`, `service`, `opt_out`}] print a land reward card; no owner, yield or service fails, no opt-out for players who skip domain play warns. Idea inspired by the Castle Keeper's Guide, pp. 161-163.
- All numbers are ours and settable; no book text or tables copied. 9 new tests.

## 0.33.0 (2026-11-26)
- `mystery --payload`: each clue carries `payload` tags (foe, backstory, work, lead) and a `difficulty` (easy, medium, hard); a clue harder than its payload is worth warns (our weights), so do mostly-hard clue sets and `backstory` facts with no clue; a `fake: true` clue fails without `planted_by` and `why`. Idea inspired by the Tome of Adventure Design, pp. 135, 140-141.
- `district --visit shopping|mission|exploration`: prints the prep depth for that kind of visit, warns on the missing fields, and wants a `first_visit` capsule (one `image`, one `risk` or `benefit`). Idea inspired by the Tome of Adventure Design, p. 267.
- `trap` fields: `kind: magical` countered only by thievery warns; `confirm_dc` under `detect_dc` warns, a `tell` DC must sit under `detect_dc`; `built: true` wants `bypass` (or "none"); a typed, built or DC-rated trap with no `disarm_fail` warns; `save_every_turn` with no `immunity` warns. Idea inspired by 20 New Traps, pp. 1-8.
- `trap --complex`: a `complex` round clock (`start`, `per_round`, `harm_at`, `delay_action`, `end`) prints the round harm starts with the hazard counter math; `lockdown: true` fails without a `door` (`ac`, `hp`, `pick_dc`) and an `exit`. Idea inspired by 20 New Traps, pp. 2-3, 6-8.
- `oneshot --newbies`: a first-session card; each of its `scenarios` wants `teaches`, `soft_fail`, `retry_easier_by`, `debrief` and `ally_gain`; `instant_death` at level 1 with no `backups` warns; a pregen role no scenario puts in the `spotlight` warns. Folded into `oneshot` rather than a new command. Idea inspired by the GM Games Starter Adventures, pp. 4, 20, 38.
- `awards`: `process: player | camp|investigation|roleplay|ambush | xp` lines (one ambush line per spotter) are totalled per log; `end: killed|fled-without|fled-with | xp` records a graded end state, any other state fails. Idea inspired by The Wizard's Amulet, p. 14.
- `wander --table`: entries may carry `from` (a hex) and need a `purpose` with it; a `meets: [A, B]` entry must name two entries on the table; a `soft` entry needs a `complication` % from 1 to 100. Idea inspired by Points of Light, pp. 5, 29.
- `rooms`: per-room `alarm` stance (fight, flee, warn, hide, parley) and `lookout` rounds (a whole number; warn with no lookout warns), idea inspired by the Book of Lairs, pp. 8, 65. `rooms` and `site` take a `prior_party` {`fate`, `left`}, and `tavern` `staff` each want `role`, `secret` and a `tie` to another NPC on the card; ideas inspired by the GM Games Starter Adventures, pp. 26-29, 38.
- All numbers are ours; no book text or tables copied. 11 new tests.

## 0.32.0 (2026-11-26)
- `site` lair card: with `lair: true` or an `owner`, wants `level`, `party_size`, a non-fight resolution (parley, bribe, recruit, capture...) and `after` (who holds the site next). `site --snitch`: a resident who is not hostile needs `if_left`. Ideas inspired by the Book of Lairs, pp. 4-8.
- `site` factions: `truce_with` must name a faction here and carry a `price`; a faction with no `after` move warns. Idea inspired by Bandits' Nest, pp. 4, 15.
- `alert waves --pool N --every R --size K`: reinforcements on a schedule with a hard total; stops when spent and says how many are still to come. Idea inspired by the Book of Lairs, p. 77.
- `chase --tally PC:sfs,...`: fixed-round skill chase, leader from the first roll, net successes against bands of +2 and -2 that include the boundary (the book leaves exactly 2 open; we close it); prints defenders removed and surprise. Idea inspired by the Book of Lairs, p. 64.
- `adventure --elements` (backstory reveal, unique foe, obstacles with 2+ kinds of solution, a clock, milestones unlike the last adventure, a lead onward) and `adventure --info` (known, learned, understood; an empty end column warns). Ideas inspired by the Tome of Adventure Design, pp. 6-7, 129, 135.
- `puzzle` `kind: cipher` needs `key_at` (placed in the puzzles), a cipher or riddle on the critical path needs `bypass`; `puzzle --encode TEXT --shift N` for handouts. Idea inspired by the Tome of Adventure Design, pp. 147-148.
- `tt.py fightcard FILE.json`: tiers that differ only in HP or count warn; escape `hatches` need trigger and effect; a boss fight with fewer than two warns. Ideas inspired by The Wizard's Amulet, pp. 10, 13.
- `oneshot` `party` {min, max}, `required` pregens that fit the smallest table, `roles_min` covered by required pregens, `thefts` of a PC's item without `heads_up` warn. Idea inspired by The Wizard's Amulet, pp. 3, 5.
- `tt.py sandbox sandbox.json`: lints the kit mapwright 0.36.0 `gen hexcrawl` writes (keys inside the map, encounter homes keyed, rumors true, false and half with true and half on keyed hexes, a clash entry) plus optional `factions` (groups tied to factions, noncombatant counts, more than 5 fighters per PC warns). Idea inspired by Points of Light, pp. 2, 5, 8-9, 15-16.
- All numbers are ours; no book text or tables copied. 12 new tests.

## 0.31.0 (2026-11-26)
- `encounter --retreat FOE:SHARE`: a foe that leaves at an HP share awards that share of its XP now and the rest when it returns (log it with `carry`); the split is our house choice. Idea inspired by Lord of Gloomthrone, pp. 8, 12.
- `encounter --ally-at ROUND:NAME [--ally-if FLAG]`: a rescued ally joins the fight at a round; joining after `--rounds` or with no flag warns. Idea inspired by Best Served Cold, p. 27.
- `tpk --capture ROOM [--taken ITEM]...`: a capture outcome instead of a wipe (where the party wakes, what was taken, one way out); `--cause` is optional with it. Idea inspired by Bandits' Nest, p. 9.
- `morale --outnumbered RATIO --allies N --foes N`: breaks on a condition, no roll. Idea inspired by Mischief Makers, p. 12.
- `tt.py exposure --stages 1,3,7,11,15 --fails PC=N... [--cured PC]`: failed saves per PC against staged thresholds; a cure resets the count. Idea inspired by No Laughing Matter, p. 7.
- `tt.py endings FILE.json`: every yes/no combination of world flags needs an ending row; a row using a foe that one of its flags removes warns; overlapping rows warn. Idea inspired by Lord of Gloomthrone, p. 7.
- `tt.py legacy FILE.json`: legacy item tiers must rise in level and never lose bonus; a bonus over our cap (1 + level / 6, at most +3) warns; a deed that needs an unplanned world event warns. Idea inspired by Weapons of Legacy, pp. 3, 5, 11.
- `wander --table FILE`: a wandering table with a non-combat share under 30% (our floor) warns. Idea inspired by WK1 and WK2.
- `party`: a `healer` role nobody covers with no `healer_fallback` warns. Idea inspired by Trail of Tyranny.
- `doomtrack --hours H [--rest 8] [--free-rest]`: long rests that fit before a hidden deadline; none warns, 2+ with free rest warns. Idea inspired by For Whom the Bell Tolls, p. 30.
- Already built before this release: `objective`, `encounter --waves` and `--protect`, `rest --interrupt`.
- All numbers are ours; no book text or tables copied. 10 new tests (281 total).

## 0.30.0 (2026-11-26)
- `fiveroom` `shape: nine`: a nine-node story chart; every node reachable from the first, one end node, dead ends warn, fewer than 3 routes through warn (our floor). Idea inspired by ICRPG 2e Core, p. 82.
- `encounter --hazard-type T --immune T`: a hazard whose damage type the boss is immune to warns that it only hurts the party. Idea inspired by the Draconomicon, p. 50.
- `hazard`: counters take `notice_dc` and `identify_dc` (identify not above notice warns), `banish` with no `on_fail` warns, `idle_until` prints when a counter wakes. Idea inspired by the Manual of the Planes, pp. 9-24.
- `hazard --party N` with counter `start_per_pc` and `cap_per_pc`; `awards` penalty lines want a cancelled_by field. Ideas inspired by CORE 2-2.
- `npcs`: `notice:` then `open:` DC secret gates (open with no notice warns, a non-number fails); `--agenda` wants 2+ `goals:` and a `tell:`. Ideas inspired by CORE 2-1, pp. 12-15, and Shadow of the Flame.
- `wander --night-chance N [--night-hours H]` and `--bump N` (after an encounter the next check is likelier). Idea inspired by WK1 and WK2.
- `adventure`: a scene `check` whose success and fail lead to the same place warns as a fake choice. Idea inspired by Crow's Rest, p. 5.
- `template --adjust elite|weak --level N [--party-level P]`: the pf2e/sf2e level shift (one level, two at the edge levels; Pathfinder Monster Core, ORC). Idea inspired by Tome of Templates.
- `battle --strength`: army strength score for two sides of units (hp x attacks x hit chance against the other side's mean AC), even within 1.25x, 2x or more warns. Our own design; Domains at War: Battles has no point-cost rule.
- Already built before this release: `encounter --spike --pc-hp`, `challenge` `on_fail_time` and `lead_in`, `handouts` purpose, sender and recap.
- All numbers are ours; no book text or tables copied. 9 new tests (271 total).

## 0.29.0 (2026-11-26)
- `tt.py haul LOG --plan GP [--per session|level] [--xp-for-gold] [--magic-shops]`: treasure brought in against a planned rate, warn outside 70% to 130%; removal kinds (theft, tax, upkeep, spend) used more than once warn as a variety check; magic shop entries warn unless allowed; `--xp-for-gold` prints 1 XP per gp. Idea inspired by the AD&D 2nd Edition Dungeon Master's Guide, pp. 104, 181-182.
- `tpk --reason dramatic|reckless|complacent`: a verdict on whether one PC's death is earned, with advice; `--cause` is now optional when `--reason` is given. Idea inspired by 4th Edition D&D For Dummies (DM part), pp. 139-140.
- `tt.py improvise --gut no|maybe|sure [--system S --level N]`: a GM gut call to a DC (5e flat 10/15/20, pf2e and sf2e 15 + level, -5 or +5). Idea inspired by 4th Edition D&D For Dummies, pp. 138-139.
- `encounter --hearts HP [--rounds N]`: foe HP in 10-HP heart blocks; warns when one foe is over 3 hearts per PC or the fight runs past 1.5x or under half the rounds wanted (our chip rate of 1 heart per PC per round). Idea inspired by ICRPG 2e Core, pp. 77, 81.
- `houserules`: a `slump` field (d4, d6 or d8 with `slump_after`) and `rebuild: yes|no` with `misread` for a corrected long-misread rule. Ideas inspired by ICRPG 2e Core, p. 80.
- `tt.py endgame FILE`: board or card game endgame check: leader reward with no catch-up (runaway leader), open scores with players out of contention who can still act (kingmaking), late turns over 1.5x early ones (slowdown). Idea inspired by the Kobold Guide to Board Game Design, pp. 22-26, 99-103.
- `tt.py scout [--scout-mod N]... [--hide-mod N]... [--seed S]`: seeded contested d20 scouting roll with additive modifiers; win by 5 for a full report, lose by under 5 for a false report, by 5 or more for no report and spotted scouts. Idea inspired by Domains at War: Campaigns, pp. 59, 62.
- `tracker poison --damage NdX [--shelf-life D --age D]`: potency now also moves the damage die one step (d4 to d12); a dose past its shelf life warns. Per-round saves (`--save-each`), potency DC and card shelf life were already built. Idea inspired by Poisons, pp. 2-4.
- All numbers are ours; no book text or tables copied. 8 new tests (262 total).

## 0.28.0 (2026-11-26)
- `tt.py vehicle check|hit CARD [--damage N] [--part P | --seed S]`: vehicle damage split over exactly three parts (for example hull, drive, crew or weapons); a hit goes to a named part or a d6 location, and a part at 0 loses its function. Idea inspired by Altered State, p. 35.
- `tt.py ladder LOGS... [--start N] [--small TEXT] [--big TEXT]`: a 10-step reward ladder; each `ladder:` log line climbs a step, step 10 pays the big reward and wraps to 1. Idea inspired by Altered State, p. 39.
- `spell forge --draws N --seed S [DECK]`: seeded push-your-luck prompt draw; each draw past the first adds 1 power and 15% mishap risk, a bust exits 1. Idea inspired by ICRPG Magic, p. 26.
- One shared size-band table (`SIZE_BANDS`: population range, civic kit, fewest inns, venue floors, price ceiling, rare-goods odds, tax multiplier). `settlement` and `venues` now read it with unchanged output. New `tt.py market --band NAME | --population N [--price item=gp]`: shelf ceiling, special order up to twice it, refused past that. Idea inspired by Cities and Towns (Kobold Press), pp. 141-147.
- `tt.py tax [--lifestyle T] [--period day|week|month|season] [--band B | --population N | --mult X] [--rate R] [--people N]`: upkeep and tax per lifestyle tier per period. Idea inspired by Cities and Towns (Kobold Press), pp. 141-147.
- `district`: when cards list `neighbours`, a district with none warns, a neighbour with no card warns, and clashing `kind`s side by side (noble next to tannery and a few more) warn.
- `heat --told-by WHO` (on `crime`) and `heat told FACTION --told-by WHO`: who went to the law shows on `show`; heat at or past `--law-threshold` (default 5, 0 off) with the law never told warns.
- `tt.py citychange check|draw|advance DECK [--by N] [--seed S]`: a deck of city change clocks; draw one, advance active clocks each session, a full clock fires its event; a clock with no trigger fails. Idea inspired by Cities and Towns (Kobold Press), pp. 168-170.
- `downtime --preset networking`: a ready networking activity (3 days, a daily cost, d6 outcomes from a rumour to a contact gained and an owed favour). Idea inspired by Cities and Towns (Kobold Press), p. 186.
- All numbers are ours; no book text or tables copied. 10 new tests (254 total).

## 0.27.0 (2026-11-26)
- `item`: a `consumable` that works with no `roll` and names no `made_by` warns; free one-use magic needs a creation sink. Idea inspired by ICRPG Magic, p. 25.
- `table FILE --band` (CSV `power,severity`): a stronger row whose mishap is milder than a weaker one fails. Idea inspired by ICRPG Magic, p. 22.
- `tt.py mastery FILE --school S --trigger KIND --mark WHY [--cost N]`: a ledger of up to 4 marks per school, all from one trigger kind; the 4th mark halves the cost (rounded up, our rounding). Idea inspired by ICRPG Magic, p. 21.
- `oneshot` `encounters`: warns outside 2 to 4, on no twist or a twist first or last, and on a finale that is not last. `prep --cues [N]`: N leads (default 3) need a `cue:` line. Ideas inspired by ICRPG Worlds, pp. 64, 110.
- `tt.py ties party.json LOGS... [--stale 3]`: how often each PC bond (`tie: A-B`) and plot tie (`plot_tie: A`) shows up in session logs; never-used and stale bonds warn. Idea inspired by Altered State, pp. 6, 22.
- All numbers are ours; no book text or tables copied. 6 new tests (244 total).

## 0.26.0 (2026-11-26)
- `adventure --pacing pendulum|pit|vise`: fight difficulty in order against a shape (swinging, easy run then spike and plateau, only tightening with no rest); a pit spike two bands over the run needs `escape: true`. Idea inspired by the Ravenloft Dungeon Master's Guide.
- `tt.py puzzle`: deadly puzzles need a warning, combination parts and the order clue are placed apart, 3+ hints not all GM-voiced at the start, `--have` covers needed items, `--hp` checks wrong tries cannot kill, critical-path puzzles open a door or fail forward; `--stall-after N` prints the hint schedule. Ideas inspired by Riddle Rooms 1 and 2 (Cloud Kingdom Games), pp. 2-5, 18, 29, 32-36.
- `prep --rotation` (no two fights of one `type:` in a row, 4 a session at most), `--purpose` (every fight states one; a show-villain fight needs an escape, a warning fight its clues), `--end HH:MM --climax-min N`. Ideas inspired by DM Design Kit I, pp. 11, 22, and Robin's Laws of Good Game Mastering, p. 32.
- `rest --awake HOURS [--allowance 24]`: a sleep-deprivation ladder. Idea inspired by the Ravenloft DMG, p. 33. `mystery --every-suspect` (each suspect has `could_have` and a clue; L5R GM's Survival Guide, p. 121), `villain --escapes` (a repeated escape method warns; same book, p. 80), `wander --split 3/2/2/1` (one die for nothing, encounter, event, discovery; DM Design Kit I, p. 13).
- All numbers are ours; no book text or tables copied. 7 new tests.

## 0.25.0 (2026-11-26)
- `xp --award-once`: each encounter's XP is paid once (foes share an `encounter` id), tagged by `how` (kill, sneak, trick, parley). `xp --per-rescue X` adds X per `rescues`. Ideas inspired by Depths of Felk Mor, p. 7, and Throne of God, p. 63.
- `rooms --routes`: every entry-to-goal path with its XP and biggest fight; a room's `alarm_to` foes joining another fight warn. `rooms --hooks`: a hook gated by a check needs `later`. Ideas inspired by A Lesson in Scripture, p. 4.
- `rooms --schedule` (activity weights, surprise per result, lethal windows at 1 in 3 or more warn) and `rooms --muffle` (which rooms hear a `noise` room; `muffled` rooms damp it). `wander --from-rooms`: patrol foes leave their room for the wandering table. `adventure --pillars`: scenes per combat, social, explore pillar. `encounter --buff-source OBJ`: the band with and without a breakable object giving foes advantage (x1.5, our number). Ideas inspired by Lost Temple of Forgotten Evil, pp. 4, 24-29.
- `rooms --teleport`: every teleport result must still reach an exit; a node with no `bypass` warns. `boons [--once-per-pc]`: a once-per-character boon taken twice fails; boon XP jumping 2+ levels warns. Ideas inspired by Depths of Felk Mor, pp. 110-111, and Darker Gifts, p. 3.
- `tt.py ritual --level N [--untrained] [--interrupted]`: whether a ritual attempt rolls for misfortune and its severity, our own ladder. `doomtrack --renewal PERIOD --streak K`: recast schedule, save per recast, permanent after K. Ideas inspired by Occult Ritual Magic, pp. 2-3.
- `doomtrack --stages birth:7,growth:90,formed --acts N --accelerant D` and `chase --collapse FEET`: a staged corruption clock and an outrun-the-edge check. Ideas inspired by Echoes of Heaven, p. 150.
- `encounter --scale 3:0,6:1,8:2`, `encounter --wave ... --trigger bloodied` (warns when the mission is not a fight), `tt.py treasure-gap --level L --party-gold G` (par wealth 100 x level squared, our curve), `objective --hold-rounds N [--wipe-counts]`. Ideas inspired by Throne of God, pp. 19, 21, 31, 52.
- `trap --reset`: a trap that `guards` a puzzle needs `reset` and `retry`. Idea inspired by A Lesson in Scripture, p. 4. `site --recorrupt DAYS --minus-per-live N --live V`: revert day per living villain. Idea inspired by Something Wicked, p. 23.
- All numbers are ours; no book text or tables copied. 9 new tests (231 total).

## 0.24.0 (2026-11-26)
- `rooms --keys` gates: room `requires: [a, b]` (multi-key hub gate), dict locks with `clue_in: ROOM` (warns when the clue is not reachable before the lock), `locked_until: EVENT` (warns on an event no room raises, and on `locked: true` with neither key nor event). `rooms --pieces`: `piece_of` items must lie before their puzzle room. Ideas inspired by Dungeons on Demand / EN5IDER: Out for Blood, pp. 5, 18; Silver Linings, pp. 5, 19; If Looks Could Kill, pp. 12, 14, 19; Time & Time Again, p. 11.
- `tt.py objective FILE --gate FLAG:N --kill-list a,b,c`: boss after N flags (unreachable flag rooms warn), any-order kill list revealed on the last kill. Same sources.
- `encounter --protect OBJ:COUNT:HP --attackers N:DMG`: round each object breaks under fixed damage. Idea inspired by That Sinking Feeling, p. 24.
- `encounter --waves`: the fight and its `--wave` entries as one no-rest day against 3 x moderate (our number). Ideas inspired by Eyes on the Prize, p. 23, and Best Served Cold, p. 27.
- `tt.py rest --interrupt T --step S`: hourly d20 interruption odds, target dropping each quiet hour, expected first event. Idea inspired by No Laughing Matter, p. 5.
- `rumors` quest mode `{quests, rumors}`: each rumour needs `quest` and `true: yes|no|later`; unknown quests and quests with no rumour warn. Idea inspired by Holdenshire Act 1, pp. 4-5.
- `chase --stations N [--pursuer B --quarry B]`: hourly opposed d20 track rolls move the lead; exact catch odds and a seeded sample (added as a chase mode, not a new command). Idea inspired by Holdenshire Act 1, pp. 23-25.
- All numbers are ours; no book text copied. 8 new tests (222 total).

## 0.23.0 (2026-11-26)
- `tt.py xp-gap --party N --level L --award X [--each] [--xp a,b]`: per PC, does the adventure's XP reach the next level and by how much (5e advancement from SRD 5.2.1, CC-BY-4.0). Idea from Dungeons on Demand: Eyes on the Prize, pp. 5, 27.
- `rooms`: a `roleplay: true` room with no `fallback` dice check warns. Idea from Dungeons on Demand: No Laughing Matter, p. 32.
- `rooms --keys` foes: `return_to` must be a room and wants a `return_after`; `fall` damage with no `flee_to` warns. Ideas from Best Served Cold, p. 10, and Eyes on the Prize, p. 13.
- All rules are ours; no book text copied. 3 new tests (214 total).

## 0.22.0 (2026-11-26)
- `rooms --keys` with several entrances: every room with `entry: true` is checked, so a key out of reach from any one entrance is flagged (else the first room is the entrance). Idea from Dungeons on Demand: Insidious Experiments, p. 5.
- `rooms --keys` multi-key locks: a lock given as a list needs all its keys; a key reachable only through that lock is flagged. Idea from Dungeons on Demand: Old Habits, pp. 18, 24.
- `rooms --keys` fleeing foes: room `foes: [{name, flee_to, keys}]`; fails a `flee_to` room that does not exist, warns when the foe flees behind a lock its room holds no key for, and when a foe carries a key past that key's lock. Ideas from Lord of Gloomthrone, pp. 15-18, Mischief Makers, p. 12, and Insidious Experiments, pp. 5, 19.
- All rules are ours; no book text copied. 3 new tests (211 total).

## 0.21.0 (2026-11-26)
- `morale --leader-cumulative N [--seed S]`: after the leader falls, flee chance +N% a round; per-round cumulative odds (to 100% or 10 rounds) and a seeded d100 per round naming the round they flee. Idea from DD2 Stealing the Night Away, p. 5.
- `encounter --boss-dpr X --pc-hp a,b,c`: warns when the boss's all-hit damage a round drops the lowest PC from full, and suggests healing or a buffer first. `--pc-hp` now takes a list (the lowest counts). Idea from Dungeons on Demand: Devils in the Details, p. 24.
- `rooms --keys`: rooms may give `locks` and `keys` (and `exits` for reachability from the first room); flags a lock with no key, a key with no lock, a key in the room it unlocks, and a key reachable only through its own lock. Idea from Dungeons on Demand: The Stuff of Nightmares, p. 24.
- All thresholds are ours; no book text copied. 4 new tests (208 total).

## 0.20.0 (2026-11-26)
- `tt.py rumors` (skills and DCs mixed, a free lead, 2+ leads per key fact, 30-70% of leads on key facts). Idea from A Crown for Strahd, p. 2, and WK1 Caves of the Kobold Queen, pp. 5-7.
- `tt.py recurring` (stages per act, rising threat, an escape until the last stage, an end condition). Idea from WK2 Curse of the Kobold Eye.
- `tt.py burst` (round-one expected damage against one target), `tt.py rollout` (disruptive content over 3+ gated sessions) and `item` `breaks_after`. Idea from The Marksman, pp. 2-7.
- `tt.py casefile` (leads with closers, minutes and varied beats against the slot). Idea from CORE 2-1 Tales of Good & Evil.
- `tt.py lore` (knowledge ladder, DCs up by 5, a twist tier) and `tt.py arc` (chapter levels and finale gold). Idea from Shadow of the Flame and Shadowed Eye of Halagar.
- tt.py back to LF line endings.
- All thresholds are ours; no book text or tables copied. 8 new tests (204 total).

## 0.19.0 (2026-11-26)
- `tt.py doomtrack` (spaces with an event and a `shown_by`, `advance_on`, scene `fail_cost` and `cap`, worst-case cost against the track, an `outcomes` finale per mix of solved `paths`), `tt.py hazard` (multi-problem round: counters with cap round, `lowered_by`, deadlines, `order`) and `challenge` `tiers` (graded gains, botch), timed `complications` (`warning`, `removes` with a `stop`) and expected rounds at an average roll. Idea from CORE: A Hole in the World, pp. 7-10, 13, 18-22, 26.
- `chase --legs FILE [--start LEG] [--party N] [--bonus N]`, `alert noise` and `alert waves --since-alarm R --schedule` (COUNTxFOE entries count XP through the encounter wave code), and `rooms` infiltration lint (an `objective` with under 2 `paths`, a `rolls` entry with no `on_fail`). Idea from CORE: Cog in the Wheel, pp. 18-29.
- `tt.py site` (site prep card with an optional `clock` of `turns` and `signs`). Idea from Dungeons on Demand: Dungeon Delves, pp. 4-12.
- `tt.py interrogate` (DC ladder with truth tags), `encounter --exit` (above the top band with no exit warns) and `tt.py carry` (carry-over foes per group, fleers as a return wave). Idea from the Crow's Rest adventure, pp. 10-15.
- `table combine --filter key=value` (blank or `any` cells always match). Idea from a fan booklet of monster tables, p. 3.
- All thresholds are ours; no book text or tables copied. 11 new tests (196 total).

## 0.18.0 (2026-11-26)
- `campaign`: `link` per adventure, a plan `guide`, level gating with `warned`, and `motif` beats; `villain` `goal:`/`meet:` coverage. Idea from a Curse of Strahd guide.
- `mystery` `schedule` (lead_from, partial, ascending times), `tt.py groupcheck` and `tt.py threshold`; hazard rider advice. Idea from A Scream in the Night.
- `tt.py convert` (old-edition foes as 5e stand-ins) and `table` `side` column. Idea from a Keep on the Borderlands conversion.
- `npcs` `roles`, `tell`, `revealed`. Idea from Dungeons on Demand: NPC Codex.
- `tt.py develop` (hook to tiered adventure variants). Idea from Dungeons on Demand: Adventure Awaits.
- `tt.py realm` (kingdom card). Idea from Dungeons on Demand: Crown and Kingdom.
- All thresholds are ours; no book text copied. 12 new tests (185 total).

## 0.17.0 (2026-11-26)
- `settlement`: optional government, defence (patrol, muster, allies), commerce (banned, black_market), lodgings and sights blocks, each with warnings. Idea from Dungeons on Demand: Cities & Towns.
- `tracker poison --save-each --dc N --potency up|down`, poison cards with `potency` and `shelf_life`. Idea from a poisons supplement, pp. 2-4.
- `tt.py handouts` (purpose, in-world sender, recap after 2+ sessions away) and `npcs` `joins_party` needs an `exit`. Idea from Trail of Tyranny.
- `encounter --spike N --pc-hp N` and `challenge` `on_fail_time` and `lead_in` DC shift. Idea from an adventure shorts collection.
- `prep` `## Flow` (start to finish graph, dead ends, single path, rules cheat sheet) and break planning (`hours:`, `## Break` with `goal_check`). Idea from Focal Point, pp. 98-99, 134, 160.
- `tt.py journey` (rolls your own lead tables, simple or complex, risk labels, clash rerolls; `--check` for a lead slate) with a neutral example table, `tt.py trade` (compounding price walk over road hexes, our flatter band, filled-market cut, no markup for common goods) and `travel --oddity`. Idea from the Borderland Provinces Journey Generator; no setting content carried.
- `prep` `## Scenes` (purpose, closing, session purpose and closing, combat victory and failure, rules lookup words), `--weak`, `--strong`, `--review [--short] [--party]`, `npcs` tactics need a flee point, `tt.py cadence`. Idea from Never Unprepared, pp. 53, 58-60, 82-97, 101, 109.
- `tt.py rival` (rival party with a dated timeline and site states) and `tt.py cascade` (disaster opening rows, fates, patrons), plus a SKILL caution on unexplained PC deaths. Idea from Deep Carbon Observatory.
- `tt.py talk` (petitions with leverage and fallbacks), `npcs --but`, `world` principles and locations, `tt.py islands` with `islands move`, `## Learned` in the session log and `review`, NPC `thread: for Name` in prep, and answer moves in SKILL.md. Idea from Unframed.
- All thresholds are ours; no book text or tables copied. 23 new tests (173 total).

## 0.16.0 (2026-11-26)
- `tt.py variant FILE.json`: monster variant cards (base, axis, keeps, tell, counter, role); fails with no base or axis, control or damage over time with no counter, a changed damage type or immunity with no tell; warns on more than one axis. Idea from New Twists on Old Monsters, pp. 2-8.
- `tt.py template --cr CR --delta N | --scale X [--template NAME...]`: steps the 5e CR ladder (1/8, 1/4, 1/2 included) or scales and rounds up, prints the new XP, exits 1 below 0, warns on stacked templates. Idea from the Tome of Templates. CR XP values are the SRD ones already bundled.
- `tt.py poison FILE.json` (delivery, save, interval, onset, stages; warns with no end condition or a DC outside 10-20) and `tracker poison NAME POISON a,b,c [ROUNDS]` (staged ticks, `poison cure`). Idea from a poisons supplement, pp. 2-4.
- `tt.py portal FILE.json` (location, destination, key, direction, timing; one-way or intermittent needs a return unless `strand: intended`) and `tracker countdown NAME dN --owner C` (a die turned down on its owner's turn). Idea from the Manual of the Planes, pp. 16-18 and 65-66.
- `tt.py short FILE.json`: one site at several tiers, XP and threat per tier, warns when the cache does not grow. `trap --full` also wants avoid, reset and alarm. Idea from an adventure shorts collection.
- `tt.py vote FILE.json [--odds]`: council roll call with hidden support, margin added to a d20, odds by simulation, warns with no undecided faction; `chase --grid N` is a progress-track chase. Idea from Trail of Tyranny, pp. 11-13 and 33-35.
- `encounter --solo` warns without `--tactics`, `--fallback`, `--terrain`; `tt.py hoard FILE.json` wants 3-5 parcels, a magic item and 3+ treasure types. Idea from the Draconomicon (chromatic dragons), pp. 47 and 61-62.
- `challenge`: per-skill `max`, `requires` gates, `assist` skills that score no success, `outcomes` by successes reached; fails when the caps cannot reach the target, warns when one uncapped skill can finish alone. `encounter` warns over 12 foes with no `--wave` (waves of about 8 with a breather) and `--throng COUNTxFOE` counts weak foes as one crowd. Trap `kind: haunt` needs a second detection route, a non-thievery disable, an anchor and `rearm` leave|rest|never. Ideas from Open Grave, pp. 26-32.
- All thresholds are ours; no book text or tables copied. 12 new tests (150 total).

## 0.15.0 (2026-11-26)
- `tt.py travel --watches N [--day-odds] [--watch-odds] [--no-fire]`: a day roll with a time slot, one check per night watch, a cold camp adding odds, weather checks every 4 hours, and the chance of at least one night event. Idea from a wilderness encounters supplement (pp. 2-3).
- `tt.py weather FILE.json`: user weather states with a change chance per check, effect flags, and encounters to reroll when `implausible_in` the current state. Same source, p. 3.
- `tt.py table check FILE.csv --dice 2d10` (gaps, overlaps, each row's probability for any dice expression) and `tt.py table lint FILE.json` (each encounter needs hook, truth, a skill-check follow-up and a morale rule). Same source, pp. 2-4.
- `tt.py encounter --count-foe DICExLEVEL`: min, mean and max XP of a dice-range foe count; notes when the max tops the deadliest band. Same source, pp. 4 and 15.
- `tt.py unit` (troop HP to unit points, one damage per hit, flags hit-only-on-20; `--hero` divides hero damage by scale and adds attack sequences), `tt.py command` (activation cost per unit against leadership, division cap), `morale --break N` and `morale --dice 2d6 --bands`, `battle --resolve` (expected hits per round to a one-third break point, then pursuit throws). Ideas from Domains at War: Battles (Autarch), pp. 12-27 and 65.
- `tt.py march`, `tt.py supply` (weekly cost, weighted line against a cap; `--forage levy|loot` with families lost), `tt.py siege`, `tt.py upkeep --weeks N`. Ideas from Domains at War: Campaigns (Autarch), pp. 54-59, 77-86.
- `tt.py forage TERRAIN --table FILE` (check, 1d4 finds, 2d6 rows, common middle, conditions, a rare swap on the tails) and `forage --check`, `tt.py craft`, `tt.py identify`, `tt.py sell`. Ideas from a herbalism and alchemy supplement (pp. 2-5, 11-12). Herb foraging is `forage`; army foraging is `supply --forage`.
- Every cost, table and band comes from the user's JSON or our own defaults; no book tables are copied. 15 new tests (138 total).

## 0.14.0 (2026-11-26)
- `tt.py xp FILE.json`: counts only faced foes that were not overmatched, with outcome killed, surrendered, routed or persuaded; a routed `group` counts once; fails when the `story` award tops the foe XP or 1/10 of any PC's `xp_to_next` (our cap); splits among survivors. Idea from the AD&D 2e Dungeon Master's Guide (TSR), pp. 101-103.
- `tt.py morale --rating N --mod NAME=V --seed S [--roll R]`: 2d10 against the modified rating; over it breaks. No `morale` command existed (0.8.0 only added `encounter --morale`). Idea from the 2e DMG, pp. 154-155.
- `tt.py awards LOGS...`: `award: player | kind | ability | reason | xp`, `milestone: player`, `coins: player N` lines; fails an award with no reason; warns the same ability twice in a session, a player with no milestone in the last 3 logs, more than 5 coins in a session (our cap). Idea from the 2e DMG, pp. 104-105, and ICRPG 2e Core (Runehammer), p. 79.
- `tt.py loot`: an optional `owner` {`intelligent`, `can_use`, `random`} warns when an intelligent owner leaves an item it could use (`can_use` names or `usable`) in its hoard, and when a random unintelligent monster carries a `magic` item. Idea from the 2e DMG, pp. 181-182.
- `tt.py rooms FILE.json`: each room needs timer, threat and treat (the tags prep reads on fights); warns outside 2-4 rooms, on no stake or wonder, on a third enemy room in a row, and on a hard room with damage, disruption and duration (1-6, prep's lever names) all at 1. Idea from ICRPG 2e Core, pp. 84-92.
- `tt.py tracker clock NAME N --unit turn|round` and `tracker clock tick [NAME] [--fail]`: turn clocks tick on each `next`, round clocks at the round wrap, a failed tick takes 2, and a clock at 0 prints "fires". Idea from ICRPG 2e Core, pp. 78 and 85.
- `tt.py session-end --seed S --die 6 --drop 1 --players A,B,C`: rounds left (dropped faces rerolled) and the final turns in seat order. Idea from ICRPG 2e Core, p. 75.
- `tt.py resize --level L --party N --foe LVL[:role]... --to M [--system]`: one foe per PC of difference, adding brutes then soldiers, cutting controllers and skirmishers first; refuses to cut a lone solo; prints XP and band before and after with the existing budget code. Idea from 4e D&D For Dummies (Wiley), pp. 85-87.
- `tt.py target FILE.json --seed N [--smart]`: the PC that marked the monster, then (with `--smart`) the clearest threat, then the easiest reach, then a seeded roll. Idea from 4e D&D For Dummies, pp. 137-138.
- `tt.py prep --hours H [--learning] [--first]`: warns on more fights than 1 an hour (0.75 with `--learning`; our default from 4e grid play); `--first` needs `## Prologue`, `## Intros` and a `bond:` line, and a later session with `--hours` wants `## Recap`. Idea from 4e D&D For Dummies, pp. 35-37 and 84.
- `tt.py playtest FILE.json`: a blind test needs a new group, an observer who answered no questions, a rule section on each question, a debrief with fun, trouble and improvements, and player counts. Idea from the Kobold Guide to Board Game Design (Kobold Press), pp. 89-90 and 118.
- 10 new tests; all caps and rates are ours and unverified.

## 0.13.0 (2026-11-26)
- `tt.py spell cost --tier 1-4 --power 1-4 [--mastered]`: cost is tier times power, capped at 16; mastered halves it (round down, floor 1); out-of-range values exit 2. Idea from ICRPG Magic (Runehammer), pp. 19 and 21.
- `tt.py spell check FILE.json`: homebrew spells (`tier`, `targets`, `range`, `duration`, `school`, `created`) against our own per-tier caps (`SPELL_CAPS` in tt.py), a creation cooldown (tier II a day, III a week, IV 30 days) and a learn cap (tier up to the spells known in that school, 4 at most). Idea from ICRPG Magic, pp. 19 and 23-24.
- `tt.py tracker effect NAME EFFECT ROUNDS`: a countdown effect on a combatant; each new round takes one off and it ends at 0. Idea from ICRPG Magic, p. 26.
- `tt.py rewards FILE.json`: a reward ladder fails when cadence (`cadence_sessions`) does not lengthen tier to tier or a tier has under 3 `triggers`; warns with no `gate`. Idea from ICRPG Worlds (Runehammer), pp. 8, 15 and 17.
- `tt.py vendors VENDORS.csv PRICES.csv [--wage N]`: fails when an item tier has no vendor, a rarer tier sits at an easier reach, or prices drop as tier rises; prints each price as days of wage. Idea from ICRPG Worlds, p. 16.
- `tt.py party [--roles a,b]`: PCs may list `roles`; warns on a PC covering every role and on a role nobody owns. Idea from ICRPG Worlds, p. 14.
- `tt.py table`: a `sub` column (`file.csv:dN`) names a nested table; its row count must equal its die faces. Idea from ICRPG Worlds, p. 68.
- `tt.py campaign`: `travel: unlimited` needs `travel_limit`; warns with no `nemesis` or one not tied to a roster PC. Idea from ICRPG Worlds, p. 66, and Vigilante City (Hit Point Press), p. 31.
- `tt.py villain`: `drive_die: dN` needs exactly N numbered actions (exit 2). Idea from Vigilante City, p. 31.
- `tt.py mob --count N --hp-each H HITS...`: each hit of H or more drops one member; prints members left and whether the mob routs (half or fewer, our number). Idea from Vigilante City, p. 32.
- `tt.py hack --system own|simple|secure --mods ...`: own is automatic, simple a check, secure an attempt; easy mods (wired, familiar, quiet) and hard mods (remote, foreign, combat, jammed) cancel pairwise to easy, normal or hard. Idea from Altered State (Runehammer), p. 38.
- `tt.py settlement card.json`: our own eight size bands (thorp to metropolis) with our population ranges, a civic kit per band and businesses each function needs. Idea from the Kobold Campaign Builder: Cities and Towns (Kobold Press), pp. 7-20.
- `tt.py favor --relation acquaintance|business|friend --risk low|moderate|high --seed N`: a seeded favor roll with our own odds; a low-risk favor is never major. Idea from Cities and Towns, pp. 182-185.
- 13 new tests; all wording, caps, bands and odds are ours and unverified.

## 0.12.0 (2026-11-26)
- `tt.py oneshot card.json`: a one-shot card with `bond` (professional, family, forced), `plot`, `finish` and `pregens` (`role`, 2+ `questions`, `stake`); fails on no bond, no finish, a pregen with no stake or under two questions; warns on shared roles and a finish that is only a payout. Idea from the Kobold Guide to Gamemastering (Kobold Press), pp. 80-82.
- `tt.py tpk --cause gm-error|bad-luck|player-error [--keep-pcs]`: a support script and a remedy per cause (refight or concede; a short, sure recovery group; let it stand or a costly return); refuses "lesson" and "reset". Idea from the Kobold Guide to Gamemastering, pp. 142-144.
- `tt.py prep`: an opposing NPC (`opposed: yes`) with fewer than two `where:` places warns; `villain` cards warn with no `absent:` (what they do if the party never comes) and on a single `where:`. Idea from the Kobold Guide to Gamemastering, pp. 62-63 and 112.
- `tt.py prep`: a bullet with `roll:` (one check gating progress, also in a new `## Obstacles` section) warns with no `on_fail:` of time, alarm, clock, cost or complication. Idea from the Kobold Guide to Roleplaying, p. 25.
- `tt.py alert init|raise|lower|show`: a dungeon alert track in `TABLEWRIGHT_HOME/alert.json` with 2 to 5 tiers, a reason per change, effects per tier and `--merge TIER:a+b` groups that join forces. Idea from the Kobold Guide to Dungeons, pp. 40-41 and 78-79.
- `tt.py prep`: a card with `## Rooms` or `## Dungeon` warns with no `## Rest` (`where:`, `cost:`). Idea from the Kobold Guide to Dungeons, pp. 75-76.
- `tt.py backlog backlog.json [--min 5 --max 15 --retell 3 --levelup]`: open hooks within a band, each with `worsens`, one tied to a PC or past event, retold hooks flagged, a what-changed prompt per hook at level up. Idea from the Kobold Guide to Plots and Campaigns, pp. 15-16.
- `tt.py prep`: fights may carry `memento:` (clue, loss, gain, plea, curse, known-foe); a card where no fight has one warns. Idea from the Kobold Guide to Plots and Campaigns, p. 14.
- `tt.py campaign`: optional `milestones` (discovery, reversal, change_in_view by session) fail out of order or at or after the climax and warn when one is missing; optional `org` warns on under 4 minion types and sergeants with no plan. Idea from the Kobold Guide to Plots and Campaigns, p. 4.
- `session-log` gains `snapshot:` and `restart:`; `review` warns when a log that ended mid-fight lacks either. Idea from the Kobold Guide to Plots and Campaigns, p. 19.
- `tt.py negotiate --start ATT --exchange MOD ...`: a multi-step negotiation, 2d6 per exchange, at most one attitude step each, talks break at hostile. `travel --navigate BONUS --seed N` rolls a getting-lost check per day off a known route; `--track-age DAYS [--rain --group N]` prints a tracking target. Idea from the D&D 5e Dungeon Master's Guide (2014), social interaction and wilderness survival.
- 10 new tests; all wording, steps and numbers are ours and unverified.

## 0.11.0 (2026-11-26)
- `tt.py calendar FILE [--drift 3]`: a world-day ledger per group; prints each group's timeline and warns when split groups drift 3 or more days apart. Idea from the 1979 AD&D Dungeon Masters Guide (time keeping, pp. 37-50).
- `tt.py hirelings FILE [--roll NAME --event E --seed N]`: hireling loyalty from pay against the going rate, treatment and the leader's charisma modifier; lists the events that call for a check (unpaid, abused, sent ahead, bribe, leader down) and rolls one. Idea from the 1979 AD&D Dungeon Masters Guide (pp. 169-170).
- `tt.py district FILE`: city district cards with watch strength, bribe cost, gate and curfew rules and the block's owner; warns on missing fields and prints a one-line card each. Idea from the Lankhmar GM guide (AD&D 2e).
- `tt.py chase [--lead --escape --rounds --table --seed]`: a seeded city pursuit, opposed d6 per round plus a complication from a built-in list or the user's table, ending when caught or escaped. Idea from the Lankhmar GM guide.
- `encounter --foe 3:brute` (or `"3 role:brute"`): foe roles, a role count, and a warning when 4 or more foes all share one role. Idea from the D&D 4e Dungeon Master's Guide.
- `tt.py prep`: fights and hazards may carry `treat:` (an edge the party can find); a fight with `threat:` or `diff:` but no `timer:`/`clock:` and no treat warns. Idea from ICRPG Master Edition (Runehammer), pp. 92-93.
- `tt.py prep`: a fight rated harder than the one before, or a climax, warns when it turns fewer than two of damage, disruption (`hazard:`, `terrain:`) and duration (`timer:`, `clock:`); `levers:` names them outright. Idea from ICRPG Master Edition, pp. 94-95.
- `session-log` gains an `ending:` line (countdown, hook, choice, ran-long); `tt.py review` counts endings by kind and warns when most ran long. Idea from ICRPG Master Edition, p. 82.
- `tt.py houserules`: entries may name a `situation` (or `trigger`) and `distinguishes`; two rules for the same situation that differ with no `distinguishes` warn. Idea from Arbiter of Worlds (Alexander Macris), ch. 13, pp. 81-82.
- `tt.py prep`: fights may carry `stakes: position|assets|character|party`; all rated fights at one level warn, a climax below character warns. Idea from Arbiter of Worlds, ch. 15, pp. 90-91.
- `session-log` gains `ended_mid_fight:` and `recap:` lines; `review` warns on a mid-fight stop and on a log with no recap. Idea from Arbiter of Worlds, ch. 10, pp. 61-62.
- `tt.py attendance ROSTER --present N [--dynamic collective|competitive|individualist]`: warns at half or fewer present and says how to handle absent PCs for the group's dynamic. Idea from Arbiter of Worlds, ch. 12, p. 77.
- `tt.py trap FILE`: each trap needs a trigger, detection, disable method, effect and a severity band (setback, dangerous, deadly); mostly deadly warns. Idea from the D&D 5e Dungeon Master's Guide (2014), ch. 5, pp. 120-122. No DCs or damage numbers included.
- `tt.py downtime FILE`: each activity needs a time cost and a money cost or sink; repeatable ones need an outcomes table; warns on no hook or one that replaces adventuring. Idea from the 5e DMG, ch. 6, pp. 127-132.
- `tt.py npcs`: a card tagged `major: true` also needs `ideal:`, `bond:` and `flaw:` (or `secret:`). Idea from the 5e DMG, ch. 4, pp. 89-91.
- `tt.py item`: an entry with `reward:` (a blessing, title or favour, not an item) needs a `condition` or `expectation`. Idea from the 5e DMG, ch. 7, p. 227.
- `tt.py villain`: optional `escape:` (how the villain avoids capture, planned in advance); warns without one unless `captured_ok: true`. Idea from the D&D 3.5 Dungeon Master's Guide, pp. 103-104.
- `tt.py fiveroom`: an area with `dynamic: yes` warns without `response` (alarm) and `plan` (left alone). Idea from the 3.5 DMG, pp. 46-47.
- `tt.py party`: optional `entry` (happenstance, rescued, remnant, errand); a PC with `joined_mid: true` and no entry warns. Idea from the 3.5 DMG, pp. 129 and 134.
- 18 new tests; all wording, steps and numbers are ours and unverified.

## 0.10.0 (2026-11-26)
- `tt.py safety`: optional `comfort` per player and topic (none, offscreen, limited, full) and `planned` levels; each topic takes the lowest player's level and a planned level above it fails. Idea from the D&D 3.5 Advanced GM guide (Dungeon Master's Guide II era, "Sensitive Subjects"). Empty `takebacks` or `info_flow` warn; idea from the D&D 3.5 Dungeon Master's Guide.
- `tt.py battle plan.json [--results]`: a mass battle played as three representative fights, each with a shape and a carry-over for a win, and a five-step result. Idea from the D&D 3.5 Advanced GM guide.
- `tt.py tracker init --timer N` and `tracker late`: a per-turn timer that delays a player who runs out. Idea from the D&D 3.5 Advanced GM guide.
- `session-log` gains `## Highlights` and `## Weak points`; `tt.py review logs` tallies them per player. Idea from the D&D 3.5 Dungeon Master's Guide.
- `tt.py prep`: `## Players` with `for:` tags (every player gets a moment) and `likely:` triage tags, from the D&D 3.5 Dungeon Master's Guide; `diff:` tags warn on a session with no easy or no hard fight, from the D&D 4e Dungeon Master's Guide.
- `tt.py houserules rules.json`: every rule needs a why; removals want an offset. Idea from the D&D 3.5 Dungeon Master's Guide.
- `tt.py fiveroom`: a climax may carry `tiers` (minimum, middle, full); warns on fewer than three or a minimum that needs a kill. Idea from the D&D 3.5 Advanced GM guide.
- `tt.py challenge card.json`: a skill challenge (goal, successes before failures, mixed skill kinds, a failure route, a shown score) from the D&D 4e Dungeon Master's Guide, with an optional progress pool, milestones and time limit from the Fallout 2d20 GM toolkit.
- `tt.py travel`: days and fatigue for an overland trip from pace, terrain, hours and route knowledge. Idea from the Fallout 2d20 GM toolkit; multipliers are ours.
- `tt.py table`: optional `when` column (moving, camped, any); all one state warns. Idea from the Fallout 2d20 GM toolkit.
- 10 new tests; all wording, steps and multipliers are ours and unverified.
- Skipped: faction reputation ladder (`heat standing` already covers it), scavenging-site builder (low checkable value), monster-role count per fight (needs a role field on every foe; later), single-path gate check (`mystery` covers most of it), cut scenes with consent, session-log recap line, 2d10 variance note (ludowright's).

## 0.9.0 (2026-11-26)
- `tt.py strength LEVELS --target-level N [--target-size 5]`: average party level (.5 rounds up) and a five-step strength label from headcount and level against the target; fails under 3 or over 7 players. Idea from the Adventurers League DM Guide 2.0.
- `tt.py loot file.json [--seed]`: gold split evenly with the remainder named; permanent items go to the agreed PC, else the interested PC with the fewest permanent items, ties by a seeded roll; consumables do not count. Idea from the Adventurers League DM Guide 2.0.
- `tt.py reaction`: an improvised NPC's first reaction, 2d6 plus `--mod` and `--approach`, in five bands of our own. Ideas from the Lankhmar GM guide (AD&D 2e) and the 1979 AD&D Dungeon Masters Guide.
- `tt.py heat show|crime|standing|cool`: a faction ledger with standing (-3 to +3, each change needs a reason) and heat that rises by 1 plus witnesses per crime, through five escalation steps (quiet, noticed, collector, enforcers, open hunt). Idea from the Lankhmar GM guide.
- `tt.py premise card.json`: core and twist, a hook layer that is not the same premise with the same root, a finish line for pursuit, an agenda per faction for a race, a losable witness or clue for investigation; warns on defend with no faulty intel or choice and an object found incomplete. Idea from the Game Ideas collection (the Big List of RPG Plots).
- `tt.py wander`: a random-encounter clock (`--every` minutes, 1 in `--chance`, `--hours`, `--budget`), `--placed` areas, and `--run` to roll distance, surprise for each side, reaction and whether the party can evade. All numbers are ours and configurable. Idea from the 1979 AD&D Dungeon Masters Guide.
- 7 new tests; wording, bands and thresholds are ours and unverified.
- Skipped: campaign premise-rut check, premise and twist tables for `table combine`, two-plot physical/personal pairing, district cards, henchman hiring, forced march (outside the six asked for).

## 0.8.0 (2026-11-26)
- `encounter`: `--wave ROUND:COUNTxFOE[:removed_by]` reinforcements with their own XP and band, a finite `--pool`, `--prep` steps that remove waves (warns when one removes nothing), `--morale`, and `--smart` foes warn with no `--escape`. Ideas from A Goblin's Tale (DM guide) and the Book of Challenges.
- `encounter --hazard`: identical hazards count barely more than one (each repeat adds a tenth); `prep` warns on repeated hazard names. Idea from the Book of Challenges.
- `table --die N`: warns when rolls do not run 1 to the die's faces; tables without a `kind` column (step tables) now check too. Idea from the Campaign Planner.
- `threads`: `(opened: session N)` tags; open threads older than `--stale` sessions (default 3) warn. Idea from the Campaign Planner.
- `campaign`: optional `events` (trigger and level each) and a `climax` with trigger, level, session and foreshadowing `signs` scheduled before it (`--signs`, default 3). Idea from the Campaign Planner.
- `fiveroom`: optional puzzle `hints` (with a `baseline:` one) and `reward`. Idea from the Book of Challenges.
- `tt.py session-log`: a session log template whose threads feed `threads`. Idea from the Adventurers League DM Guide 4.0 and the Campaign Planner.
- 9 new tests; wording and thresholds are ours and unverified.
- Skipped: AL party-strength overlay and loot split (more than a small item), a separate set-piece command (folded into `encounter --wave`).

## 0.7.0 (2026-11-26)
- `tt.py mystery`: each conclusion needs 2 clues (3 is safe) a typical party can find, 3+ suspects, and an opening scene that does not point only at the culprit. Idea from the Kobold Guide to Game Design (p. 158-162).
- `tt.py safety`: a cut call, a brake call, a debrief of 10+ minutes, content warnings for lines and veils, and every player confirmed (`--party`). Idea from Beyond Role and Play (the Hamlet safety report, Wieslander).
- `item`: optional `cost_axis`, `uses`, `unpredictable`, `bypasses` and `friction`; old files still pass. Idea from the Kobold Guide to Magic (p. 29-36, 59-60, 83-88).
- `tt.py table combine`: roll 2 to 4 checked tables of 6+ rows together, seeded, no repeats while the tables allow. Idea from the AEG Ultimate Toolbox (p. 353).
- 5 new tests; wording and thresholds are ours and unverified.

## 0.6.0 (2026-11-26)
- `tt.py hooks`: city hook decks (shape, district and stakes tags; two choices per plot hook; followups for framed, accused, mistaken and ambush hooks; rumours keep a separate truth; shape and colour mix). Ideas from Johnn Four, 650 City Encounters (p. 2-45) and Goodman Games, GM Gems (p. 8-9).
- `tt.py tavern`: tavern and inn cards by role (map dot, plot point, encounter, adventure), a house special, a map that fits the expected play, two-sided conflicts, hooks that say where to go, stock encounter variety and a hook per PC. Idea from the RoleplayingTips Inns, Taverns, Restaurants Design Guide (p. 13-52, 139-140).
- `tt.py venues`: taverns, restaurants and inns for a population, with `--anomaly` for a story reason. Same guide (p. 40).
- `tt.py party`: PCs tied to two others and to the main plot; every planned reveal has a fallback. Idea from Panshin, The Game Master (p. 21-24, 153-154).
- 4 new tests; wording and thresholds are ours and unverified.

## 0.5.0 (2026-11-26)
- `tt.py villain`: villain cards (want, public face, reach, indirect harms, offers with more than one option). Idea from Johnn Four, 7 Ways to Improve Your GMing (p. 13-14, 20).
- `tt.py twist`: planned twists need a workaround when they remove an ability, spread over axes and include a positive one. Idea from McDonald, Plot Twists (p. 4-8).
- `tt.py campaign`: PC plotlines, adventure phase and reason, written-out NPCs stay out, opposition, aftermath after major adventures, payback payoffs. Idea from Johnn Four, Campaign Creation Guide (p. 59, 93, 122-133).
- `prep`: optional `## Clock` with a consequence per step and a `shown:` line. Idea from Wick, Play Dirty.
- 4 new tests; wording and thresholds are ours and unverified.

## 0.4.0 (2026-11-26)
- `tt.py table`: random encounter table check (roll gaps and overlaps, fight share, unavoidable easy fights). Idea from Nerzugal's Dungeon Master Toolkit (travel tables).
- `tt.py item`: magic items pair each boon with an equal or stronger drawback. Idea from Nerzugal's Dungeon Master Toolkit.
- `encounter --mission --clock --healers`: warnings for kill-only fights, missing or long clocks, and healing foes. Idea from How to Run Fast and Exciting Combats (2.02, 2.10).
- `fiveroom`: puzzle `fail_cost`, `lock_in`/`reset`, `min_players`; climax `immune` without `weakness`; setback plus climax XP over `fight_budget`. Ideas from Nerzugal's Toolkit, Bill Webb's Book of Dirty Tricks and 5 Room Dungeons.
- `prep`: `## Hazards` need a warning; lethal threats need a tell and may not be hidden; false leads fewer than real ones, each with an ending. Ideas from Nerzugal's Toolkit and Bill Webb's Book of Dirty Tricks.
- `world`: optional nation (internal and external conflict), society (leader, goal, rule) and city (theme, food, shelter, shop, twist) cards. Idea from the Kobold Guide to Worldbuilding.
- 7 new tests; wording and thresholds are ours and unverified.

## 0.3.0 (2026-11-26)
- `tt.py world`: setting card check (6 to 8 traits, each anchored to a place, NPC or faction). Idea from Shea, The Lazy Dungeon Master (ch. XIV).
- `tracker --public`: players' board with damage taken and no HP; `+` marks who is on deck. Ideas from The Lazy Dungeon Master and Johnn Four, How to Run Fast and Exciting Combats (3.04).
- `tt.py combat-log`: turn times of a real fight from a CSV, flags players over 90 s a turn. Idea from How to Run Fast and Exciting Combats (1.01).
- `tt.py threads`: open story promises, latest first, `--finale` check. Idea from Walmsley, Play Unsafe (p. 43-47).
- `tt.py npcs`: three-line NPC card check. Idea from Johnn Four, 3 Line NPCs.
- 7 new tests; wording and thresholds are ours.

## 0.2.0 (2026-11-26)
- `tt.py prep`: checks a session prep card (opening, three leads, NPCs with current goals, a way out of each fight) with 2 tests. Idea from Shea, The Lazy Dungeon Master (session prep and combat chapters); the checks and wording are ours.
- `tt.py fiveroom`: checks an adventure plan against the five-role arc (entrance, puzzle, setback, climax, reward) with 2 tests. Idea from Johnn Four, 5 Room Dungeons (method section); thresholds are one GM's advice, unverified.

## 0.1.1 (2026-11-25)
- Licence fixes: encounter budgets credited to Pathfinder and Starfinder GM Core, ORC notice added, SRD 5.2.1 with the exact CC-BY-4.0 attribution.
- Full eval suite results in TESTS.md.

## 0.1.0 (2026-11-25)
- First version: hub skill (encounters, table tracker, characters, minis and maps routing), references for encounter math, the character schema and minis, `tt.py` (encounter, budget, tracker, sheet, check, licence) with 12 tests. An eval found `--foe 0.25` refused; decimal CRs are accepted. Starfinder character and mini pipelines stay in their project; tablewright routes to them as the first system adapter.
