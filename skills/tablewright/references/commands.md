# Commands: what each one reads

One section per command, grouped by what you are doing. Print only the ones you need: `tt.py about NAME [NAME...]` (`tt.py about advice` for the last section). Flags in full: `tt.py NAME --help`.

- Files are JSON unless a sentence says CSV or a markdown card. A name in code before braces is a key: `foes` [{`name`, `hp`}] is a list of objects.
- "Fails" and "errors" mean exit 1 or 2, "warns" and "wants" mean a line to read. A check says what is missing; you and the person decide.
- `--seed N` repeats a roll.
- Numbers, odds and defaults are our own unless a section names a rulebook, and flags or fields change most of them.

## Fights

### encounter

- `tt.py encounter --system pf2e --party 4 --level 3 --foe 5 --foe 2 --foe 2` gives total XP, the threat band and what the next band needs. It exits 1 when a foe is more than 4 levels above the party.
- `--mission rescue --clock 4 --healers 1` gives warnings for a kill-only goal, a goal with no round limit, a clock outside 1 to 5 rounds, and foes that heal.
- Reinforcements: `--wave 3:2x1` (round 3, two level-1 foes; add `:bridge` if the prep step `bridge` removes it), `--pool N` warns when waves draw past the defenders, `--prep bridge` marks done prep (warns when it removes no wave), `--morale half` says when foes retreat (warned when waves have none), `--smart` warns without `--escape`. `--hazard L` adds hazards; identical ones count barely more than one.
- `encounter` is the real math.
- `encounter --foe 3:brute`; prints a role count, warns when 4+ foes share one role.
- `encounter --count-foe 2d4x1` (min, mean, max XP; warns when the max tops the deadliest band).
- `encounter --solo` wants `--tactics`, `--fallback`, `--terrain`; over 12 foes with no `--wave` warns (waves of about 8); `--throng 10x2` counts 10 weak foes as one crowd of level or CR 2.
- `encounter --spike 30 --pc-hp 24` warns when one foe's burst can drop a PC from full.
- `encounter --boss-dpr 30 --pc-hp 24,31,40` warns when the boss's all-hit round drops the lowest PC from full.
- `encounter --protect pillar:3:20 --attackers 4:6` prints the round each object breaks; `encounter --wave ... --waves` sums the fight as one no-rest day against 3 x moderate.
- `encounter --buff-source idol`, `--scale 3:0,6:1`, `--trigger bloodied`.
- `encounter --hearts 60 --hearts 40 [--rounds 3]`.
- `encounter --exit "safe room"`: above the top band with no exit warns.
- `encounter --hazard 3 --hazard-type fire --immune fire` warns the hazard hurts only the party.
- `encounter --retreat 5:0.5` (XP now and on return), `--ally-at 3:Smith --ally-if rescued`.
- `encounter --card e.json` (`encounters` [{`type` combat|roleplay|puzzle, `function` [hook|obstacle|prospect], `point` endpoint|turning|intermediate, `arc`, `random`, `outlives`}]).
- `encounter --cascade c.json --context wilds|road|city|dungeon --terrain T`.
- `encounter ... --phase TERRAIN [--summons a,b]`.

### budget

- `tt.py budget --system 5e --party 4 --level 5 --threat moderate` gives the XP to spend and sample foe counts. Tables and sources: [encounters.md](encounters.md).

### tactics

- `tt.py tactics foes.json` turns 5e stat blocks into a role, target rule, opening move and retreat point. Input and method: "Read the stat block" in [encounters.md](encounters.md).

### target

- `tt.py target pcs.json --smart --seed 1` (`pcs` [{`name`, `marked`, `threat`, `reach`}]).

### resize

- `tt.py resize --level 3 --party 4 --foe 3:soldier --foe 3:controller --to 3` (adds brutes, soldiers; cuts controllers, skirmishers; a lone solo needs a level change).

### convert

- `tt.py convert foes.json --levels 1-3`: old-edition foes as 5e stand-ins ({name, treat_as, cr, tweaks, boss}); warns on 3+ untweaked clones and CR over top level + 2 without `boss`.

### template

- `tt.py template --cr 1/4 --delta 2` or `--scale 1.5` (5e ladder 0, 1/8, 1/4, 1/2, 1..30, rounds up, exit 1 below 0, `--template` twice warns).
- `template --adjust elite|weak --level 3 [--party-level 3]` (pf2e/sf2e level shift).

### variant

- `tt.py variant v.json` ([{`base`, `axis` [damage_type, immunity, control, dot, ...], `keeps`, `tell`, `counter`, `role`}]; control or dot needs a counter, damage type or immunity a tell, more than one axis warns).

### burst

- `tt.py burst b.json` (`target` {`ac`, `hp`}, `attackers` [{`bonus`, `damage`, `first_strike`, `attacks`}]): warns at 75% of HP in round one, fails at 100%.

### threshold

- `tt.py threshold --party 4 --apl 3 [--shield 1]`: damage in one round to break a set piece, a guide only.

### fightcard

- `tt.py fightcard f.json` (`tiers` [{`tactics`, `roster`}], `hatches` [{`trigger`, `effect`}], `boss`).
- More in [subsystems.md](subsystems.md).

### foeprep

- Input in [subsystems.md](subsystems.md).

### defeat

- Input in [subsystems.md](subsystems.md).

### hazard

- `tt.py hazard h.json` (`goal`, `counters` [{`name`, `start`, `cap`, `per_round`, `extra_if`, `lowered_by`}], `deadlines` [{`what`, `round`}], `order`) prints each counter's cap round.
- `hazard h.json --party 4` reads counter `start_per_pc`, `cap_per_pc`, `notice_dc` and `identify_dc` (identify not above notice warns), `banish` (wants `on_fail`) and `idle_until`.

### objective

- `tt.py objective rooms.json --gate rune:3 --kill-list a,b,c` (rooms `flags`, foes by name; unreachable ones warn).
- `objective --hold-rounds 5 [--wipe-counts]`.
- More in [worlds-loot.md](worlds-loot.md).

### threats

- Input in [subsystems.md](subsystems.md).

### mob

- `tt.py mob --count 6 --hp-each 5 7 2 5` (each hit of 5+ drops one; routs at half or fewer).

### morale

- `tt.py morale --rating 12 --mod leader=2 --mod losses=-3 --seed 4` (2d10 over the modified rating breaks; `--roll` for a table roll).
- `tt.py morale --leader-cumulative 20 [--seed 3]` (flee chance +N% a round after the leader falls: cumulative odds per round, a seeded roll naming the round they flee).
- `morale --break 12` (a third of starting units) and `morale --dice 2d6 --rating 1 --bands "rout<=4,fall back<=7,hold"`.
- `morale --outnumbered 2 --allies 3 --foes 6` (no roll).
- `morale --recover 3 --day 5`.

## At the table

### tracker

- The basics are in the skill itself, under "At the table": init, next, hit, heal, cond, add, show, `--public`.
- `tt.py tracker init ... --timer 60`, then `tracker late` marks the current player delayed and moves on. The GM may pause the clock while looking things up.
- `tt.py tracker effect Orc "on fire" 3` counts down a round each new round and ends at 0.
- `tt.py tracker clock Fuse 3 --unit turn`. `tracker clock tick Fuse --fail`; at 0 the clock fires.
- `tracker poison NAME POISON a,b,c [ROUNDS]` (a stage per interval at the round wrap, ends past the last; `tracker poison cure NAME`); `tracker countdown NAME d6 --owner COMBATANT` (turns down one on the owner's turn, fires at 0).
- `tracker poison ... --save-each --dc 15 --potency up|down` (a save every round, DC +/-2); poison cards take `potency` and `shelf_life`/`age` in days.
- `tracker poison ... --damage 1d6 --potency up --shelf-life 10 --age 12`.
- `tracker curse NAME CURSE [steps] --stack 3 [--clear-flag F] [--upkeep 24h]`, `curse clear NAME CURSE F`. `tracker rest NAME [--failed]`.

### combat-log

- `tt.py combat-log fight.csv` reads `actor,start,end` in seconds: total time, GM share, median and longest turn per actor, and who runs over 90 s a turn (`--budget`, `--gm NAME`).

### session-end

- `tt.py session-end --seed 3 --die 6 --drop 1 --players Ann,Bo,Cy`.

### groupcheck

- `tt.py groupcheck --party 4 --successes 2` (or `--roll --dc 12 --bonus 2,5 --seed N`): more than half, some or none, and where each result starts the next scene.

### improvise

- `tt.py improvise --gut no|maybe|sure [--system pf2e --level 3]`.

### odds

- `tt.py odds "Is the duke home?" --likely`.
- `odds Q --shown safe|risky|deadly` (describe one level, roll the true odds).

### contest

- `tt.py contest --a 2 --b 1 [--preset joust|archery]`.

### challenge

- `tt.py challenge card.json` (`goal`, `successes`, `failures`, `skills` with `kind`, `on_fail`, `shown`; optional `pool` with `milestones` [{`at`}], `minutes` and `limit`) fails on no goal, under 3 skills or no failure route, and warns on one skill kind, a hidden score or a time limit shorter than a flawless run.
- `challenge` skills may carry `max`, `requires`, `assist` (scores nothing) and the card `outcomes` {successes: text}; caps that cannot reach the target fail, an uncapped skill that can finish alone warns.
- `challenge` takes `on_fail_time` (minutes a failure costs, checked against `limit`) and `lead_in` {`dc_shift`} (over 5 warns).
- `challenge` takes `tiers` [{`dc`, `gain`}, {`under`, `gain`: -1}], `bonus`, `checks_per_round` and `complications` [{`round` or `every`, `effect`, `warning`, `removes`, `stop`}] and prints the expected rounds at an average roll.

### reaction

- `tt.py reaction --approach friendly|neutral|hostile --mod N` rolls 2d6 into hostile, wary, neutral, open or helpful. Only for NPCs made on the spot.
- `reaction --rank-gap 2`.
- `reaction --asked 2 --best-case open --worst-case wary`.

### tpk

- `tt.py tpk --cause gm-error|bad-luck|player-error [--keep-pcs]` prints the support script and remedy (refight or concede; a short, sure recovery group; let it stand or a costly return). A wipe is never a lesson; those causes are refused.
- `tt.py tpk --reason dramatic|reckless|complacent`.
- `tpk --capture cells --taken swords`.
- `tpk --reprieve`.

### rulings

- `tt.py rulings [add --question Q --call C --source S --revisit] [--revisit] [--find T]`.

### houserules

- `tt.py houserules rules.json` (list of `rule`, `kind` add/change/remove, `why`, `offset`, `review_after`) fails a rule with no why and warns on a removal with no offset or a rule with no review date.
- House rules may add `situation:` and `distinguishes:`; same situation ruled two ways warns.
- `houserules` reads `slump`, `slump_after`, `rebuild`, `misread`.
- `houserules` {`rules`, `dice_norms` {`in_view`, `cocked`, `ambiguous`}}.

### attendance

- `tt.py attendance roster.json --present N --dynamic collective|competitive|individualist` warns at half or fewer and says what absent PCs do.
- `attendance R --present N --roles [--session N]`.
- `attendance roster.txt --leaves [--combat]`.

### hack

- `tt.py hack --system own|simple|secure --mods wired remote`; easy and hard mods cancel in pairs.

## Session prep

### prep

- Before a session, write a card in markdown with `## Opening`, `## Leads` (three bullets), `## NPCs` (`Name: what they want now`) and optional `## Fights` (each with `out: ...`, a way the fight can end before anyone dies or flees), then `tt.py prep card.md`. It exits 1 on a missing opening, the wrong number of leads (`--leads N` to change) or an NPC without a goal, and warns on a fight with no way out. Optional `## Hazards` bullets need `warned: where players learn of it`. A fight or hazard marked `lethal` needs a `tell:` (warns) and fails when also `hidden: yes`. Leads tagged `(false)` should be fewer than real ones and carry `ends: how players learn it is a dead end`. A `## Clock` lists `step: what happens` lines plus a `shown:` line saying how players see it tick. Keep the card short: prep what the table will actually touch.
- Prep cards may add `## Players` (`Name: hook`) and tag leads, fights, hazards and `## Scenes` bullets with `; for: Name`, `; likely: definite|possible|unlikely` and on fights `; diff: easy|moderate|hard`: a player with no moment warns, no definite item or mostly unlikely ones warn, three or more rated fights with no easy or no hard one warn.
- Fight pressure in `prep`: tag fights `treat:` (an edge to find) or `timer:`; a harder fight or climax should turn two of damage, disruption (`hazard:`/`terrain:`), duration (`timer:`), or say `levers: a, b`. Fights may add `stakes: position|assets|character|party` (vary them; a climax risks character or party).
- A bullet with `roll:` (one check that gates progress; list them under `## Obstacles`) wants `on_fail:` time|alarm|clock|cost|complication; fights want a `memento:` (clue, loss, gain, plea, curse, known-foe) on at least one; an NPC tagged `opposed: yes` wants `where:` with two or more places; a card with `## Rooms` or `## Dungeon` wants `## Rest` with `where:` and `cost:`.
- `prep --hours 4 [--learning]` (1 fight an hour, 0.75 for new players; a 4e-grid number, our default). `prep --first` (`## Prologue`, `## Intros` with `bond:`), else `## Recap`.
- `prep` reads `## Flow` (`- id: text -> a, b; rules: chase`; `start` and `finish` required; dead ends and unreached scenes fail, a single path warns, `rules:` print as a cheat sheet), `hours: N` on the card and `## Break` (`at: 2; goal_check: fallback ending`; 4+ hours with no break warns). `## Scenes` with `### Title` each want `purpose:` (one sentence) and `closing:`; then `## Session` needs `purpose:` and `closing:`; `type: combat` wants `victory:` and `failure:`; water, ice, falling, fire, poison, grapple or chase with no `rules:` warns. `--weak dialog,weather` warns on scenes missing those fields, `--strong description` on fields over 40 words. `--review [--short] [--party char.json]` runs proofreader (stats, treasure), director (each scene linked by `from:` or `next:`) and playtester (flight, teleport or scrying vs scenes with no `bypass:`); short on time, drop proofreader, then playtester, director last. NPC bullets may carry `thread: for Name`; once any does, a player with no thread warns.
- `prep card.md --rotation` (fight `type:`), `--purpose` (fight `purpose:`; show-villain needs `escape:`, warning needs `clues:`), `--end 22:30 --climax-min 45`.
- `prep --cues [N]` wants N leads with `cue:` (default 3).
- `prep card.md --players pl.json` (scenes `serves:`, `lead:`; players `wants`, `engagement`) or `--finale [--pcs]` (scenes `conflict:`; ## Finale `beat:` mayhem|duel|resolution, `pc:`, `opponent:`).
- More in [subsystems.md](subsystems.md).

### threads

- Keep a `## Threads` list of promises and planted objects (`- thing: open` or `- thing: paid`); `tt.py threads card.md` lists the open ones latest first, the usual payoff order, and `--finale` exits 1 while any is open. Tag `(opened: session N)` and open ones older than `--stale 3` sessions warn (`--session` sets now).
- `threads t.md --spotlight [--pcs a,b]` (bullets `pc:`, `kind: conflict`, `opposes:`).

### session-log

- `tt.py session-log --session N` prints a log template (present, summary, NPCs, places, loot, threads, next opening) whose threads feed this check.
- The `session-log` template has `## Highlights` (`scene; players; payoff`) and `## Weak points` (`scene; players; problem; fix`).
- Session logs take `ending: countdown|hook|choice|ran-long`, `ended_mid_fight:` and `recap:`.
- Session logs that end mid-fight want `snapshot:` and `restart:`.
- The session log has `## Learned` (`Player: a; b; c`).
- `session-log --roster Ana:3,Bo:1` and `--sheet --width 2`.

### review

- `tt.py review logs/*.md` tallies both per player, lists the fixes and warns on a player with no highlight.
- `review` counts endings and warns on missing recaps.
- `review` warns on a player in 3+ logs who never logs one.

### cadence

- `tt.py cadence --every-days 14 --hours 6 --phase brainstorm=1 write=3` adds 20% slack and exits 1 with the shortest interval that fits.

### islands

- `tt.py islands i.json` (band start|middle|end, kind, `at`, 2+ `entries`; `islands move FILE NAME --to PLACE`).

### handouts

- `tt.py handouts h.json` wants a `purpose` and an in-world `sender` per handout and a `recap` once `sessions_away` is 2+.

### safety

- `tt.py safety plan.json --party party.json` fails with no `cut_call` or a PC's player (`player`, else `name`) missing from `players_confirmed`, and warns on no `brake_call`, `debrief_minutes` under 10, or lines and veils with no `content_warnings`.
- A safety plan may add `comfort` ({player: {topic: none|offscreen|limited|full}}) and `planned` ({topic: level}); each topic is set at the lowest player's level, a planned level above it fails, an unrated planned topic warns. Empty `takebacks` or `info_flow` warn.

### cuts

- `tt.py cuts c.json` ({`pcs`, `knowledge_rule`, `cuts` [{`group`, `tag`, `ends`}]}).

### table

- For random tables, `tt.py table travel.csv` (columns `roll,kind,difficulty,avoidable`, rolls like `1-4`) exits 1 on rolls with no row or overlaps, warns when rolls do not run 1 to a standard die (`--die N` to name it; step tables without `kind` work) and warns when fights fill over 35% of the die (`--max-fight`) or an easy fight cannot be avoided. `tt.py table combine a.csv b.csv [c.csv d.csv] --seed N --count K` rolls 2 to 4 tables together (each checked, 6+ rows) and prints K combinations without repeats while the tables allow.
- `tt.py table check t.csv --dice 2d10` (gaps, overlaps, each row's chance); `tt.py table lint enc.json` (each entry needs `hook`, `truth`, `check`, `morale`).
- A `table` CSV may add a `when` column (moving, camped, any); all one state warns.
- A `table` CSV `sub` column names `file.csv:dN`; the sub-table must have N rows.
- `table` takes an optional `side` column (party, residents, both) and warns when nothing troubles the residents.
- `table m.csv --band` (columns `power`, `severity` as a number or none..catastrophic) fails when a stronger row is milder.
- `table combine a.csv b.csv --filter size=large` keeps matching rows (blank or `any` match all; `|` lists several).
- `table roll t.csv [--columns] [--count N]` (d1000 as three d10s).
- `table t.csv` `origin` column for route or water rows.

## Campaigns and stories

### campaign

- `tt.py campaign plan.json` checks a campaign: every PC in `pcs` has an adventure on their `plotline`, each adventure has `phase` and `why`, no NPC returns after an adventure that `writes_out` them, and it warns on no `opposed_by` or `opportunist`, a `major` adventure not followed by an `aftermath`, and `payback` NPCs with no `payoff`. Optional arc: `events` each need `trigger` and `level`; a `climax` needs `trigger`, `level` and `session`, with `signs` (`text`, `session`) all before it (`--signs 3` wanted).
- `campaign` plans may add `milestones` [{`kind` discovery|reversal|change_in_view, `session`}] (in that order, before the climax) and `org` {`minions` (4+ types), `sergeants` [{`name`, `plan`}]}.
- `travel: unlimited` needs `travel_limit`; when `travel` or `nemesis` is set, a missing `nemesis` {`name`, `pc`} or one not tied to a roster PC (`roster` or `pcs`) warns.
- `campaign` warns on an adventure after the first with no `link`, a plan with no `guide`, an adventure `level` 2+ over `party_level` without `warned: true`, and a `motif` in under a third of the adventures' `beats`.
- `campaign c.json --pacing` (`sessions` [{`advances`, `stake_raise`, `hook`, `finale`, `scenes` [{`kind` plot|side|combat, `deadly`, `warning`}]}]).
- `campaign c.json --epic` (`epic` {`pcs`, `jobs`, `goals`, `judge`}).

### arc

- `tt.py arc a.json` (`chapters` [{`level`, `gold`}]: levels never drop, at most +2, finale gold share).

### backlog

- `tt.py backlog backlog.json` (hooks with `text`, `status` live|back-burner|dropped, `worsens`, `tie` pc:Name or past:event, `heard`) warns outside 5 to 15 open hooks (`--min`, `--max`), on no `worsens`, no tied hook, and a live hook heard over 3 times (`--retell`). `--levelup` prints a what-changed prompt per hook.

### hooks

- City hook decks: `tt.py hooks deck.json` (rows with `text`, `shape`, `district`, `stakes`, `choice`, `followup`, `rumour`, `truth`) wants every tag, two choices on plot hooks, a followup on framed, accused, mistaken or ambush hooks and a truth behind each rumour.
- More in [worlds-loot.md](worlds-loot.md).

### premise

- `tt.py premise card.json` (`type`, `core`, `twist`, `root`, `hook` {`type`, `root`}, `finish_line`, `factions` [{`name`, `agenda`}], `at_risk`, `faulty_intel`, `choice`) fails on a missing core or twist, a hook layer that is the same premise and root, pursuit with no finish line, a race without an agenda per faction, or an investigation with nothing that can be lost.
- More in [worlds-loot.md](worlds-loot.md).

### develop

- `tt.py develop hook.json`: origin, why_now, if_ignored, 2+ tier variants each with encounters (warning, bystanders) and rewards (where or from).

### twist

- `tt.py twist twists.json` checks planned twists (`text`, `axis`, `sign`, `removes`, `workaround`): a twist that takes an ability away needs a workaround, all on one axis warns, none positive warns.
- `twist p.json --prophecy` (`kind` if|when, `goal`, `symbols` [{`symbol`, `referent`, `hints`}]).
- `twist --briefing`: a twist in which the mission briefing is wrong.

### villain

- Villains go one per `## Name` section: `tt.py villain card.md` wants `wants:`, `public:`, `reach:` (why the party cannot just attack), two or more indirect `harm:` lines, and offers written `offer: option (serves: how it helps them) | option (serves: ...)`.
- Villains may add `escape:` (or `captured_ok: true`).
- Villains want `absent:` (what they do if the party never comes) and two `where:` places. Keep the villain moving off-screen and jump-cut dull travel.
- Villains with `drive_die: dN` list numbered actions `1.` to `N.` (else exit 2).
- `goal:` lines each want a `meet:` naming them, and 3+ `meet:` lines before the showdown.
- `villain --escapes`.
- `villain v.md [--clues c.json]` (`stimuli:`, `weakness:` need `clue: ..; reveals: K`).
- `villain v.md --scheme` (`motive: envy because ...`, `side_goal:`, `step: ...; interrupt: ...`, `if_wins:`, `stop:`, `hireling:`/`henchman:`/`lackey:`).
- `villain card.md --org|--interview|--key`.
- More in [subsystems.md](subsystems.md).

### recurring

- `tt.py recurring v.json` (`stages` [{`act`, `threat`, `escape`}], `ends_when`).

### rival

- `tt.py rival r.json [--day N]` (members with `watches` and `bond`, `principles`, tactics with a `kind` and a `tell`, a dated `timeline` of site states, `arrival_day`, `foreshadow`).

### triggers

- `triggers t.json` ([{`if`, `then`, `bound` true|false, `offstage`, `visible`}]).

### endings

- `endings e.json` (`flags`, `removes`, `endings` [{`when`, `uses`}]; every combination covered).

### act

- `tt.py act a.json` (`system`, `pcs`, `split`, `start_level`, `quests` [{`xp`, `gate`, `min_level`}]).

### rollout

- `tt.py rollout r.json` (3+ `stages` [{`session`, `gate`}], `off_switch`).

### calendar

- `tt.py calendar days.json` ({"groups": {name: [{day, event}]}}) prints each timeline and warns when groups drift `--drift 3` days apart.
- `calendar --holidays`.
- `calendar --reckonings`: older calendar reckonings with their offsets, and a dated clue that needs converting.

### playtest

- `tt.py playtest log.json` (`new_group`, `questions` [{`text`, `answered`, `section`}], `debrief` {`fun`, `trouble`, `improvements`}, `player_counts`).

## Adventures and dungeons

### fiveroom

- Entrance, puzzle, setback, climax, reward (a role is a step, not one map room). `tt.py fiveroom plan.json` exits 1 on roles out of order, not exactly one climax near the end, a puzzle with under two solutions, a setback that costs nothing, or a climax with no non-damage lever; it warns on a missing earlier clue, missing climax terrain, no twist or hook in the reward, areas 1 and 2 in the same mode, and planned minutes outside 120 to 240. Fields: `role`, `mode`, `solutions`, `clue_in` (area number), `fail_cost`, `lock_in` and `reset`, `min_players`, `cost`, `lever`, `terrain`, `immune` and `weakness`, `twist` or `hook`, `minutes`, `xp`; plan-level `party` and `fight_budget`. Puzzles warn without a `fail_cost` and fail when they lock in with no reset or need more players than the party; a climax foe `immune` with no `weakness` warns; a puzzle with `hints` or `reward` warns on no hints, no `baseline:` hint or no reward; setback plus climax `xp` over `fight_budget` warns. Hand the map to mapwright with the roles marked on its rooms; keep loops around the critical path.
- A `fiveroom` climax may carry `tiers` {`minimum`, `middle`, `full`}; fewer than three, or a minimum that needs a kill, warns.
- Fiveroom areas with `dynamic: yes` want `response` and `plan`.
- `fiveroom plan.json` with `shape: nine` and `nodes` [{`id`, `links`, `end`}] (9 nodes, all reachable, 3+ routes start to end, dead ends warn).

### adventure

- `tt.py adventure a.json --pillars` (`scenes` [{`name`, `pillar`, `optional`}]).
- `adventure a.json --pacing pendulum|pit|vise` (scenes `difficulty`, `rest: true`, pit spike `escape: true`).
- `adventure` scenes with `check` {`success`, `fail`} naming the same place warn as a fake choice.
- `adventure a.json --elements` (`backstory.reveal_at`, `unique_foe`, `obstacles` [{`solutions`}], `clock`, `milestones`, `last_milestones`, `lead_on`) and `--info` (`info` {`known`, `learned`, `understood`}).
- `adventure a.json --twists 3 --epilogue --hook`.
- `adventure a.json --day [--cap 12]` (scenes `difficulty`, `rest` short|long).
- `adventure a.json --matrix time` (`events` [{`name`, `date`, `where`, `readings`}]).
- `adventure a.json --false-patron` (`patron` {`motive`, `knows`, `intermediaries`, `betrayal_trigger`, `escape`, `tell`}).
- More in [subsystems.md](subsystems.md).

### oneshot

- `tt.py oneshot card.json` (`bond` professional|family|forced, `plot` duty|heist|investigation|survival|other, `finish`, `pregens` with `role`, 2+ `questions`, `stake`) fails on no bond, no finish, a pregen with no stake or under two questions; warns on shared roles or a finish that is only loot.
- `oneshot` `encounters` [{`name`, `twist`, `finale`}]: about 3, twist in the middle, finale last.
- `oneshot` `party` {`min`, `max`}, `required`, `roles_min`, `thefts` [{`item`, `pc`, `heads_up`}].

### short

- `tt.py short s.json` (`site`, `system`, `tiers` [{`level`, `party`, `foes`, `cache`}]; prints each tier's XP and threat, warns when the cache does not grow).

### rooms

- `tt.py rooms rooms.json` (`rooms` [{`name`, `timer`, `threat`, `treat`, `stake`, `wonder`, `enemies`, `difficulty`, `damage`, `disruption`, `duration` 1-6}]).
- `tt.py rooms --keys rooms.json` (rooms take `locks`, `keys`, optional `exits` [room names] with the first room as the entrance): flags a lock with no key, a key with no lock, a key in the room it unlocks, a key reachable only through its own lock.
- With `--keys`, `--pieces`, `--routes`, `--schedule`, `--muffle`, `--teleport`, `--hooks` or `--shift`, a file whose rooms have no timer, threat, treat, stake or wonder at all gets that one check and a line that says so. One such field anywhere makes the file a pacing plan, checked in full.
- `rooms --keys` also checks every room with `entry: true` (several allowed), a lock given as a list (`locks: [["red", "blue"]]`, all keys needed) and room `foes: [{name, flee_to, keys}]`: fails a `flee_to` room that does not exist, warns when the foe flees behind a lock its room holds no key for, or carries a key past that key's lock.
- `rooms` warns on a `roleplay: true` room with no `fallback` check; `rooms --keys` foes may give `return_to` (a room) with `return_after`, and `fall` damage with their `flee_to`.
- `rooms --keys` takes room `requires: [a, b]` (hub gate, all keys), dict locks `{key or requires, clue_in: ROOM}` (warns when the clue room is not reachable before the lock), `locked_until: EVENT` (warns when no room lists it in `events`; `locked: true` with neither warns). `rooms --pieces`: items `{name, piece_of: P}` must lie before the room with `puzzle: P`.
- `rooms --routes` (rooms `xp`, `goal: true`, `alarm_to: ROOM`), `--schedule` (`schedule` {activity: weight}, `lethal` [..]), `--muffle` (`noise`, `muffled`), `--teleport` (`teleport` [rooms], `bypass`, an `exit: true` room), `--hooks` (`hooks` [{`name`, `dc`, `later`}]).
- `rooms` warns on an `objective` with under 2 `paths` and a `rolls` entry with no `on_fail`.
- `rooms r.json --shift` (`day`, `night`, `stairs_rank`, `guard`).
- `rooms r.json --skip DOOR` (`shortcuts` [{`door`, `to`}], `goal`, `awards`) or `--rally FOE` (foes `flee_to`/`flees`, `count`).
- `rooms r.json --force DOOR [--pick]` (`doors` [{`force`/`lock` {`dc`, `minutes`, `noise`}}]) or `--eras present,past` (rooms `eras` {era: {`treasure`, `portal`}}).
- `rooms r.json --surrender` (`schedule`, `surrender` or `flee`) or `--readaloud` (`read_aloud`).
- More in [subsystems.md](subsystems.md).

### site

- `tt.py site s.json` (`location`, `entries`, `upkeep`, `ecology`, `visitors`, `doors` [{`locked`, `lock`, `beyond`}], `drops` [{`depth`, `bottom`}], `treasure` [{`guard`}], `rumours` [{`text`, `true`}], `clock` {`turns`, `signs` [{`turn`}]}).
- `site --recorrupt 10 --live 3`.
- `site` lair card (`lair: true` or `owner`, with `level`, `party_size`, `resolutions` [parley, bribe...], `after`). `site --snitch` (`residents` [{`name`, `hostile`, `if_left`}]), `factions` [{`name`, `truce_with`, `price`, `after`}].
- `site s.json --food [--prey-per 4]` (`creatures` [{`diet` predator|prey|guardian, `count`, `food`, `hoard_origin`}]), `--purpose defensive|residential|storage|temple` (`areas` [{`name`, `kind`}]), `--water` (`settlements`/`camps` [{`heads`, `water` {`source`, `flow` trickle|well|spring|stream|river|lake}}]).
- `site s.json --stronghold` (`stronghold` {`purpose`, `builder`, `age`, `condition` ruin..pristine}, `traps`, `odd_guards`), `--access secret|controlled|fluctuating|public` (`halls` [{`name`, `door`, `test`, `access`}], `test_at`).
- `site s.json --lint|--upkeep|--threats`.
- `site s.json --edge --ward` (`areas` [{`edge`, `fall_safe`, `ward`, `routes` [{`magic`}]}]).
- `site` `castle_kind` ruler seat|vassal seat|border fort|bandit hold.
- `site --bluffs 4 [--guardian 6] --seed N` (layered deterrents, one real, a guardian that breaks after a third fall).
- More in [subsystems.md](subsystems.md).

### sandbox

- `tt.py sandbox sandbox.json [--party 4]` (mapwright `gen hexcrawl` kit plus optional `factions` [{`name`, `fighters`, `noncombatants`}]).
- `sandbox` `start` {`hex`, `kit`}.

### trap

- `tt.py trap traps.json` (`trigger`, `detection`, `disable`, `effect`, `severity` setback|dangerous|deadly).
- `tt.py trap t.json --full` (also wants `avoid`, `reset`, `alarm`); a trap with `kind: haunt` needs 2+ `detection` routes, a non-thievery `disable`, an `anchor` and `rearm` leave|rest|never.
- `trap --reset` (`guards`, `reset`, `retry`).
- `trap t.json --rooms 12`.

### puzzle

- `tt.py puzzle p.json [--have a,b] [--hp 30] [--stall-after 2]` (puzzles `deadly`, `warning`, `parts` [{`name`, `at`}], `order_clue_at`, `hints` [{`source`: npc|room|gm}], `needs`, `wrong_cost` minor|moderate|deadly, `tries`, `critical`, `reward`, `fail_forward`).
- `puzzle` `kind: cipher` (`key_at`) or `riddle`, `bypass`; `puzzle --encode TEXT --shift 3`.

### portal

- `tt.py portal p.json` (`location`, `destination`, `key`, `direction` two-way|one-way|intermittent, `timing`; one-way or intermittent needs `return` or `strand: intended`).

### alert

- `tt.py alert init --tiers 3 [--merge 2:guards+kennel]`. `alert raise --why "..." [--by N]`. `alert lower --why "..."`. `alert show`. Each tier prints its effect (wandering checks, sentries, armed traps, merged groups). File `TABLEWRIGHT_HOME/alert.json` (`--file`); one per dungeon.
- `alert noise --quiet 3 --check 4 --arrive 5 --round R` (hidden, checker coming, checker here); `alert waves --since-alarm R --schedule "8:2x3,10:captain" [--system pf2e --level 3]` lists what has arrived.
- `alert waves --pool 6 --every 2 --size 2 [--since-alarm R]`.

### doomtrack

- `tt.py doomtrack d.json` (`spaces` [{`n`, `event`, `shown_by`}], `advance_on` encounter|rest|switch|scene, `scenes` [{`name`, `fail_cost`, `cap`}], `states` [{`place`, `by_space`}], `paths` and `outcomes` {"gate+wall": finale, "none": ...}); a space with no event or a missing outcome mix fails; no `shown_by`, an uncapped cost, more than 7 spaces, or scene costs that can use up the track before the last scene warn.
- `doomtrack --stages birth:7,growth:90,formed --acts 2`. `doomtrack --renewal 28 --streak 3`.
- `doomtrack --hours 20 [--rest 8] [--free-rest]`.

### cascade

- `tt.py cascade c.json` (rows of events with `fate` and `next`, a `timer`, patrons offering money, info or gear).

### escort

- `tt.py escort r.json NAME --route a,b,c [--patience 3]` (rooms `linger`).

### carry

- `tt.py carry raiders --start 8`, then `carry raiders --killed 3 --fled 2` (file `TABLEWRIGHT_HOME/carry.json`).
- `carry G --resources --hp-lost P --slots-spent N --xp X`.

### air

- `air --volume 2000 --breathers rest:2,work:1 --fires 1 --vent sealed|poor|fair|good`.

### collapse

- `collapse cells.json --start A [--rotten]` or `--daily`.

### exposure

- `exposure --stages 1,3,7 --fails Ana=4 --cured Bo`.

### explore

- `tt.py explore e.json` (`turns` [{`pace`, `tasks` {pc: [watch|map|navigate|sneak|forage]}}], `--lost-dc`, `--map-cut`).

### deckcrawl

- Input in [worlds-loot.md](worlds-loot.md).

### chase

- `tt.py chase --lead 3 --escape 6 --seed N [--table file]` (lines `complication;shift`) runs opposed d6 rounds until caught or escaped.
- `chase --grid 12` (progress track: each side moves 1-3 a round).
- `chase --lead 3 --stations 8 [--pursuer 2 --quarry 0] --seed N`: exact catch odds plus a sample run.
- `chase --collapse 120 [--speed --edge-speed --accel --head-start]`.
- `chase --legs legs.json [--start LEG] --party 4 --bonus 5 --seed N` (legs [{`name`, `rounds`, `approaches` [{`skill`, `dc`, `fail` round|attack|damage:XdY}], `complications`}]) prints the slowest PC's rounds.
- `chase --tally Ana:ssf,Bo:fss` (net +2 ahead, -2 behind, closed).

## Clues and talk

### mystery

- `tt.py mystery case.json` (`party_level`, `conclusions` with `id` and `final`, `clues` with `points_to`, `source`, `dc`, `scene`, `suspects` with `culprit`) fails a conclusion with under 2 clues or only clues more than 5 over the typical DC (10 + level/2), and warns on exactly 2 clues, under 3 suspects, or a first scene whose clues all point at the culprit.
- `mystery` takes `schedule` [{clue, at, lead_from, partial}]; errors on an unknown `lead_from`, warns on a missing one, a missing `partial` and times out of order.
- `mystery --every-suspect` (suspects `could_have`, clues `suspect`).

### casefile

- `tt.py casefile c.json` (`slot_minutes`, `leads` [{`closed_by`, `minutes`, `beat`, `points_to`}]).

### clues

- `tt.py clues c.json` (`facts` [{`fact`, `core`, `clues` [{`tier` known|cheap|costly|never, `cost`}]}]).

### lore

- `tt.py lore l.json` (3-5 `tiers` [{`dc`, `reveals`, `twist`}], DCs up by 5).
- `lore --seeds saga|myth`: a quest seed, heroic saga or divine myth.

### interrogate

- `tt.py interrogate i.json` (rungs [{`dc`, `fact`, `truth` true|half|believed|false, `real`, `revealed_at`}], DCs ascending).

### rumors

- `tt.py rumors r.json` (`leads` [{`skill`, `dc`, `reveals`, `points_to`, `free`, `gives_answer`}], `facts`): a lead with no reveals or points_to, a single skill, no free lead, or a key fact with under 2 leads fails.
- `rumors` with `{quests, rumors: [{quest, true: yes|no|later}]}`.
- `rumors --spread 6 [--edge 20] [--rate 1]` (hours for hot news); `rumors r.json --truth [--max-true 0.25]` (`true: partial` allowed).
- `rumors --venue eatery|inn|tavern --hours N`.
- `rumors --retold 3 --event TEXT`.
- `rumors --calendar c.json` (`items` [{`id`, `happened`, `month`, `text`, `updates`, `dead_end`, `cancelled_by`}]).
- `rumors --pacts N`: N unconfirmed rumours of alliances and pacts between factions, as hooks.

### negotiate

- `tt.py negotiate --start wary --goal open --exchange 1 --exchange 0` rolls 2d6 plus each exchange's modifier: 10+ moves one step up, 4 or less one step down, never more than one step an exchange; at hostile the talks end. `--rolls` uses given results.
- `negotiate --bribe X --wealth W [--honest]`.
- `negotiate --ask --wealth W --danger 2 --exposure 1 --urgency 1 [--rival BID]`.

### talk

- `tt.py talk t.json` (petitioner, granter, want, `opening` leverage, 2+ `fallback`, `bottom_line`; `resist: no` should be a quick answer; `talk --list`).
- `talk --rapport --acts coin,favour,secret,cost`.
- `talk --address`: forms of address by rank; too low costs rapport, too high reads as flattery.

### favor

- `tt.py favor --relation friend --risk moderate --seed 3` rolls d100 against our odds (acquaintance 30, business 50, friend 75; minus 15 or 30 for risk) and names the favor owed back; low risk is never major.

### vote

- `tt.py vote council.json [--dc 10] [--odds] --seed 1` ([{`name`, `votes`, `support` for|against|undecided, `hidden`}]; margin added to a d20, odds by 10,000 trials, warns with no undecided faction).

### trial

- `tt.py trial --crime serious --advocate 2 --witnesses 1 --evidence weak --rank-gap -1 --rank 2 [--purse P]`.

## Player characters

### check

- `check c.json --lint` (`mods`, `fail` safe|hazardous|fateful). `check --uncertain --dc 15 --bonus 5`.
- `check --haste|--caution --dc N --bonus B [--time M]`.
- `check c.json --open-choices`.
- `tt.py check char.json` checks a character against the common schema ([characters.md](characters.md)).

### sheet

- `tt.py sheet char.json --out sheet.md` turns a character in the common schema ([characters.md](characters.md)) into a one-page sheet.

### party

- `tt.py party party.json` wants each PC tied to two others and given a `plot_tie`, and a `fallback` on every planned reveal.
- Party PCs with `joined_mid: true` want `entry` (happenstance|rescued|remnant|errand).
- Party PCs may list `roles`, with the needed roles in the file's `roles` or `party --roles a,b`; warns on one PC covering all and on a role nobody owns.
- `party` `healer_fallback`.
- `party p.json --check-stakes` (`goal`, `stake`, `blocker`, `threads`).

### ties

- `tt.py ties party.json s1.md s2.md [--stale 3]` counts `tie: A-B` and `plot_tie: A` log lines per bond.

### pcs

- `tt.py pcs p.json [--drift]` (`secrets`, `devices`, `owed`, `writeout`, `level`).

### strength

- `tt.py strength 3 4 4 4 --target-level 4` gives the average party level (.5 rounds up) and very weak to very strong from headcount against `--target-size` (default 5) and level against the target; it fails under 3 or over 7 players. A coarse overlay.

### awards

- `tt.py awards s1.md s2.md s3.md` reads `award: player | kind | ability | reason | xp`, `milestone: player` and `coins: player N` lines, oldest log first.
- `awards` lines of kind `penalty` want a 6th field, cancelled_by.

### mastery

- `tt.py mastery m.json --school fire --trigger risk --mark "why" [--cost 5]` (4 marks from one trigger kind; the 4th halves the cost).

### xp

- `tt.py xp xp.json` (`party` [{`name`, `level`, `xp_to_next`, `alive`}], `foes` [{`name`, `xp`, `faced`, `overmatched`, `outcome` killed|surrendered|routed|persuaded, `group`}], `story`): faced, not overmatched foes count, a routed group once; the story award may not top the foe XP or 1/10 of any PC's `xp_to_next`; the total splits among survivors.
- `xp --award-once` (foes `encounter`, `how`) and `--per-rescue X` (`rescues`).

### xp-gap

- `tt.py xp-gap --party 4 --level 3 --award 7000 [--each] [--xp 900,1200]` says per PC whether the award reaches the next 5e level.

### boons

- `tt.py boons b.json [--once-per-pc]`.

### legacy

- `legacy l.json` (`tiers` [{`level`, `bonus`, `deed`, `world_event`, `planned`}]).

### rewards

- `tt.py rewards ladder.json` (`tiers` [{`name`, `cadence_sessions`, `gate`, `triggers`}]): cadence must lengthen each tier, 3+ triggers each, a gate wanted.

### ladder

- `tt.py ladder s1.md s2.md [--start N]` counts `ladder:` lines over a 10-step ladder that wraps.

### downtime

- Downtime: `tt.py downtime acts.json` (`time`, `cost` or `sink`, `outcomes` when `repeatable`, `hook`).
- `downtime --preset networking`.

## NPCs and helpers

### npcs

- For NPCs, `tt.py npcs card.md` checks three-line cards under `## NPCs`: `- Name: look; doing now; hook because why`.
- Major NPCs (`; major: true`) need `ideal:`, `bond:`, `flaw:` or `secret:`.
- `npcs`: `joins_party: yes` needs `exit:`; `tactics:` needs a flee point; `--but` warns on an NPC with no contradiction.
- NPC cards take `roles:`, `tell:` and `revealed:`; a `secret:` wants a tell and a revealed, a major NPC wants 2+ roles.
- `npcs` reads `notice: 15; open: 20` secret gates; `--agenda` wants `goals: a | b` and `tell:`.
- `npcs card.md --recurring --pcs Ana,Bo` (`recurring: yes; reacts: Ana=.. | Bo=..; danger: ..; questions: ..; survival: ..`, reused first names warn).
- `npcs card.md --roles` (`role: patron|ally|neutral|hinderer|competitor|enemy|wild card; activates: ..`, hinderers want `tell:`, `central: yes` warns).
- `npcs` `kind: official; controls: ...; skim: ...`.
- `npcs --whereabouts morning|day|evening|night [--roll N]`.
- More in [subsystems.md](subsystems.md).

### hirelings

- `tt.py hirelings roster.json` (`going_rate`, `leader_cha_mod`, `hirelings` with `name`, `pay`, `treatment`) gives each a loyalty score and the check triggers; `--roll NAME --event unpaid|abused|sent-ahead|bribe|leader-down --seed N` rolls d100.

### hire

- `tt.py hire --rate L [--danger] [--days N]`.

### uplift

- Input in [worlds-loot.md](worlds-loot.md).

## Treasure, trade and crafts

### loot

- `tt.py loot loot.json --seed N` with `gold`, `pcs` (`name`, `permanent` count) and `items` (`name`, `kind` permanent or consumable, `interested`, `agreed`). Gold splits evenly; a permanent item goes to the agreed PC, else the interested PC with the fewest permanent items, ties by a seeded roll; consumables are left to the players.
- `loot` files may add `owner` {`intelligent`, `can_use` [item names], `random`}; items may carry `usable` and `magic`.
- More in [worlds-loot.md](worlds-loot.md).

### hoard

- `tt.py hoard h.json` (parcels [{`type`, `magic`}]: 3-5, a magic item, 3+ types).

### haul

- `tt.py haul log.json --plan 200 [--per level] [--xp-for-gold] [--magic-shops]`.

### treasure-gap

- `tt.py treasure-gap --level 5 --party-gold 3000`.

### item

- `tt.py item items.json` checks each magic item has a `drawback_tier` at least its `benefit_tier` (minor, moderate, major, legendary, campaign) and warns on campaign-changing drawbacks. Items may also carry `cost_axis` (coin, body, mind, time, social, risk, none), `uses` (at-will, per-day, charges, once), `unpredictable`, `bypasses` (distance, communication, scouting) and `friction`: when any is set, an item above minor with no cost axis fails, a bypass with no friction fails, and unpredictable at will warns.
- Non-item rewards in `item` (`reward: blessing`) need `condition` or `expectation`.
- `item` warns on a `consumable` with no `roll` and no `made_by`.
- `item` takes `breaks_after` (failures per rest) with a `save`.
- `item --look`: rolls an unknown item's look, limit and use hint.

### stash

- `tt.py stash [--count N]`.

### shop

- `tt.py shop s.json` (`quarter`, `keepers` [{`role`}], `customers`, `price` {`min_order`, `lead_time`, `trade_ins`, `buy_back`}, `quirk`, `hook`).

### vendors

- `tt.py vendors vendors.csv prices.csv --wage 2` (vendor,tier,reach and item,tier,price; higher reach is harder): every item tier needs a vendor, rarer stock is never easier to reach, prices never drop as tier rises. Prints prices as days of wage.

### market

- `tt.py market --band village --price plate=400` and `tt.py tax --lifestyle modest --band small town --period week` read the shared size-band table that `settlement` and `venues` use.
- `market --availability abundant|common|rare [--step 0.1]`.

### haggle

- `tt.py haggle --base 100 --foreign --stalls 5 [--offer X]`.

### trade

- `tt.py trade --price P --hexes N [--step 5] [--band down20,...,up20 --weights 2,4,8,4,2] [--capacity C --sold S] [--regional]` compounds one d20 step per step hexes (our flatter band), cuts a batch into a filled market to 80%, and adds no markup without `--regional`.
- `trade --week N --price P [--upkeep U]`.
- `trade --route 6 --mods road,escort`.

### sell

- `tt.py sell --market m.json --rarity rare [--risky]` (`search_dc`, `days_die`, `bands` [{`max`, `offer`}], `risky_bonus`, `risk`).

### tax

- `tax --collect 1000 --control 60 --kind head`.
- `tt.py tax --lifestyle modest --band small town --period week`; the size bands are those of `market`.

### invest

- `tt.py invest --kind canal --gp 2000 [--years 5] [--no-upkeep]`.

### craft

- `tt.py craft --recipes r.json --base root --mods salt,ash --mod 4` (one base, 3 modifiers at most, none with a catalyst; DC 10 + values; save DC 8 + mod).

### identify

- `tt.py identify --dc 12 --mod 3 [--rare]`.

### forage

- `tt.py forage marsh --table herbs.json --mod 4 [--dc 15] [--night] [--rain] --seed 3` (`terrains` {name: {'2'..'12': {`item`, `rarity`, `conditions` night|rain|x2}}}, `common`, `rare`). `forage --table herbs.json --check`.
- `forage ... --spoil`.

### poison

- `tt.py poison p.json` (`delivery`, `save`, `interval`, `onset`, `stages`, `end`, `dc` 10-20).

### repair

- `tt.py repair --stack minor,major,destroyed --bonus B`.

### spell

- `tt.py spell cost --tier T --power P [--mastered]` (tier times power, cap 16; mastered halves, floor 1). `tt.py spell check spells.json` ({`known`: {school: count}, `spells`: [{`name`, `tier`, `school`, `targets`, `range` close|near|far|distant, `duration` rounds, `created` YYYY-MM-DD}]}) checks our default caps (tier 1: 1 target, near, 1 round; 2: 3, far, 3; 3: 6, far, 10; 4: 12, distant, 100), a creation cooldown (tier 2 a day, 3 a week, 4 30 days) and that a tier is no higher than spells known in that school (4 at most).
- `spell forge --draws N --seed S` draws prompts, each extra one adds power and 15% mishap risk.

### ritual

- `tt.py ritual --level 6 --interrupted`.

### vehicle

- `tt.py vehicle check|hit car.json [--damage N --part P | --seed S]` (exactly three parts; 0 disables a part's function).

## Travel and wilds

### travel

- `tt.py travel --miles 48 --terrain forest --hours 8 [--known]` gives miles a day (pace times terrain), days, +25% on an unknown route and a fatigue point per hour past 8. Multipliers are ours. `--navigate BONUS --seed N` rolls a getting-lost check a day off a known route (half a day lost each failure); `--track-age DAYS [--rain] [--group N]` prints a tracking target.
- `tt.py travel --watches 3 --watch-odds 1/6 [--no-fire] --seed 2` (day roll with a time slot, one check per watch, chance of at least one night event).
- `travel --oddity events.json` draws one colour event a journey, never repeated unless `repeat`, written back to `used`; `slow_offroad: 0.5` halves miles off road.
- `travel --navigate 2 --navigators 3`, `--light day|moon|dark --obscure fog|snow|blizzard|dust [--push]`, `--road-segment [segs.json] [--segment-odds 13/19]`.
- `travel --miles M --carry [--hex-miles 6]` (part-hexes carried day to day, push on when the goal is in the hex); `travel --transition road-forest [--left M]` (x0.5 or x0.25 into harder terrain, x1.5 or x2 out).

### journey

- `tt.py journey tables.json --kind simple|complex --leads 3 --seed N` rolls your own tables (destination with `places`, patron, motive, purpose or the six `mission` parts, `arrival`); rows may carry `risk` low|mid|high and `clashes` (rerolled); `references/journey-example.json` is a neutral example. `journey --check leads.json` warns under 2 leads, no or uniform risk, no moral or reward, a simple purpose with no `constraint`, payment as the only arrival; a complex lead missing objective, location or threat fails.

### wander

- `tt.py wander --every 60 --chance 6 --hours 4 --budget 2` says how many encounters to expect; `--placed AREA` reminds you to use the placed population there; `--run --seed N` rolls each check, then distance (2d6 x `--feet`), surprise per side (1 in `--surprise`), reaction, and whether the party can evade before any fight. Every number is ours and configurable.
- `wander --from-rooms rooms.json` (foes `patrol: true`).
- `wander --split 3/2/2/1`.
- `wander --night-chance 3 [--night-hours 8] [--bump 2]`.
- `wander --table t.json` (non-combat share under 30% warns).
- `wander --risk low..extreme`.
- `wander --per-hex --status civilized|border|wild` or `--city-miles`/`--town-miles` (18 and 6, double is border) `[--hexes N --mixed a,b]`; `wander --build d6+d8` (bell table, rare edges).

### weather

- `tt.py weather w.json --hours 24 --every 4 --seed 1` (`states` {name: {`change`, `next`, `effects`}}, `encounters` [{`name`, `implausible_in`}] to reroll).
- `weather --days 7 [--band cold,cool,mild] [--view gm|player]`.

### rest

- `tt.py rest --interrupt 18 --step 1 [--hours 8]` prints hourly odds and the expected first event.
- `rest --awake 40 [--allowance 24]`.
- `rest --sleep-log 8,5,4,8`.

### survey

- Input in [worlds-loot.md](worlds-loot.md).

## Towns and streets

### settlement

- `tt.py settlement card.json` (`size` thorp|hamlet|village|small town|large town|small city|large city|metropolis, `population`, `civic`, `inns`, `function`, `businesses`) checks our band ranges (20, 100, 1000, 2500, 6000, 12000, 25000, more), the civic kit (hamlet+ authority; village+ council, defence, hall; town+ walls and 2+ inns) and function kits (trade hub: lodging, stables, smith).
- `settlement` takes optional `government`, `defence` {`patrol`, `muster`, `allies`}, `commerce` {`banned`, `black_market`}, `lodgings` [{`name`, `price`, `near`, `hook`}] and `sights` [{`name`, `npc`, `hook`}]; a small town or bigger missing government, defence or commerce warns, so do a patrol with no muster, banned goods with no black market, lodgings all at one price or with no hook, and a sight with neither npc nor hook.
- `settlement c.json --farmland 1000 [--per-acre 0.5]` (`food_imports`).
- `settlement c.json --news` (`news`, `law` lists by size; cities want a crier and a constable), `--temples` (`temples` [{`name`, `kind`, `faithful`}]), `--justice` (`justice` [{`offence`, `sentence`}]).
- `settlement c.json --purchase-limit`.
- `settlement --justice` `courts` [{`case`, `judge`, `speed` swift|steady|slow, `predictability` strict|fair|erratic|bought, `tip`}].
- `settlement --law [--power --code-age --enforce --honest --blind 0-4] [--outlawry]`: how fair justice is, with carry and spell levels.

### tavern

- `tt.py tavern card.json` checks a tavern by `role` (map_dot, plot_point, encounter, adventure), a `special` menu item, `map` against `expects`, two `factions` in a `conflict`, a `goto` on each hook and a hook `for` each PC.

### venues

- `tt.py venues --population N --taverns T --inns I` says how many fit.
- `venues --den [--cap 500] --seed N`.

### district

- `tt.py district districts.json` (`name`, `watch`, `bribe`, `gate`, `curfew`, `owner`) warns on gaps and prints one card each.
- `district` cards with `neighbours` and `kind` warn on clashes and lone districts.
- `district` `patrol_style`.
- `district` `street_bits` [{`name`, `hidden`, `if_harmed`}].

### street

- `tt.py street --district market --time night [--season winter]`.

### building

- `tt.py building --district docks [--promote WHY --ledger F]`.

### pockets

- `tt.py pockets --who clerk --district rich|common|rough`.

### heat

- `tt.py heat crime Watch --witnesses 2 --why "..."`. `heat standing Guild --by -1 --why "..."`. `heat cool --by 1` after a quiet session. `heat show`. The ledger lives in `TABLEWRIGHT_HOME/heat.json` (`--file`). Heat steps: quiet, noticed, collector, enforcers, open hunt.
- `heat told FACTION --told-by WHO`; `--law-threshold 5` warns when nobody told the law.

### guild

- `guild q.json` (`ranks`, `quests` [{`location`, `distance`, `contact`, `proof` trophy|item|witness, `no_proof`, `voucher_by`, `posted_by`, `rank`}]).

### citychange

- `tt.py citychange check|draw|advance deck.json` runs city change clocks.
- `citychange --festival` draws a festival card for the city's change step, `citychange --yearly` a yearly regional event.

### spree

- `tt.py spree [--cause NAME] --seed N`: a crime spree with its root cause, a fix or a patch, what each costs, and questions to answer.

### riot

- `tt.py riot [--mobs N] [--citywide] [--boiling] [--roll N] --seed N`: a riot as component mobs, with calm-down check, counter-demonstration and damage.

### blaze

- `tt.py blaze b.json --start Inn --brigade 4` (`buildings` {name: [near] or {`near`, `oil`}}).

### plague

- `tt.py plague p.json --start Ash [--quarantine]` (`settlements` [{`name`, `pop`, `was`, `miles` {name: n}}], `--mode fire|abandon`).

## Realms and worlds

### realm

- `tt.py realm kingdom.json [--strict]`: kingdom or region prep goes here; ruler name and relations required, warns on no chosen_by, goal, deterrent, posture, entry, uncontrolled place, place hook or custom.
- `realm r.json --government` (`government` {`type`, `gained`, `titles` [{`title`, `rank`}]}) and `--grant` (`grants` [{`land`, `owner`, `yield`, `service`, `opt_out`}]).
- `realm r.json --changing-times`.
- `realm r.json --check` (`ruler.title`, `capital`, `population`, `main_population`, `minorities` [{`name`, `band` many|some|few, `share`, `attitude` friendly|hostile}], `exports`, `militia_arms`, `standing_force`, `backers`|`threats`; `patron` {`pays`, `if_stops`}).
- `realm r.json --turn` (`regime` {`control`, `corruption`, `classes` {name: goodwill}}) or `--food --months 12` (`food` {`population`, `stock`, `harvest`}).

### world

- For a setting, write `## Traits` with 6 to 8 bullets, each `trait: the place, NPC or faction where players meet it`, then `tt.py world card.md`; it exits 1 on too few or too many traits or a trait with no anchor. Optional sections are checked too: `## Nations` bullets need `internal:` and `external:` conflicts, `## Societies` need `leader:`, `goal:` and `rule:` (reward or punishment), `## Cities` need `theme:`, `food:`, `shelter:`, `shop:` and `twist:`.
- `world` takes `## Principles` (3 to 7) and `## Locations` (3 to 5 details plus `weather:`).
- `world w.md --magic` (## Magic `abundance:`, `cost_per_use:`, `finite:`, `controller:`, `lever:`).

### approach

- Input in [worlds-loot.md](worlds-loot.md).

### pantheon

- Input in [worlds-loot.md](worlds-loot.md).

### worldhop

- Input in [subsystems.md](subsystems.md).

### colony

- Input in [worlds-loot.md](worlds-loot.md).

### habitation

- `tt.py habitation --terrain fertile|rough|harsh --area 400`.

### populate

- `tt.py populate --hexes 20` or `--migrate --season spring --cleared 3`.

## War

### battle

- `tt.py battle plan.json --results won,lost,drawn` wants exactly three `fights`, each with a `shape` (the moment the PCs play) and a `carry` (what a win gives the next fight); it prints the carries earned and a result from rout to decisive win. Narrate the armies between fights, never the PCs.
- `battle sides.json --resolve --seed 1` (`sides` [two {`name`, `units` [{`attacks`, `to_hit`, `ac`, `hp`, `pursue`}]}]).
- `battle sides.json --strength` (our score: hp x attacks x hit chance per unit; 2x warns).
- `battle plan.json --caster [--absorb 3]` (`caster` {`area_spells`, `per_spell`}, `enemy_size`).

### unit

- `tt.py unit --hp 45 --block 10 --attacks 2 --ac 18 --enemy-hit -2` (unit points, flags hit-only-on-20). `unit --hero 25 --scale 10 --sequences 3`.

### command

- `tt.py command army.json` (`general` {`cap`}, `divisions` [{`commander`, `leadership`, `units` [{`out_of_radius`, `disordered`, `lieutenant`}]}], cost 1 +1 +1 -1, floor 1).

### march

- `tt.py march --speed 120 [--road] [--forced] --days-marched 8`.

### supply

- `tt.py supply army.json` (`costs`, `units`, `multipliers` {`mounted`, `meat`}, `base_value`, `weights`, `line`, `line_cap`) and `supply army.json --forage levy|loot` (`forage` {`families`, `levy_yield`, `loot_yield`, `loot_loss`}).
- Army foraging is `supply --forage`.

### siege

- `tt.py siege siege.json`.
- `siege s.json --phases` (`assault` {`attackers`, `defenders`, `waves`, `walls`}).

### upkeep

- `tt.py upkeep army.json --weeks 4` (`treasury`, `income`, `wages`). All costs come from the user's file.
- `upkeep --tithe`: a yearly tithe convoy as an escort job card.

### war

- `tt.py war w.json --peace` ({`cause`, `goals`, `stop`, `met`, `losses`}).

## Starfinder 2e subsystems

### vp

- Input in [subsystems.md](subsystems.md).

### influence

- Input in [subsystems.md](subsystems.md).

### research

- Input in [subsystems.md](subsystems.md).

### infiltration

- Input in [subsystems.md](subsystems.md).

### starship

- Input in [subsystems.md](subsystems.md).

### subsystem

- Input in [subsystems.md](subsystems.md).

## Other

### endgame

- `tt.py endgame game.json` (goal, leader_reward, catch_up, hidden_score, out_of_contention_can_act, turn_minutes).

### scout

- `tt.py scout --scout-mod 2 --hide-mod 1 --seed 5`.

### about

- `tt.py about` lists the commands by theme; `tt.py about rooms xp` prints their notes.

### licence

- `tt.py licence` prints the notices for the bundled rules tables.

## Advice

### advice

- At the table, answer a player's question with yes-and, yes-but, no-and or no-but, and reuse an element already in play before inventing one.
- Pushing what scares the players stays inside the safety levels they set.
- A reskinned PF2e or SF2e creature keeps its level, so its XP does not change.
- A pickup game wants pregens, one clear goal and a finish inside the time slot (`oneshot`).
- A surprise PC death with no warning and no explanation goes against the safety and TPK guidance.
- Telegraph lethal threats.
- Avoid two level-ups in one session.
- For a hazard with riders, have a random rider attack each turn but never the same target twice running.
- Tactics can name an opening move and a fallback as well as the flee point.
- A hook lands best on an object the party cannot easily throw away.
- Before a session, brush up on the rules the site leans on and keep one unkeyed area ready for wherever the party wanders.
