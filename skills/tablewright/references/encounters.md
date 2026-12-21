# Encounter math

Load when building or judging an encounter, or when a number looks wrong.

## Pathfinder 2e and Starfinder 2e (ORC)

Budget for 4 players: trivial 40, low 60, moderate 80, severe 120, extreme 160. Each player above or below four adds or removes 10, 20, 20, 30, 40 respectively.

Creature XP by creature level minus party level: -4 is 10, -3 is 15, -2 is 20, -1 is 30, 0 is 40, +1 is 60, +2 is 80, +3 is 120, +4 is 160. Lower than -4 does not count; higher than +4 should not be used against that party. Hazards use the same table (simple hazards cost a fifth).

Source: Pathfinder GM Core (p. 75, Combat Threats) and Starfinder GM Core encounter building rules, under the ORC License: https://2e.aonprd.com/Rules.aspx?ID=2716 and https://2e.aonsrd.com/rules/793-xp-budget (checked 2026-11-25; link them, do not copy the rules text). Attribution notice: `tt.py licence`.

## D&D 5e (2024)

XP budget per character by level, low / moderate / high:

| Lvl | Low | Mod | High | Lvl | Low | Mod | High |
|---|---|---|---|---|---|---|---|
| 1 | 50 | 75 | 100 | 11 | 1900 | 2900 | 4100 |
| 2 | 100 | 150 | 200 | 12 | 2200 | 3700 | 4700 |
| 3 | 150 | 225 | 400 | 13 | 2600 | 4200 | 5400 |
| 4 | 250 | 375 | 500 | 14 | 2900 | 4900 | 6200 |
| 5 | 500 | 750 | 1100 | 15 | 3300 | 5400 | 7800 |
| 6 | 600 | 1000 | 1400 | 16 | 3800 | 6100 | 9800 |
| 7 | 750 | 1300 | 1700 | 17 | 4500 | 7200 | 11700 |
| 8 | 1000 | 1700 | 2100 | 18 | 5000 | 8700 | 14200 |
| 9 | 1300 | 2000 | 2600 | 19 | 5500 | 10700 | 17200 |
| 10 | 1600 | 2300 | 3100 | 20 | 6400 | 13200 | 22000 |

Multiply by the number of characters. The 2024 rules drop the old group-size multiplier: monster XP adds up as listed by challenge rating. Source: System Reference Document 5.2.1 (Combat Encounters, XP Budget per Character) by Wizards of the Coast LLC, https://www.dndbeyond.com/srd, CC-BY-4.0 (checked 2026-11-25). Full attribution statement: `tt.py licence`.

## Beyond the number

Many weak foes act more often than one strong one; a solo boss at +3 or +4 (PF2e) lands crits; ranged foes behind cover and difficult terrain raise the real threat. Mention these before the band.

## Read the stat block (5e)

Before a fight, turn each foe's numbers into a plan so no choice is made cold at the table. `tt.py tactics foes.json` does steps 1 to 5. The bands and HP bars are a book rule, unverified in play; override any line that clashes with your story.

1. Role: the highest attack stat (Str, Dex or a mental score) and whether Dex or Con is higher. Str and Con slug it out; Str and Dex strike hard and fast; high Dex with a ranged attack snipes; Dex and Con skirmish; a mental score casts, from range when Dex leads, up close when Con leads; Charisma with social skills talks first; Str, Dex and Con all 10 or less avoid fighting.
2. Int sets how well it plans (7 or less: one routine; 12 or more: coordinates; 14 or more: aims at weak spots). Wis sets how it picks targets and when it gives up.
3. Opening: Perception plus Stealth means ambush; a bonus-action Hide means hit and run; pack foes close in numbers.
4. Retreat point: cautious foes leave after losing 30% of their HP, aggressive ones after 60%, fanatic or mindless ones never. A shock attacker that drops no one in 3 rounds leaves.
5. Retreat style: walking speed over 30 Dashes, AC over 15 Dodges, another movement mode leaves where the party cannot follow.
6. Motive from creature type, attitude from alignment, flavour text last. Write one line on what it does when the party refuses it what it wants.
7. A dull foe needs one enlivener: more and weaker, lower HP, terrain, a hazard, a way around, a third party, or a quick end.

Input: a JSON list (or `{"foes": [...]}`) of foes with `name`, `str` to `cha`, `hp`, `ac`, `speed` (`{"walk": 30, "fly": 60}`), `skills` (`{"stealth": 4}`), `ranged` (true when it has a ranged attack) and `flags` (`fanatic`, `mindless`, `pack`, `bonus_hide`, `cautious`, `aggressive`). Brutes and shock attackers default to aggressive, the rest to cautious. A typed `role` that disagrees with the scores warns and exits 1; the derived role is a guide, so keep yours when the creature is odd.

Source: Keith Ammann, The Monsters Know What They're Doing (2019), chapter "Why These Tactics?", and MOAR! Monsters Know What They're Doing (2021), chapter "How to Analyze a Stat Block". Method summarised in our words.
