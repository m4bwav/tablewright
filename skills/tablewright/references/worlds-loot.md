# Worlds, colonies, loot and deck crawls (0.45.0)

All lists and numbers are our own.

- `approach --start S`: prints the worldbuilding steps in order for the start; zoom-out starts mark world and history as skippable until play needs them.
- `premise --clash 2|3 --seed N`: one hook from each of 2 or 3 different themes, then a mix line.
- `pantheon --seed N --deities 6`: relation, theme, involvement (aloof to meddlesome), deities as portfolio plus alignment, a creation prompt.
- `survey --hex H --care fast|normal|careful --repeat N --seed N`: error chance 30/10/0 percent, divided by the repeat count; the report is always phrased as certain.
- `colony --turn c.json --seed N`: `month`, `food`, `shelter`, `goods` (0 or less counts -1 on the politics d6), `unrest` 0-6, `sectors` {name: output}. A d6 total of 2 or less raises unrest, 6+ lowers it. Goods lose 1 a month.
- `colony --unrest [LEVEL]`: grumbling, slowdown, strike, riot, assassination attempt, coup.
- `uplift --teams N [--tour] --seed N`: five roles per team (leader, scout, medic, engineer, speaker), a site and a trouble each, plus a base team.
- `loot --compose GP [--magic-first 1200,500] [--tolerance P]`: tiers 5000/1000/250/50/10 gp; fewest-rolls and many-small-rolls mixes; band 10 percent, 20 once magic is in.
- `loot hoard.json --lint`: `items` [{`name`, `read_aloud`, `value`, `hidden` 0-3, `magic`, `identify`}]; ordered obvious to hidden, value kept out of read-aloud text, a total line.
- `loot hoard.json --fit lair --seed N`: a state per item; given-away or broken items offer an equal coin swap.
- `hooks --from-loot hoard.json [--min-value 100]`: provenance for items that are `notable`, `magic` or worth the minimum.
- `deckcrawl --seed N --rooms 6`: location, occupant and treasure decks of tiers 1-3; doors match tier with the third draw forced; every third room is marked and forced occupied; traps sit in two decks.
- `deckcrawl --stack plan.json`: {`location`, `occupant`, `treasure`} lists in reveal order.
- `objective quest.json --fallback`: {`goals` [...], `need` N}; warns on one goal or when every goal is required.
