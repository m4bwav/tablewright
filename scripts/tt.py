#!/usr/bin/env python3
"""tablewright CLI: tabletop RPG table work, standard library only.

Commands:
  encounter   XP total and threat band of a planned fight (pf2e, sf2e, 5e)
  budget      XP to spend for a threat, with example foe mixes
  tracker     initiative and HP tracker kept in a JSON file
  sheet       character JSON (common schema) to a one-page markdown sheet
  check       check a character JSON against the common schema
  prep        check a session prep card (opening, leads, NPC goals, fight exits)
  combat-log  turn times of a real fight, flags players over 90 s a turn
  threads     story promises still open, latest first; --finale fails on any open
  session-log print a session log template (its threads feed 'threads')
  npcs        check three-line NPC cards (look; doing now; hook because why)
  world       check a setting card (6 to 8 traits, each anchored)
  fiveroom    check an adventure plan against the five-role arc
  table       check a roll table CSV; 'table combine A B' rolls tables together
  item        check magic items (drawback, cost axis, uses, friction)
  mystery     check a mystery's clues per conclusion and its suspects
  safety      check a table safety plan (cut and brake calls, debrief, confirmations)
  calendar    world-day ledger; warns when split groups drift apart
  hirelings   hireling loyalty from pay, treatment, charisma; --roll a check
  district    check city district cards (watch, bribe, gate, curfew, owner)
  chase       seeded city pursuit with complications
  trap        check traps (trigger, detection, disable, effect, severity band)
  downtime    check downtime activities (time, cost or sink, outcome table)
  attendance  players present against the roster; advice for absent PCs
  oneshot     check a one-shot card (bond, plot, finish, pregens with stakes)
  fightcard   check a fight card (tiers that change tactics, escape hatches)
  sandbox     check a hex sandbox kit (keys, homes, rumors, clash, factions)
  tpk         remedy after a total party kill, by cause; --reason judges one PC death
  haul        treasure in against a planned rate, removal variety, magic shops
  improvise   a GM gut call (no, maybe, sure) to a DC, our numbers
  endgame     check a board or card game's endgame: runaway leader, kingmaking, slowdown
  tactics     5e foe tactics card: role, target rule, opening, retreat point
  scout       seeded contested scouting roll; a bad loss gives a false report
  alert       dungeon alert track (init, raise, lower, show)
  backlog     check a campaign hook backlog (5 to 15 open, worsens, ties)
  negotiate   multi-step negotiation, one attitude step per exchange
  spell       spell cost (tier x power) and homebrew spell checks
  rewards     check a reward ladder (cadence, triggers, gates)
  vendors     vendor tiers, reach and prices as days of wage
  mob         mob members dropped by big hits; left or routed
  hack        hacking difficulty from system and modifiers
  settlement  check a settlement card (size band, civic kit, function)
  favor       seeded favor request by relation and risk
  xp          foe and story XP award split among survivors
  morale      2d10 morale check against a modified rating
  awards      per-player awards, milestones and coins across session logs
  rooms       check rooms (timer, threat, treat, stake, wonder, dials)
  session-end rounds left and final turns in seat order
  resize      add or cut foes for a different party size
  target      pick a monster's target (marked, threat, reach, roll)
  playtest    check a blind playtest log
  mastery     mastery marks per school (4 from one trigger kind, 4th halves the cost)
  ties        PC bonds and plot ties used across session logs
  explore     exploring turns: pace and tasks per PC
  stash       where a keeper hides valuables
  shop        check shop entries
  clues       clue tiers per fact
  repair      stacked damage, diagnose then repair
  hire        hired help wage by skill level
  act         gate quests reachable from the other quests' XP
  pcs         per-PC files and level drift
  licence     notices for the bundled rules tables

Exit 2 is a usage or validation error.
"""
import argparse
import csv
import json
import math
import os
import sys
from pathlib import Path

# Pathfinder 2e and Starfinder 2e (ORC): creature XP by level minus party level, budgets for 4 players.
PF_XP = {-4: 10, -3: 15, -2: 20, -1: 30, 0: 40, 1: 60, 2: 80, 3: 120, 4: 160}
PF_BUDGET = {"trivial": 40, "low": 60, "moderate": 80, "severe": 120, "extreme": 160}
PF_ADJUST = {"trivial": 10, "low": 20, "moderate": 20, "severe": 30, "extreme": 40}

# D&D 5e 2024 (SRD 5.2.1, CC-BY-4.0): XP budget per character by level, and XP by challenge rating.
DND_BUDGET = {
    1: (50, 75, 100), 2: (100, 150, 200), 3: (150, 225, 400), 4: (250, 375, 500), 5: (500, 750, 1100),
    6: (600, 1000, 1400), 7: (750, 1300, 1700), 8: (1000, 1700, 2100), 9: (1300, 2000, 2600),
    10: (1600, 2300, 3100), 11: (1900, 2900, 4100), 12: (2200, 3700, 4700), 13: (2600, 4200, 5400),
    14: (2900, 4900, 6200), 15: (3300, 5400, 7800), 16: (3800, 6100, 9800), 17: (4500, 7200, 11700),
    18: (5000, 8700, 14200), 19: (5500, 10700, 17200), 20: (6400, 13200, 22000),
}
DND_BANDS = ("low", "moderate", "high")
CR_XP = {"0": 10, "1/8": 25, "1/4": 50, "1/2": 100, "1": 200, "2": 450, "3": 700, "4": 1100, "5": 1800,
         "6": 2300, "7": 2900, "8": 3900, "9": 5000, "10": 5900, "11": 7200, "12": 8400, "13": 10000,
         "14": 11500, "15": 13000, "16": 15000, "17": 18000, "18": 20000, "19": 22000, "20": 25000,
         "21": 33000, "22": 41000, "23": 50000, "24": 62000, "25": 75000, "26": 90000, "27": 105000,
         "28": 120000, "29": 135000, "30": 155000}

LICENCE = """Pathfinder 2e and Starfinder 2e encounter tables (XP budget, character adjustment, creature XP):
game mechanics under the ORC License (https://paizo.com/orclicense, text by Azora Law).
ORC Notice / attribution: this product is based on the following Licensed Material:
Pathfinder GM Core, (c) 2023 Paizo Inc.; Starfinder GM Core, (c) Paizo Inc.
(encounter building rules; subsystem numbers for vp, influence, research, infiltration
and starship scene XP: Starfinder 2e GM Core, Paizo, ORC License; https://2e.aonprd.com/Rules.aspx?ID=2716, https://2e.aonsrd.com/rules/793-xp-budget).
D&D 2024 encounter tables: This work includes material taken from the System Reference Document 5.2.1
("SRD 5.2.1") by Wizards of the Coast LLC and available at https://www.dndbeyond.com/srd.
The SRD 5.2.1 is licensed under the Creative Commons Attribution 4.0 International License (CC-BY-4.0)
available at https://creativecommons.org/licenses/by/4.0/legalcode.
tablewright bundles numbers only, no rules text, creatures or art. Sources checked 2026-11-25."""

SCHEMA_REQUIRED = ["name", "system", "level", "ancestry", "class", "abilities", "hp"]
ABILITIES = ["str", "dex", "con", "int", "wis", "cha"]


def die(msg):
    print("error: " + msg, file=sys.stderr)
    sys.exit(2)


def pf_budgets(party):
    return {k: v + (party - 4) * PF_ADJUST[k] for k, v in PF_BUDGET.items()}


def dnd_budgets(party, level):
    if level not in DND_BUDGET:
        die("5e level must be 1 to 20")
    return {b: x * party for b, x in zip(DND_BANDS, DND_BUDGET[level])}


def foe_xp(system, foe, level):
    if system in ("pf2e", "sf2e"):
        try:
            d = int(foe) - level
        except ValueError:
            die(f"foe level must be a number: {foe}")
        if d < -4:
            return 0, "too weak to count"
        if d > 4:
            return None, "more than 4 levels above the party: do not use"
        return PF_XP[d], ""
    foe = {"0.125": "1/8", "0.25": "1/4", "0.5": "1/2", ".125": "1/8", ".25": "1/4", ".5": "1/2"}.get(foe, foe)
    if foe not in CR_XP:
        die(f"unknown challenge rating: {foe} (use 0, 1/8, 1/4, 1/2, 1..30)")
    return CR_XP[foe], ""


def band_for(total, budgets):
    name = None
    for k, v in sorted(budgets.items(), key=lambda kv: kv[1]):
        if total >= v:
            name = k
    return name or "below " + min(budgets, key=budgets.get)


def cmd_encounter(a):
    if a.phase:
        encounter_phase(a)
    if a.card:
        return encounter_card(a.card)
    if a.cascade:
        return encounter_cascade(a)
    for k in ("system", "level", "foe"):
        if getattr(a, k) is None:
            die(f"encounter needs --{k} (or --card FILE)")
    budgets = pf_budgets(a.party) if a.system != "5e" else dnd_budgets(a.party, a.level)
    total, notes = 0, []
    a.foe, roles = split_roles(a.foe)
    if a.scale:
        add = scale_foes(a.scale, a.party)
        a.foe = a.foe + [a.foe[0]] * add
        notes.append(f"scale {a.scale}: party of {a.party} adds {add} foe(s) of {a.foe[0]}")
    for f in a.foe:
        xp, note = foe_xp(a.system, f, a.level)
        if xp is None:
            notes.append(f"foe {f}: {note}")
            continue
        total += xp
        if note:
            notes.append(f"foe {f}: {note}")
    for spec in a.throng or []:
        cnt, _, crowd = spec.partition("x")
        if not cnt.isdigit() or not crowd:
            die(f"bad throng {spec!r} (use COUNTxFOE: COUNT weak foes fought as one crowd of level or CR FOE)")
        xp, note = foe_xp(a.system, crowd, a.level)
        total += xp or 0
        notes.append(f"throng {spec}: {cnt} weak foes count as one crowd, {xp or 0} XP" + (f" ({note})" if note else ""))
    haz_xp, haz_notes = hazard_xp(a.system, a.hazard or [], a.level)
    total += haz_xp
    notes += haz_notes
    waves, wave_xp, wave_warns = plan_waves(a)
    counted = count_foes(a)
    deadly = "high" if a.system == "5e" else "extreme"
    for spec, lo, mean, hi in counted:
        notes.append(f"count {spec}: {lo} / {mean:g} / {hi} XP (min / mean / max) on top of {total}")
        if total + hi > budgets[deadly]:
            notes.append(f"count {spec}: the max roll ({total + hi} XP) is over the {deadly.title()} budget; cap the count")
    if counted:
        total += sum(round(m) for _, _, m, _ in counted)
    band = band_for(total, budgets)
    nxt =[(k, v) for k, v in sorted(budgets.items(), key=lambda kv: kv[1]) if v > total]
    res = {"system": a.system, "party": a.party, "level": a.level, "xp": total, "threat": band,
           "budgets": budgets, "next": {"threat": nxt[0][0], "xp_needed": nxt[0][1] - total} if nxt else None, "notes": notes}
    if a.system == "5e" and total > budgets["high"]:
        res["notes"].append("above the High budget (2024 has no higher band): expect a character to drop")
    if a.system != "5e" and total > budgets["extreme"]:
        res["notes"].append("over the Extreme budget")
    res["warnings"] = mission_warnings(a) + wave_warns + role_warnings(roles, len(a.foe)) + solo_horde_warnings(a)
    res["warnings"] += hearts_warnings(a, notes)
    res["warnings"] += hazard_immune_warnings(a)
    if total > budgets[deadly] and not a.exit:
        res["warnings"].append(f"above {deadly.title()} with no --exit: name the way out (retreat, safe room, parley)")
    if roles:
        res["roles"] = roles
    if waves:
        res["waves"] = waves
        res["xp_with_waves"] = total + wave_xp
        res["threat_with_waves"] = band_for(total + wave_xp, budgets)
        notes.append(f"with reinforcements: {total + wave_xp} XP, threat {res['threat_with_waves']}")
    if a.protect:
        res["protect"] = protect_rounds(a.protect, a.attackers)
        for o in res["protect"]:
            notes.append(f"protect {o['object']} #{o['n']}: breaks in round {o['round']} ({o['hp']} HP)")
    if a.buff_source:
        buffed = round(total * BUFF_MULT)
        res["buffed_xp"], res["buffed_threat"] = buffed, band_for(buffed, budgets)
        notes.append(f"while the {a.buff_source} stands (foes have advantage): {buffed} XP, threat {res['buffed_threat']};"
                     f" once destroyed: {total} XP, threat {band}")
    res["warnings"] += retreat_ally(a, res, notes)
    if a.trigger:
        if not a.wave:
            res["warnings"].append("--trigger with no --wave")
        for i, w in enumerate(waves, 1):
            notes.append(f"wave {i} ({w['count']}x{w['foe']}) enters when a foe on the field is {a.trigger}, not on a round")
        if a.mission and a.mission != "kill":
            res["warnings"].append(f"waves on {a.trigger} reward fighting, but the mission is {a.mission};"
                                   " let the real solution stop the waves")
    if a.waves:
        day = total + wave_xp
        cap = budgets["moderate"] * DAY_FIGHTS
        res["day_xp"], res["day_budget"] = day, cap
        notes.append(f"waves as one no-rest fight: {day} XP against a day budget of {cap} ({DAY_FIGHTS} x moderate)")
        if day > cap:
            res["warnings"].append(f"waves total {day} XP with no rest, over the day budget of {cap}; cut a wave or allow a breather")
    bad = any("do not use" in n for n in notes)
    if a.json:
        print(json.dumps(res, indent=2))
        sys.exit(1 if bad else 0)
    print(f"{a.system} party of {a.party} at level {a.level}: {total} XP, threat {band}")
    print("budgets: " + ", ".join(f"{k} {v}" for k, v in budgets.items()))
    if res["next"]:
        print(f"next band: {res['next']['threat']} needs {res['next']['xp_needed']} XP more")
    if roles:
        print("roles: " + ", ".join(f"{k} {v}" for k, v in sorted(roles.items())))
    for n in res["notes"]:
        print("note: " + n)
    for w in res["warnings"]:
        print("warn: " + w)
    sys.exit(1 if bad else 0)


DAY_FIGHTS = 3  # a no-rest day's budget in moderate fights; our number


def protect_rounds(spec, attackers):
    """OBJ:COUNT:HP objects hit one at a time by N attackers doing DMG each, no rolls: the round each one breaks."""
    try:
        obj, cnt, hp = spec.split(":")
        cnt, hp = int(cnt), int(hp)
        n, dmg = (int(x) for x in (attackers or "").split(":"))
    except ValueError:
        die("--protect OBJ:COUNT:HP wants --attackers N:DMG, e.g. --protect pillar:3:20 --attackers 4:6")
    if min(cnt, hp, n, dmg) < 1:
        die("--protect and --attackers numbers must be 1 or more")
    hits = -(-hp // dmg)
    return [{"object": obj, "n": i, "hp": hp, "round": -(-(i * hits) // n)} for i in range(1, cnt + 1)]


HORDE = 12  # more single foes than this at once bog the table down; our number
HORDE_WAVE = 8


def solo_horde_warnings(a):
    """--solo needs tactics, a fallback and terrain; a horde over HORDE foes with no --wave should come in waves."""
    w = []
    if a.solo:
        for flag, why in (("tactics", "what the solo does each round"), ("fallback", "what it does when hurt or cornered"),
                          ("terrain", "the ground it uses")):
            if not getattr(a, flag):
                w.append(f"solo with no --{flag}: {why}; a lone foe with only attacks folds to action economy")
    if (a.spike or a.boss_dpr) and not a.pc_hp:
        w.append("--spike with no --pc-hp: give the lowest PC's full HP")
    for sp in a.spike or []:
        if a.pc_hp and sp >= a.pc_hp:
            w.append(f"a foe's burst of {sp} can drop a PC from full ({a.pc_hp} HP) in one turn; cut it or telegraph it")
    if a.boss_dpr and a.pc_hp and a.boss_dpr >= a.pc_hp:
        w.append(f"boss all-hit damage {a.boss_dpr} a round kills the lowest PC ({a.pc_hp} HP) in one round;"
                 " give healing, temp HP or a buffer before the fight")
    if len(a.foe) > HORDE and not a.wave:
        w.append(f"{len(a.foe)} foes at once with no --wave: send waves of about {HORDE_WAVE} with a breather between,"
                 " or fold weak ones into a --throng")
    return w


def pc_hp_arg(v):
    """'24' or '24,31,40' -> the lowest PC's full HP."""
    try:
        return min(int(x) for x in v.split(",") if x.strip())
    except ValueError:
        raise argparse.ArgumentTypeError(f"--pc-hp wants a number or a,b,c, got {v!r}")


def split_roles(foes):
    """'5:brute' or '5 role:brute' -> level '5' and a role count. Unroled foes count as 'none'."""
    levels, roles = [], {}
    for f in foes:
        f = str(f).strip()
        role = None
        if " role:" in f:
            f, role = f.split(" role:", 1)
        elif ":" in f:
            f, role = f.split(":", 1)
        levels.append(f.strip())
        if role and role.strip():
            r = role.strip().lower()
            roles[r] = roles.get(r, 0) + 1
    if roles and sum(roles.values()) < len(levels):
        roles["none"] = len(levels) - sum(roles.values())
    return levels, roles


def role_warnings(roles, n):
    """A fight of 4+ foes that all share one role plays as one long repeated turn."""
    named = {k: v for k, v in roles.items() if k != "none"}
    if n >= 4 and len(named) == 1 and sum(named.values()) == n:
        return [f"{n} foes, all {next(iter(named))}: mix roles (brute, skirmisher, artillery, controller, leader, lurker) so the fight has more than one problem"]
    return []


HAZARD_REPEAT = 0.1  # each copy of an identical hazard adds this share of one; one answer beats them all


def hazard_xp(system, hazards, level):
    """Identical hazards count barely more than one: the first in full, each repeat a tenth."""
    xp, notes = 0, []
    for h in sorted(set(hazards)):
        n = hazards.count(h)
        one, note = foe_xp(system, h, level)
        if one is None:
            notes.append(f"hazard {h}: {note}")
            continue
        xp += round(one * (1 + HAZARD_REPEAT * (n - 1)))
        if n > 1:
            notes.append(f"hazard {h} x{n}: counted as about one; vary them so one answer does not beat all")
    return xp, notes


def plan_waves(a):
    """Reinforcement waves 'ROUND:COUNTxFOE[:removed_by]'; a finite --pool; --prep steps remove waves."""
    waves, xp, warns = [], 0, []
    done = set(a.prep or [])
    drawn = 0
    for spec in a.wave or []:
        parts = spec.split(":")
        try:
            rnd = int(parts[0])
            cnt, _, foe = parts[1].partition("x")
            cnt = int(cnt)
        except (ValueError, IndexError):
            die(f"bad wave {spec!r} (use ROUND:COUNTxFOE, e.g. 3:2x1, optional :removed_by)")
        foe = foe or str(a.level)
        by = parts[2] if len(parts) > 2 and parts[2] else None
        w = {"round": rnd, "count": cnt, "foe": foe, "removed_by": by, "removed": bool(by and by in done)}
        waves.append(w)
        if w["removed"]:
            continue
        drawn += cnt
        if a.pool is not None and drawn > a.pool:
            warns.append(f"wave at round {rnd} draws past the defender pool ({drawn} of {a.pool}); cut it or grow the pool")
        one, _ = foe_xp(a.system, foe, a.level)
        xp += (one or 0) * cnt
    for p in done - {w["removed_by"] for w in waves}:
        warns.append(f"prep step {p!r} removes no wave; let it change the fight or drop it")
    if waves and a.morale is None:
        warns.append("reinforcements with no --morale: say when the foes retreat (e.g. half) so the fight can end")
    if a.smart and not a.escape:
        warns.append("intelligent foes with no escape route (--escape): they will flee anyway or fight to a pointless death")
    return waves, xp, warns


def mission_warnings(a):
    """Warnings for a fight that is only a damage race (no goal, no clock, foes that undo damage)."""
    w = []
    if a.mission is None:
        return w
    if a.mission == "kill":
        w.append("kill-only mission: add a goal besides killing (rescue, hold, escape, steal, stop a ritual)")
    elif a.clock is None:
        w.append(f"{a.mission} mission has no clock: give it a round limit (--clock N)")
    if a.clock is not None and not 1 <= a.clock <= 5:
        w.append(f"clock of {a.clock} rounds; 1 to 5 keeps pressure on")
    if a.healers:
        w.append(f"{a.healers} foe(s) heal or grant temp HP: fights drag; cap it or make the healer a target")
    return w


def cmd_budget(a):
    if a.system == "5e":
        budgets = dnd_budgets(a.party, a.level)
        if a.threat not in budgets:
            die("5e threats: low, moderate, high")
        xp = budgets[a.threat]
        mixes = []
        for cr, v in sorted(CR_XP.items(), key=lambda kv: kv[1]):
            n = xp // v
            if 1 <= n <= 8:
                mixes.append(f"{n} x CR {cr} ({n * v} XP)")
        mixes = mixes[-4:]
    else:
        budgets = pf_budgets(a.party)
        if a.threat not in budgets:
            die("pf2e/sf2e threats: trivial, low, moderate, severe, extreme")
        xp = budgets[a.threat]
        mixes = []
        for d in range(4, -5, -1):
            v = PF_XP[d]
            n = xp // v
            if 1 <= n <= 8:
                mixes.append(f"{n} x level {a.level + d} ({n * v} XP)")
        mixes = mixes[:4]
    if a.json:
        print(json.dumps({"xp": xp, "mixes": mixes}, indent=2))
        return
    print(f"{a.threat} for {a.party} at level {a.level}: {xp} XP")
    for m in mixes:
        print("  " + m)


# ---------- tracker ----------

def tload(p):
    if not p.exists():
        die(f"no tracker at {p}; start one with: tracker init")
    return json.loads(p.read_text(encoding="utf-8"))


def tsave(p, d):
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(d, indent=2) + "\n", encoding="utf-8", newline="\n")
    os.replace(tmp, p)


def find(d, name):
    for c in d["order"]:
        if c["name"].lower() == name.lower():
            return c
    die(f"no combatant named {name}")


def show(d, public=False):
    """Print the order. public: the players' board, damage taken but never HP or HP max."""
    print(f"round {d['round']}" + (f", turn timer {d['timer']} s (GM may pause it)" if d.get("timer") else ""))
    up = [i for i, c in enumerate(d["order"]) if c["hp"] > 0 and i != d["turn"]]
    deck = next((i for i in up if i > d["turn"]), up[0] if up else None)
    for i, c in enumerate(d["order"]):
        mark = ">" if i == d["turn"] else ("+" if i == deck else " ")
        conds = (" [" + ", ".join(c["conditions"]) + "]") if c["conditions"] else ""
        conds += "".join(f" ({e['name']} {e['rounds']}r)" for e in c.get("effects", []))
        conds += "".join(f" ({x['name']} stage {x['stage'] + 1}/{len(x['stages'])})" for x in c.get("poisons", []))
        conds += "".join(f" ({x['name']} step {x['step'] + 1}/{len(x['steps'])})" for x in c.get("curses", []))
        state = " DOWN" if c["hp"] <= 0 else ""
        hp = f"took {c['max_hp'] - c['hp']}" if public else f"{c['hp']}/{c['max_hp']}"
        print(f"{mark} {c['init']:>3} {c['name']:<16} {hp}{state}{conds}")
    for c in d.get("clocks", []):
        print(f"clock {c['name']}: {c['left']} {c['unit']}(s) left" + (f" ({c['owner']})" if c.get("owner") else ""))


def tick_effects(d):
    """A new round: every effect loses a round; at 0 it ends and is logged."""
    for c in d["order"]:
        keep = []
        for e in c.get("effects", []):
            e["rounds"] -= 1
            if e["rounds"] > 0:
                keep.append(e)
            else:
                d["log"].append(f"r{d['round']} {c['name']}: {e['name']} ended")
                print(f"{c['name']}: {e['name']} ended")
        if "effects" in c:
            c["effects"] = keep


def tick_poisons(d):
    """A new round: each poison's interval counts down; at 0 it moves to its next stage, past the last it ends."""
    for c in d["order"]:
        keep = []
        for x in c.get("poisons", []):
            x["left"] -= 1
            if x["left"] <= 0:
                x["stage"] += 1
                x["left"] = x["every"]
                if x["stage"] >= len(x["stages"]):
                    d["log"].append(f"r{d['round']} {c['name']}: {x['name']} ran its course")
                    print(f"{c['name']}: {x['name']} ran its course")
                    continue
                print(f"{c['name']}: {x['name']} stage {x['stage'] + 1}: {x['stages'][x['stage']]} (save again{dc_text(x)})")
            elif x.get("save_each"):
                print(f"{c['name']}: {x['name']} save again{dc_text(x)} (each round)")
            keep.append(x)
        if "poisons" in c:
            c["poisons"] = keep


def dc_text(x):
    return (f", DC {x['dc']}" if x.get("dc") else "") + (f", {x['damage']} damage" if x.get("damage") else "")


DIE_STEPS = (4, 6, 8, 10, 12)


def step_die(spec, potency):
    """'2d6' one die step up or down (d4 floor, d12 cap) for a stronger or weaker dose."""
    import re
    m = re.fullmatch(r"(\d*)d(\d+)", spec.strip().lower())
    if not m or int(m.group(2)) not in DIE_STEPS:
        die(f"--damage {spec!r}: use NdX with X one of 4, 6, 8, 10, 12")
    i = DIE_STEPS.index(int(m.group(2))) + {"up": 1, "down": -1}.get(potency, 0)
    return f"{m.group(1)}d{DIE_STEPS[max(0, min(i, len(DIE_STEPS) - 1))]}"


def tick_owner(d, name):
    """A countdown die turns down one on its owner's turn; at 0 it fires."""
    for c in d.get("clocks", []):
        if c["unit"] == "owner" and c.get("owner") == name:
            c["left"] -= 1
            if c["left"] > 0:
                print(f"countdown {c['name']}: {c['left']} on the die")
    tick_clocks(d, None)


def tick_clocks(d, unit):
    """unit turn or round: those clocks lose one; None only reports. A clock at 0 fires and is removed."""
    keep = []
    for c in d.get("clocks", []):
        if unit and c["unit"] == unit:
            c["left"] -= 1
        if c["left"] <= 0:
            d["log"].append(f"r{d['round']} clock {c['name']} fires")
            print(f"clock {c['name']} fires")
        else:
            keep.append(c)
    if "clocks" in d:
        d["clocks"] = keep


HEART = 10  # HP in one heart block
HEART_CHIP = 1  # our number: hearts one PC knocks off a foe per round, on average


def hazard_immune_warnings(a):
    """A hazard whose damage type the boss is immune to hurts only the party."""
    imm = {x.strip().lower() for x in (getattr(a, "immune", None) or [])}
    out = []
    for t in getattr(a, "hazard_type", None) or []:
        if t.strip().lower() in imm:
            out.append(f"hazard deals {t} and the boss is immune to {t}: the hazard only hurts the party; "
                       "make that the point (lure them in) or change the type")
    if getattr(a, "hazard_type", None) and not a.hazard:
        out.append("--hazard-type with no --hazard")
    return out


def hearts_warnings(a, notes):
    """Foe HP as heart blocks against party size and the fight length wanted."""
    hp = getattr(a, "hearts", None)
    if not hp:
        return []
    warns, total = [], 0
    for h in hp:
        if h < 1:
            die(f"--hearts {h}: foe HP must be 1 or more")
        n = -(-h // HEART)
        total += n
        if n > a.party * 3:
            warns.append(f"foe with {h} HP is {n} hearts, over 3 per PC ({a.party * 3}); "
                         "it soaks the whole fight, split it or give it phases")
    rounds = total / (a.party * HEART_CHIP)
    notes.append(f"hearts: {total} block(s) of {HEART} HP, about {rounds:.1f} round(s) for {a.party} PCs "
                 f"(our chip rate {HEART_CHIP} heart per PC per round)")
    want = a.rounds
    if rounds > want * 1.5:
        warns.append(f"{total} hearts is about {rounds:.1f} rounds, past 1.5x the {want} wanted; cut HP or add a way to end it early")
    elif rounds < want * 0.5:
        warns.append(f"{total} hearts is about {rounds:.1f} rounds, under half the {want} wanted; the fight may end before it starts")
    return warns


def cmd_tracker(a):
    p = Path(a.file)
    if a.action == "init":
        order = []
        for spec in a.args:
            parts = spec.split(":")
            if len(parts) != 3:
                die(f"combatant as name:initiative:hp, got {spec}")
            try:
                order.append({"name": parts[0], "init": int(parts[1]), "hp": int(parts[2]), "max_hp": int(parts[2]), "conditions": []})
            except ValueError:
                die(f"initiative and hp must be numbers: {spec}")
        if len({c["name"].lower() for c in order}) != len(order):
            die("combatant names must be unique")
        order.sort(key=lambda c: -c["init"])
        d = {"round": 1, "turn": 0, "order": order, "log": []}
        if a.timer:
            d["timer"] = a.timer
    else:
        d = tload(p)
        if a.action in ("hit", "heal"):
            if len(a.args) != 2:
                die(f"{a.action} NAME AMOUNT")
            c = find(d, a.args[0])
            n = int(a.args[1])
            c["hp"] = max(0, c["hp"] - n) if a.action == "hit" else min(c["max_hp"], c["hp"] + n)
            d["log"].append(f"r{d['round']} {c['name']} {a.action} {n} -> {c['hp']}")
        elif a.action == "late":
            c = d["order"][d["turn"]]
            if "delayed" not in c["conditions"]:
                c["conditions"].append("delayed")
            d["log"].append(f"r{d['round']} {c['name']} out of time ({d.get('timer', '?')} s), delayed")
            a.action = "next"
        if a.action == "next":
            alive = [i for i, c in enumerate(d["order"]) if c["hp"] > 0]
            if not alive:
                die("everyone is down")
            i = d["turn"]
            while True:
                i += 1
                if i >= len(d["order"]):
                    i, d["round"] = 0, d["round"] + 1
                    tick_effects(d)
                    tick_poisons(d)
                    tick_clocks(d, "round")
                if d["order"][i]["hp"] > 0:
                    break
            d["turn"] = i
            tick_clocks(d, "turn")
            tick_owner(d, d["order"][i]["name"])
        elif a.action == "clock":
            if a.args and a.args[0] == "tick":
                names = a.args[1:] or [c["name"] for c in d.get("clocks", [])]
                for n in names:
                    c = next((c for c in d.get("clocks", []) if c["name"].lower() == n.lower()), None)
                    if not c:
                        die(f"no clock named {n}")
                    c["left"] -= 2 if a.fail else 1
                tick_clocks(d, None)
            elif len(a.args) == 2:
                try:
                    n = int(a.args[1])
                except ValueError:
                    die("clock NAME N")
                d.setdefault("clocks", []).append({"name": a.args[0], "left": n, "unit": a.unit})
            else:
                die("clock NAME N --unit turn|round, or clock tick [NAME] [--fail]")
        elif a.action == "poison":
            if a.args[:1] == ["cure"] and len(a.args) >= 2:
                c = find(d, a.args[1])
                c["poisons"] = [x for x in c.get("poisons", []) if len(a.args) > 2 and x["name"].lower() != a.args[2].lower()]
                d["log"].append(f"r{d['round']} {c['name']} cured")
            elif len(a.args) in (3, 4):
                c = find(d, a.args[0])
                stages = [x.strip() for x in a.args[2].split(",") if x.strip()]
                try:
                    every = int(a.args[3]) if len(a.args) == 4 else 1
                except ValueError:
                    die("poison interval must be a number of rounds")
                if not stages or every < 1:
                    die("poison needs stages a,b,c and an interval of 1 or more rounds")
                x = {"name": a.args[1], "stages": stages, "stage": 0, "every": every, "left": every}
                if a.save_each:
                    x["save_each"] = True
                if a.dc:
                    x["dc"] = a.dc + POTENCY.get(a.potency, 0)
                elif a.potency and not a.damage:
                    die("--potency needs --dc or --damage")
                if a.damage:
                    x["damage"] = step_die(a.damage, a.potency)
                    print(f"{a.args[1]} damage {x['damage']} per stage" + (f" (potency {a.potency} from {a.damage})" if a.potency else ""))
                if a.shelf_life is not None and a.age is not None and a.age > a.shelf_life:
                    print(f"warn: {a.args[1]} is {a.age:g} days old, past its {a.shelf_life:g}-day shelf life; "
                          "treat it as potency down or inert")
                c.setdefault("poisons", []).append(x)
                print(f"{c['name']}: {a.args[1]} stage 1: {stages[0]}{dc_text(x)}")
            else:
                die("poison NAME POISON STAGE1,STAGE2,... [INTERVAL_ROUNDS], or poison cure NAME [POISON]")
        elif a.action == "curse":
            tracker_curse(a, d)
        elif a.action == "rest":
            tracker_rest(a, d)
        elif a.action == "countdown":
            if len(a.args) != 2 or not a.owner:
                die("countdown NAME dN --owner COMBATANT")
            try:
                n = int(a.args[1].lstrip("dD"))
            except ValueError:
                die("countdown die as dN, e.g. d6")
            owner = find(d, a.owner)["name"]
            d.setdefault("clocks", []).append({"name": a.args[0], "left": n, "unit": "owner", "owner": owner})
        elif a.action == "cond":
            if len(a.args) < 2:
                die("cond NAME CONDITION [--remove]")
            c = find(d, a.args[0])
            cond = " ".join(a.args[1:])
            if a.remove:
                c["conditions"] = [x for x in c["conditions"] if x != cond]
            elif cond not in c["conditions"]:
                c["conditions"].append(cond)
        elif a.action == "effect":
            if len(a.args) < 3:
                die("effect NAME EFFECT ROUNDS")
            c = find(d, a.args[0])
            try:
                n = int(a.args[-1])
            except ValueError:
                die("effect rounds must be a number")
            if n < 1:
                die("effect rounds must be at least 1")
            c.setdefault("effects", []).append({"name": " ".join(a.args[1:-1]), "rounds": n})
        elif a.action == "add":
            if len(a.args) != 1 or len(a.args[0].split(":")) != 3:
                die("add name:initiative:hp")
            n, i, h = a.args[0].split(":")
            cur = d["order"][d["turn"]]
            d["order"].append({"name": n, "init": int(i), "hp": int(h), "max_hp": int(h), "conditions": []})
            d["order"].sort(key=lambda c: -c["init"])
            d["turn"] = d["order"].index(cur)
    if a.action != "show":
        tsave(p, d)
    show(d, a.public)


def cmd_combatlog(a):
    """Time a real fight: CSV rows actor,start,end in seconds (round,actor,start,end also works)."""
    import csv, statistics
    turns = {}
    rows = list(csv.reader(Path(a.log).read_text(encoding="utf-8").splitlines()))
    rows = [r for r in rows if r and not r[0].strip().lower() in ("actor", "round")]
    if not rows:
        die("no turns in log")
    for r in rows:
        try:
            actor, start, end = r[-3].strip(), float(r[-2]), float(r[-1])
        except (ValueError, IndexError):
            die(f"row as actor,start,end: {','.join(r)}")
        turns.setdefault(actor, []).append(end - start)
    total = max(float(r[-1]) for r in rows) - min(float(r[-2]) for r in rows)
    gm = sum(turns.get(a.gm, []))
    print(f"fight {total / 60:.1f} min, {sum(map(len, turns.values()))} turns, GM share {gm / total:.0%}" if total else "fight 0 min")
    slow = []
    for actor, ts in sorted(turns.items(), key=lambda kv: -statistics.median(kv[1])):
        med = statistics.median(ts)
        flag = " SLOW" if med > a.budget and actor != a.gm else ""
        if flag:
            slow.append(actor)
        print(f"  {actor:<16} median {med:>5.0f}s  longest {max(ts):>5.0f}s  turns {len(ts)}{flag}")
    if slow:
        print(f"over {a.budget:.0f}s a turn: {', '.join(slow)}")


# ---------- character ----------

def check_char(c):
    errs = [f"missing {k}" for k in SCHEMA_REQUIRED if k not in c]
    ab = c.get("abilities", {})
    if isinstance(ab, dict):
        errs += [f"abilities missing {k}" for k in ABILITIES if k not in ab]
        errs += [f"ability {k} is not a number" for k, v in ab.items() if not isinstance(v, (int, float))]
    else:
        errs.append("abilities must be an object")
    if "level" in c and not (isinstance(c["level"], int) and 1 <= c["level"] <= 20):
        errs.append("level must be 1 to 20")
    return errs


def load_char(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        die(f"{path}: {e}")


def cmd_check(a):
    if getattr(a, "open_choices", False):
        return check_open(a)
    if a.haste or a.caution:
        return check_pace(a)
    if a.lint:
        return check_lint(a)
    if a.uncertain:
        return check_uncertain(a)
    if not a.character:
        die("check CHARACTER.json, or --lint FILE, or --uncertain --dc N")
    errs = check_char(load_char(a.character))
    for e in errs:
        print("error: " + e)
    print("ok" if not errs else f"{len(errs)} problem(s)")
    sys.exit(1 if errs else 0)


def mod(c, k):
    v = c["abilities"][k]
    return v if c.get("modifiers") else (v - 10) // 2


def cmd_sheet(a):
    c = load_char(a.character)
    errs = check_char(c)
    if errs:
        die("; ".join(errs))
    L = [f"# {c['name']}", f"Level {c['level']} {c['ancestry']} {c['class']} ({c['system']})", ""]
    L.append("| " + " | ".join(k.upper() for k in ABILITIES) + " |")
    L.append("|" + "---|" * len(ABILITIES))
    L.append("| " + " | ".join(f"{mod(c, k):+d}" for k in ABILITIES) + " |")
    L += ["", f"**HP** {c['hp']}" + (f"  **AC** {c['ac']}" if "ac" in c else "") + (f"  **Speed** {c['speed']}" if "speed" in c else "")]
    for key, head in (("saves", "Saves"), ("skills", "Skills")):
        if c.get(key):
            L += ["", f"## {head}", ", ".join(f"{k} {v:+d}" if isinstance(v, int) else f"{k} {v}" for k, v in c[key].items())]
    for key, head in (("attacks", "Attacks"), ("feats", "Feats and abilities"), ("gear", "Gear")):
        if c.get(key):
            L += ["", f"## {head}"]
            for x in c[key]:
                if isinstance(x, dict):
                    L.append("- " + " ".join(str(v) for v in x.values()))
                else:
                    L.append(f"- {x}")
    if c.get("notes"):
        L += ["", "## Notes", c["notes"]]
    md = "\n".join(L) + "\n"
    if a.out:
        Path(a.out).write_text(md, encoding="utf-8", newline="\n")
        print(f"wrote {a.out}")
    else:
        sys.stdout.write(md)


def prep_sections(text):
    sec, cur = {}, None
    for line in text.splitlines():
        if line.startswith("## "):
            cur = line[3:].strip().lower()
            sec[cur] = []
        elif cur is not None and line.strip():
            sec[cur].append(line.strip())
    return sec


LIKELY = ["definite", "possible", "unlikely"]


def tag(text, key):
    """Value of a 'key: value' tag inside a bullet, up to the next ';' (lower case, '' if absent)."""
    for part in text.split(";"):
        k, _, v = part.partition(":")
        if k.strip().lower().endswith(key) and k.strip().lower().split()[-1:] == [key]:
            return v.strip().lower()
    return ""


DIFF_RANK = {"trivial": 0, "easy": 1, "low": 1, "moderate": 2, "hard": 3, "high": 3, "severe": 4, "deadly": 4, "extreme": 5}
STAKES = ("position", "assets", "character", "party")
LEVERS = {"damage": ("damage",), "disruption": ("hazard", "terrain"), "duration": ("timer", "clock")}
FAIL_KINDS = ("time", "alarm", "clock", "cost", "complication")
MEMENTOS = ("clue", "loss", "gain", "plea", "curse", "known-foe")


def cmd_prep(a):
    """Check a session card: an opening, N leads, NPCs that each want something, fights with a way out."""
    if a.secret:
        return prep_secret(a)
    if a.players:
        return prep_players(a)
    if a.finale:
        return prep_finale(a)
    sec = prep_sections(Path(a.card).read_text(encoding="utf-8"))
    bullets = lambda k: [l[2:].strip() for l in sec.get(k, []) if l[:2] in ("- ", "* ")]
    errs, warns = [], []
    if not sec.get("opening"):
        errs.append("no ## Opening: write how the session starts")
    leads = bullets("leads")
    if len(leads) != a.leads:
        errs.append(f"## Leads has {len(leads)}, want {a.leads}: enough for a real choice, few enough to prep")
    npcs = bullets("npcs")
    if not npcs:
        errs.append("no ## NPCs bullets")
    for n in npcs:
        if ":" not in n or not n.split(":", 1)[1].strip():
            errs.append(f"NPC without a goal (write 'Name: what they want now'): {n}")
    for f in bullets("fights"):
        if "out:" not in f.lower():
            warns.append(f"fight without a way to end early (add 'out: ...'): {f}")
    for h in bullets("hazards"):
        if "warned:" not in h.lower():
            errs.append(f"hazard with no warning before players can prepare (add 'warned: where they learn of it'): {h}")
    hz = [h.split(":", 1)[0].strip().lower() for h in bullets("hazards")]
    for h in sorted({h for h in hz if hz.count(h) > 1}):
        warns.append(f"{hz.count(h)} hazards named {h!r}: one answer beats them all, so they count as about one; vary them")
    for x in bullets("fights") + bullets("hazards"):
        lx = x.lower()
        if "lethal" in lx and "hidden: yes" in lx:
            errs.append(f"lethal and hidden: players get no fair chance; make it visible or weaker: {x}")
        elif "lethal" in lx and "tell:" not in lx and "warned:" not in lx:
            warns.append(f"lethal threat with no tell (add 'tell: the sign players can notice'): {x}")
    clock = bullets("clock")
    if clock:
        if not any(c.lower().startswith("shown:") for c in clock):
            warns.append("## Clock has no 'shown:' line; players should see it tick")
        for c in clock:
            if not c.lower().startswith("shown:") and (":" not in c or not c.split(":", 1)[1].strip()):
                errs.append(f"clock step without a consequence (write 'step: what happens'): {c}")
    players = [x.split(":", 1)[0].strip() for x in bullets("players")]
    items = leads + bullets("fights") + bullets("hazards") + bullets("scenes")
    for pl in players:
        if not any(pl.lower() in [w.strip() for w in tag(x, "for").split(",")] for x in items):
            warns.append(f"{pl} has no moment (tag a lead, fight or scene 'for: {pl}')")
    tags = [tag(x, "likely") for x in items if tag(x, "likely")]
    for t in tags:
        if t not in LIKELY:
            errs.append(f"likely: {t}, use {LIKELY}")
    if tags:
        if "definite" not in tags:
            warns.append("no item is likely: definite; prep first what will surely happen")
        if tags.count("unlikely") * 2 > len(tags):
            warns.append(f"{tags.count('unlikely')} of {len(tags)} tagged items are unlikely; prep those last or lightly")
    diffs = [tag(x, "diff") for x in bullets("fights") if tag(x, "diff")]
    if len(diffs) >= 3:
        if not set(diffs) & {"trivial", "easy", "low"}:
            warns.append("no easy fight among the rated ones; give the party a fight to feel strong in")
        if not set(diffs) & {"hard", "severe", "extreme", "high", "deadly"}:
            warns.append("no hard fight among the rated ones; one should test them")
    prev = None
    for f in bullets("fights"):
        timed = tag(f, "timer") or tag(f, "clock")
        if (tag(f, "threat") or tag(f, "diff")) and not timed and not tag(f, "treat"):
            warns.append(f"fight with a threat but no timer and no treat (add 'timer: ...' or 'treat: an edge they can find'): {f}")
        rank = DIFF_RANK.get(tag(f, "diff"), None)
        harder = "climax" in f.lower() or (rank is not None and prev is not None and rank > prev)
        if harder:
            lv = {x.strip() for x in tag(f, "levers").split(",") if x.strip()}
            if not lv:
                lv = {k for k, keys in LEVERS.items() if any(tag(f, t) for t in keys)}
            if len(lv) < 2:
                warns.append(f"harder fight turns {len(lv)} lever(s) ({', '.join(sorted(lv)) or 'none'}); "
                             f"raise two of damage, disruption, duration: {f}")
        if rank is not None:
            prev = rank
    stakes = [(f, tag(f, "stakes")) for f in bullets("fights") if tag(f, "stakes")]
    for f, s in stakes:
        if s not in STAKES:
            errs.append(f"stakes: {s}, use {', '.join(STAKES)}")
        elif "climax" in f.lower() and STAKES.index(s) < STAKES.index("character"):
            warns.append(f"climax risks only {s}; a climax should put a character or the party on the line: {f}")
    if len(stakes) >= 2 and len({s for _, s in stakes}) == 1:
        warns.append(f"every rated fight risks {stakes[0][1]}; vary what is at stake")
    for x in items + bullets("obstacles"):
        if tag(x, "roll"):
            of = tag(x, "on_fail")
            if not of:
                warns.append(f"one roll gates progress with no on_fail: (time, alarm, clock, cost or complication): {x}")
            elif of.split()[0].strip(",.") not in FAIL_KINDS:
                warns.append(f"on_fail: {of}; a failure should move play: " + ", ".join(FAIL_KINDS))
    fights = bullets("fights")
    if fights and not any(tag(f, "memento") for f in fights):
        warns.append("no fight leaves a memento: (" + ", ".join(MEMENTOS) + "); give one fight something to remember")
    for f in fights:
        m = tag(f, "memento")
        if m and m.split()[0].strip(",.") not in MEMENTOS:
            warns.append(f"memento: {m}, use " + ", ".join(MEMENTOS))
    for n in npcs:
        if tag(n, "opposed") in YES or tag(n, "foe") in YES:
            places = [p for p in tag(n, "where").replace("|", ",").split(",") if p.strip()]
            if len(places) < 2:
                warns.append(f"opposing NPC found in {len(places)} place(s); give two or more (where: a, b) "
                             f"so the party can meet them whichever way they go: {n}")
    if "rooms" in sec or "dungeon" in sec:
        rest = bullets("rest")
        if not rest:
            warns.append("dungeon card with no ## Rest: say where the party can rest (where:) and what it costs (cost:)")
        elif not any("where:" in r.lower() for r in rest) or not any("cost:" in r.lower() for r in rest):
            warns.append("## Rest wants a where: line and a cost: line (a clock, an alarm or a spent resource)")
    if a.hours:
        rate = 0.75 if a.learning else 1.0
        if len(fights) > a.hours * rate:
            warns.append(f"{len(fights)} fights in {a.hours:g} h; about {rate:g} an hour fits (our default, from 4e grid play)")
    if a.first:
        for k in ("prologue", "intros"):
            if not sec.get(k):
                errs.append(f"first session with no ## {k.title()}")
        if not any("bond:" in l.lower() for l in sec.get("intros", [])):
            errs.append("first session: no bond: line in ## Intros (why these PCs travel together)")
    elif a.hours and not sec.get("recap"):
        warns.append("no ## Recap: open a later session with what happened last time")
    prep_flow(bullets("flow"), errs, warns)
    prep_scenes(sec, a, errs, warns)
    threads = [tag(n, "thread") for n in npcs if tag(n, "thread")]
    if players and threads:
        for pl in players:
            if not any(t.startswith("for") and pl.lower() in t[3:].replace(",", " ").split() for t in threads):
                warns.append(f"{pl} has no NPC thread (tag an NPC 'thread: for {pl}')")
    import re
    m = re.search(r"^hours:\s*([\d.]+)", Path(a.card).read_text(encoding="utf-8"), re.M | re.I)
    hours = float(m.group(1)) if m else a.hours
    breaks = bullets("break")
    if hours and hours >= 4 and not breaks:
        warns.append(f"{hours:g} h session with no ## Break (at: hour; goal_check: fallback ending)")
    for b in breaks:
        if not tag(b, "goal_check"):
            warns.append(f"break with no goal_check: (where the night ends if time runs short): {b}")
    false = [l for l in leads if "(false)" in l.lower()]
    if false and len(false) >= len(leads) - len(false):
        warns.append(f"{len(false)} false leads of {len(leads)}; keep them fewer than the real ones")
    for l in false:
        if "ends:" not in l.lower():
            warns.append(f"false lead with no ending (add 'ends: how players learn it is a dead end'): {l}")
    prep_rotation_purpose(fights, a, errs, warns)
    if a.cues:
        cued = [l for l in leads if "cue:" in l.lower()]
        if len(cued) < a.cues:
            errs.append(f"{len(cued)} lead(s) with a cue:, want {a.cues}+ (the line or sight that puts the lead "
                        "in front of the players)")
    if a.end:
        prep_climax_time(a.end, a.climax_min)
    for w in warns:
        print("warn: " + w)
    for e in errs:
        print("error: " + e)
    if errs:
        sys.exit(1)
    print(f"ok: opening, {len(leads)} leads, {len(npcs)} NPCs with goals")


PURPOSES = ("show-villain", "warning", "obstacle", "reward", "pace", "story")


def prep_rotation_purpose(fights, a, errs, warns):
    """--rotation: no two fights of one type: in a row, at most 4 a session. --purpose: every fight names a
    purpose:; show-villain needs escape:, warning needs clues:."""
    if a.rotation:
        types = [tag(f, "type") for f in fights]
        for i in range(1, len(types)):
            if types[i] and types[i] == types[i - 1]:
                warns.append(f"fights {i} and {i + 1} are both {types[i]}; alternate the kind of encounter")
        if len(fights) > 4:
            warns.append(f"{len(fights)} fights in one session; 4 is the most that stays fresh (our number)")
    if a.purpose:
        for f in fights:
            pu = tag(f, "purpose")
            if not pu:
                errs.append(f"fight with no purpose: ({', '.join(PURPOSES)}): {f}")
            elif pu not in PURPOSES:
                warns.append(f"purpose: {pu}, use {', '.join(PURPOSES)}")
            elif pu == "show-villain" and not tag(f, "escape"):
                errs.append(f"purpose show-villain with no escape: (how the villain leaves alive): {f}")
            elif pu == "warning" and not tag(f, "clues"):
                warns.append(f"purpose warning with no clues: (what the party learns from it): {f}")


def prep_climax_time(end, minutes):
    """--end HH:MM --climax-min N: the latest clock time the final scene can start."""
    hh, _, mm = end.partition(":")
    if not (hh.isdigit() and mm.isdigit() and len(mm) == 2 and int(hh) < 24 and int(mm) < 60):
        die("--end wants HH:MM")
    t = (int(hh) * 60 + int(mm) - minutes) % 1440
    print(f"start the climax by {t // 60:02d}:{t % 60:02d} to end at {end} ({minutes} min)")


SCENE_KEYS = ("purpose", "closing", "type", "victory", "failure", "rules", "description", "dialog", "weather", "time",
              "tactics", "names", "stats", "treasure", "from", "next", "bypass")
RULES_WORDS = r"\b(water|ice|fall|falls|falling|fire|poison|poisoned|grapple|grappled|chase)\b"
BYPASS = {"flight": ("flight", "fly", "flying"), "teleport": ("teleport", "dimension door", "misty step"),
          "scrying": ("scry", "scrying", "clairvoyance")}
REVIEW_PASSES = ("proofreader", "director", "playtester")
REVIEW_DROP = ("proofreader", "playtester", "director")  # cut first to last when time runs short


def parse_scenes(lines):
    """'### Title' sub-sections of ## Scenes; 'key: value' lines (bullets too) become fields."""
    scenes = []
    for l in lines:
        if l.startswith("### "):
            scenes.append({"title": l[4:].strip(), "f": {}, "text": []})
        elif scenes:
            body = l[2:].strip() if l[:2] in ("- ", "* ") else l
            k, _, v = body.partition(":")
            if k.strip().lower() in SCENE_KEYS and v.strip():
                scenes[-1]["f"][k.strip().lower()] = v.strip()
            scenes[-1]["text"].append(body)
    return scenes


def prep_scenes(sec, a, errs, warns):
    import re
    scenes = parse_scenes(sec.get("scenes", []))
    if not scenes:
        if a.review:
            errs.append("--review needs ## Scenes with ### Title sub-sections")
        return
    sess = " ".join(sec.get("session", [])).lower()
    for k in ("purpose", "closing"):
        if f"{k}:" not in sess:
            errs.append(f"## Scenes with no session {k}: under ## Session")
    weak = [x.strip() for x in (a.weak or "").split(",") if x.strip()]
    strong = [x.strip() for x in (a.strong or "").split(",") if x.strip()]
    for i, sc in enumerate(scenes):
        t, f = sc["title"], sc["f"]
        p = f.get("purpose")
        if not p:
            errs.append(f"scene {t}: no purpose: (what it is for)")
        elif len([x for x in re.split(r"[.!?]+", p) if x.strip()]) > 1:
            warns.append(f"scene {t}: purpose has more than one sentence; split the scene")
        if not f.get("closing"):
            warns.append(f"scene {t}: no closing: (how you know it is over)")
        if f.get("type", "").lower() == "combat":
            for k in ("victory", "failure"):
                if not f.get(k):
                    warns.append(f"scene {t}: combat with no {k}:")
        for k in weak:
            if not f.get(k):
                warns.append(f"scene {t}: no {k}: (a weak spot you listed in --weak)")
        for k in strong:
            if len(f.get(k, "").split()) > 40:
                warns.append(f"scene {t}: {k} runs over 40 words; you are strong there, write less")
        body = " ".join(sc["text"]).lower()
        if not f.get("rules") and re.search(RULES_WORDS, body):
            warns.append(f"scene {t}: mentions {re.search(RULES_WORDS, body).group(1)} with no rules: line; note the rule and page")
    if a.review:
        prep_review(scenes, a, warns)


def prep_review(scenes, a, warns):
    print("review passes, run separately: " + ", ".join(REVIEW_PASSES))
    if a.short:
        print("short on time, drop in this order: " + ", ".join(REVIEW_DROP) + " (director last)")
    for sc in scenes:
        f = sc["f"]
        if f.get("type", "").lower() == "combat" and not f.get("stats"):
            warns.append(f"proofreader: scene {sc['title']}: foes with no stats:")
        if "treasure" in [x.split(":", 1)[0].strip().lower() for x in sc["text"]] and not f.get("treasure") or \
                f.get("treasure", "").lower() in ("tbd", "?", "todo"):
            warns.append(f"proofreader: scene {sc['title']}: treasure not filled in")
    for prev, sc in zip(scenes, scenes[1:]):
        linked = prev["title"].lower() in sc["f"].get("from", "").lower() or sc["title"].lower() in prev["f"].get("next", "").lower()
        if not linked:
            warns.append(f"director: scene {sc['title']} is not linked from {prev['title']} (add from: or next:)")
    for path in a.party or []:
        c = load_char(path)
        blob = json.dumps(c).lower()
        for power, words in BYPASS.items():
            if any(w in blob for w in words):
                open_ = [sc["title"] for sc in scenes if not sc["f"].get("bypass")]
                if open_:
                    warns.append(f"playtester: {c.get('name', path)} has {power}; could it skip "
                                 + ", ".join(open_) + "? add bypass: to each")


def prep_flow(lines, errs, warns):
    """## Flow bullets '- id: text -> a, b; rules: chase, social'. start and finish required."""
    if not lines:
        return
    nxt, rules = {}, {}
    for l in lines:
        sid, _, rest = l.partition(":")
        sid = sid.strip().lower()
        parts = rest.split(";")
        _, arrow, tgt = parts[0].partition("->")
        nxt[sid] = [t.strip().lower() for t in tgt.split(",") if t.strip()] if arrow else []
        for r in (x.strip() for x in tag(rest, "rules").split(",") if x.strip()):
            rules.setdefault(r, []).append(sid)
    for k in ("start", "finish"):
        if k not in nxt:
            errs.append(f"## Flow has no {k} scene")
    for sid, ts in nxt.items():
        for t in ts:
            if t not in nxt:
                errs.append(f"flow: {sid} leads to unknown scene {t}")
    if "start" not in nxt or "finish" not in nxt:
        return

    def reach(src, edges):
        seen, todo = set(), [src]
        while todo:
            x = todo.pop()
            if x not in seen:
                seen.add(x)
                todo += edges.get(x, [])
        return seen
    back = {}
    for sid, ts in nxt.items():
        for t in ts:
            back.setdefault(t, []).append(sid)
    fwd, rev = reach("start", nxt), reach("finish", back)
    for sid in sorted(fwd - rev):
        errs.append(f"flow: {sid} is reachable from start but cannot reach finish (a dead end)")
    for sid in sorted(set(nxt) - {"start"} - set(back)):
        errs.append(f"flow: nothing leads to {sid}")

    def paths(x, seen):
        if x == "finish":
            return 1
        return sum(paths(t, seen | {t}) for t in nxt.get(x, []) if t in nxt and t not in seen)
    n = paths("start", {"start"})
    if n == 1:
        warns.append("flow has one path from start to finish; add a second route so choices matter")
    print(f"flow: {len(nxt)} scenes, {n} path(s) start to finish")
    for r, ids in sorted(rules.items()):
        print(f"rules cheat sheet: {r} ({', '.join(ids)})")


def cmd_world(a):
    """Check a setting card: 6 to 8 traits, each tied to a place, NPC or faction the players can meet."""
    if a.magic:
        return world_magic(a)
    sec = prep_sections(Path(a.card).read_text(encoding="utf-8"))
    traits = [l[2:].strip() for l in sec.get("traits", []) if l[:2] in ("- ", "* ")]
    errs = []
    if not 6 <= len(traits) <= 8:
        errs.append(f"## Traits has {len(traits)}, want 6 to 8: enough to feel distinct, few enough to remember")
    for t in traits:
        if ":" not in t or not t.split(":", 1)[1].strip():
            errs.append(f"trait not tied to a place, NPC or faction (write 'trait: where it shows'): {t}")
    for k, one, need, why in (
            ("nations", "nation", ("internal:", "external:"), "a conflict inside and one with a neighbour"),
            ("societies", "society", ("leader:", "goal:", "rule:"), "a leader, a goal now and a reward or punishment rule"),
            ("cities", "city", ("theme:", "food:", "shelter:", "shop:", "twist:"),
             "one theme, a standout food, shelter and shop, and an unwelcome twist")):
        for x in (l[2:].strip() for l in sec.get(k, []) if l[:2] in ("- ", "* ")):
            miss = [n.rstrip(":") for n in need if n not in x.lower()]
            if miss:
                errs.append(f"{one} missing {', '.join(miss)} (wants {why}): {x.split(':', 1)[0]}")
    pr = [l for l in sec.get("principles", []) if l[:2] in ("- ", "* ")]
    if "principles" in sec and not 3 <= len(pr) <= 7:
        print(f"warn: ## Principles has {len(pr)}, want 3 to 7")
    for l in (l[2:].strip() for l in sec.get("locations", []) if l[:2] in ("- ", "* ")):
        name, _, rest = l.partition(":")
        parts = [x.strip() for x in rest.split(";") if x.strip()]
        det = [x for x in parts if not x.lower().startswith("weather:")]
        if not 3 <= len(det) <= 5:
            print(f"warn: location {name.strip()}: {len(det)} details, want 3 to 5")
        if len(det) == len(parts):
            print(f"warn: location {name.strip()}: no weather:")
    for e in errs:
        print("error: " + e)
    if errs:
        sys.exit(1)
    print(f"ok: {len(traits)} traits, each with an anchor")


def cmd_threads(a):
    """Promises and planted objects: '- thread: open' or '- thread: paid'. --finale fails on any still open."""
    if a.spotlight:
        return threads_spotlight(a)
    sec = prep_sections(Path(a.card).read_text(encoding="utf-8"))
    th = [l[2:].strip() for l in sec.get("threads", []) if l[:2] in ("- ", "* ")]
    if not th:
        die("no ## Threads bullets")
    import re
    since = {}
    for t in th:
        m = re.search(r"\(opened:\s*session\s*(\d+)\)", t, re.I)
        if m:
            since[re.sub(r"\s*\(opened:[^)]*\)", "", t)] = int(m.group(1))
    th = [re.sub(r"\s*\(opened:[^)]*\)", "", t) for t in th]
    opened = [t.rsplit(":", 1)[0].strip() for t in th if t.rsplit(":", 1)[-1].strip().lower() != "paid"]
    print(f"{len(th) - len(opened)} paid, {len(opened)} open")
    now = a.session or max(since.values(), default=0)
    for t in th:
        name = t.rsplit(":", 1)[0].strip()
        if name in opened and t in since and now - since[t] > a.stale:
            print(f"warn: {name}: open {now - since[t]} sessions (since session {since[t]}); "
                  f"pay it off, advance it or drop it on purpose (--stale {a.stale})")
    if opened:
        # Bring threads back roughly in reverse order: the latest promise pays off first.
        print("pay off next (latest first): " + "; ".join(reversed(opened)))
    if a.finale and opened:
        print(f"error: finale with {len(opened)} open promise(s); pay them off or drop them on purpose")
        sys.exit(1)


SESSION_LOG = """# Session {n} log

## Played
- date:
- players present:
- characters present:

## Summary
- (three to five lines; the first becomes next session's recap)

## NPCs met
- Name: what they want now

## Places
-

## Loot
- item: who took it

## Threads
- lead or promise: open (opened: session {n})

## Highlights
- scene; players; what paid off

## Weak points
- scene; players; problem; fix

## Learned
- Player: a; b; c

## Next opening
- where the next session starts
- ending: countdown | hook | choice | ran-long (how this session stopped)
- ended_mid_fight: no
- snapshot: (if mid-fight: positions, HP, effects, initiative)
- restart: (if mid-fight: the line that starts the next session)
- recap: two lines read aloud to open next session
"""
ENDINGS = ("countdown", "hook", "choice", "ran-long")


def cmd_sessionlog(a):
    """A session log in prep-card markdown; its ## Threads feed 'tt.py threads'."""
    if a.sheet:
        return sessionlog_sheet(a)
    if a.roster:
        return sessionlog_roster(a)
    print(SESSION_LOG.format(n=a.session), end="")


NPC_DEPTH = ("ideal", "bond", "flaw")
NPC_EXTRA = ("major", "secret", "joins_party", "exit", "tactics", "but", "roles", "tell", "revealed",
             "notice", "open", "goals", "recurring", "reacts", "danger", "questions", "survival",
             "role", "activates", "central", "kind", "controls", "skim", "aim")


def cmd_npcs(a):
    """Three-line NPC cards: '- Name: look; doing now; hook because why'."""
    if a.whereabouts:
        return npcs_whereabouts(a)
    if a.cast:
        return npcs_cast(a)
    if not a.card:
        die("npcs needs a card, or --whereabouts TIME")
    sec = prep_sections(Path(a.card).read_text(encoding="utf-8"))
    npcs = [l[2:].strip() for l in sec.get("npcs", []) if l[:2] in ("- ", "* ")]
    if not npcs:
        die("no ## NPCs bullets")
    errs, rows = [], []
    for n in npcs:
        name, _, rest = n.partition(":")
        parts = [x.strip() for x in rest.split(";")]
        extra = {p.split(":", 1)[0].strip().lower(): p.split(":", 1)[1].strip()
                 for p in parts if ":" in p and p.split(":", 1)[0].strip().lower() in NPC_DEPTH + NPC_EXTRA}
        parts = [p for p in parts if not (":" in p and p.split(":", 1)[0].strip().lower() in extra)]
        rows.append((name.strip(), extra))
        if extra.get("major", "").lower() in ("true", "yes"):
            for k in NPC_DEPTH:
                if not extra.get(k) and not (k == "flaw" and extra.get("secret")):
                    errs.append(f"{name.strip()}: major NPC with no {k}" + (" or secret" if k == "flaw" else ""))
        if extra.get("joins_party", "").lower() in ("true", "yes") and not extra.get("exit"):
            print(f"warn: {name.strip()}: joins the party with no exit: (how and when they leave so the PCs stay the heroes)")
        if extra.get("tactics") and "flee" not in extra["tactics"].lower():
            print(f"warn: {name.strip()}: tactics with no flee (the HP fraction where they run, e.g. flee 1/3)")
        if extra.get("secret") and not extra.get("tell"):
            print(f"warn: {name.strip()}: secret with no tell: (players cannot discover it)")
        if extra.get("secret") and not extra.get("revealed"):
            print(f"warn: {name.strip()}: secret with no revealed: (what changes when it comes out)")
        for k in ("notice", "open"):
            if extra.get(k) and not extra[k].isdigit():
                errs.append(f"{name.strip()}: {k}: wants a DC number")
        if extra.get("open") and not extra.get("notice"):
            print(f"warn: {name.strip()}: open: gate with no notice: gate (players must first see there is a secret)")
        if (extra.get("notice") or extra.get("open")) and not extra.get("secret"):
            print(f"warn: {name.strip()}: secret gates with no secret:")
        if extra.get("notice", "").isdigit() and extra.get("open", "").isdigit():
            print(f"{name.strip()}: secret gates notice DC {extra['notice']}, then open DC {extra['open']}")
        if getattr(a, "agenda", False):
            goals = [x for x in extra.get("goals", "").split("|") if x.strip()]
            if len(goals) < 2 or not extra.get("tell"):
                print(f"warn: {name.strip()}: agenda wants 2+ goals: (a | b) and a tell: (got {len(goals)} goals"
                      + (", no tell)" if not extra.get("tell") else ")"))
        roles = [x for x in extra.get("roles", "").replace("|", ",").split(",") if x.strip()]
        if extra.get("major", "").lower() in ("true", "yes") and len(roles) < 2:
            print(f"warn: {name.strip()}: major NPC with {len(roles)} roles:, give 2+ so they stay useful (e.g. roles: fence, informant)")
        if getattr(a, "but", False) and not extra.get("but") and " but " not in f" {' '.join(parts).lower()} ":
            print(f"warn: {name.strip()}: no contradiction; add a 'but' to the look, activity or hook, or a but: field")
        if extra.get("kind", "").lower() == "official":
            for w in npc_official(name.strip(), extra):
                print("warn: " + w)
        if len(parts) != 3 or not all(parts):
            errs.append(f"{name.strip()}: want three parts 'look; doing now; hook because why'")
        elif "because" not in parts[2].lower():
            errs.append(f"{name.strip()}: hook has no why (add 'because ...')")
    if getattr(a, "recurring", False):
        pcs = [x.strip() for x in (a.pcs or "").split(",") if x.strip()]
        for w in npcs_recurring(rows, pcs):
            print("warn: " + w)
    if getattr(a, "roles", False):
        for w in npcs_roles(rows):
            print("warn: " + w)
    for e in errs:
        print("error: " + e)
    if errs:
        sys.exit(1)
    print(f"ok: {len(npcs)} NPCs, each with look, activity and a hook with a why")


FIVE = ["entrance", "puzzle", "setback", "climax", "reward"]
NINE_PATHS = 3  # our floor: distinct start-to-end routes for the chart to offer a real choice


def fiveroom_nine(plan):
    """Nine-node story chart {shape: nine, nodes: [{id, links, end}]}: the first node starts, one node ends;
    every node reachable, the end reachable from each, and 3+ distinct routes through."""
    nodes = plan.get("nodes") or []
    errs, warns = [], []
    if len(nodes) != 9:
        errs.append(f"{len(nodes)} nodes, the nine-node chart wants 9")
    ids = [str(n.get("id")) for n in nodes]
    links = {str(n.get("id")): [str(x) for x in n.get("links") or []] for n in nodes}
    for i, ls in links.items():
        for x in ls:
            if x not in links:
                errs.append(f"node {i}: link to unknown node {x}")
    ends = [str(n.get("id")) for n in nodes if n.get("end")]
    if len(ends) != 1:
        errs.append(f"{len(ends)} end nodes, want exactly 1 (end: true)")
    if errs:
        return report(errs, warns, "")
    start, end = ids[0], ends[0]

    def reach(frm):
        seen, todo = {frm}, [frm]
        while todo:
            for x in links[todo.pop()]:
                if x not in seen:
                    seen.add(x)
                    todo.append(x)
        return seen
    seen = reach(start)
    for i in ids:
        if i not in seen:
            errs.append(f"node {i}: cannot be reached from the start ({start})")
        elif i != end and end not in reach(i):
            warns.append(f"node {i}: dead end, the end cannot be reached from it")
    if links[end]:
        warns.append(f"end node {end} links onward; the chart should close there")

    def routes(at, path):
        if at == end:
            return 1
        return sum(routes(x, path | {x}) for x in links[at] if x not in path)
    n = routes(start, {start})
    print(f"{n} route(s) from {start} to {end}")
    if n < NINE_PATHS:
        warns.append(f"{n} route(s) through; {NINE_PATHS}+ gives the players a real choice (our floor)")
    report(errs, warns, f"nine nodes, start {start}, end {end}")


def cmd_fiveroom(a):
    """Check an adventure plan against the five-role arc (entrance, puzzle, setback, climax, reward)."""
    plan = json.loads(Path(a.plan).read_text(encoding="utf-8"))
    if plan.get("shape") == "nine":
        return fiveroom_nine(plan)
    areas, party = plan.get("areas", []), plan.get("party")
    errs, warns = [], []
    roles = [x.get("role") for x in areas]
    if not 3 <= len(areas) <= 10:
        errs.append(f"{len(areas)} areas, want 3 to 10")
    elif not 4 <= len(areas) <= 6:
        warns.append(f"{len(areas)} areas; 4 to 6 fits one session")
    bad = [r for r in roles if r not in FIVE]
    if bad:
        errs.append(f"unknown roles {bad}; use {FIVE}")
    order = [FIVE.index(r) for r in roles if r in FIVE]
    if order != sorted(order):
        errs.append("roles out of order: " + " > ".join(map(str, roles)))
    if roles.count("climax") != 1:
        errs.append(f"{roles.count('climax')} climax areas, want exactly 1")
    elif roles.index("climax") < len(roles) - 2:
        errs.append("climax is not at or next to the end")
    for i, x in enumerate(areas):
        n, r = i + 1, x.get("role")
        if str(x.get("dynamic", "")).lower() in ("yes", "true"):
            for k, why in (("response", "what happens when the alarm goes up"), ("plan", "what the occupants do if left alone")):
                if not x.get(k):
                    warns.append(f"area {n}: dynamic with no {k} ({why})")
        if r == "puzzle":
            if len(x.get("solutions", [])) < 2:
                errs.append(f"area {n}: puzzle needs at least 2 solutions")
            if not x.get("fail_cost"):
                warns.append(f"area {n}: puzzle has no fail_cost (what a wrong answer costs)")
            if x.get("lock_in") and not x.get("reset"):
                errs.append(f"area {n}: puzzle locks in with no reset; a stuck party cannot recover")
            mp = x.get("min_players")
            if mp and party and mp > party:
                errs.append(f"area {n}: needs {mp} players, party has {party}")
            if "hints" in x or "reward" in x:
                hints = x.get("hints") or []
                if not hints:
                    warns.append(f"area {n}: puzzle has no hints; write them before play so a stuck table can earn one")
                elif not any(str(h).lower().startswith(("baseline", "any")) for h in hints):
                    warns.append(f"area {n}: no baseline hint (start one 'baseline:'); any check should at least name the puzzle's type")
                if not x.get("reward"):
                    warns.append(f"area {n}: puzzle has no reward; solving it should pay")
            c = x.get("clue_in")
            if not isinstance(c, int) or not 1 <= c < n:
                warns.append(f"area {n}: no clue planted in an earlier area (clue_in)")
        if r == "setback" and not x.get("cost"):
            errs.append(f"area {n}: setback costs nothing (name a cost)")
        if r == "climax":
            if not x.get("lever"):
                errs.append(f"area {n}: climax needs a lever that is not damage")
            if not x.get("terrain"):
                warns.append(f"area {n}: climax has no terrain that matters")
            tiers = x.get("tiers")
            if tiers is not None:
                if not isinstance(tiers, dict) or len([k for k in ("minimum", "middle", "full") if tiers.get(k)]) < 3:
                    warns.append(f"area {n}: climax tiers want minimum, middle and full outcomes so a worn party still wins something")
                elif "kill" in str(tiers.get("minimum")).lower():
                    warns.append(f"area {n}: the minimum tier needs a kill; make the least win reachable without one")
            if x.get("immune") and not x.get("weakness"):
                warns.append(f"area {n}: climax foe is immune ({x['immune']}) with no weakness to find in the room")
        if r == "reward" and not (x.get("twist") or x.get("hook")):
            warns.append(f"area {n}: reward has no twist or next hook")
    if len(areas) > 1 and areas[0].get("mode") and areas[0].get("mode") == areas[1].get("mode"):
        warns.append("areas 1 and 2 use the same mode; vary them (fight, talk, explore, puzzle)")
    plan_budget = plan.get("fight_budget")
    hard = sum(x.get("xp", 0) for x in areas if x.get("role") in ("setback", "climax"))
    if plan_budget and hard > plan_budget:
        warns.append(f"setback and climax fights total {hard} XP, over one fight's budget of {plan_budget}; "
                     "the party meets them without a full rest")
    mins = sum(x.get("minutes", 0) for x in areas)
    if mins and not 120 <= mins <= 240:
        warns.append(f"{mins} minutes planned; one session is about 120 to 240")
    for w in warns:
        print("warn: " + w)
    for e in errs:
        print("error: " + e)
    if errs:
        sys.exit(1)
    print(f"ok: {len(areas)} areas in five-role order")


def report(errs, warns, ok):
    for w in warns:
        print("warn: " + w)
    for e in errs:
        print("error: " + e)
    if errs:
        sys.exit(1)
    print("ok: " + ok)


def cmd_villain(a):
    """Villain cards: one '## Name' section each with wants:, public:, reach:, 2+ harm:, offers with 2+ options."""
    sec = prep_sections(Path(a.card).read_text(encoding="utf-8"))
    if a.proxies:
        return villain_proxies(sec)
    if a.org:
        if not sec:
            die("no '## Name' sections")
        return villain_org(sec)
    errs, warns = [], []
    for name, lines in sec.items():
        b = [l[2:].strip() for l in lines if l[:2] in ("- ", "* ")]
        key = lambda k: [x.split(":", 1)[1].strip() for x in b if x.lower().startswith(k + ":")]
        for k, why in (("wants", "what they want"), ("public", "the face the world sees"),
                       ("reach", "why the party cannot just attack them")):
            if not key(k):
                errs.append(f"{name}: no {k}: ({why})")
        if len(key("harm")) < 2:
            errs.append(f"{name}: {len(key('harm'))} harm: lines, want 2+ indirect ways they hurt the party")
        for o in key("offer"):
            opts = [x.strip() for x in o.split("|") if x.strip()]
            if len(opts) < 2:
                warns.append(f"{name}: offer with one option is an ultimatum; give 2+: {o}")
            for x in opts:
                if "serves:" not in x.lower():
                    warns.append(f"{name}: offer option does not say how it serves the villain: {x}")
        if not key("escape") and [v.lower() for v in key("captured_ok")] != ["true"]:
            warns.append(f"{name}: no escape: (how they avoid capture, planned before the showdown); "
                         "or 'captured_ok: true' if capture is a fine ending")
        if not key("absent"):
            warns.append(f"{name}: no absent: (what they do if the party never comes for them)")
        where = [p for w in key("where") for p in w.replace("|", ",").split(",") if p.strip()]
        dd = key("drive_die")
        if dd:
            import re
            m = re.fullmatch(r"d(\d+)", dd[0].lower())
            if not m:
                die(f"{name}: drive_die {dd[0]!r}, use dN")
            nums = sorted(int(x.split(".", 1)[0]) for x in (l.strip() for l in lines) if re.match(r"\d+\.\s", x))
            if nums != list(range(1, int(m.group(1)) + 1)):
                die(f"{name}: drive_die {dd[0]} wants actions numbered 1 to {m.group(1)}, found {nums}")
        goals, meets = key("goal"), key("meet")
        if goals:
            for g in goals:
                if not any(g.lower() in m.lower() for m in meets):
                    warns.append(f"{name}: goal {g!r} has no meet: line naming it (where the party runs into it)")
            if len(meets) < 3:
                warns.append(f"{name}: {len(meets)} meet: lines before the showdown, want 3+ so the villain is known before the fight")
        if key("where") and len(where) < 2:
            warns.append(f"{name}: met in one place only; give two or more (where: a, b) so a missed scene is not a lost villain")
        if a.scheme:
            villain_scheme(name, lines, key, warns)
        if a.interview:
            villain_interview(name, key, errs, warns)
        if a.key:
            villain_key(name, key, errs)
    if not sec:
        die("no '## Name' villain sections")
    villain_clues(sec, a.clues, warns, errs)
    if a.escapes:
        seen = {}
        for name, lines in sec.items():
            for l in lines:
                b = l[2:].strip() if l[:2] in ("- ", "* ") else ""
                if b.lower().startswith("escape:"):
                    for e in b.split(":", 1)[1].split("|"):
                        k = e.strip().lower().split(" ")[0]
                        if k and k in seen:
                            warns.append(f"{name}: escape {e.strip()!r} repeats {seen[k]}'s; players see it coming, vary it")
                        elif k:
                            seen[k] = name
    report(errs, warns, f"{len(sec)} villains")


def cmd_twist(a):
    """Twists (JSON list of {text, axis, sign, removes, workaround}): axis spread, a positive one, workarounds."""
    if a.briefing:
        return twist_briefing(a)
    if not a.twists:
        die("twist FILE, or --briefing")
    if a.prophecy:
        return twist_prophecy(a)
    tw = json.loads(Path(a.twists).read_text(encoding="utf-8"))
    errs, warns = [], []
    for t in tw:
        if t.get("removes") and not t.get("workaround"):
            errs.append(f"twist takes away {t['removes']} with no other route to success: {t.get('text', '?')}")
    axes = {t.get("axis") for t in tw}
    if len(tw) >= 2 and len(axes) == 1:
        warns.append(f"all {len(tw)} twists are on one axis ({axes.pop()}); vary them")
    if tw and not any(t.get("sign") == "+" for t in tw):
        warns.append("no twist helps the party; add one positive")
    report(errs, warns, f"{len(tw)} twists")


def cmd_campaign(a):
    """Campaign plan JSON: every PC has a plotline, adventures have phase and why, NPCs stay out once written out."""
    c = json.loads(Path(a.plan).read_text(encoding="utf-8"))
    if a.epic:
        return campaign_epic(c)
    if a.pacing:
        return campaign_pacing(c)
    adv, errs, warns = c.get("adventures", []), [], []
    for pc in c.get("pcs", []):
        if not any(pc in x.get("plotline", []) for x in adv):
            errs.append(f"PC {pc} has no adventure on their plotline")
    out = {}
    for i, x in enumerate(adv):
        n = x.get("name", f"#{i + 1}")
        for k in ("phase", "why"):
            if not x.get(k):
                errs.append(f"{n}: no {k}:")
        for npc in x.get("npcs", []):
            if npc in out:
                errs.append(f"{n}: uses {npc}, written out in {out[npc]}")
        for npc in x.get("writes_out", []):
            out[npc] = n
        if not (x.get("opposed_by") or x.get("opportunist")):
            warns.append(f"{n}: nobody opposes it or profits from it (opposed_by:, opportunist:)")
        if x.get("major") and i + 1 < len(adv) and not adv[i + 1].get("aftermath"):
            warns.append(f"{n}: major adventure with no aftermath or downtime after it")
    for i, x in enumerate(adv):
        n = x.get("name", f"#{i + 1}")
        if i and not x.get("link"):
            warns.append(f"{n}: no link: (what sends the party here from the last adventure)")
        lv, pl = x.get("level"), x.get("party_level", c.get("party_level"))
        if isinstance(lv, int) and isinstance(pl, int) and lv - pl >= 2 and x.get("warned") is not True:
            warns.append(f"{n}: level {lv} is {lv - pl} above the party (level {pl}) with no warned: true (a sign it is too deadly yet)")
    if len(adv) > 1 and not c.get("guide"):
        warns.append("no guide: (a person, omen or rumour source that nudges the party to the next adventure)")
    if c.get("motif") and adv:
        hit = sum(1 for x in adv if c["motif"] in x.get("beats", []))
        if hit * 3 < len(adv):
            warns.append(f"motif {c['motif']!r} is in the beats of {hit} of {len(adv)} adventures, want a third or more")
    for npc in c.get("payback", []):
        if not any(npc in x.get("payoff", []) for x in adv):
            warns.append(f"{npc} is owed payback with no payoff beat")
    last = 0
    for e in c.get("events", []):
        n = e.get("name", "event")
        for k in ("trigger", "level"):
            if not e.get(k):
                errs.append(f"event {n}: no {k} (plan arcs by what sets them off and the party level, not by date)")
        if isinstance(e.get("level"), int):
            if e["level"] < last:
                warns.append(f"event {n}: level {e['level']} after an event at level {last}")
            last = max(last, e["level"])
    cl = c.get("climax")
    if cl:
        for k in ("trigger", "level"):
            if not cl.get(k):
                errs.append(f"climax: no {k}")
        signs, at = cl.get("signs", []), cl.get("session")
        if len(signs) < a.signs:
            warns.append(f"climax has {len(signs)} foreshadowing signs, want {a.signs}+")
        for s in signs:
            t, when = s.get("text", "?"), s.get("session")
            if not isinstance(when, int):
                errs.append(f"sign {t!r}: no session to show it in")
            elif isinstance(at, int) and when >= at:
                errs.append(f"sign {t!r}: session {when} is not before the climax (session {at})")
        if signs and not isinstance(at, int):
            warns.append("climax has no session, so sign timing cannot be checked")
    ms = c.get("milestones", [])
    if ms:
        at = (cl or {}).get("session")
        seen = {}
        for m in ms:
            k, s = m.get("kind"), m.get("session")
            if k not in MILESTONES:
                errs.append(f"milestone kind {k!r}, use " + ", ".join(MILESTONES))
                continue
            if not isinstance(s, int):
                errs.append(f"milestone {k}: no session")
                continue
            seen[k] = s
            if isinstance(at, int) and s >= at:
                errs.append(f"milestone {k} at session {s} is not before the climax (session {at})")
        order = [k for k in MILESTONES if k in seen]
        for x, y in zip(order, order[1:]):
            if seen[x] >= seen[y]:
                errs.append(f"milestone {y} (session {seen[y]}) should come after {x} (session {seen[x]})")
        for k in MILESTONES:
            if k not in seen:
                warns.append(f"no {k} milestone")
    org = c.get("org")
    if org:
        if len(org.get("minions", [])) < 4:
            warns.append(f"org has {len(org.get('minions', []))} minion types, want 4+ so fights vary")
        for sg in org.get("sergeants", []):
            if not sg.get("plan"):
                warns.append(f"sergeant {sg.get('name', '?')}: no plan of their own")
        if not org.get("sergeants"):
            warns.append("org has no sergeants (mid-level leaders with their own plans)")
    if c.get("travel") == "unlimited" and not c.get("travel_limit"):
        errs.append("travel: unlimited with no travel_limit (what still costs or stops a jump)")
    if "nemesis" in c or "travel" in c:
        nem = c.get("nemesis")
        roster = c.get("roster") or c.get("pcs") or []
        if not nem:
            warns.append("no nemesis (a foe tied to one PC)")
        elif roster and nem.get("pc") not in roster:
            warns.append(f"nemesis {nem.get('name', '?')} is not tied to a roster PC")
    report(errs, warns, f"{len(adv)} adventures, {len(c.get('pcs', []))} PCs with plotlines")


MILESTONES = ("discovery", "reversal", "change_in_view")


FOLLOWUP_SHAPES = ("framed", "accused", "mistaken", "ambush")


def cmd_hooks(a):
    """Hook deck JSON list of {text, shape, district, stakes, choice, followup, truth, rumour}."""
    hs = json.loads(Path(a.deck).read_text(encoding="utf-8"))
    errs, warns = [], []
    shapes = {}
    for i, h in enumerate(hs):
        n = h.get("text", f"#{i + 1}")[:40]
        for k in ("shape", "district", "stakes"):
            if not h.get(k):
                errs.append(f"{n}: no {k}: tag")
        if h.get("stakes") != "colour" and len(h.get("choice", [])) < 2:
            warns.append(f"{n}: plot hook with fewer than two choices")
        if h.get("shape") in FOLLOWUP_SHAPES and not h.get("followup"):
            errs.append(f"{n}: {h['shape']} hook with no followup (who did it, what next)")
        if h.get("rumour") and (not h.get("truth") or h.get("truth") == h.get("text")):
            errs.append(f"{n}: rumour with no separate truth:")
        if h.get("shape"):
            shapes[h["shape"]] = shapes.get(h["shape"], 0) + 1
    if len(hs) >= 5:
        top, cnt = max(shapes.items(), key=lambda kv: kv[1], default=("", 0))
        if cnt / len(hs) > 0.4:
            warns.append(f"{cnt} of {len(hs)} hooks are shape {top}; vary them")
        colour = sum(h.get("stakes") == "colour" for h in hs) / len(hs)
        if colour > 0.8 or colour < 0.2:
            warns.append(f"colour-only share is {colour:.0%}; mix colour with plot hooks")
    report(errs, warns, f"{len(hs)} hooks")


TAVERN_NEEDS = {
    "map_dot": ("name",),
    "plot_point": ("name", "location", "hook"),
    "encounter": ("name", "location", "hook", "rooms", "menu", "npcs", "furnishing"),
    "adventure": ("name", "location", "hook", "rooms", "menu", "npcs", "furnishing", "conflict"),
}


def cmd_tavern(a):
    """Tavern card JSON: fields by role, a house special, map fits play, conflict sides, hooks say where to go."""
    t = json.loads(Path(a.card).read_text(encoding="utf-8"))
    errs, warns = [], []
    role = t.get("role", "encounter")
    if role not in TAVERN_NEEDS:
        die(f"role must be one of {', '.join(TAVERN_NEEDS)}")
    for k in TAVERN_NEEDS[role]:
        if not t.get(k):
            errs.append(f"{role} card has no {k}:")
    if t.get("menu") and not any(m.get("special") for m in t["menu"]):
        warns.append("no house special on the menu")
    exp = t.get("expects", [])
    if "combat" in exp and t.get("map") != "battlemap":
        warns.append("combat expected but no battlemap")
    if {"explore", "stealth"} & set(exp) and t.get("map", "none") == "none":
        warns.append("exploration or stealth expected but no map")
    c = t.get("conflict")
    if c and len(c.get("factions", [])) < 2:
        errs.append("conflict needs at least two factions")
    for h in t.get("hooks", []):
        if not h.get("goto"):
            warns.append(f"hook does not say where to go: {h.get('text', '?')[:40]}")
    kinds = {e.get("type") for e in t.get("encounters", [])}
    if len(t.get("encounters", [])) >= 3 and len(kinds) == 1:
        warns.append(f"every stock encounter is {kinds.pop()}; vary them")
    pcs = t.get("pcs", [])
    for pc in pcs:
        if not any(pc in h.get("for", []) for h in t.get("hooks", [])):
            warns.append(f"no hook for {pc}")
    staff_check(t, warns)
    report(errs, warns, f"{role} card {t.get('name', '?')}")


def cmd_venues(a):
    """Venue counts for a settlement against one tavern per 2,000, restaurant per 3,500, inn per 5,000."""
    if a.den:
        return venues_den(a)
    if a.population is None:
        die("venues needs --population, or --den")
    errs, warns = [], []
    for kind, per, have in (("taverns", 2000, a.taverns), ("restaurants", 3500, a.restaurants), ("inns", 5000, a.inns)):
        floor = size_band(population=max(1, a.population))["venue_floor"][kind]
        want = max(floor, round(a.population / per))
        if have is None:
            print(f"{kind}: about {want}")
            continue
        if kind != "restaurants" and have < 1:
            errs.append(f"no {kind[:-1]}; every community has one")
        elif want and (have > 2 * want or have * 2 < want) and not a.anomaly:
            warns.append(f"{have} {kind}, expected about {want}; give a reason with --anomaly or adjust")
    report(errs, warns, f"population {a.population}")


PARTY_ENTRY = ("happenstance", "rescued", "remnant", "errand")


def cmd_party(a):
    """Party JSON {pcs: [{name, ties, plot_tie}], reveals: [{text, fallback}]}: PC ties, plot ties, plan B."""
    if a.check_stakes:
        return party_stakes(a)
    d = json.loads(Path(a.file).read_text(encoding="utf-8"))
    pcs = d.get("pcs", [])
    names = {p.get("name") for p in pcs}
    errs, warns = [], []
    need = min(2, len(pcs) - 1)
    for p in pcs:
        n = p.get("name", "?")
        ties = p.get("ties", [])
        for t in ties:
            if t not in names or t == n:
                errs.append(f"{n}: tie to {t}, who is not another PC")
        if len(set(ties) & (names - {n})) < need:
            warns.append(f"{n}: tied to fewer than {need} other PCs")
        if not p.get("plot_tie"):
            errs.append(f"{n}: no plot_tie to the main plot")
        e = p.get("entry")
        if e and e not in PARTY_ENTRY:
            errs.append(f"{n}: entry {e!r}, use {', '.join(PARTY_ENTRY)}")
        elif p.get("joined_mid") and not e:
            warns.append(f"{n}: joined mid-campaign with no entry ({', '.join(PARTY_ENTRY)}): how they meet the party")
    roles = [x for x in (a.roles.split(",") if a.roles else d.get("roles", [])) if x]
    if roles:
        for p in pcs:
            if len(pcs) > 1 and set(roles) <= set(p.get("roles", [])):
                warns.append(f"{p.get('name', '?')} covers every role; spread them so each PC has a job")
        for r in roles:
            if not any(r in p.get("roles", []) for p in pcs):
                warns.append(f"role {r} has no owner")
    if "healer" in roles and not any("healer" in p.get("roles", []) for p in pcs) and not d.get("healer_fallback"):
        warns.append("no healer and no healer_fallback: name the plan B (potions, a hireling, a rest spot)")
    for r in d.get("reveals", []):
        if not r.get("fallback"):
            errs.append(f"reveal with no fallback if the players guess or skip it: {r.get('text', '?')[:40]}")
    report(errs, warns, f"{len(pcs)} PCs, {len(d.get('reveals', []))} reveals")


TIERS = ["minor", "moderate", "major", "legendary", "campaign"]
YES = ("yes", "y", "true", "1")


ITEM_NEW = ("cost_axis", "uses", "unpredictable", "bypasses", "friction", "breaks_after")
COST_AXES = ["coin", "body", "mind", "time", "social", "risk", "none"]
USES = ["at-will", "per-day", "charges", "once"]


def cmd_mystery(a):
    """Mystery JSON: each conclusion has 3 clues a party can find, 3+ suspects, an opening not aimed at the culprit."""
    m = json.loads(Path(a.file).read_text(encoding="utf-8"))
    errs, warns = [], []
    lvl = m.get("party_level", 1)
    dc = 10 + lvl // 2
    clues, sus = m.get("clues", []), m.get("suspects", [])
    concl = m.get("conclusions", [])
    if not concl:
        die("no conclusions")
    for c in concl:
        cid = c.get("id", "?")
        cs = [x for x in clues if x.get("points_to") == cid]
        if len(cs) < 2:
            errs.append(f"conclusion {cid}: {len(cs)} clue(s); one missed roll stalls the case, want 3")
        elif len(cs) == 2:
            warns.append(f"conclusion {cid}: 2 clues; 3 is the safe count")
        if cs and all(isinstance(x.get("dc"), (int, float)) and x["dc"] > dc + 5 for x in cs):
            errs.append(f"conclusion {cid}: every clue needs a DC over {dc + 5} (typical {dc} at level {lvl})")
    if len(sus) < 3:
        warns.append(f"{len(sus)} suspects; 3+ keeps the answer from being obvious")
    culprits = {s.get("name") for s in sus if s.get("culprit")}
    finals = {c.get("id") for c in concl if c.get("final")}
    targets = culprits | finals
    first = min((x.get("scene", 1) for x in clues), default=1)
    opening = [x for x in clues if x.get("scene", 1) == first]
    if opening and targets and all(x.get("points_to") in targets for x in opening):
        warns.append(f"every scene {first} clue points at the culprit; the case ends in the first scene")
    sched = m.get("schedule", [])
    names = {x.get("id") or x.get("name") for x in clues} | {e.get("clue") for e in sched}
    seen, last = set(), None
    for i, e in enumerate(sched):
        n, lf = e.get("clue", f"#{i + 1}"), e.get("lead_from")
        if i and not lf:
            warns.append(f"schedule {n}: no lead_from (which earlier clue points here)")
        elif lf and lf not in names:
            errs.append(f"schedule {n}: lead_from {lf!r} is not a known clue")
        elif lf and lf not in seen:
            warns.append(f"schedule {n}: lead_from {lf!r} is not an earlier clue")
        if not e.get("partial"):
            warns.append(f"schedule {n}: no partial (what a half-solved clue still gives)")
        at = e.get("at")
        if isinstance(at, (int, float)):
            if last is not None and at < last:
                warns.append(f"schedule {n}: at {at} comes before the previous entry ({last}); keep times ascending")
            last = at
        seen.add(n)
    if getattr(a, "payload", False):
        mystery_payload(m, clues, errs, warns)
    if a.every_suspect:
        for su in sus:
            n = su.get("name", "?")
            if not su.get("could_have"):
                warns.append(f"suspect {n}: no could_have (how they could have done it)")
            if not any(n in (x.get("points_to"), x.get("suspect")) for x in clues):
                warns.append(f"suspect {n}: no clue points at them; a suspect with no clue is not a suspect")
    report(errs, warns, f"{len(concl)} conclusions, {len(clues)} clues, {len(sus)} suspects")


COMFORT = ["none", "offscreen", "limited", "full"]


def cmd_safety(a):
    """Safety plan JSON: a cut call, a brake call, a debrief, warnings for lines and veils, every player confirmed."""
    s = json.loads(Path(a.file).read_text(encoding="utf-8"))
    errs, warns = [], []
    if not s.get("cut_call"):
        errs.append("no cut_call: the word that stops a scene at once")
    if "dice_norms" in s:
        warns += dice_norms_check(s["dice_norms"], None)
    if not s.get("brake_call"):
        warns.append("no brake_call: the word that slows a scene down")
    dm = s.get("debrief_minutes")
    if not isinstance(dm, (int, float)) or dm < 10:
        warns.append(f"debrief_minutes {dm}; plan 10 or more to talk after play")
    if (s.get("lines") or s.get("veils")) and not s.get("content_warnings"):
        warns.append("lines or veils set but no content_warnings for the players before play")
    comfort, planned = s.get("comfort") or {}, s.get("planned") or {}
    floor = {}
    for who, topics in comfort.items():
        for t, lv in topics.items():
            if lv not in COMFORT:
                errs.append(f"{who}: {t} level {lv!r}, use {COMFORT}")
            else:
                floor[t] = min(floor.get(t, 3), COMFORT.index(lv))
    for t, lv in planned.items():
        if lv not in COMFORT:
            errs.append(f"planned {t} level {lv!r}, use {COMFORT}")
        elif t not in floor:
            warns.append(f"planned topic {t} that no player rated; ask before play")
        elif COMFORT.index(lv) > floor[t]:
            errs.append(f"{t} planned {lv} but the most cautious player allows {COMFORT[floor[t]]}; the lowest level wins")
    if floor:
        print("topic levels: " + ", ".join(f"{t} {COMFORT[v]}" for t, v in sorted(floor.items())))
    for k, why in (("takebacks", "when a player may take back an action"), ("info_flow", "what is said openly and what goes by note")):
        if k in s and not s[k]:
            warns.append(f"{k} empty: agree {why}")
    conf = set(s.get("players_confirmed", []))
    if a.party:
        pcs = json.loads(Path(a.party).read_text(encoding="utf-8")).get("pcs", [])
        for p in pcs:
            who = p.get("player") or p.get("name")
            if who not in conf:
                errs.append(f"{who} has not confirmed the safety plan")
    report(errs, warns, f"cut call set, {len(conf)} player(s) confirmed")


DICE = (2, 3, 4, 6, 8, 10, 12, 20, 100, 1000)


def roll_range(r):
    lo, _, hi = r["roll"].strip().partition("-")
    return int(lo), int(hi or lo)


def read_table(path):
    """Rows of a roll table CSV plus the covered rolls and gap/overlap errors."""
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    errs, covered = [], set()
    for r in rows:
        try:
            lo, hi = roll_range(r)
        except (KeyError, ValueError, AttributeError):
            die(f"{path}: bad roll {r.get('roll')!r} (use 3 or 1-4)")
        span = set(range(lo, hi + 1))
        if covered & span:
            errs.append(f"roll {r['roll']} overlaps another row")
        covered |= span
    top = max(covered) if covered else 0
    gaps = sorted(set(range(1, top + 1)) - covered)
    if gaps:
        errs.append(f"rolls with no row: {gaps[:10]}{' ...' if len(gaps) > 10 else ''}")
    return rows, covered, errs


def filter_rows(rows, filters, name):
    """Keep rows whose column matches each key=value; a blank or 'any' cell matches all; '|' or ';' list several."""
    for f in filters:
        k, _, v = f.partition("=")
        if not k or not v:
            die(f"--filter {f!r}: write key=value")
        if rows and k not in rows[0]:
            continue
        v = v.strip().lower()
        rows = [r for r in rows if (r.get(k) or "").strip().lower() in ("", "any")
                or v in [x.strip().lower() for x in (r.get(k) or "").replace(";", "|").split("|")]]
    if not rows:
        die(f"{name}: no rows left after --filter")
    return rows


def cmd_combine(a):
    """Roll 2 to 4 tables together: K distinct combinations, seeded."""
    import itertools, random
    if not 2 <= len(a.tables) <= 4:
        die("combine takes 2 to 4 tables")
    tabs = []
    for t in a.tables:
        rows, _, errs = read_table(t)
        if errs:
            die(f"{t}: " + "; ".join(errs))
        if len(rows) < 6:
            die(f"{t}: {len(rows)} rows, want at least 6 so combinations stay varied")
        rows = filter_rows(rows, a.filter or [], t)
        tabs.append(rows)
    for f in a.filter or []:
        if not any(f.partition("=")[0] in rows[0] for rows in tabs):
            die(f"--filter {f!r}: no table has that column")
    label = lambda r: " / ".join(v.strip() for k, v in r.items() if k != "roll" and v and v.strip()) or r["roll"]
    total = 1
    for rows in tabs:
        total *= len(rows)
    rng = random.Random(a.seed)
    if a.count <= total:
        picks = []
        for i in rng.sample(range(total), a.count):
            idx = []
            for rows in reversed(tabs):
                i, j = divmod(i, len(rows))
                idx.append(j)
            picks.append(tuple(reversed(idx)))
    else:
        print(f"note: {a.count} asked, only {total} distinct combinations; repeats follow")
        picks = [tuple(rng.randrange(len(rows)) for rows in tabs) for _ in range(a.count)]
    for n, p in enumerate(picks, 1):
        print(f"{n}. " + " + ".join(label(tabs[t][j]) for t, j in enumerate(p)))


def cmd_table(a):
    """Check a random encounter table CSV (roll,kind,difficulty,avoidable): gaps, fight share, unavoidable easy fights."""
    if a.table == "combine":
        return cmd_combine(a)
    if a.table == "check":
        return table_check(a)
    if a.table == "lint":
        return table_lint(a)
    if a.table == "roll":
        return table_roll(a)
    if a.band:
        return table_band(a)
    if a.tables:
        die("table takes one file (or: table combine A.csv B.csv ...)")
    rows, covered, errs = read_table(a.table)
    warns, fights = [], 0
    for r in rows:
        lo, hi = roll_range(r)
        span = set(range(lo, hi + 1))
        kind = (r.get("kind") or "").strip().lower()
        if kind == "fight":
            fights += len(span)
            if r.get("difficulty", "").strip().lower() in ("trivial", "easy", "low") and r.get("avoidable", "").strip().lower() not in YES:
                warns.append(f"roll {r['roll']}: easy fight the party cannot avoid (a speed bump; make it avoidable)")
    top = max(covered) if covered else 0
    low = min(covered) if covered else 1
    if a.die:
        if top != a.die or low != 1:
            warns.append(f"rolls run {low} to {top} but the die is d{a.die}: every face 1 to {a.die} needs exactly one row")
    elif top not in DICE or low != 1:
        warns.append(f"rolls run {low} to {top}, not a standard die; pass --die N if that is meant")
    whens = [(r.get("when") or "").strip().lower() for r in rows if "when" in r]
    if whens:
        bad = sorted(set(whens) - {"moving", "camped", "any"})
        if bad:
            warns.append(f"when values {bad}; use moving, camped or any")
        if len(set(whens)) == 1 and whens[0] != "any":
            warns.append(f"every row is {whens[0]}; give the other state some rows too")
    for r in rows:
        ref = (r.get("sub") or "").strip()
        if not ref:
            continue
        f, _, dn = ref.partition(":")
        sp = Path(a.table).parent / f
        if not sp.exists():
            errs.append(f"roll {r['roll']}: sub-table {f} not found")
            continue
        srows, scov, serrs = read_table(sp)
        faces = int(dn.lstrip("dD")) if dn else (max(scov) if scov else 0)
        if len(srows) != faces:
            errs.append(f"roll {r['roll']}: sub-table {f} has {len(srows)} rows for a d{faces}; one row per face")
    sides = [(r.get("side") or "").strip().lower() for r in rows if "side" in r]
    if sides:
        bad = sorted(set(sides) - {"party", "residents", "both"})
        if bad:
            warns.append(f"side values {bad}; use party, residents or both")
        if not {"residents", "both"} & set(sides):
            warns.append("no row is residents or both; wanderers never trouble the dungeon's own dwellers")
    table_origins(rows, warns)
    share = fights / top if top else 0
    if share > a.max_fight:
        warns.append(f"fights fill {share:.0%} of the table, over {a.max_fight:.0%}; travel should be mostly other things")
    for w in warns:
        print("warn: " + w)
    for e in errs:
        print("error: " + e)
    if errs:
        sys.exit(1)
    print(f"ok: d{top} table, {len(rows)} rows, fights {share:.0%}")


def cmd_item(a):
    """Check magic items (JSON list) for a drawback at least as strong as the boon."""
    if a.look:
        return item_look(a)
    if not a.items:
        die("item FILE, or --look")
    items = json.loads(Path(a.items).read_text(encoding="utf-8"))
    errs, warns = [], []
    for it in items if isinstance(items, list) else [items]:
        n, b, d = it.get("name", "?"), it.get("benefit_tier"), it.get("drawback_tier")
        if it.get("reward"):
            if not (it.get("condition") or it.get("expectation")):
                errs.append(f"{n}: {it['reward']} reward with no condition or expectation (what the giver expects, "
                            "and what makes it lapse)")
            continue
        if b not in TIERS:
            errs.append(f"{n}: benefit_tier must be one of {TIERS}")
        elif not d:
            errs.append(f"{n}: no drawback")
        elif d not in TIERS:
            errs.append(f"{n}: drawback_tier must be one of {TIERS}")
        elif TIERS.index(d) < TIERS.index(b):
            errs.append(f"{n}: {d} drawback under a {b} boon; random items inflate power")
        elif d == "campaign":
            warns.append(f"{n}: drawback changes the campaign; confirm you will run it and the players agree")
        if any(k in it for k in ITEM_NEW):
            cost = it.get("cost_axis")
            if cost is not None and cost not in COST_AXES:
                errs.append(f"{n}: cost_axis must be one of {COST_AXES}")
            elif cost in (None, "none") and b in TIERS and b != TIERS[0]:
                errs.append(f"{n}: {b} item with no cost_axis; magic above the lowest tier should cost coin, body, mind, time, standing or risk")
            if it.get("uses") is not None and it["uses"] not in USES:
                errs.append(f"{n}: uses must be one of {USES}")
            if it.get("unpredictable") and it.get("uses") == "at-will":
                warns.append(f"{n}: unpredictable at will; players will spam it until it fires right, limit the uses")
            if it.get("breaks_after") is not None:
                if not isinstance(it["breaks_after"], int) or it["breaks_after"] < 1:
                    errs.append(f"{n}: breaks_after must be a whole number of failures per rest, 1 or more")
                elif not it.get("save"):
                    warns.append(f"{n}: breaks_after with no save; say what roll counts as a failure")
            if it.get("bypasses") and not it.get("friction"):
                errs.append(f"{n}: bypasses {', '.join(it['bypasses'])} with no friction; it erases that part of the game")
        if it.get("consumable") and not it.get("roll") and not it.get("made_by"):
            warns.append(f"{n}: consumable that works with no roll and no made_by; name who makes more and what that "
                         "costs, or the supply has no limit")
    for w in warns:
        print("warn: " + w)
    for e in errs:
        print("error: " + e)
    if errs:
        sys.exit(1)
    print("ok: every boon has a matching drawback")


SEVERITY_WORDS = ("none", "minor", "moderate", "major", "severe", "catastrophic")


def table_band(a):
    """Mishap bands CSV (power,severity): as power rises the worst result must not get milder."""
    with open(a.table, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        die("no rows")
    out = []
    for r in rows:
        try:
            pw = float(r["power"])
        except (KeyError, TypeError, ValueError):
            die(f"bad power {r.get('power')!r}: use a number (spell level, tier, dice pushed)")
        sv = (r.get("severity") or "").strip().lower()
        if sv in SEVERITY_WORDS:
            sv_n = SEVERITY_WORDS.index(sv)
        else:
            try:
                sv_n = float(sv)
            except ValueError:
                die(f"bad severity {sv!r}: a number or one of {', '.join(SEVERITY_WORDS)}")
        out.append((pw, sv_n, sv))
    out.sort(key=lambda x: x[0])
    errs = []
    for (p0, s0, w0), (p1, s1, w1) in zip(out, out[1:]):
        if s1 < s0:
            errs.append(f"power {p1:g} mishap ({w1}) is milder than power {p0:g} ({w0}); bigger magic must risk as much or more")
    report(errs, [], f"{len(out)} band(s), severity never drops as power rises")


MASTERY_MARKS = 4


def cmd_mastery(a):
    """Mastery ledger JSON {school: {trigger, marks: [why...]}}: marks come from the school's trigger kind,
    four at most; the fourth halves the cost (rounded up). Our own ladder."""
    path = Path(a.file)
    led = load_json(path) if path.exists() else {}
    if a.school:
        e = led.get(a.school)
        if e is None:
            if not a.trigger:
                die(f"new school {a.school}: give --trigger (the kind of deed that earns a mark)")
            e = led[a.school] = {"trigger": a.trigger, "marks": []}
        elif a.trigger and a.trigger != e["trigger"]:
            die(f"{a.school} marks come from {e['trigger']!r}, not {a.trigger!r}")
        if a.mark:
            if len(e["marks"]) >= MASTERY_MARKS:
                die(f"{a.school} already has {MASTERY_MARKS} marks: mastered")
            e["marks"].append(a.mark)
        path.write_bytes((json.dumps(led, indent=2) + "\n").encode("utf-8"))
    for name, e in led.items():
        m = len(e.get("marks", []))
        line = f"{name}: {m}/{MASTERY_MARKS} marks ({e.get('trigger', '?')})"
        if m >= MASTERY_MARKS:
            line += "; mastered: half cost"
            if a.cost:
                line += f", {a.cost} -> {-(-a.cost // 2)}"
        print(line)


def cmd_ties(a):
    """Bond use across session logs: 'tie: A-B' lines (PC to PC) and 'plot_tie: A' lines, against party JSON ties."""
    d = load_json(a.party)
    pcs = d.get("pcs", [])
    pairs = {}
    for p in pcs:
        for t in p.get("ties", []):
            pairs.setdefault(frozenset((p.get("name"), t)), [])
    plots = {p.get("name"): [] for p in pcs if p.get("plot_tie")}
    if not pairs and not plots:
        die("party has no ties or plot_tie")
    warns = []
    for i, f in enumerate(a.logs):
        for line in Path(f).read_text(encoding="utf-8").splitlines():
            k, _, v = line.lstrip("-* ").partition(":")
            k, v = k.strip().lower(), v.strip()
            if k == "tie" and v:
                ab = frozenset(x.strip() for x in v.replace("/", "-").split("-", 1))
                if ab in pairs:
                    pairs[ab].append(i)
                else:
                    warns.append(f"{f}: tie {v!r} is not a bond in the party file")
            elif k == "plot_tie" and v:
                if v in plots:
                    plots[v].append(i)
                else:
                    warns.append(f"{f}: plot_tie {v!r} is not a PC with a plot_tie")
    n = len(a.logs)
    rows = [("-".join(sorted(x)), u) for x, u in pairs.items()] + [(f"{k} (plot)", u) for k, u in plots.items()]
    for label, used in rows:
        print(f"{label}: used in {len(set(used))} of {n} session(s)")
        if not used:
            warns.append(f"{label}: never used; give it a scene")
        elif n - 1 - max(used) >= a.stale:
            warns.append(f"{label}: unused for the last {n - 1 - max(used)} session(s)")
    report([], warns, f"{len(pairs)} bond(s), {len(plots)} plot tie(s) over {n} session(s)")


# 0.9.0: table-running helpers. Bands, steps and odds are ours and configurable.

def cmd_strength(a):
    """Average party level (.5 rounds up) and a strength label from headcount and APL against the target."""
    n = len(a.levels)
    total = sum(a.levels)
    apl = (2 * total + n) // (2 * n)
    errs, warns = [], []
    if n < 3 or n > 7:
        errs.append(f"{n} players; a drop-in table runs 3 to 7")
    size = (n > a.target_size) - (n < a.target_size)
    lvl = (apl > a.target_level) - (apl < a.target_level)
    label = {-2: "very weak", -1: "weak", 0: "average", 1: "strong", 2: "very strong"}[size + lvl]
    print(f"APL {apl} ({total}/{n}); size {n} vs {a.target_size}, level {apl} vs {a.target_level}: {label}")
    if label != "average":
        warns.append("a coarse overlay; check the fight itself with tt.py encounter")
    report(errs, warns, label)


def cmd_loot(a):
    """Loot JSON {gold, pcs: [{name, permanent}], items: [{name, kind, interested, agreed}]}: split and award."""
    import random
    d = json.loads(Path(a.file).read_text(encoding="utf-8"))
    pcs = d.get("pcs", [])
    if not pcs:
        die("loot needs pcs")
    names = [p["name"] for p in pcs]
    count = {p["name"]: int(p.get("permanent", 0)) for p in pcs}
    rng = random.Random(a.seed)
    share, rest = divmod(int(d.get("gold", 0)), len(pcs))
    print(f"gold: {share} each to {len(pcs)}" + (f", {rest} left over for the party fund" if rest else ""))
    errs = []
    for it in d.get("items", []):
        n = it.get("name", "?")
        if it.get("kind", "permanent") != "permanent":
            print(f"{n}: consumable, players divide it; a dispute goes to a roll")
            continue
        who, why = it.get("agreed"), "agreed"
        if who and who not in names:
            errs.append(f"{n}: agreed PC {who} is not in pcs")
            continue
        if not who:
            want = [w for w in it.get("interested", []) if w in names]
            if not want:
                print(f"{n}: nobody wants it; sell it into the gold")
                continue
            low = min(count[w] for w in want)
            tied = [w for w in want if count[w] == low]
            who = tied[0] if len(tied) == 1 else rng.choice(tied)
            why = f"fewest permanent items ({low})" + (f", won a roll among {len(tied)}" if len(tied) > 1 else "")
        count[who] += 1
        print(f"{n}: {who} ({why})")
    warns = []
    own = d.get("owner")
    if own:
        use = {str(x).lower() for x in own.get("can_use", [])}
        for it in d.get("items", []):
            n = it.get("name", "?")
            if own.get("intelligent") and (n.lower() in use or it.get("usable")):
                warns.append(f"{n}: an intelligent owner would use it, not leave it in the hoard")
            if not own.get("intelligent") and own.get("random") and it.get("magic"):
                warns.append(f"{n}: a random unintelligent monster carrying a magic item; put it in a lair instead")
    report(errs, warns, "loot split")


REACTION_BANDS = [(3, "hostile"), (6, "wary"), (9, "neutral"), (11, "open"), (99, "helpful")]


def reaction_band(total):
    return next(b for top, b in REACTION_BANDS if total <= top)


def cmd_reaction(a):
    """First reaction of an improvised NPC: 2d6 plus modifiers, banded (our bands)."""
    import random
    rng = random.Random(a.seed)
    roll = a.roll if a.roll is not None else rng.randint(1, 6) + rng.randint(1, 6)
    mods = sum(a.mod or []) + {"friendly": 1, "neutral": 0, "hostile": -2}[a.approach]
    if a.rank_gap is not None:
        mods += reaction_rank(a.rank_gap)
    if a.asked:
        mods += reaction_asked(a.asked)
        print(f"asked {a.asked} time(s) before: {reaction_asked(a.asked):+d}")
    total = roll + mods
    band, why = reaction_clamp(reaction_band(total), a.best_case, a.worst_case)
    print(f"roll {roll} {mods:+d} = {total}: {band}" + (f" ({why})" if why else ""))
    print("use it for NPCs made on the spot; a written NPC reacts as written")


HEAT_STEPS = [(2, "quiet"), (4, "noticed: rumours, a warning"), (6, "collector: a fine, a bribe or a favour owed"),
              (8, "enforcers sent"), (10 ** 9, "open hunt")]


def heat_step(h):
    return next(s for top, s in HEAT_STEPS if h <= top)


def cmd_heat(a):
    """Faction ledger JSON: standing (-3..3) with reasons, heat that rises with crimes and witnesses."""
    f = Path(a.file)
    led = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    if a.action in ("crime", "standing", "told") and not a.faction:
        die(f"heat {a.action} needs a faction")
    if a.action == "standing" and not a.why:
        die("a standing change needs --why")
    if a.action in ("crime", "standing"):
        e = led.setdefault(a.faction, {"standing": 0, "heat": 0, "log": []})
    if a.action == "crime":
        before = heat_step(e["heat"])
        e["heat"] += 1 + a.witnesses
        e["log"].append(f"crime, {a.witnesses} witnesses: {a.why or 'no note'}")
        if a.told_by:
            e.setdefault("law_told", []).append(a.told_by)
        if heat_step(e["heat"]) != before:
            print(f"{a.faction} escalates: {heat_step(e['heat'])}")
    elif a.action == "told":
        if not a.told_by:
            die("heat told needs --told-by (who went to the law)")
        e = led.setdefault(a.faction, {"standing": 0, "heat": 0, "log": []})
        e.setdefault("law_told", []).append(a.told_by)
        e["log"].append(f"law told by {a.told_by}")
    elif a.action == "standing":
        e["standing"] = max(-3, min(3, e["standing"] + a.by))
        e["log"].append(f"standing {a.by:+d}: {a.why}")
    elif a.action == "cool":
        for e in led.values():
            e["heat"] = max(0, e["heat"] - a.by)
    if a.action != "show":
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(led, indent=2), encoding="utf-8")
    for name, e in sorted(led.items(), key=lambda kv: -kv[1]["heat"]):
        last = e["log"][-1] if e["log"] else "-"
        print(f"{name}: standing {e['standing']:+d}, heat {e['heat']} ({heat_step(e['heat'])}); last: {last}")
        told = e.get("law_told") or []
        if told:
            print(f"  law told by: {', '.join(dict.fromkeys(told))}")
        elif a.law_threshold and e["heat"] >= a.law_threshold:
            print(f"warn: {name}: heat {e['heat']} at or past {a.law_threshold} and the law was never told; "
                  "who saw it, and why have they kept quiet?")


def cmd_premise(a):
    """Premise card JSON: core and twist, a hook layer unlike the real one, per-type needs."""
    d = json.loads(Path(a.card).read_text(encoding="utf-8"))
    errs, warns = [], []
    for k in ("type", "core", "twist"):
        if not d.get(k):
            errs.append(f"no {k}")
    hook = d.get("hook")
    if hook and hook.get("type") == d.get("type") and hook.get("root", "") == d.get("root", ""):
        errs.append("hook layer is the same premise with the same root; change one")
    t = d.get("type")
    if t == "pursuit" and not d.get("finish_line"):
        errs.append("pursuit needs a finish_line past which the quarry is lost")
    if t == "race":
        fs = d.get("factions", [])
        if len(fs) < 2:
            errs.append("race needs 2+ factions")
        for fc in fs:
            if not fc.get("agenda"):
                errs.append(f"faction {fc.get('name', '?')} has no agenda")
    if t == "investigation" and not d.get("at_risk"):
        errs.append("investigation needs a witness or clue that can be lost (at_risk)")
    if t == "defend" and not (d.get("faulty_intel") or d.get("choice")):
        warns.append("defend: add faulty_intel or a choice beat")
    if t == "object" and "incomplete" in str(d.get("twist", "")).lower():
        warns.append("an object found incomplete frustrates players; pick another twist")
    report(errs, warns, f"{t} premise")


def cmd_wander(a):
    """Random-encounter clock: checks per period, then distance, surprise, reaction or evasion. Numbers configurable."""
    import random
    if a.per_hex:
        return wander_per_hex(a)
    if a.build:
        return wander_build(a)
    if a.from_rooms:
        return wander_from_rooms(a.from_rooms)
    if a.split:
        return wander_split(a.split)
    if a.chance < 1 or a.every <= 0:
        die("--chance and --every must be positive")
    warns = []
    checks = int(a.hours * 60 // a.every)
    if a.night_chance is not None and a.night_chance < 1:
        die("--night-chance must be positive")
    night = min(checks, int(a.night_hours * 60 // a.every)) if a.night_chance else 0
    expected = (checks - night) / a.chance + (night / a.night_chance if night else 0)
    if night:
        print(f"{checks - night} day checks at 1 in {a.chance}, {night} night checks at 1 in {a.night_chance}:"
              f" about {expected:.1f} encounters in {a.hours:g} h")
    else:
        print(f"{checks} checks at 1 in {a.chance}: about {expected:.1f} encounters in {a.hours:g} h")
    if a.risk:
        add, why = WANDER_RISK[a.risk]
        print(f"risk {a.risk} ({why}): add {add} to each group's count")
    if a.bump:
        print(f"bump: a fight makes noise; the next check is 1 in {max(1, a.chance - a.bump)}")
    if expected > a.budget:
        warns.append(f"about {expected:.1f} encounters, over the budget of {a.budget:g}; check less often or lower the chance")
    if a.placed:
        warns.append(f"placed population in {', '.join(a.placed)}: use it there instead of rolling")
    if a.table:
        warns += wander_table(a.table)
    if a.run:
        rng = random.Random(a.seed)
        loud = False
        for i in range(1, checks + 1):
            odds = a.night_chance if i > checks - night else a.chance
            if loud:
                odds = max(1, odds - a.bump)
            loud = False
            if rng.randint(1, odds) != 1:
                continue
            loud = bool(a.bump)
            dist = (rng.randint(1, 6) + rng.randint(1, 6)) * a.feet
            us = rng.randint(1, a.surprise) == 1
            them = rng.randint(1, a.surprise) == 1
            if us != them:
                dist = max(a.feet, dist // 2)
            r = rng.randint(1, 6) + rng.randint(1, 6)
            line = f"check {i} (minute {i * a.every:g}): encounter at {dist} ft"
            line += ", party surprised" if us else ""
            line += ", foes surprised" if them else ""
            line += f"; reaction {r}: {reaction_band(r)}"
            if not us and dist > 3 * a.feet:
                line += "; party can evade"
            print(line)
    report([], warns, "encounter clock")


# 0.10.0: battles, reviews, house rules, challenges, travel. Steps and multipliers are ours.
BATTLE_STEPS = {2: "decisive win", 1: "win at a cost", 0: "stalemate", -1: "pushed back", -2: "rout"}
RESULT = {"won": 1, "drawn": 0, "lost": -1}


def cmd_battle(a):
    """Mass battle JSON: exactly three fights the PCs play, each with a shape and what a win carries forward."""
    if a.caster:
        return battle_caster(a)
    if a.resolve:
        return battle_resolve(a)
    if a.strength:
        return battle_strength(a)
    d = json.loads(Path(a.plan).read_text(encoding="utf-8"))
    fights = d.get("fights", [])
    errs, warns = [], []
    if len(fights) != 3:
        errs.append(f"{len(fights)} fights, want 3: the PCs play three moments that stand for the whole battle")
    for i, f in enumerate(fights, 1):
        if not f.get("shape"):
            errs.append(f"fight {i}: no shape (what this moment is: hold the gate, break the line, save the banner)")
        if i < len(fights) and not f.get("carry"):
            warns.append(f"fight {i}: no carry (what winning gives fight {i + 1})")
    shapes = [str(f.get("shape", "")).lower() for f in fights]
    if len(set(shapes)) < len(shapes):
        warns.append("two fights share a shape; vary them")
    if d.get("narration") and any(w in str(d["narration"]).lower() for w in ("pcs ", "the party ", "players ")):
        warns.append("narration describes the PCs; the story between fights covers the armies, the players act for their own")
    if errs:
        return report(errs, warns, "")
    if a.results:
        res = [x.strip().lower() for x in a.results.split(",")]
        if len(res) != 3 or any(x not in RESULT for x in res):
            die("--results wants three of won, drawn, lost")
        for i, x in enumerate(res[:2]):
            if x == "won":
                print(f"fight {i + 2} starts with: {fights[i].get('carry', 'the edge from fight %d' % (i + 1))}")
        score = sum(RESULT[x] for x in res)
        print(f"battle: {BATTLE_STEPS[max(-2, min(2, score))]} (score {score:+d})")
    report([], warns, "three fights with shapes")


def cmd_review(a):
    """Merge '## Highlights' and '## Weak points' from session logs into a per-player tally."""
    hi, weak, fixes, ends = {}, {}, [], {}
    seen_in, learned = {}, set()
    for f in a.logs:
        text = Path(f).read_text(encoding="utf-8")
        recap, mid, have = False, False, set()
        for line in text.splitlines():
            k, _, v = line.lstrip("-* ").partition(":")
            v = v.strip().lower()
            if k.strip().lower() in ("snapshot", "restart") and v and not v.startswith("("):
                have.add(k.strip().lower())
            if k.strip().lower() == "ended_mid_fight" and v in ("yes", "true", "y"):
                mid = True
            if k.strip().lower() == "recap" and v and not v.startswith("two lines read aloud"):
                recap = True
            if k.strip().lower() == "ended_mid_fight" and v in ("yes", "true", "y"):
                print(f"warn: {f}: ended mid-fight; open next time with the board as it stood and a quick recap of positions")
            if k.strip().lower() == "ending" and v and "|" not in v:
                ends[v] = ends.get(v, 0) + 1
                if v not in ENDINGS:
                    print(f"warn: {f}: ending {v!r}, use " + ", ".join(ENDINGS))
        for k in ("snapshot", "restart"):
            if mid and k not in have:
                print(f"warn: {f}: ended mid-fight with no {k}: line"
                      + (" (positions, HP, effects)" if k == "snapshot" else " (how next session opens)"))
        if not recap:
            print(f"warn: {f}: no recap: line; write two lines to read aloud next session")
        sec = prep_sections(text)
        for key, tally in (("highlights", hi), ("weak points", weak)):
            for line in sec.get(key, []):
                if line[:2] not in ("- ", "* "):
                    continue
                parts = [x.strip() for x in line[2:].split(";")]
                if len(parts) < 3 or not parts[0] or parts[0] == "scene":
                    continue
                for who in [w.strip() for w in parts[1].split(",") if w.strip()]:
                    tally.setdefault(who, []).append(parts[2])
                if key == "weak points":
                    fixes.append(f"{parts[0]}: {parts[3] if len(parts) > 3 and parts[3] else 'no fix written'}")
        pres = [l for l in text.splitlines() if l.lstrip("-* ").lower().startswith("players present:")]
        for l in pres:
            for who in (x.strip() for x in l.split(":", 1)[1].split(",") if x.strip()):
                seen_in[who] = seen_in.get(who, 0) + 1
        for line in sec.get("learned", []):
            who, _, items = line.lstrip("-* ").partition(":")
            if who.strip() and who.strip() != "Player" and [x for x in items.split(";") if x.strip()]:
                learned.add(who.strip())
    for who, n in sorted(seen_in.items()):
        if n >= 3 and who not in learned:
            print(f"warn: {who} was present in {n} logs and never named anything learned (## Learned)")
    people = sorted(set(hi) | set(weak))
    if ends:
        print("endings: " + ", ".join(f"{k} {v}" for k, v in sorted(ends.items())))
        if ends.get("ran-long", 0) * 2 > sum(ends.values()):
            print("warn: most sessions ran long instead of stopping on a planned ending")
    if not people and ends:
        return
    if not people:
        die("no filled Highlights or Weak points bullets in those logs")
    for who in people:
        print(f"{who}: {len(hi.get(who, []))} highlights, {len(weak.get(who, []))} weak points"
              + (f"; liked: {', '.join(hi[who])}" if who in hi else ""))
    for x in fixes:
        print("fix: " + x)
    for who in people:
        if who not in hi:
            print(f"warn: {who} has no highlight in {len(a.logs)} session(s); plan a moment for them")


def cmd_houserules(a):
    """House rules JSON list: each rule has kind (add, change, remove) and why; removals want an offset."""
    rules = json.loads(Path(a.file).read_text(encoding="utf-8"))
    norms = None
    if isinstance(rules, dict):
        norms, rules = rules.get("dice_norms"), rules.get("rules", [])
    errs, warns = [], []
    warns += dice_norms_check(norms, rules)
    for r in rules:
        name = r.get("rule") or "?"
        if r.get("kind") not in ("add", "change", "remove"):
            errs.append(f"{name}: kind {r.get('kind')!r}, use add, change or remove")
        if not r.get("why"):
            errs.append(f"{name}: no why; a rule nobody can explain is hard to defend or drop")
        if r.get("kind") == "remove" and not r.get("offset"):
            warns.append(f"{name}: removed with no offset; whatever relied on it (a class, a threat) is now off balance")
        if r.get("kind") in ("add", "change") and not r.get("review_after"):
            warns.append(f"{name}: no review_after (sessions until the table decides to keep it)")
        if "slump" in r:
            if str(r["slump"]).lower() not in ("d4", "d6", "d8"):
                errs.append(f"{name}: slump {r['slump']!r}, use d4, d6 or d8 (a small die added after a run of misses)")
            if not r.get("slump_after"):
                warns.append(f"{name}: slump die with no slump_after (how many misses in a row earn it)")
        if "rebuild" in r:
            rb = str(r["rebuild"]).lower()
            if rb not in ("yes", "no"):
                errs.append(f"{name}: rebuild {r['rebuild']!r}, use yes or no")
            elif not r.get("misread"):
                warns.append(f"{name}: rebuild set but no misread (how the table played it until now)")
            elif rb == "yes":
                print(f"{name}: corrected rule; let players rebuild what the misread shaped before next session")
            else:
                warns.append(f"{name}: corrected rule with rebuild no; say why, a choice built on the misread now feels like a nerf")
    seen = {}
    for r in rules:
        sit = str(r.get("situation") or r.get("trigger") or "").strip().lower()
        if not sit:
            continue
        for o in seen.get(sit, []):
            if o.get("rule") != r.get("rule") and not o.get("distinguishes") and not r.get("distinguishes"):
                warns.append(f"{o.get('rule')!r} and {r.get('rule')!r} rule the same situation ({sit}) differently; "
                             "add 'distinguishes:' saying what sets them apart, or merge them")
        seen.setdefault(sit, []).append(r)
    report(errs, warns, f"{len(rules)} house rule(s) with reasons")


SKILL_KINDS = ("social", "physical", "knowledge", "perception", "stealth", "magic", "craft")


def cmd_challenge(a):
    """Skill challenge or long task JSON: goal, successes before failures, varied skills, a failure route, a shown score."""
    d = json.loads(Path(a.card).read_text(encoding="utf-8"))
    errs, warns = [], []
    succ, fail = d.get("successes"), d.get("failures")
    if not d.get("goal"):
        errs.append("no goal: what the party gets when it succeeds")
    if not isinstance(succ, int) or succ < 2:
        errs.append(f"successes {succ!r}, want 2 or more")
    if not isinstance(fail, int) or fail < 1:
        errs.append(f"failures {fail!r}, want 1 or more")
    elif isinstance(succ, int) and fail > succ:
        warns.append(f"{fail} failures allowed for {succ} successes; it can barely fail")
    skills = d.get("skills", [])
    kinds = {s.get("kind") for s in skills}
    if len(skills) < 3:
        errs.append(f"{len(skills)} skills, want 3 or more so every player can add something")
    elif len(kinds) < 2:
        warns.append("all skills are one kind; mix them (" + ", ".join(SKILL_KINDS) + ")")
    if not d.get("on_fail"):
        errs.append("no on_fail: the story goes on after a failure, at a cost; name it")
    if not d.get("shown"):
        warns.append("no shown: how players see the running score")
    pool, ms = d.get("pool"), d.get("milestones") or []
    if pool is not None:
        if not isinstance(pool, int) or pool < 1:
            errs.append(f"pool {pool!r}, want a positive number")
        else:
            for m in ms:
                if not isinstance(m.get("at"), int) or not 0 < m["at"] < pool:
                    errs.append(f"milestone at {m.get('at')!r} is outside the pool 1 to {pool - 1}")
            if not ms:
                warns.append("long task with no milestones; partial progress should show and pay")
    errs += challenge_caps(d, skills, succ, warns)
    challenge_tiers(d, succ, errs, warns)
    ft = d.get("on_fail_time")
    if ft is not None:
        if not isinstance(ft, int) or ft < 1:
            errs.append(f"on_fail_time {ft!r}, want minutes lost per failed check (1 or more)")
        elif d.get("limit") and d.get("minutes") and isinstance(succ, int) and isinstance(fail, int):
            worst = succ * d["minutes"] + (fail - 1) * (d["minutes"] + ft)
            if worst > d["limit"]:
                warns.append(f"with {fail - 1} failures at {ft} min each the run takes {worst} min, over the limit {d['limit']}")
    li = d.get("lead_in")
    if li is not None:
        sh = li.get("dc_shift") if isinstance(li, dict) else None
        if not isinstance(sh, int):
            errs.append("lead_in wants dc_shift: how many points the opening scene moves every DC")
        elif abs(sh) > 5:
            warns.append(f"lead_in shifts DCs by {sh}; more than 5 decides the challenge before it starts")
        else:
            print(f"lead_in: a won opening moves DCs {-abs(sh):+d}, a lost one {abs(sh):+d}")
    mins, limit = d.get("minutes"), d.get("limit")
    if mins and limit and isinstance(succ, int) and limit < succ * mins:
        warns.append(f"limit {limit} min is under {succ} attempts x {mins} min; the clock beats a flawless run")
    report(errs, warns, f"{succ} successes before {fail} failures, {len(skills)} skills")


def challenge_caps(d, skills, succ, warns):
    """Per-skill max, requires gates and assists (no success). Only checked when some skill has a max."""
    errs = []
    names = {s.get("name") for s in skills}
    for s in skills:
        if s.get("requires") and s["requires"] not in names:
            errs.append(f"{s.get('name')}: requires {s['requires']!r}, which is not a skill here")
    outs = d.get("outcomes") or {}
    for k in outs:
        if not str(k).isdigit() or (isinstance(succ, int) and int(k) >= succ):
            errs.append(f"outcome at {k!r} successes; use 0 to {succ - 1 if isinstance(succ, int) else '?'}")
    if not isinstance(succ, int) or not any("max" in s for s in skills):
        return errs
    scoring = [s for s in skills if not s.get("assist")]
    if all("max" in s for s in scoring) and sum(s["max"] for s in scoring) < succ:
        errs.append(f"skill caps add to {sum(s['max'] for s in scoring)}, under the {succ} successes needed")
    for s in scoring:
        if s.get("max", succ) >= succ and not s.get("requires"):
            warns.append(f"{s.get('name')}: uncapped, it can finish the challenge alone; give it a max")
    return errs


CHALLENGE_BONUS = 5  # an average PC's skill bonus at low level; our number


def challenge_tiers(d, succ, errs, warns):
    """Graded tiers [{dc, gain}] and botch [{under, gain<0}], timed complications, and expected rounds at an average roll."""
    import math
    tiers = d.get("tiers") or []
    comps = d.get("complications") or []
    for c in comps:
        rnd, every = c.get("round"), c.get("every")
        if not isinstance(rnd, int) and not isinstance(every, int):
            errs.append(f"complication {c.get('effect', '?')!r}: give round or every")
        if not c.get("warning"):
            warns.append(f"complication {c.get('effect', '?')!r}: no warning; show it coming a round before")
        if c.get("removes") and not c.get("stop"):
            warns.append(f"complication {c.get('effect', '?')!r} removes successes with no stop: name how the party prevents it")
    if not tiers or not isinstance(succ, int):
        return
    up = sorted((t for t in tiers if "dc" in t), key=lambda t: t["dc"])
    if any(not isinstance(t.get("gain"), int) for t in tiers):
        errs.append("every tier wants an integer gain")
        return
    bonus = d.get("bonus", CHALLENGE_BONUS)
    eg = 0.0
    for face in range(1, 21):
        tot, g = face + bonus, 0
        for t in up:
            if tot >= t["dc"]:
                g = t["gain"]
        for t in tiers:
            if "under" in t and tot < t["under"]:
                g = t["gain"]
        eg += g / 20
    per = d.get("checks_per_round", d.get("party", 4))
    if eg <= 0:
        warns.append(f"expected gain per check is {eg:.2f} at +{bonus}; the party cannot finish on average")
        return
    prog, rnd = 0.0, 0
    while prog < succ and rnd < 50:
        rnd += 1
        prog += eg * per
        for c in comps:
            hit = c.get("round") == rnd or (isinstance(c.get("every"), int) and c["every"] > 0 and rnd % c["every"] == 0)
            if hit and prog < succ:
                prog = max(0.0, prog - (c.get("removes") or 0))
    print(f"expected rounds at an average roll (+{bonus}, {per} checks a round): "
          + (str(rnd) if prog >= succ else "over 50") + f"; {eg:.2f} successes a check")


TERRAIN = {"road": 1.0, "plains": 0.75, "forest": 0.5, "hills": 0.5, "swamp": 0.35, "mountain": 0.25, "desert": 0.5}


def travel_oddity(a):
    """One colour event per journey from {events: [{text, repeat, slow_offroad}], used: []}; writes the pick back."""
    import random
    p = Path(a.oddity)
    d = json.loads(p.read_text(encoding="utf-8"))
    evs = [jrow(e) for e in d.get("events", [])]
    used = d.setdefault("used", [])
    pool = [e for e in evs if e.get("repeat") or e["text"] not in used]
    if not pool:
        print("oddity: every event used; add more or tag some repeat")
        return 1
    e = random.Random(a.seed).choice(pool)
    used.append(e["text"])
    p.write_text(json.dumps(d, indent=2), encoding="utf-8", newline="\n")
    f = e.get("slow_offroad")
    print(f"oddity: {e['text']}" + (f" (off-road miles x{f:g})" if f and a.terrain != "road" else ""))
    return f if f and a.terrain != "road" else 1


def cmd_travel(a):
    """Days for a trip: pace times terrain, hours past 8 a day cost fatigue, an unknown route adds a quarter."""
    if a.road_segment is not None:
        travel_road_segment(a)
        if a.miles is None:
            return
    if a.watches is not None:
        travel_watches(a)
        if a.miles is None:
            return
    if a.transition:
        travel_transition(a)
        if a.miles is None:
            return
    if a.miles is None:
        die("travel needs --miles (or --watches N for the day and night rhythm)")
    if a.terrain not in TERRAIN:
        die(f"terrain {a.terrain!r}, use {', '.join(TERRAIN)}")
    if a.miles <= 0 or a.pace <= 0 or not 1 <= a.hours <= 16:
        die("miles and pace above 0, hours 1 to 16")
    per_day = a.pace * TERRAIN[a.terrain] * a.hours / 8
    if a.oddity:
        per_day *= travel_oddity(a)
    per_day *= travel_light_frac(a)
    days = a.miles / per_day * (1 if a.known else 1.25)
    whole = math.ceil(days - 1e-9)
    print(f"{per_day:.1f} miles a day on {a.terrain}; {whole} day(s) for {a.miles:g} miles"
          + ("" if a.known else " (unknown route: +25%, one navigation check a day)"))
    over = max(0, a.hours - 8)
    if over:
        print(f"fatigue: {math.ceil(over)} point(s) a day from {over:g} hour(s) past 8; {math.ceil(over) * whole} over the trip")
    if a.carry:
        travel_carry(a, per_day / (1 if a.known else 1.25), whole)
    travel_checks(a, whole)


# 0.11.0 and up: calendar, hirelings, districts, chases. Numbers and wording are ours.
def cmd_calendar(a):
    """World-day ledger JSON {"groups": {name: [{"day": N, "event": "..."}]}}: flags split groups that drift apart."""
    if getattr(a, "reckonings", False):
        return calendar_reckonings(a)
    if a.holidays:
        return calendar_holidays(a)
    if not a.file:
        die("calendar needs a file, or --holidays")
    d = json.loads(Path(a.file).read_text(encoding="utf-8"))
    groups = d.get("groups", d) if isinstance(d, dict) else None
    if not isinstance(groups, dict) or not groups:
        die('want {"groups": {"Name": [{"day": 1, "event": "..."}]}}')
    errs, warns, now = [], [], {}
    for name, evs in groups.items():
        last = None
        print(f"{name}:")
        for e in evs:
            day = e.get("day")
            if not isinstance(day, int):
                errs.append(f"{name}: event {e.get('event', '?')!r} has no whole-number day")
                continue
            if last is not None and day < last:
                errs.append(f"{name}: day {day} after day {last}; keep each group's events in order")
            last = day if last is None else max(last, day)
            print(f"  day {day}: {e.get('event', '')}")
        now[name] = last if last is not None else 0
    if len(now) > 1:
        ahead = max(now, key=now.get)
        for name, day in sorted(now.items(), key=lambda kv: kv[1]):
            gap = now[ahead] - day
            if gap >= a.drift:
                warns.append(f"{name} is on day {day}, {gap} days behind {ahead} (day {now[ahead]}); "
                             "play the lagging group forward before the groups meet or trade news")
    report(errs, warns, f"{len(now)} group(s), world day {max(now.values())}")


HIRE_TREAT = {"good": 10, "fair": 0, "poor": -15, "abusive": -30}
HIRE_EVENTS = {"unpaid": -15, "abused": -20, "sent-ahead": -10, "bribe": -15, "leader-down": -10}


def hire_base(h, d):
    """Loyalty base (5 to 95): 50, pay against the going rate, treatment, 5 per point of leader charisma modifier."""
    rate = h.get("going_rate", d.get("going_rate"))
    pay = h.get("pay")
    base, why = 50, []
    if isinstance(rate, (int, float)) and isinstance(pay, (int, float)) and rate > 0:
        r = pay / rate
        adj = 15 if r >= 1.5 else 5 if r >= 1.0 else -10 if r >= 0.75 else -25
        base += adj
        why.append(f"pay {pay:g} vs rate {rate:g} {adj:+d}")
    treat = str(h.get("treatment", "fair")).lower()
    t = HIRE_TREAT.get(treat, 0)
    base += t
    why.append(f"treatment {treat} {t:+d}")
    cha = d.get("leader_cha_mod", 0)
    if isinstance(cha, int) and cha:
        base += 5 * cha
        why.append(f"leader charisma {cha:+d} x5")
    return max(5, min(95, base)), why


def cmd_hirelings(a):
    """Hireling roster JSON: loyalty base from pay vs going rate, treatment, leader charisma; --roll NAME checks it."""
    d = json.loads(Path(a.file).read_text(encoding="utf-8"))
    hs = d.get("hirelings", [])
    if not hs:
        die("no hirelings in the roster")
    errs, warns, base = [], [], {}
    for h in hs:
        n = h.get("name") or "?"
        if h.get("pay") is None:
            errs.append(f"{n}: no pay")
        if h.get("going_rate", d.get("going_rate")) is None:
            warns.append(f"{n}: no going_rate (here or roster-wide); pay counts as neutral")
        if str(h.get("treatment", "fair")).lower() not in HIRE_TREAT:
            warns.append(f"{n}: treatment {h.get('treatment')!r}, use " + ", ".join(HIRE_TREAT))
        base[n], why = hire_base(h, d)
        print(f"{n}: loyalty {base[n]} ({'; '.join(why)})")
    print("check loyalty on: " + ", ".join(HIRE_EVENTS) + " (left unpaid, mistreated, sent first into danger, "
          "offered a better deal by a rival, the leader falls)")
    if a.roll:
        if a.roll not in base:
            die(f"no hireling {a.roll!r}")
        if a.event and a.event not in HIRE_EVENTS:
            die("--event is one of " + ", ".join(HIRE_EVENTS))
        target = max(5, min(95, base[a.roll] + HIRE_EVENTS.get(a.event, 0)))
        import random
        r = a.die if a.die else random.Random(a.seed).randint(1, 100)
        res = ("stays loyal" if r <= target else
               "wavers: refuses this order" if r <= target + 20 else "breaks: flees, deserts or takes the deal")
        print(f"check {a.roll}{' (' + a.event + ')' if a.event else ''}: d100 {r} vs {target}: {res}")
    report(errs, warns, f"{len(hs)} hireling(s)")


DISTRICT_FIELDS = ("watch", "bribe", "curfew", "owner")


def cmd_district(a):
    """City district cards JSON list: watch strength, bribe cost, gate and curfew rules, who holds the block."""
    ds = raw = json.loads(Path(a.file).read_text(encoding="utf-8"))
    if isinstance(ds, dict):
        ds = ds.get("districts", [])
    if not ds:
        die("no districts")
    warns = []
    for x in ds:
        n = x.get("name") or "?"
        for f in DISTRICT_FIELDS:
            if x.get(f) in (None, ""):
                warns.append(f"{n}: no {f}")
        if x.get("gate") in (None, ""):
            warns.append(f"{n}: no gate rule (say 'open' if anyone may pass)")
        warns += district_patrol(x)
        print(f"[{n}] watch {x.get('watch', '?')} | bribe {x.get('bribe', '?')} | gate {x.get('gate', '?')} | "
              f"curfew {x.get('curfew', '?')} | owner {x.get('owner', '?')}")
    if any("neighbours" in x or "neighbors" in x for x in ds):
        warns += district_neighbours(ds)
    if getattr(a, "visit", None):
        warns += district_visit(ds, a.visit)
    warns += district_bits(raw, ds)
    report([], warns, f"{len(ds)} district card(s)")


# Our own short list of district kinds that grate when side by side (a prompt, not a law).
DISTRICT_CLASH = [({"noble", "tannery"}, "the stink drifts uphill"), ({"noble", "slum"}, "guards and grudges at the line"),
                  ({"temple", "vice"}, "the faithful march on the dens"), ({"market", "graveyard"}, "buyers stay away"),
                  ({"docks", "noble"}, "dockers and bluebloods brawl"), ({"barracks", "thieves"}, "raids every week")]


def district_neighbours(ds):
    """Warn on a district with no neighbours and on clashing kinds side by side (DISTRICT_CLASH)."""
    kinds = {x.get("name"): str(x.get("kind", "")).lower() for x in ds}
    warns, seen = [], set()
    for x in ds:
        n = x.get("name") or "?"
        nb = x.get("neighbours", x.get("neighbors")) or []
        if not nb:
            warns.append(f"{n}: no neighbours listed")
        for m in nb:
            if m not in kinds:
                warns.append(f"{n}: neighbour {m!r} has no card")
                continue
            pair = frozenset((n, m))
            if pair in seen:
                continue
            seen.add(pair)
            for clash, why in DISTRICT_CLASH:
                if {kinds.get(n), kinds[m]} == clash:
                    warns.append(f"{n} ({kinds.get(n)}) next to {m} ({kinds[m]}): {why}; give a reason or move one")
    return warns


CHASE_COMPLICATIONS = [
    ("a cart blocks the lane", -1), ("a crowd thickens around a street preacher", -1),
    ("laundry lines drop across the alley", 0), ("a shortcut over a low roof", 1),
    ("a watch patrol turns the corner", -1), ("a dog pack bolts out of a yard", 0),
    ("a bridge choked with porters", -1), ("an open cellar door to dive through", 1),
    ("rain makes the cobbles slick", 0), ("a market stall to tip over behind you", 1),
]


def cmd_chase(a):
    """City pursuit: each round both sides roll d6, the higher moves the lead one step, then a complication shifts it."""
    import random
    rng = random.Random(a.seed)
    if a.tally:
        return chase_tally(a)
    if a.collapse:
        return chase_collapse(a)
    if a.legs:
        return chase_legs(a, rng)
    if a.stations:
        return chase_pursuit(a, rng)
    comps = CHASE_COMPLICATIONS
    if a.table:
        comps = []
        for line in Path(a.table).read_text(encoding="utf-8").splitlines():
            if not line.strip() or line.startswith("#"):
                continue
            text, _, shift = line.partition(";")
            try:
                comps.append((text.strip(), int(shift) if shift.strip() else 0))
            except ValueError:
                die(f"bad shift in {line!r}; write 'text;-1'")
        if not comps:
            die("complication table is empty")
    if a.lead < 1 or a.escape <= a.lead:
        die("--lead at least 1 and --escape above it")
    if a.grid:
        if a.grid <= a.lead:
            die("--grid must be longer than --lead")
        quarry, hunter = a.lead, 0
        for rnd in range(1, a.rounds + 1):
            q, h = rng.randint(1, 3), rng.randint(1, 3)
            text, shift = rng.choice(comps)
            quarry, hunter = quarry + q + max(shift, 0), hunter + h - min(shift, 0)
            track = "".join("Q" if i == quarry else "P" if i == hunter else "." for i in range(a.grid + 1))
            print(f"round {rnd}: quarry +{q}, pursuer +{h}; {text} ({shift:+d}) {track}")
            if hunter >= quarry:
                print(f"caught in round {rnd}")
                return
            if quarry >= a.grid:
                print(f"escaped in round {rnd}")
                return
        print(f"after {a.rounds} rounds the gap is {quarry - hunter}: the quarry goes to ground")
        return
    lead = a.lead
    for rnd in range(1, a.rounds + 1):
        q, p = rng.randint(1, 6), rng.randint(1, 6)
        lead += (q > p) - (p > q)
        text, shift = rng.choice(comps)
        lead += shift
        print(f"round {rnd}: quarry {q} vs pursuer {p}; {text} ({shift:+d}); lead {lead}")
        if lead <= 0:
            print(f"caught in round {rnd}")
            return
        if lead >= a.escape:
            print(f"escaped in round {rnd}")
            return
    print(f"after {a.rounds} rounds the lead is {lead}: the quarry goes to ground; search or let them go")


TRAP_FIELDS = ("trigger", "detection", "disable", "effect")
TRAP_BANDS = ("setback", "dangerous", "deadly")
TRAP_FULL = ("avoid", "reset", "alarm")
HAUNT_REARM = ("leave", "rest", "never")


def load_list(path, key):
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    d = d.get(key, []) if isinstance(d, dict) else d
    if not d:
        die(f"no {key}")
    return d


def cmd_trap(a):
    """Traps JSON list: trigger, detection, disable, effect and a severity band each."""
    traps = load_list(a.file, "traps")
    errs = []
    for t in traps:
        n = t.get("name") or "?"
        for f in TRAP_FIELDS:
            if not t.get(f):
                errs.append(f"{n}: no {f}")
        if t.get("severity") not in TRAP_BANDS:
            errs.append(f"{n}: severity {t.get('severity')!r}, use {', '.join(TRAP_BANDS)}")
        if t.get("kind") == "haunt":
            det = t.get("detection")
            if not (isinstance(det, list) and len(det) >= 2):
                errs.append(f"{n}: a haunt needs a second detection route (detection as a list of 2+)")
            if "thiever" in str(t.get("disable", "")).lower():
                errs.append(f"{n}: a haunt is laid to rest, not picked; give a non-thievery disable")
            if not t.get("anchor"):
                errs.append(f"{n}: a haunt needs an anchor (what holds it here)")
            if t.get("rearm") not in HAUNT_REARM:
                errs.append(f"{n}: rearm {t.get('rearm')!r}, use {', '.join(HAUNT_REARM)}")
    warns = []
    if a.full:
        for t in traps:
            miss = [f for f in TRAP_FULL if not t.get(f)]
            if miss:
                warns.append(f"{t.get('name') or '?'}: no {', '.join(miss)}")
    if a.reset:
        errs += trap_reset_errors(traps)
    trap_fields_v033(traps, a, errs, warns)
    if a.rooms and len(traps) * 4 > a.rooms:
        warns.append(f"{len(traps)} traps in {a.rooms} rooms, over about 1 in 4; players slow to a crawl")
    deadly = [t for t in traps if t.get("severity") == "deadly"]
    if deadly and len(deadly) * 2 > len(traps):
        warns.append(f"{len(deadly)} of {len(traps)} traps are deadly; most should cost resources, not lives")
    report(errs, warns, f"{len(traps)} trap(s) with all four parts and a band")


# Ready downtime activities; time, cost and outcome odds are tablewright's own numbers.
DOWNTIME_PRESETS = {"networking": {
    "name": "networking", "time": "3 days in town", "cost": "10 gp a day on drinks, gifts and doors",
    "roll": "d6 + social modifier (+1 per extra 10 gp a day, up to +2)", "repeatable": True,
    "outcomes": [("1-2", "a rumour, half of it true; nobody remembers you"),
                 ("3-4", "a rumour worth chasing and one contact gained (name, trade, what they want)"),
                 ("5-6", "a contact gained who owes you a favour, once"),
                 ("7+", "a contact gained, an owed favour and a rumour only insiders know")],
    "hook": "the contact or the rumour points at the next lead",
}}


def cmd_downtime(a):
    """Downtime activities JSON list: time cost and money cost or sink; repeatable ones need an outcome table."""
    if a.preset:
        x = DOWNTIME_PRESETS[a.preset]
        print(f"{x['name']}: {x['time']}, cost {x['cost']}; roll {x['roll']}")
        for r, o in x["outcomes"]:
            print(f"  {r}: {o}")
        print(f"  hook: {x['hook']}")
        acts = [x]
    elif not a.file:
        die("downtime FILE.json or --preset " + "|".join(DOWNTIME_PRESETS))
    else:
        acts = load_list(a.file, "activities")
    errs, warns = [], []
    for x in acts:
        n = x.get("name") or "?"
        if not x.get("time"):
            errs.append(f"{n}: no time cost")
        if not (x.get("cost") or x.get("sink")):
            errs.append(f"{n}: no cost or sink (money in, or where the money goes)")
        if x.get("repeatable") and not x.get("outcomes"):
            errs.append(f"{n}: repeatable with no outcomes table")
        if x.get("replaces_adventure"):
            warns.append(f"{n}: replaces adventuring; downtime should feed play, not stand in for it")
        if not x.get("hook"):
            warns.append(f"{n}: no hook (a lead the activity can turn up)")
    report(errs, warns, f"{len(acts)} downtime activit{'y' if len(acts) == 1 else 'ies'}")


ABSENT_PCS = {
    "collective": "the group shares one goal: absent PCs stay with the group as quiet background, take no risks and earn the same rewards",
    "competitive": "players pursue rival aims: absent PCs step out of the story (busy elsewhere) so nobody gains or loses ground while away",
    "individualist": "each PC follows a separate thread: pause the absent players' threads and play the present ones' own scenes",
}


def cmd_attendance(a):
    """Roster (JSON list, {"pcs": [...]}, or one name per line) and how many came; advice for absent PCs."""
    text = Path(a.roster).read_text(encoding="utf-8")
    try:
        d = json.loads(text)
        pcs = d.get("pcs", []) if isinstance(d, dict) else d
    except json.JSONDecodeError:
        pcs = [l.strip() for l in text.splitlines() if l.strip() and not l.startswith("#")]
    n = len(pcs)
    if a.leaves:
        return attendance_leaves(a)
    if a.present is None or not n or not 0 <= a.present <= n:
        die(f"--present must be 0 to {n} (roster size)")
    print(f"{a.present} of {n} present")
    if a.present * 2 <= n:
        print("warn: half or fewer present; consider a side adventure, a one-shot, or moving the session")
    if a.present < n:
        print(f"absent PCs ({a.dynamic}): {ABSENT_PCS[a.dynamic]}")
    if getattr(a, "roles", False):
        attendance_roles(pcs, a.session)


# 0.12.0: one-shots, TPK triage, dungeon alert, hook backlog, negotiation, navigation. Numbers and wording are ours.
ONESHOT_BONDS = ("professional", "family", "forced")
ONESHOT_PLOTS = ("duty", "heist", "investigation", "survival", "other")
LOOT_WORDS = ("loot", "treasure", "gold", "reward", "payday", "coin")
DEED_WORDS = ("defeat", "escape", "stop", "save", "rescue", "decide", "choose", "choice", "confront", "reveal",
              "survive", "win", "catch", "expose", "finish", "deliver", "seal", "kill", "capture")


def cmd_oneshot(a):
    """One-shot card JSON: a group bond, a plot shape, a finish scene, pregens with role, 2+ questions and a stake."""
    c = json.loads(Path(a.card).read_text(encoding="utf-8"))
    errs, warns = [], []
    bond = str(c.get("bond") or "").lower()
    if not bond:
        errs.append("no bond: say why these characters are together (" + ", ".join(ONESHOT_BONDS) + ")")
    elif bond not in ONESHOT_BONDS:
        warns.append(f"bond {bond!r}; the usual kinds are " + ", ".join(ONESHOT_BONDS))
    plot = str(c.get("plot") or "").lower()
    if plot and plot not in ONESHOT_PLOTS:
        warns.append(f"plot {plot!r}, use " + ", ".join(ONESHOT_PLOTS))
    elif not plot:
        warns.append("no plot: name the shape (" + ", ".join(ONESHOT_PLOTS) + ")")
    finish = str(c.get("finish") or "").lower()
    if not finish:
        errs.append("no finish: write the scene that ends the night, so it ends in one sitting")
    elif any(w in finish for w in LOOT_WORDS) and not any(w in finish for w in DEED_WORDS):
        warns.append("finish is only a payout; end on a deed or a choice, with the loot after it")
    pre = c.get("pregens", [])
    if not pre:
        errs.append("no pregens")
    roles = {}
    for p in pre:
        n = p.get("name") or "?"
        if not p.get("stake"):
            errs.append(f"{n}: no stake (what this character personally wins or loses tonight)")
        if len(p.get("questions") or []) < 2:
            errs.append(f"{n}: {len(p.get('questions') or [])} question(s), want 2+ for the player to answer at the table")
        r = str(p.get("role") or "").lower()
        if not r:
            warns.append(f"{n}: no role")
        else:
            roles.setdefault(r, []).append(n)
    oneshot_party(c, pre, errs, warns)
    if getattr(a, "newbies", False):
        oneshot_newbies(c, roles, errs, warns)
    for r, ns in roles.items():
        if len(ns) > 1:
            warns.append(f"{' and '.join(ns)} share the role {r}; give each pregen its own job")
    enc = c.get("encounters")
    if enc is not None:
        k = len(enc)
        if not 2 <= k <= 4:
            warns.append(f"{k} encounter(s); one sitting holds about three")
        tw = [i for i, e in enumerate(enc) if e.get("twist")]
        fin = [i for i, e in enumerate(enc) if e.get("finale")]
        if not tw:
            warns.append("no encounter with twist: true; turn the night around somewhere in the middle")
        for i in tw:
            if i in (0, k - 1):
                warns.append(f"twist in {enc[i].get('name', i + 1)}, the {'first' if i == 0 else 'last'} encounter; "
                             "put it between the opening and the finale")
        if not fin:
            warns.append("no encounter with finale: true")
        elif fin != [k - 1]:
            warns.append("the finale is not the last encounter; nothing should follow it")
    report(errs, warns, f"{len(pre)} pregen(s), bond {bond or '?'}, finish set")


TPK_CAUSES = {
    "gm-error": ("The fight was mis-built or a ruling went wrong. Own it out loud.",
                 "Offer a refight from the start of the encounter with the fix in place, or concede: the party "
                 "wakes up beaten but alive, and the foes take what they came for."),
    "bad-luck": ("The dice turned on a fair fight. Say so, and say the choices were sound.",
                 "Keep it short and sure: a recovery group (kin, comrades, hirelings) goes in for the bodies in one "
                 "session, with the odds tilted their way, and a raise or a return waits at the end."),
    "player-error": ("The party took a risk they were warned about. No blame; name the warning they had.",
                     "Let the death stand and start fresh characters tied to the fallen, or run a story return "
                     "that costs something real (a debt, a geas, a lost item)."),
}
TPK_KEEP = {
    "gm-error": "they keep their characters: refight or concede, nothing else is needed",
    "bad-luck": "they keep their characters: the party is captured, left for dead or pulled out by an ally instead of killed",
    "player-error": "they keep their characters: the return comes with a lasting cost the table agrees to",
}


DEATH_REASONS = {
    "dramatic": ("earned", "the death came from a choice made for the story (a last stand, a sacrifice). "
                 "Give it its moment: a last action, a scene at the end of the session, a mark on the world."),
    "reckless": ("earned", "the player took a risk the table saw coming. If the danger was shown, let it stand; "
                 "if nobody could have known, the warning was missing, so offer a way back."),
    "complacent": ("not earned", "the table coasted and the fight punished it with no warning sign. "
                   "Look at your setup first: a sudden death with no tell feels arbitrary. "
                   "Offer a costly rescue or a dying condition instead, and show the threat next time."),
}


def cmd_tpk(a):
    """Support script and remedy after a total party kill, chosen by cause."""
    if a.reason:
        verdict, why = DEATH_REASONS[a.reason]
        print(f"death {a.reason}: {verdict}")
        print(why)
        if verdict == "not earned":
            print("warn: an unearned death costs trust; talk to the player before the next session")
        if not a.cause:
            return
    if a.reprieve:
        tpk_reprieve(a)
        if not a.cause:
            return
    if a.capture:
        capture_outcome(a)
        if not a.cause:
            return
    if not a.cause:
        die("--cause (gm-error, bad-luck, player-error) for a wipe, or --reason for one PC's death")
    cause = a.cause.lower()
    if cause in ("lesson", "reset", "punish", "punishment"):
        die(f"{cause!r} is not a cause; a wipe is never a lesson to teach. Use gm-error, bad-luck or player-error")
    if cause not in TPK_CAUSES:
        die("--cause is one of " + ", ".join(TPK_CAUSES))
    say, fix = TPK_CAUSES[cause]
    print("1. Stop play. Thank the players; check in with anyone upset before any rules talk.")
    print("2. " + say)
    print("3. Remedy: " + fix)
    if a.keep_pcs:
        print("4. The players want their characters back: " + TPK_KEEP[cause] + ".")
    else:
        print("4. Ask whether the players want these characters back (--keep-pcs) before you pick for them.")
    print("5. Decide together before the next session; write it in the session log under ending.")


ALERT_EFFECTS = [
    "calm: wandering check once an hour, guards at their posts",
    "wary: wandering check every half hour, sentries doubled, doors barred",
    "alarmed: wandering check in every room entered, patrols hunt the intruders, traps reset and armed",
    "mustered: groups merge into strong points, the way out is watched",
    "lockdown: the lair is held to the last; its owner gets ready to flee or bargain",
]


def alert_effect(tier, tiers):
    return ALERT_EFFECTS[round(tier * (len(ALERT_EFFECTS) - 1) / tiers)]


def cmd_alert(a):
    """Dungeon alert track in a JSON file: init --tiers N, raise/lower --why, show."""
    if a.action == "noise":
        return alert_noise(a)
    if a.action == "waves":
        return alert_waves(a)
    f = Path(a.file)
    if a.action == "init":
        if not 2 <= a.tiers <= 5:
            die("--tiers 2 to 5")
        merge = {}
        for m in a.merge or []:
            t, _, groups = m.partition(":")
            if not t.isdigit() or not groups:
                die(f"--merge {m!r}: write TIER:group+group")
            merge[t] = [g.strip() for g in groups.split("+") if g.strip()]
        d = {"tier": 0, "tiers": a.tiers, "merge": merge, "history": []}
    else:
        if not f.exists():
            die(f"no alert track at {f}; run 'alert init' first")
        d = json.loads(f.read_text(encoding="utf-8"))
    if a.action in ("raise", "lower"):
        if not a.why:
            die("--why: say what raised or lowered the alert")
        old = d["tier"]
        d["tier"] = max(0, min(d["tiers"], old + (a.by if a.action == "raise" else -a.by)))
        d["history"].append({"from": old, "to": d["tier"], "why": a.why})
        if a.action == "raise" and old == d["tiers"]:
            print("warn: already at the top tier")
    if a.action != "show":
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(d, indent=1), encoding="utf-8")
    t = d["tier"]
    print(f"alert {t}/{d['tiers']}: {alert_effect(t, d['tiers'])}")
    if d.get("merge", {}).get(str(t)):
        print("merge now: " + " + ".join(d["merge"][str(t)]))
    for h in d["history"][-3:]:
        print(f"  {h['from']} -> {h['to']}: {h['why']}")
    if t and a.action == "show":
        print("lower it with time unseen, a believable cover story, or by removing the one who raised the alarm")


BACKLOG_STATUS = ("live", "back-burner", "dropped")


def cmd_backlog(a):
    """Hook backlog JSON: live and back-burner hooks within a band, each worsening if ignored, some tied to the party."""
    hooks = load_list(a.file, "hooks")
    if a.min < 1 or a.max < a.min:
        die("--min at least 1 and --max at least --min")
    errs, warns = [], []
    open_ = []
    for h in hooks:
        t = h.get("text") or "?"
        st = str(h.get("status") or "live").lower()
        if st not in BACKLOG_STATUS:
            errs.append(f"{t}: status {st!r}, use " + ", ".join(BACKLOG_STATUS))
            continue
        if st == "dropped":
            continue
        open_.append(h)
        if not h.get("worsens"):
            warns.append(f"{t}: no worsens: (what gets worse if the party ignores it)")
        heard = h.get("heard", 0)
        if st == "live" and isinstance(heard, int) and heard > a.retell:
            warns.append(f"{t}: heard {heard} times with no bite; retell it with new stakes or drop it")
    if not a.min <= len(open_) <= a.max:
        warns.append(f"{len(open_)} open hooks, want {a.min} to {a.max}: "
                     + ("too few for a real choice" if len(open_) < a.min else "too many to keep alive"))
    if open_ and not any(str(h.get("tie") or "").lower().startswith(("pc:", "past:")) for h in open_):
        warns.append("no hook is tied to a PC (tie: pc:Name) or a past event (tie: past:what happened)")
    if a.levelup:
        print("level-up review: for each hook, what changed while the party was busy?")
        for h in open_:
            print(f"- {h.get('text', '?')} [{h.get('status', 'live')}]: what changed? worsens: {h.get('worsens', '?')}")
    report(errs, warns, f"{len(open_)} open hook(s) of {len(hooks)}")


ATTITUDES = ["hostile", "wary", "neutral", "open", "helpful"]


def cmd_negotiate(a):
    """Multi-step negotiation: start attitude, one 2d6 check per exchange, at most one step of shift each."""
    import random
    rng = random.Random(a.seed)
    if a.start not in ATTITUDES:
        die("--start is one of " + ", ".join(ATTITUDES))
    i = ATTITUDES.index(a.start)
    goal = ATTITUDES.index(a.goal)
    mods = list(a.exchange or [])
    rolls = a.rolls or []
    print(f"start: {a.start}; goal: {a.goal}")
    if a.ask:
        price = bribe_price(a)
        if a.bribe is None:
            return
        if a.bribe >= price:
            print(f"bribe {a.bribe:g} meets the price: they take it; goal reached")
            return
        print(f"bribe {a.bribe:g} is under the price {price:.0f}")
    if a.bribe is not None:
        m = bribe_mod(a)
        if m is None:
            i = max(0, i - 1)
            print(f"now: {ATTITUDES[i]}")
        elif mods:
            mods[0] += m
    for n, m in enumerate(mods, 1):
        r = rolls[n - 1] if n - 1 < len(rolls) else rng.randint(1, 6) + rng.randint(1, 6)
        total = r + m
        step = 1 if total >= 10 else -1 if total <= 4 else 0
        i = max(0, min(len(ATTITUDES) - 1, i + step))
        print(f"exchange {n}: 2d6 {r} {m:+d} = {total}: {('moves up' if step > 0 else 'moves down' if step else 'holds')}"
              f" -> {ATTITUDES[i]}")
        if i == 0:
            print("talks break off: the other side walks away or turns to force")
            return
        if i >= goal:
            print(f"goal reached in {n} exchange(s)")
            return
    print(f"after {len(mods)} exchange(s): {ATTITUDES[i]}"
          + ("" if i >= goal else "; more exchanges need a new argument, an offer or leverage, not the same plea"))


NAV_DC = {"road": 0, "plains": 10, "forest": 15, "hills": 12, "swamp": 15, "mountain": 15, "desert": 13}


def travel_checks(a, whole):
    """Seeded navigation per day off a known route, and a tracking target number."""
    import random
    rng = random.Random(a.seed)
    if a.navigate is not None and (a.navigators > 1 or a.light in ("moon", "dark")):
        travel_navigators(a, whole)
    elif a.navigate is not None:
        dc = NAV_DC[a.terrain]
        lost = 0
        if a.known or not dc:
            print("navigation: no checks (known route or road)")
        else:
            for day in range(1, whole + 1):
                r = rng.randint(1, 20)
                ok = r + a.navigate >= dc
                lost += not ok
                print(f"day {day}: d20 {r} {a.navigate:+d} vs {dc}: " + ("on course" if ok else "lost: half a day gone"))
            if lost:
                print(f"lost {lost} time(s): about {lost * 0.5:g} extra day(s)")
    if a.track_age is not None:
        dc = max(NAV_DC[a.terrain], 10) + 2 * a.track_age + (5 if a.rain else 0) - (3 if a.group >= 6 else 0)
        print(f"tracking: target {dc} ({a.terrain} base, +2 a day old, {'+5 rain, ' if a.rain else ''}"
              f"{'-3 big group, ' if a.group >= 6 else ''}one check per half day; a failure loses the trail until a new sign)")


# ---- 0.13.0 ----

def cmd_spell(a):
    if a.action == "forge":
        return spell_forge(a)
    if a.action == "cost":
        if a.tier not in range(1, 5) or a.power not in range(1, 5):
            die("--tier and --power must be 1 to 4")
        c = min(16, a.tier * a.power)
        if a.mastered:
            c = max(1, c // 2)
        print(f"cost {c} (tier {a.tier} x power {a.power}, cap 16{', mastered: halved, floor 1' if a.mastered else ''})")
        return
    if not a.file:
        die("spell check FILE.json")
    spell_check(json.loads(Path(a.file).read_text(encoding="utf-8")))


# Our own per-tier caps for homebrew spells (tablewright defaults, not from any book):
# tier: (max targets, max range band, max duration in rounds).
SPELL_CAPS = {1: (1, "near", 1), 2: (3, "far", 3), 3: (6, "far", 10), 4: (12, "distant", 100)}
SPELL_RANGES = ("close", "near", "far", "distant")
SPELL_COOLDOWN = {2: 1, 3: 7, 4: 30}


def spell_check(d):
    import datetime
    spells = d if isinstance(d, list) else d.get("spells", [])
    known = d.get("known", {}) if isinstance(d, dict) else {}
    errs, warns, last, dated = [], [], {}, []
    for s in spells:
        n, t = s.get("name", "?"), s.get("tier")
        if t not in SPELL_CAPS:
            errs.append(f"{n}: tier {t!r}, use 1 to 4")
            continue
        mt, mr, md = SPELL_CAPS[t]
        if not isinstance(s.get("targets"), int) or s["targets"] > mt:
            errs.append(f"{n}: targets {s.get('targets')!r}, tier {t} cap is {mt}")
        r = s.get("range")
        if r not in SPELL_RANGES:
            errs.append(f"{n}: range {r!r}, use " + ", ".join(SPELL_RANGES))
        elif SPELL_RANGES.index(r) > SPELL_RANGES.index(mr):
            errs.append(f"{n}: range {r}, tier {t} cap is {mr}")
        if not isinstance(s.get("duration"), int) or s["duration"] > md:
            errs.append(f"{n}: duration {s.get('duration')!r} rounds, tier {t} cap is {md}")
        sch = s.get("school")
        if sch is not None:
            cap = min(4, max(1, known.get(sch, 0)))
            if t > cap:
                errs.append(f"{n}: tier {t} in {sch}, but {known.get(sch, 0)} known there allows tier {cap} at most")
        if t in SPELL_COOLDOWN:
            if not s.get("created"):
                warns.append(f"{n}: no created date, cooldown not checked")
                continue
            try:
                dated.append((datetime.date.fromisoformat(s["created"]), t, n))
            except ValueError:
                errs.append(f"{n}: created {s['created']!r} is not YYYY-MM-DD")
    for day, t, n in sorted(dated):
        if t in last and (day - last[t][0]).days < SPELL_COOLDOWN[t]:
            errs.append(f"{n}: tier {t} created {(day - last[t][0]).days} days after {last[t][1]}, "
                        f"cooldown is {SPELL_COOLDOWN[t]} days")
        last[t] = (day, n)
    report(errs, warns, f"{len(spells)} spells")


def cmd_rewards(a):
    d = json.loads(Path(a.file).read_text(encoding="utf-8"))
    tiers = d if isinstance(d, list) else d.get("tiers", [])
    errs, warns, prev = [], [], None
    for t in tiers:
        n, c = t.get("name", "?"), t.get("cadence_sessions")
        if not isinstance(c, (int, float)):
            errs.append(f"{n}: no cadence_sessions")
        else:
            if prev is not None and c <= prev:
                errs.append(f"{n}: cadence {c} sessions does not lengthen past the tier before ({prev})")
            prev = c
        if len(t.get("triggers", [])) < 3:
            errs.append(f"{n}: {len(t.get('triggers', []))} triggers, want 3+")
        if not t.get("gate"):
            warns.append(f"{n}: no gate (what must happen before this tier opens)")
    report(errs, warns, f"{len(tiers)} reward tiers")


def cmd_vendors(a):
    with open(a.vendors, encoding="utf-8", newline="") as f:
        vend = list(csv.DictReader(f))
    with open(a.prices, encoding="utf-8", newline="") as f:
        prices = list(csv.DictReader(f))
    try:
        vend = [(v["vendor"], int(v["tier"]), int(v["reach"])) for v in vend]
        prices = [(p["item"], int(p["tier"]), float(p["price"])) for p in prices]
    except (KeyError, ValueError, TypeError) as e:
        die(f"vendors want vendor,tier,reach and prices item,tier,price: {e}")
    if a.wage <= 0:
        die("--wage must be above 0")
    errs = []
    have = {t for _, t, _ in vend}
    for t in sorted({t for _, t, _ in prices} - have):
        errs.append(f"item tier {t} has no vendor")
    for v1, t1, r1 in vend:
        for v2, t2, r2 in vend:
            if t2 > t1 and r2 < r1:
                errs.append(f"{v2} (tier {t2}) is easier to reach ({r2}) than {v1} (tier {t1}, reach {r1})")
    by = {}
    for _, t, p in prices:
        by.setdefault(t, []).append(p)
    ts = sorted(by)
    for x, y in zip(ts, ts[1:]):
        if min(by[y]) < max(by[x]):
            errs.append(f"prices drop from tier {x} (up to {max(by[x]):g}) to tier {y} (from {min(by[y]):g})")
    for n, t, p in prices:
        print(f"{n} (tier {t}): {p:g} = {p / a.wage:.1f} days of wage {a.wage:g}")
    report(errs, [], f"{len(vend)} vendors, {len(prices)} prices")


def cmd_mob(a):
    if a.count < 1 or a.hp_each < 1:
        die("--count and --hp-each must be at least 1")
    left = a.count
    for h in a.hits:
        if h >= a.hp_each and left > 0:
            left -= 1
    state = "destroyed" if left == 0 else ("routed" if left <= a.count // 2 else "holding")
    print(f"left {left} of {a.count}, {state} (a hit of {a.hp_each}+ drops one member; routs at half or fewer)")


HACK_EASY = ("wired", "familiar", "quiet")
HACK_HARD = ("remote", "foreign", "combat", "jammed")


def cmd_hack(a):
    mods = [m for x in (a.mods or []) for m in x.split(",") if m]
    bad = [m for m in mods if m not in HACK_EASY + HACK_HARD]
    if bad:
        die(f"unknown mods {bad}; easy: {', '.join(HACK_EASY)}; hard: {', '.join(HACK_HARD)}")
    net = sum(m in HACK_HARD for m in mods) - sum(m in HACK_EASY for m in mods)
    diff = "easy" if net < 0 else "hard" if net > 0 else "normal"
    if a.system == "own":
        print("own system: automatic, no roll")
    elif a.system == "simple":
        print(f"simple system: one check, {diff}")
    else:
        print(f"secure system: an attempt (a failure costs something), {diff}")


# One shared size-band table (tablewright's own numbers, not from any book): population range, the civic
# kit a place that size should have, the fewest inns, venue floors, the price ceiling in gp for goods found
# on the shelf, how rare goods turn up, and a tax multiplier for upkeep. settlement, market, venues and tax read it.
_CIVIC = ("authority", "council", "defence", "hall", "walls")
_VENUE_FLOOR = {"taverns": 1, "restaurants": 0, "inns": 1}
SIZE_BANDS = [
    {"name": "thorp", "lo": 1, "hi": 20, "civic": (), "min_inns": 0, "ceiling": 25, "wealth": "bare", "rare": "never", "tax": 0.5},
    {"name": "hamlet", "lo": 21, "hi": 100, "civic": _CIVIC[:1], "min_inns": 0, "ceiling": 75, "wealth": "poor", "rare": "never", "tax": 0.6},
    {"name": "village", "lo": 101, "hi": 1000, "civic": _CIVIC[:4], "min_inns": 0, "ceiling": 250, "wealth": "modest", "rare": "1 in 6", "tax": 0.8},
    {"name": "small town", "lo": 1001, "hi": 2500, "civic": _CIVIC, "min_inns": 2, "ceiling": 800, "wealth": "steady", "rare": "1 in 4", "tax": 1.0},
    {"name": "large town", "lo": 2501, "hi": 6000, "civic": _CIVIC, "min_inns": 2, "ceiling": 2000, "wealth": "comfortable", "rare": "1 in 3", "tax": 1.1},
    {"name": "small city", "lo": 6001, "hi": 12000, "civic": _CIVIC, "min_inns": 2, "ceiling": 6000, "wealth": "prosperous", "rare": "1 in 2", "tax": 1.25},
    {"name": "large city", "lo": 12001, "hi": 25000, "civic": _CIVIC, "min_inns": 2, "ceiling": 15000, "wealth": "rich", "rare": "2 in 3", "tax": 1.5},
    {"name": "metropolis", "lo": 25001, "hi": 10 ** 9, "civic": _CIVIC, "min_inns": 2, "ceiling": 50000, "wealth": "opulent", "rare": "5 in 6", "tax": 2.0},
]
for _b in SIZE_BANDS:
    _b["venue_floor"] = _VENUE_FLOOR
SETTLE_BANDS = [(b["name"], b["lo"], b["hi"]) for b in SIZE_BANDS]


def size_band(name=None, population=None):
    """A band from SIZE_BANDS by name or by population; die on neither or no match."""
    for b in SIZE_BANDS:
        if (name is not None and b["name"] == name) or (name is None and population is not None
                                                          and b["lo"] <= population <= b["hi"]):
            return b
    die(f"no size band for {name or population!r}; use " + ", ".join(b["name"] for b in SIZE_BANDS))
SETTLE_FUNCTIONS = {"trade hub": ("lodging", "stables", "smith"), "port": ("docks", "lodging", "chandler"),
                    "mining": ("smith", "assayer", "provisioner"), "farming": ("mill", "market"),
                    "religious": ("temple", "lodging"), "military": ("barracks", "smith", "armory")}


def cmd_settlement(a):
    if a.law:
        return settlement_law(a)
    if not a.card:
        die("settlement CARD, or --law")
    c = json.loads(Path(a.card).read_text(encoding="utf-8"))
    if a.purchase_limit:
        settlement_purchase(c, a.purchase_base)
    names = [b[0] for b in SETTLE_BANDS]
    size, pop = c.get("size"), c.get("population")
    errs, warns = [], []
    if size not in names:
        die(f"size {size!r}, use " + ", ".join(names))
    i = names.index(size)
    _, lo, hi = SETTLE_BANDS[i]
    if not isinstance(pop, int) or not lo <= pop <= hi:
        errs.append(f"population {pop!r} does not fit {size} ({lo} to {hi})")
    civic = {x.lower() for x in c.get("civic", [])}
    band = SIZE_BANDS[i]
    need = list(band["civic"])
    if band["min_inns"] and c.get("inns", 0) < band["min_inns"]:
        errs.append(f"{size}: {c.get('inns', 0)} inns, a town or bigger wants {band['min_inns']}+")
    for k in need:
        if k not in civic:
            errs.append(f"{size}: no {k} in civic")
    biz = {x.lower() for x in c.get("businesses", [])}
    fns = c.get("function") or []
    for fn in [fns] if isinstance(fns, str) else fns:
        if fn not in SETTLE_FUNCTIONS:
            warns.append(f"function {fn!r} has no kit; known: " + ", ".join(SETTLE_FUNCTIONS))
            continue
        for b in SETTLE_FUNCTIONS[fn]:
            if b not in biz:
                errs.append(f"function {fn}: no {b} among businesses")
    warns += settlement_extras(c, i)
    if a.farmland is not None and isinstance(pop, int):
        fed = a.farmland * a.per_acre + c.get("food_imports", 0)
        print(f"farmland {a.farmland:g} acres x {a.per_acre:g} + imports {c.get('food_imports', 0)} feeds {fed:g}")
        if pop > fed:
            warns.append(f"population {pop} is more than farmland and imports feed ({fed:g}); "
                         "more acres, food_imports, or famine as a hook")
    if a.news:
        settlement_news(c, i, warns)
    if a.temples:
        settlement_temples(c, warns)
    if a.justice:
        settlement_justice(c, warns)
    report(errs, warns, f"{c.get('name', 'settlement')}: {size}, {pop}")


def settlement_extras(c, i):
    """Optional government, defence, commerce, lodgings and sights blocks; all checks are warnings."""
    w = []
    if i >= 3:
        for k in ("government", "defence", "commerce"):
            if not c.get(k):
                w.append(f"{c.get('size')}: no {k} block; a town or bigger wants who rules, who guards and what trades")
    d = c.get("defence")
    if isinstance(d, dict) and d.get("patrol") and not d.get("muster"):
        w.append("defence has a patrol but no muster: who answers when the patrol cannot cope")
    com = c.get("commerce")
    if isinstance(com, dict) and com.get("banned") and not com.get("black_market"):
        w.append("commerce bans goods but has no black_market: banned goods still find a seller; say where")
    lod = c.get("lodgings") or []
    if len(lod) >= 2 and len({str(x.get("price")) for x in lod}) == 1:
        w.append(f"{len(lod)} lodgings all at one price; vary them so the choice says something")
    if lod and not any(x.get("hook") for x in lod):
        w.append("no lodging carries a hook; give one a reason to stay there")
    for x in c.get("sights") or []:
        if not x.get("npc") and not x.get("hook"):
            w.append(f"sight {x.get('name', '?')}: no npc and no hook; scenery the players will walk past")
    return w


# Our own favor odds: base percent by relation, minus a risk penalty; the debt size by risk.
FAVOR_BASE = {"acquaintance": 30, "business": 50, "friend": 75}
FAVOR_RISK = {"low": (0, ("minor",)), "moderate": (15, ("minor", "moderate")), "high": (30, ("moderate", "major"))}


def cmd_favor(a):
    import random
    rng = random.Random(a.seed)
    pen, sizes = FAVOR_RISK[a.risk]
    chance = FAVOR_BASE[a.relation] - pen
    roll = rng.randint(1, 100)
    if roll > chance:
        print(f"d100 {roll} vs {chance}: refused")
    else:
        print(f"d100 {roll} vs {chance}: granted, a {rng.choice(sizes)} favor; you owe one back")


# ---------- 0.14.0 ----------

XP_OUTCOMES = ("killed", "surrendered", "routed", "persuaded")
XP_HOWS = ("kill", "sneak", "trick", "parley")
STORY_CAP = 10  # our default: a story award above 1/10 of any PC's xp_to_next is too big


def cmd_xp(a):
    """XP JSON {party: [{name, level, xp_to_next, alive}], foes: [{name, xp, faced, overmatched, outcome, group}], story}."""
    d = json.loads(Path(a.file).read_text(encoding="utf-8"))
    party, foes = d.get("party", []), d.get("foes", [])
    if not party:
        die("xp needs party")
    errs, seen, total = [], set(), 0
    hows, done = {}, set()
    for f in foes:
        n = f.get("name", "?")
        if a.award_once:
            key = f.get("encounter", n)
            if key in done:
                print(f"{n}: encounter {key} already awarded, 0 XP")
                continue
            done.add(key)
            how = str(f.get("how", "kill")).lower()
            if how not in XP_HOWS:
                errs.append(f"{n}: how {how}, use " + ", ".join(XP_HOWS))
                continue
            hows[how] = hows.get(how, 0) + 1
        out = str(f.get("outcome", "")).lower()
        if out not in XP_OUTCOMES:
            errs.append(f"{n}: outcome {out or 'missing'}, use " + ", ".join(XP_OUTCOMES))
            continue
        if not f.get("faced", True):
            print(f"{n}: not faced, 0 XP")
            continue
        if f.get("overmatched"):
            print(f"{n}: overmatched (no real risk), 0 XP")
            continue
        g = f.get("group")
        if out == "routed" and g is not None:
            if g in seen:
                print(f"{n}: routed group {g} already counted")
                continue
            seen.add(g)
        total += int(f.get("xp", 0))
    story = int(d.get("story", 0))
    if hows:
        print("overcome by: " + ", ".join(f"{k} {v}" for k, v in sorted(hows.items())))
    if a.per_rescue:
        res = int(d.get("rescues", 0))
        print(f"rescues: {res} x {a.per_rescue} = {res * a.per_rescue} XP")
        total += res * a.per_rescue
    if story > total:
        errs.append(f"story award {story} is more than the foe XP {total}")
    for p in party:
        cap = int(p.get("xp_to_next", 0)) // STORY_CAP
        if story > cap:
            errs.append(f"story award {story} is over 1/{STORY_CAP} of {p.get('name', '?')}'s xp_to_next ({cap})")
    alive = [p["name"] for p in party if p.get("alive", True)]
    if not alive:
        errs.append("no survivors to split among")
    if errs:
        return report(errs, [], "")
    share, rest = divmod(total + story, len(alive))
    print(f"foe XP {total} + story {story} = {total + story}: {share} each to " + ", ".join(alive)
          + (f" ({rest} left over)" if rest else ""))
    report([], [], "xp award")


def cmd_morale(a):
    """2d10 against the rating plus modifiers; a roll over the modified rating breaks."""
    import random
    mod = 0
    for m in a.mod or []:
        k, _, v = m.partition("=")
        try:
            mod += int(v)
        except ValueError:
            die(f"--mod NAME=V, got {m}")
        print(f"{k}: {int(v):+d}")
    if a.recover is not None:
        return morale_recover(a)
    if a.leader_cumulative is not None:
        return morale_leader(a)
    if a.outnumbered is not None:
        return morale_outnumbered(a)
    if a.break_units is not None or a.dice == "2d6":
        if a.dice == "2d6" and a.rating is None:
            die("--dice 2d6 needs --rating (the morale score)")
        return morale_extra(a, mod)
    if a.rating is None:
        die("morale needs --rating (or --break UNITS)")
    target = a.rating + mod
    roll = a.roll
    if roll is None:
        rng = random.Random(a.seed)
        roll = rng.randint(1, 10) + rng.randint(1, 10)
    print(f"2d10 {roll} vs {target}: " + ("breaks (flee or surrender)" if roll > target else "holds"))


LEADER_ROUNDS = 10  # list at most this many rounds after the leader falls; our cap


def morale_leader(a):
    """After the leader falls the flee chance rises N% a round; print the odds they have fled by each round."""
    import random
    n = a.leader_cumulative
    if not 1 <= n <= 100:
        die("--leader-cumulative N wants 1 to 100 (percent added each round)")
    rng = random.Random(a.seed) if a.seed is not None else None
    stay, fled = 1.0, None
    for r in range(1, LEADER_ROUNDS + 1):
        p = min(100, n * r)
        stay *= 1 - p / 100
        line = f"round {r}: {p}% this round, {round((1 - stay) * 100)}% fled by now"
        if rng and fled is None:
            roll = rng.randint(1, 100)
            line += f", d100 {roll}" + (" flee" if roll <= p else " stay")
            if roll <= p:
                fled = r
        print(line)
        if p >= 100:
            break
    if rng:
        print(f"they flee in round {fled}" if fled else f"they stay through round {r}")


COIN_CAP = 5  # our default: more coins than this in one session is generous


def cmd_awards(a):
    """Session logs (oldest first): 'award: player | kind | ability | reason | xp', 'milestone: player', 'coins: player N'."""
    errs, warns, last, players = [], [], [], set()
    for path in a.logs:
        seen, ms, coins, procs = {}, set(), {}, {}
        for ln in Path(path).read_text(encoding="utf-8").splitlines():
            k, _, v = ln.strip().lstrip("-* ").partition(":")
            k = k.strip().lower()
            if k == "award":
                f = [x.strip() for x in v.split("|")] + [""] * 6
                pl, kind, ab, reason, xp, cancel = f[:6]
                players.add(pl)
                if kind.lower() == "penalty" and not cancel:
                    warns.append(f"{path}: penalty to {pl} with no cancelled_by (6th field: what the player can do to clear it)")
                if not reason:
                    errs.append(f"{path}: award to {pl} has no reason")
                if ab:
                    key = (pl, ab.lower())
                    seen[key] = seen.get(key, 0) + 1
                    if seen[key] == 2:
                        warns.append(f"{path}: {pl} got {ab} awarded twice this session; reward something new")
                print(" ".join(x for x in (f"{pl}:", kind or "award", ab, xp, f"({reason or 'no reason'})") if x))
            elif k in ("process", "end"):
                awards_v033(k, v, path, ln, procs, errs, warns)
            elif k == "milestone":
                pl = v.strip()
                players.add(pl)
                ms.add(pl)
            elif k == "coins":
                pl, _, n = v.strip().rpartition(" ")
                pl = pl.strip()
                players.add(pl)
                try:
                    coins[pl] = coins.get(pl, 0) + int(n)
                except ValueError:
                    errs.append(f"{path}: coins line wants 'player N': {ln.strip()}")
        if procs:
            print(f"{path}: process XP " + ", ".join(f"{k} {v}" for k, v in sorted(procs.items())))
        for pl, n in coins.items():
            if n > COIN_CAP:
                warns.append(f"{path}: {pl} got {n} coins in one session (over {COIN_CAP}, our default)")
        last.append(ms)
    if len(last) >= 3:
        recent = set().union(*last[-3:])
        for pl in sorted(players - recent):
            warns.append(f"{pl}: no milestone in the last 3 logs")
    report(errs, warns, f"{len(a.logs)} log(s), {len(players)} player(s)")


ROOM_KEYS = ("timer", "threat", "treat")  # the same tags prep's fight check reads


def cmd_rooms(a):
    """Rooms JSON {rooms: [{name, timer, threat, treat, stake, wonder, enemies, difficulty, damage, disruption, duration}]}."""
    if a.force:
        return rooms_force(a)
    rooms = load_list(a.file, "rooms")
    if a.showcase:
        return rooms_showcase(rooms)
    if a.readaloud:
        return rooms_readaloud(rooms)
    if a.surrender:
        return rooms_surrender(rooms)
    if a.eras:
        return rooms_eras(a, rooms)
    if a.skip:
        return rooms_skip(a, rooms)
    if a.rally:
        return rooms_rally(a, rooms)
    errs, warns = [], []
    if not 2 <= len(rooms) <= 4:
        warns.append(f"{len(rooms)} rooms; 2 to 4 keeps a session moving (our default)")
    streak = 0
    for r in rooms:
        n = r.get("name", "?")
        miss = [k for k in ROOM_KEYS if not r.get(k)]
        if miss:
            errs.append(f"{n}: no " + ", ".join(miss))
        for k in ("stake", "wonder"):
            if not r.get(k):
                warns.append(f"{n}: no {k}")
        dials = {k: r.get(k, 1) for k in LEVERS}
        for k, v in dials.items():
            if not isinstance(v, int) or not 1 <= v <= 6:
                errs.append(f"{n}: {k} {v}, use 1 to 6")
        if str(r.get("difficulty", "")).lower() == "hard" and all(v == 1 for v in dials.values()):
            warns.append(f"{n}: hard with every dial at 1; turn up damage, disruption or duration")
        if r.get("objective") and len(r.get("paths") or []) < 2:
            warns.append(f"{n}: objective with {len(r.get('paths') or [])} paths; give 2+ ways to reach it")
        if r.get("roleplay") and not r.get("fallback"):
            warns.append(f"{n}: roleplay gate with no fallback; give a dice check for when the talk stalls")
        for roll in r.get("rolls") or []:
            if not roll.get("on_fail"):
                warns.append(f"{n}: roll {roll.get('skill', '?')} with no on_fail; a failed roll must still move the scene")
        streak = streak + 1 if r.get("enemies") else 0
        if streak == 3:
            warns.append(f"{n}: third room in a row with enemies; give one a breather")
    if a.keys:
        e2, w2 = lock_key_errors(rooms)
        errs += e2
        warns += w2
    if a.pieces:
        e2, w2 = piece_errors(rooms)
        errs += e2
        warns += w2
    e2, w2 = rooms_extras(a, rooms)
    errs += e2
    warns += w2
    rooms_v033(rooms, errs, warns)
    if a.shift:
        rooms_shift(rooms, warns)
    report(errs, warns, f"{len(rooms)} rooms")


def lock_needs(r):
    """A room's locks as sets of keys; a list item is one lock needing all its keys."""
    out = []
    for x in r.get("locks") or []:
        if isinstance(x, dict):
            x = x.get("requires") or [x.get("key")]
        out.append(set(x) if isinstance(x, list) else {x})
    if r.get("requires"):
        out.append(set(r["requires"]))
    return out


def lock_specs(r):
    """(keys needed, clue room) per lock; dict locks may give clue_in."""
    clues = [x.get("clue_in") if isinstance(x, dict) else None for x in r.get("locks") or []]
    if r.get("requires"):
        clues.append(r.get("clue_in"))
    return list(zip(lock_needs(r), clues))


def room_keys(r):
    return set(r.get("keys") or []).union(*[set(f.get("keys") or []) for f in r.get("foes") or []])


def grow_keys(by, start, given):
    """Every key the party can pick up from start, starting with these."""
    found, grew = set(given), True
    while grew:
        grew = False
        for rn in reach_rooms(by, start, found):
            new = room_keys(by[rn]) - found
            if new:
                found |= new
                grew = True
    return found


def entry_rooms(rooms):
    return [r.get("name", "?") for r in rooms if r.get("entry")] or [rooms[0].get("name", "?")]


def lock_name(need):
    return "+".join(sorted(need))


def reach_rooms(by, start, found):
    """Rooms open from start with these keys in hand."""
    seen, todo = set(), [start]
    while todo:
        rn = todo.pop()
        r = by.get(rn)
        if rn in seen or r is None or not all(n <= found for n in lock_needs(r)):
            continue
        seen.add(rn)
        todo += list(r.get("exits") or [])
    return seen


def lock_key_errors(rooms):
    """Rooms may give locks: [key or [keys all needed]] and keys: [..]; exits: [room names] give reachability
    from every room with entry: true (else the first room); foes: [{name, flee_to, keys}] are checked too."""
    errs, warns, locks, keys = [], [], {}, {}
    by = {r.get("name", "?"): r for r in rooms}
    for r in rooms:
        rn = r.get("name", "?")
        for need in lock_needs(r):
            for k in need:
                locks.setdefault(k, []).append(rn)
        for k in r.get("keys") or []:
            keys.setdefault(k, []).append(rn)
        for f in r.get("foes") or []:
            for k in f.get("keys") or []:
                keys.setdefault(k, []).append(rn)
    for k in sorted(set(locks) - set(keys)):
        errs.append(f"lock {k} ({', '.join(locks[k])}) has no key")
    for k in sorted(set(keys) - set(locks)):
        errs.append(f"key {k} ({', '.join(keys[k])}) opens no lock")
    for k in sorted(set(locks) & set(keys)):
        for rn in sorted(set(locks[k]) & set(keys[k])):
            errs.append(f"key {k} is in {rn}, the room it unlocks")
    events = {e for r in rooms for e in r.get("events") or []}
    for r in rooms:
        rn = r.get("name", "?")
        until = r.get("locked_until")
        if r.get("locked") and not lock_needs(r) and not until:
            warns.append(f"{rn}: locked with neither a key nor a locked_until event; say how it opens")
        if until and events and until not in events:
            warns.append(f"{rn}: locked until {until}, but no room raises that event")
    for r in rooms:
        for f in r.get("foes") or []:
            to = f.get("flee_to")
            if to and to not in by:
                errs.append(f"{r.get('name', '?')}: {f.get('name', 'foe')} flees to {to}, no such room")
            back = f.get("return_to")
            if back and back not in by:
                errs.append(f"{r.get('name', '?')}: {f.get('name', 'foe')} returns to {back}, no such room")
            elif back and not f.get("return_after"):
                warns.append(f"{r.get('name', '?')}: {f.get('name', 'foe')} returns to {back} with no return_after; say when")
            if f.get("fall") and not to:
                warns.append(f"{r.get('name', '?')}: {f.get('name', 'foe')} has fall damage but no flee_to")
    if not any("exits" in r for r in rooms):
        return errs, warns
    entries = entry_rooms(rooms)

    def reach(start, given):
        return grow_keys(by, start, given)

    for start in entries:
        found = reach(start, ())
        where = f" from {start}" if len(entries) > 1 else ""
        for k in sorted(set(keys) - found):
            if any(f"key {k} is in" in e for e in errs):
                continue
            own = [n for r in rooms for n in lock_needs(r) if k in n]
            if any(set(keys[k]) & reach_rooms(by, start, reach(start, n)) for n in own):
                errs.append(f"key {k} can only be reached through its own lock ({', '.join(lock_name(n) for n in own)}){where}")
            else:
                errs.append(f"key {k} is never reachable from {start}")
        for r in rooms:
            for need, clue in lock_specs(r):
                if not clue:
                    continue
                if clue not in by:
                    errs.append(f"{r.get('name', '?')}: lock {lock_name(need)} has its clue in {clue}, no such room")
                elif start == entries[0] and clue not in reach_rooms(by, start, grow_keys(by, start, ()) - need):
                    warns.append(f"{r.get('name', '?')}: the clue for lock {lock_name(need)} is in {clue}, not reachable before the lock")
        for r in rooms:
            rn = r.get("name", "?")
            held = set(r.get("keys") or [])
            for f in r.get("foes") or []:
                to, fk = f.get("flee_to"), set(f.get("keys") or [])
                if to not in by or to == rn:
                    continue
                if start == entries[0]:
                    shut = [lock_name(n) for n in lock_needs(by[to]) if not n <= held | fk]
                    if shut:
                        warns.append(f"{rn}: {f.get('name', 'foe')} flees to {to} behind lock {', '.join(shut)} with no key in {rn}")
                for k in sorted(fk & found):
                    if to not in reach_rooms(by, start, found - {k}):
                        warns.append(f"{rn}: {f.get('name', 'foe')} carries key {k} and flees past its lock to {to}; the key goes out of reach{where}")
    return errs, warns


def piece_errors(rooms):
    """Items {name, piece_of: PUZZLE} must lie in rooms reachable without passing the room with puzzle: PUZZLE."""
    errs, warns = [], []
    by = {r.get("name", "?"): r for r in rooms}
    puzzles = {r.get("puzzle"): r.get("name", "?") for r in rooms if r.get("puzzle")}
    pieces = [(it.get("name", "item"), it.get("piece_of"), r.get("name", "?"))
              for r in rooms for it in r.get("items") or [] if isinstance(it, dict) and it.get("piece_of")]
    for pz, pr in puzzles.items():
        if not any(p == pz for _, p, _ in pieces):
            warns.append(f"puzzle {pz} ({pr}) has no pieces")
    start = entry_rooms(rooms)[0]
    for name, pz, rn in pieces:
        if pz not in puzzles:
            errs.append(f"{rn}: {name} is a piece of {pz}, no room has that puzzle")
            continue
        cut = dict(by)
        cut[puzzles[pz]] = dict(by[puzzles[pz]], exits=[])
        if rn not in reach_rooms(cut, start, grow_keys(cut, start, ())):
            errs.append(f"{rn}: {name} (piece of {pz}) lies past the puzzle room {puzzles[pz]}; move it before the gate")
    return errs, warns


def cmd_objective(a):
    """Boss gates over a rooms JSON: --gate FLAG:N needs N rooms with flags: [FLAG]; --kill-list a,b,c any order."""
    if a.fallback:
        return objective_fallback(a)
    rooms = load_list(a.file, "rooms")
    by = {r.get("name", "?"): r for r in rooms}
    start = entry_rooms(rooms)[0]
    open_rooms = reach_rooms(by, start, grow_keys(by, start, ())) if any("exits" in r for r in rooms) else set(by)
    errs, warns, done = [], [], []
    if not a.gate and not a.kill_list and not a.hold_rounds:
        die("give --gate FLAG:N, --kill-list a,b,c and/or --hold-rounds N")
    if a.hold_rounds:
        if a.hold_rounds < 1:
            die("--hold-rounds must be 1 or more")
        done.append(f"hold for {a.hold_rounds} rounds" + ("; the hold counts even if the party falls in the last round"
                                                         if a.wipe_counts else "; a wipe before the end fails it"))
        if not any(r.get("anchor") or r.get("rite") for r in rooms):
            warns.append("no room has an anchor or rite; a hold with no way to end the threat early drags")
    for g in a.gate or []:
        flag, _, n = g.rpartition(":")
        if not flag or not n.isdigit():
            die(f"bad gate {g!r} (use FLAG:N)")
        where = [r.get("name", "?") for r in rooms if flag in (r.get("flags") or [])]
        if len(where) < int(n):
            errs.append(f"gate {flag}: needs {n}, only {len(where)} room(s) set it")
        for rn in where:
            if rn not in open_rooms:
                warns.append(f"gate {flag}: {rn} sets it but is unreachable from {start}")
        done.append(f"boss appears after {n} {flag} of {len(where)}")
    if a.kill_list:
        names = [x.strip() for x in a.kill_list.split(",") if x.strip()]
        home = {f.get("name"): r.get("name", "?") for r in rooms for f in r.get("foes") or []}
        for x in names:
            if x not in home:
                errs.append(f"kill list: {x} is in no room's foes")
            elif home[x] not in open_rooms:
                warns.append(f"kill list: {x} is in {home[x]}, unreachable from {start}")
        done.append(f"any-order kill list of {len(names)}; reveal on the last kill")
    report(errs, warns, "; ".join(done))


# D&D 5e 2024 (SRD 5.2.1, CC-BY-4.0, attribution above): XP total needed for levels 1 to 20.
LEVEL_XP_5E = (0, 300, 900, 2700, 6500, 14000, 23000, 34000, 48000, 64000, 85000, 100000, 120000, 140000,
               165000, 195000, 225000, 265000, 305000, 355000)


def cmd_xp_gap(a):
    """Does an adventure's total XP award carry each PC to the next level? Award split evenly unless --each."""
    if not 1 <= a.level <= 20:
        die("level 1 to 20")
    if a.level == 20:
        print("level 20 is the cap; XP no longer levels")
        return
    share = a.award if a.each else a.award // max(1, a.party)
    start = [int(x) for x in a.xp.split(",")] if a.xp else [LEVEL_XP_5E[a.level - 1]] * a.party
    short = 0
    for i, have in enumerate(start, 1):
        need = LEVEL_XP_5E[a.level] - have
        if need <= 0:
            print(f"PC {i}: already at level {a.level + 1} XP")
        elif share >= need:
            print(f"PC {i}: levels with {share - need} XP to spare")
        else:
            short += 1
            print(f"PC {i}: {need - share} XP short of level {a.level + 1} ({share} of {need})")
    if short:
        print(f"warn: {short} PC(s) end below level {a.level + 1}; add {a.award} more or plan a milestone")
    else:
        print(f"ok: every PC reaches level {a.level + 1}")


def cmd_session_end(a):
    """Roll the rounds left (rerolling dropped values) and list the final turns in seat order."""
    import random
    rng = random.Random(a.seed)
    drop = set(a.drop or [])
    if set(range(1, a.die + 1)) <= drop:
        die("every face is dropped")
    while True:
        r = rng.randint(1, a.die)
        if r not in drop:
            break
    players = [p.strip() for p in a.players.split(",") if p.strip()]
    print(f"d{a.die} {r}: {r} round(s) left")
    print("final turns: " + ", ".join(players))


ADD_FIRST = ("brute", "soldier")
CUT_FIRST = ("controller", "skirmisher")


def cmd_resize(a):
    """Resize an encounter to a new party size: one foe per PC of difference."""
    foes = [(f.partition(":")[0], f.partition(":")[2].lower()) for f in a.foe]

    def xp(fs, party):
        tot = sum(foe_xp(a.system, lv, a.level)[0] or 0 for lv, _ in fs)
        b = dnd_budgets(party, a.level) if a.system == "5e" else pf_budgets(party)
        return tot, band_for(tot, b)

    before = xp(foes, a.party)
    new = list(foes)
    diff = a.to - a.party
    if diff < 0:
        if len(foes) == 1 and foes[0][1] == "solo":
            die("a lone solo cannot lose a foe; lower its level instead")
        for _ in range(-diff):
            if len(new) <= 1:
                print("one foe left; lower its level instead")
                break
            idx = next((i for i, f in enumerate(new) if f[1] in CUT_FIRST), len(new) - 1)
            print(f"cut: level {new[idx][0]} {new[idx][1] or 'foe'}")
            new.pop(idx)
    else:
        lv = sorted(foes, key=lambda f: float(eval_cr(f[0])))[len(foes) // 2][0]
        for i in range(diff):
            role = ADD_FIRST[i % 2]
            print(f"add: level {lv} {role}")
            new.append((lv, role))
    after = xp(new, a.to)
    print(f"before: {a.party} PCs, {before[0]} XP, {before[1]}")
    print(f"after: {a.to} PCs, {after[0]} XP, {after[1]}")


def eval_cr(x):
    n, _, d = x.partition("/")
    try:
        return float(n) / float(d) if d else float(n)
    except ValueError:
        die(f"foe level must be a number: {x}")


def cmd_target(a):
    """Target JSON {pcs: [{name, marked, threat, reach}]}: marked first, then (--smart) threat, then reach, then a roll."""
    import random
    pcs = load_list(a.file, "pcs")
    rng = random.Random(a.seed)
    marked = [p for p in pcs if p.get("marked")]
    pick, why = (marked, "marked it") if marked else (pcs, "")
    if not marked and a.smart:
        top = max(int(p.get("threat", 0)) for p in pick)
        pick = [p for p in pick if int(p.get("threat", 0)) == top]
        why = "clearest threat"
    if len(pick) > 1:
        near = min(int(p.get("reach", 0)) for p in pick)
        pick = [p for p in pick if int(p.get("reach", 0)) == near]
        why = "easiest to reach"
    if len(pick) > 1:
        t = rng.choice(pick)
        print(f"target: {t['name']} (tie among {', '.join(p['name'] for p in pick)}, rolled)")
    else:
        print(f"target: {pick[0]['name']} ({why})")


PLAYTEST_DEBRIEF = ("fun", "trouble", "improvements")


def cmd_playtest(a):
    """Blind playtest JSON {new_group, questions: [{text, answered, section}], debrief: {fun, trouble, improvements}, player_counts}."""
    d = json.loads(Path(a.file).read_text(encoding="utf-8"))
    errs = []
    if not d.get("new_group"):
        errs.append("not a new group; a blind test needs players who never saw the game")
    for q in d.get("questions", []):
        t = q.get("text", "?")
        if q.get("answered"):
            errs.append(f"observer answered a question: {t}")
        if not q.get("section"):
            errs.append(f"question with no rule section: {t}")
    for k in PLAYTEST_DEBRIEF:
        if not d.get("debrief", {}).get(k):
            errs.append(f"debrief has no {k}")
    if not d.get("player_counts"):
        errs.append("no player_counts")
    report(errs, [], f"{len(d.get('questions', []))} question(s) logged")



# 0.15.0: wilderness rhythm, mass battles, army logistics, herbalism. Every number is ours or the user's file.
def parse_dice(expr):
    """'2d10', 'd100', '3d6+2', '4' -> (count, faces, plus)."""
    s = str(expr).strip().lower().replace(" ", "")
    try:
        if "d" not in s:
            return 0, 0, int(s)
        n, _, rest = s.partition("d")
        plus = 0
        for sign in "+-":
            if sign in rest:
                rest, _, k = rest.partition(sign)
                plus = int(k) * (1 if sign == "+" else -1)
        n, f = int(n or 1), int(rest)
        if n < 1 or f < 2:
            raise ValueError
        return n, f, plus
    except ValueError:
        die(f"bad dice {expr!r}; use NdM, NdM+K or a number")


def dice_dist(expr):
    """Exact distribution {total: probability} of a dice expression."""
    n, f, plus = parse_dice(expr)
    dist = {0: 1.0}
    for _ in range(n):
        nxt = {}
        for t, p in dist.items():
            for k in range(1, f + 1):
                nxt[t + k] = nxt.get(t + k, 0) + p / f
        dist = nxt
    return {t + plus: p for t, p in dist.items()}


def roll_expr(expr, rng):
    n, f, plus = parse_dice(expr)
    return sum(rng.randint(1, f) for _ in range(n)) + plus


def parse_odds(s):
    """'1/6', '0.2' or '20%' -> a probability."""
    s = str(s).strip()
    try:
        if "/" in s:
            x, y = s.split("/")
            p = int(x) / int(y)
        elif s.endswith("%"):
            p = float(s[:-1]) / 100
        else:
            p = float(s)
    except (ValueError, ZeroDivisionError):
        die(f"bad odds {s!r}; use 1/6, 0.2 or 20%")
    if not 0 <= p <= 1:
        die(f"odds {s} outside 0 to 1")
    return p


def load_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        die(f"{path}: {e}")


DAY_SLOTS = ("morning", "midday", "afternoon", "evening")


def travel_watches(a):
    """A day roll with a time slot, one check per night watch (a cold camp adds odds), weather every few hours."""
    import random
    rng = random.Random(a.seed)
    day_p, watch_p = parse_odds(a.day_odds), parse_odds(a.watch_odds)
    if a.no_fire:
        watch_p = min(1.0, watch_p + parse_odds(a.no_fire_odds))
    any_night = 1 - (1 - watch_p) ** a.watches
    print(f"day: {day_p:.0%} event chance; night: {a.watches} watch(es) at {watch_p:.0%} each"
          + (" (no fire)" if a.no_fire else "") + f"; at least one night event {any_night:.1%}")
    if a.no_fire:
        base = 1 - (1 - parse_odds(a.watch_odds)) ** a.watches
        print(f"a fire would make it {base:.1%}; the cold camp hides you less well, the fire shows you from afar")
    print(f"weather checks: every {a.weather_every:g} hours, {math.ceil(24 / a.weather_every)} a day")
    if a.seed is not None:
        if rng.random() < day_p:
            print(f"day roll: event in the {rng.choice(DAY_SLOTS)}")
        else:
            print("day roll: quiet")
        for w in range(1, a.watches + 1):
            print(f"watch {w}: " + ("event" if rng.random() < watch_p else "quiet"))


def cmd_weather(a):
    """Weather states from a JSON file: change chance per check, effect flags, encounters implausible in a state."""
    import random
    if a.days:
        return weather_days(a)
    if not a.file:
        die("weather needs a file (or --days N)")
    d = load_json(a.file)
    states = d.get("states") or {}
    if not states:
        die("weather file needs states: {name: {change, next, effects}}")
    cur = a.start or d.get("start") or next(iter(states))
    if cur not in states:
        die(f"start state {cur!r} not in states")
    errs = [f"state {k}: next names unknown {n}" for k, v in states.items() for n in v.get("next", []) if n not in states]
    if errs:
        report(errs, [], "")
    rng = random.Random(a.seed)
    hours = 0
    while hours < a.hours:
        st = states[cur]
        eff = st.get("effects") or []
        print(f"hour {hours:g}: {cur}" + (f" ({', '.join(eff)})" if eff else ""))
        hours += a.every
        if hours < a.hours and st.get("next") and rng.random() < float(st.get("change", 0)):
            cur = rng.choice(st["next"])
    for e in d.get("encounters", []):
        if cur in (e.get("implausible_in") or []):
            print(f"reroll: {e.get('name')} makes no sense in {cur}")


def table_check(a):
    """Coverage of a roll table against a dice expression: gaps, overlaps, and each row's chance."""
    if not a.dice or len(a.tables) != 1:
        die("table check FILE.csv --dice 2d10 (or d100, 3d6...)")
    with open(a.tables[0], encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    dist = dice_dist(a.dice)
    seen, errs = {}, []
    for r in rows:
        try:
            lo, hi = roll_range(r)
        except (KeyError, ValueError, AttributeError):
            die(f"bad roll {r.get('roll')!r} (use 3 or 1-4)")
        for v in range(lo, hi + 1):
            if v in seen:
                errs.append(f"{v} is in rows {seen[v]} and {r['roll']}")
            seen.setdefault(v, r["roll"])
        outside = [v for v in range(lo, hi + 1) if v not in dist]
        if outside:
            errs.append(f"row {r['roll']}: {a.dice} cannot roll {outside[:5]}")
        p = sum(dist.get(v, 0) for v in range(lo, hi + 1))
        name = r.get("result") or r.get("kind") or r.get("name") or ""
        print(f"{r['roll']:>7} {p:6.1%} {name}")
    gaps = sorted(v for v in dist if v not in seen)
    if gaps:
        errs.append(f"{a.dice} can roll {gaps[:10]} with no row")
    report(errs, [], f"{len(rows)} rows cover {a.dice}")


def table_lint(a):
    """Encounter entries (JSON list) each need a hook, a truth, a skill-check follow-up and a morale rule."""
    if len(a.tables) != 1:
        die("table lint FILE.json")
    d = load_json(a.tables[0])
    ents = d.get("encounters", []) if isinstance(d, dict) else d
    errs = []
    for i, e in enumerate(ents, 1):
        miss = [k for k in ("hook", "truth", "check", "morale") if not e.get(k)]
        if miss:
            errs.append(f"{e.get('name', 'entry %d' % i)}: no {', '.join(miss)}")
    report(errs, [], f"{len(ents)} encounter entries")


def count_foes(a):
    """--count-foe DICExLVL: (spec, min, mean, max) XP of a dice-range foe count."""
    rows = []
    for spec in a.count_foe or []:
        expr, _, lvl = spec.partition("x")
        if not lvl:
            die(f"--count-foe DICExLEVEL, got {spec}")
        xp, note = foe_xp(a.system, lvl, a.level)
        if xp is None:
            die(f"--count-foe {spec}: {note}")
        dist = dice_dist(expr)
        mean = sum(k * p for k, p in dist.items())
        rows.append((spec, min(dist) * xp, mean * xp, max(dist) * xp))
    return rows


def cmd_unit(a):
    """A troop type as a unit rating: HP in blocks, one damage per hit; flags foes that hit only on a 20. Or hero scale."""
    if a.hero is not None:
        if a.scale < 1:
            die("--scale at least 1")
        dmg = a.hero // a.scale
        print(f"hero at unit scale: {a.hero} damage / {a.scale} = {dmg} to a unit per hit"
              + (" (too small to wound a unit; count it as 1 on a hit)" if dmg == 0 else ""))
        print(f"attack sequences a round: {a.sequences} (give the hero more swings, not more damage)")
        return
    if a.hp is None or a.block < 1:
        die("unit needs --hp (and --block at least 1), or --hero")
    pts = max(1, math.ceil(a.hp / a.block))
    print(f"unit: {pts} point(s) of HP ({a.hp:g} HP / {a.block}), {a.attacks} attack(s), AC {a.ac}, morale {a.morale}; each hit does 1")
    warns = []
    if a.enemy_hit is not None:
        need = a.ac - a.enemy_hit
        if need >= 20:
            warns.append(f"enemy at {a.enemy_hit:+d} needs {need} on the d20: hits only on a natural 20")
        else:
            print(f"enemy at {a.enemy_hit:+d} hits on {max(2, need)}+ ({(21 - max(2, need)) / 20:.0%})")
    report([], warns, f"rating {pts * max(1, a.attacks)} (points x attacks)")


def cmd_command(a):
    """Divisions' activation cost against each commander's leadership, and division count against the general's cap."""
    d = load_json(a.file)
    errs, warns = [], []
    divs = d.get("divisions", [])
    cap = d.get("general", {}).get("cap")
    if cap is not None and len(divs) > cap:
        errs.append(f"{len(divs)} divisions, the general can lead {cap}")
    for dv in divs:
        cost = 0
        for u in dv.get("units", []):
            c = 1 + bool(u.get("out_of_radius")) + bool(u.get("disordered")) - bool(u.get("lieutenant"))
            cost += max(1, c)
        lead = dv.get("leadership", 0)
        who = dv.get("commander", "?")
        print(f"{who}: {len(dv.get('units', []))} unit(s) cost {cost} of {lead}")
        if cost > lead:
            errs.append(f"{who} needs {cost} to activate all, has {lead}")
        elif cost == lead:
            warns.append(f"{who} has no spare points")
    report(errs, warns, f"{len(divs)} division(s)")


BATTLE_EVEN, BATTLE_LOPSIDED = 1.25, 2.0  # our bands for the strength ratio


def battle_strength(a):
    """Strength per side: sum of each unit's hp x attacks x hit chance against the other side's mean AC
    (staying power times output). Our own score, no book numbers."""
    sides = load_json(a.plan).get("sides") or []
    if len(sides) != 2:
        die("--strength wants sides: [two armies of units]")
    score = []
    for i in (0, 1):
        foe = sides[1 - i].get("units") or []
        ac = sum(u.get("ac", 10) for u in foe) / max(1, len(foe))
        t = 0.0
        for u in sides[i].get("units") or []:
            need = max(2, min(20, math.ceil(ac - u.get("to_hit", 0))))
            t += u.get("hp", 1) * u.get("attacks", 1) * (21 - need) / 20
        score.append(t)
    names = [s.get("name", "AB"[i]) for i, s in enumerate(sides)]
    for n, t in zip(names, score):
        print(f"{n}: strength {t:.1f}")
    lo, hi = sorted(score)
    ratio = hi / lo if lo else float("inf")
    strong = names[score.index(hi)]
    warns = []
    if ratio >= BATTLE_LOPSIDED:
        warns.append(f"{strong} is {ratio:.1f}x stronger; a foregone battle unless the PCs' fights or terrain change it")
    elif ratio > BATTLE_EVEN:
        print(f"{strong} has the edge ({ratio:.2f}x)")
    report([], warns, f"ratio {ratio:.2f}" + (" (even)" if ratio <= BATTLE_EVEN else ""))


def battle_resolve(a):
    """Expected hits each round per side, run until one side loses a third of its units, then pursuit throws."""
    import random
    d = load_json(a.plan)
    sides = d.get("sides") or []
    if len(sides) != 2:
        die("--resolve wants sides: [two armies of units]")
    hp = [[u.get("hp", 1) for u in s["units"]] for s in sides]
    start = [len(s["units"]) for s in sides]
    brk = [math.ceil(n / 3) for n in start]
    carry = [0.0, 0.0]
    broken = [False, False]
    for rnd in range(1, a.rounds + 1):
        hits = []
        for i in (0, 1):
            alive_foe = [u for u, h in zip(sides[1 - i]["units"], hp[1 - i]) if h > 0]
            ac = sum(u.get("ac", 10) for u in alive_foe) / max(1, len(alive_foe))
            e = 0.0
            for u, h in zip(sides[i]["units"], hp[i]):
                if h > 0:
                    need = max(2, min(20, math.ceil(ac - u.get("to_hit", 0))))
                    e += u.get("attacks", 1) * (21 - need) / 20
            hits.append(e)
        for i in (0, 1):
            carry[1 - i] += hits[i]
            while carry[1 - i] >= 1 and any(h > 0 for h in hp[1 - i]):
                j = next(k for k, h in enumerate(hp[1 - i]) if h > 0)
                hp[1 - i][j] -= 1
                carry[1 - i] -= 1
        lost = [sum(h <= 0 for h in hp[i]) for i in (0, 1)]
        print(f"round {rnd}: {sides[0].get('name', 'A')} {hits[0]:.1f} hits, {sides[1].get('name', 'B')} {hits[1]:.1f} hits;"
              f" lost {lost[0]}/{start[0]} and {lost[1]}/{start[1]}")
        broken = [lost[i] >= brk[i] for i in (0, 1)]
        if any(broken):
            break
    if not any(broken):
        print(f"no side broke in {a.rounds} rounds")
        return
    if all(broken):
        print("both sides reach their break point: a mutual withdrawal")
        return
    loser = broken.index(True)
    win = 1 - loser
    print(f"{sides[loser].get('name', 'side')} breaks (lost {lost[loser]} of {start[loser]}, break point {brk[loser]})")
    rng = random.Random(a.seed)
    for u, h in zip(sides[win]["units"], hp[win]):
        if h > 0 and u.get("pursue", True):
            print(f"pursuit: {u.get('name', 'unit')} throws 2d6 {rng.randint(1, 6) + rng.randint(1, 6)}")


def parse_bands(spec):
    """'rout<=4,fall back<=7,hold' -> [(name, max or None)]."""
    out = []
    for part in spec.split(","):
        name, _, mx = part.partition("<=")
        try:
            out.append((name.strip(), int(mx) if mx.strip() else None))
        except ValueError:
            die(f"--bands: bad part {part!r}")
    if out[-1][1] is not None:
        die("--bands: the last band takes no <= (it is everything above)")
    return out


def morale_extra(a, mod):
    """--break N: the army break point. --dice 2d6: odds of each band for 2d6 + rating + mods."""
    if a.break_units is not None:
        print(f"break point: the army breaks after losing {math.ceil(a.break_units / 3)} of {a.break_units} units (a third)")
    if a.dice == "2d6":
        dist = dice_dist("2d6")
        prev = -999
        for name, mx in parse_bands(a.bands):
            top = mx if mx is not None else 999
            p = sum(q for t, q in dist.items() if prev < t + a.rating + mod <= top)
            print(f"{name}: {p:.1%}")
            prev = top


MARCH_REST = 6  # our default: days marched before a rest day is owed


def cmd_march(a):
    """Tactical speed to daily and weekly miles, with terrain and road, rest debt and forced-march fatigue."""
    daily = a.speed / a.per_mile * a.terrain_mult * (a.road_mult if a.road else 1) * (1.5 if a.forced else 1)
    print(f"{daily:.1f} miles a day, {daily * MARCH_REST:.0f} a week (one rest day)")
    warns = []
    debt = max(0, a.days_marched - MARCH_REST)
    if debt:
        warns.append(f"{debt} rest day(s) owed after {a.days_marched} days without one: -{debt} to fighting until rested")
    if a.forced:
        warns.append("forced march: -1 fatigue per forced day; each rest day clears one")
    report([], warns, f"speed {a.speed:g}")


def supply_cost(d):
    mult = d.get("multipliers", {})
    base = d.get("base_value", 1)
    total, errs = 0.0, []
    for u in d.get("units", []):
        c = d.get("costs", {}).get(u.get("type"))
        if c is None:
            errs.append(f"no cost for unit type {u.get('type')}")
            continue
        m = (mult.get("mounted", 1) if u.get("mounted") else 1) * (mult.get("meat", 1) if u.get("meat") else 1)
        total += c * m * base * u.get("count", 1)
    return total, errs


def cmd_supply(a):
    """Weekly supply cost, weighted supply line length against a cap, or foraging (levy or loot)."""
    d = load_json(a.file)
    if a.forage:
        f = d.get("forage") or die("--forage needs a forage block: families, levy_yield, loot_yield, loot_loss")
        fam = f.get("families", 0)
        if a.forage == "levy":
            print(f"levy: {fam * f.get('levy_yield', 0):g} from {fam} families, none lost")
        else:
            lost = math.ceil(fam * f.get("loot_loss", 0))
            print(f"loot: {fam * f.get('loot_yield', 0):g} from {fam} families; {lost} families lost (dead or fled)")
            print("warn: looted land yields less next season and turns the locals against you")
        return
    total, errs = supply_cost(d)
    warns = []
    print(f"weekly supply: {total:g}")
    line = d.get("line")
    if line is not None:
        length = sum(d.get("weights", {}).get(h, 1) for h in line)
        cap = d.get("line_cap")
        print(f"supply line: {len(line)} hexes, weighted {length:g}" + (f" of {cap}" if cap is not None else ""))
        if cap is not None and length > cap:
            warns.append(f"line {length:g} over the cap {cap}: out of supply")
    report(errs, warns, "supply")


def cmd_siege(a):
    """Structure points to a garrison capacity, the blockade, breaches from bombardment, and days to fall."""
    d = load_json(a.file)
    if a.phases:
        return siege_phases(d, a.seed)
    f, s = d.get("fortress", {}), d.get("siege", {})
    warns = []
    cap = f.get("structure", 0) // max(1, f.get("per_unit", 1))
    gar = f.get("garrison", 0)
    print(f"capacity {cap} unit(s), garrison {gar}")
    if gar > cap:
        warns.append(f"garrison {gar} over capacity {cap}")
    block = s.get("units", 0) + s.get("ships", 0) * s.get("ship_weight", 1) + (s.get("circumvallation_bonus", 0) if s.get("circumvallation") else 0)
    need = f.get("blockade_need", 0)
    print(f"blockade {block:g} of {need} needed")
    if block < need:
        warns.append("blockade too thin: the fortress can be resupplied")
    bomb = s.get("bombard_per_day", 0)
    if bomb and f.get("breach_at"):
        print(f"first breach after {math.ceil(f['breach_at'] / bomb)} day(s) of bombardment")
    net = s.get("advantage", 0) - f.get("advantage", 0)
    if net <= 0:
        print("no net advantage: the siege does not end by itself")
    else:
        days = math.ceil(d.get("base_days", 30) / net * f.get("site_mult", 1))
        print(f"falls in about {days} day(s) (net advantage {net:g}, site x{f.get('site_mult', 1)})")
    report([], warns, "siege")


def cmd_upkeep(a):
    """Weekly campaign tick: income minus supply and wages, treasury per week; fails a week that goes negative."""
    if a.tithe:
        return upkeep_tithe(a)
    if not a.file:
        die("upkeep FILE, or --tithe")
    d = load_json(a.file)
    cost, errs = supply_cost(d)
    cost += d.get("wages", 0)
    tre = d.get("treasury", 0)
    for wk in range(1, a.weeks + 1):
        tre += d.get("income", 0) - cost
        print(f"week {wk}: +{d.get('income', 0):g} -{cost:g} = {tre:g}")
        if tre < 0 and not errs:
            errs.append(f"treasury negative in week {wk}: cut units, forage or raise income")
    report(errs, [], f"{a.weeks} week(s)")


RARITY = ("common", "uncommon", "rare", "very rare", "legendary")


def forage_check(d):
    errs, warns = [], []
    for name, t in (d.get("terrains") or {}).items():
        miss = [k for k in range(2, 13) if str(k) not in t]
        if miss:
            errs.append(f"{name}: no rows {miss}")
            continue
        rar = {k: t[str(k)].get("rarity", "common") for k in range(2, 13)}
        bad = [k for k, v in rar.items() if v not in RARITY]
        if bad:
            errs.append(f"{name}: unknown rarity on {bad}; use {', '.join(RARITY)}")
            continue
        rk = {k: RARITY.index(v) for k, v in rar.items()}
        if any(rk[k] for k in (6, 7, 8)):
            warns.append(f"{name}: rows 6-8 should be common (or route to the common table)")
        if any(rk[k] > rk[k + 1] for k in range(7, 12)) or any(rk[k] > rk[k - 1] for k in range(3, 8)):
            errs.append(f"{name}: rarity should rise from 7 toward both 2 and 12")
    return errs, warns


def cmd_forage(a):
    """Roll a forage check, 1d4 finds, each a 2d6 row on the user's terrain table; or --check the table."""
    import random
    if not a.table:
        die("forage needs --table FILE.json (terrains: {name: {'2'..'12': {item, rarity, conditions}}}, common: [...])")
    d = load_json(a.table)
    if a.check:
        errs, warns = forage_check(d)
        return report(errs, warns, f"{len(d.get('terrains', {}))} terrain(s)")
    t = (d.get("terrains") or {}).get(a.terrain)
    if t is None:
        die(f"terrain {a.terrain!r} not in the table ({', '.join(d.get('terrains', {}))})")
    rng = random.Random(a.seed)
    r = rng.randint(1, 20)
    found = r + a.mod >= a.dc
    print(f"check d20 {r} {a.mod:+d} vs {a.dc}: " + ("found something" if found else "nothing"))
    if not found:
        return
    have = {c for c, on in (("night", a.night), ("rain", a.rain)) if on}
    for i in range(rng.randint(1, 4)):
        k = rng.randint(1, 6) + rng.randint(1, 6)
        row = t.get(str(k), {})
        item = row.get("item", "?")
        if 6 <= k <= 8 and d.get("common"):
            item = rng.choice(d["common"])
        conds = set(row.get("conditions", []))
        qty = 2 if "x2" in conds else 1
        need = conds - {"x2"} - have
        if need:
            print(f"find {i + 1}: 2d6 {k} {item} needs {', '.join(sorted(need))}; nothing")
            continue
        if k in (2, 12) and d.get("rare") and rng.randint(1, 6) == 6:
            item = rng.choice(d["rare"]) + " (rare swap)"
        print(f"find {i + 1}: 2d6 {k} {qty} x {item} ({row.get('rarity', 'common')})")
        if a.spoil:
            forage_spoil(rng, a.mod, i)


def cmd_craft(a):
    """One base, up to three modifiers (none with a catalyst); DC 10 plus their values; output save DC 8 + mod."""
    import random
    ing = load_json(a.recipes).get("ingredients", {})
    mods = [m.strip() for m in (a.mods or "").split(",") if m.strip()]
    if a.base not in ing:
        die(f"base {a.base!r} not in ingredients")
    errs = [f"unknown ingredient {m}" for m in mods if m not in ing]
    if ing[a.base].get("catalyst") and mods:
        errs.append("a catalyst base takes no modifiers")
    if len(mods) > 3:
        errs.append(f"{len(mods)} modifiers, 3 at most")
    if errs:
        report(errs, [], "")
    dc = 10 + ing[a.base].get("value", 0) + sum(ing[m].get("value", 0) for m in mods)
    r = a.roll if a.roll is not None else random.Random(a.seed).randint(1, 20)
    m = r + a.mod - dc
    print(f"DC {dc}; d20 {r} {a.mod:+d}: " + (f"pass by {m}" if m >= 0 else f"fail by {-m}") + f"; save DC {8 + a.mod}")


def cmd_identify(a):
    """Identify check: a tier per 5 of margin (per 10 when rare); a failure locks retries until something changes."""
    import random
    r = a.roll if a.roll is not None else random.Random(a.seed).randint(1, 20)
    m = r + a.mod - a.dc
    if m < 0:
        print(f"d20 {r} {a.mod:+d} vs {a.dc}: fail; no retry until a new clue, tool or a day's study")
        return
    step = 10 if a.rare else 5
    print(f"d20 {r} {a.mod:+d} vs {a.dc}: pass by {m}, tier {1 + m // step} (a tier per {step})")


def cmd_sell(a):
    """Find a buyer (check), days to the buyer (die), then d% plus modifier into the user's offer bands."""
    import random
    d = load_json(a.market)
    rng = random.Random(a.seed)
    key = a.rarity or ("ingredients" if a.ingredients else None)
    if not key:
        die("sell --rarity R or --ingredients K")
    dc = (d.get("search_dc") or {}).get(key)
    if dc is None:
        die(f"no search_dc for {key}")
    r = rng.randint(1, 20)
    if r + a.mod < dc:
        print(f"buyer search d20 {r} {a.mod:+d} vs {dc}: no buyer this time")
        return
    days = roll_expr(d.get("days_die", "1d4"), rng)
    pct = rng.randint(1, 100) + a.mod + (d.get("risky_bonus", 0) if a.risky else 0)
    bands = d.get("bands") or [{"max": 999, "offer": "?"}]
    band = next((b for b in bands if pct <= b["max"]), bands[-1])
    print(f"buyer in {days} day(s); d% {pct}: offer {band['offer']}" + (f" ({a.ingredients} ingredient lot)" if a.ingredients else ""))
    if a.risky:
        print(f"risky buyer: {d.get('risk', 'the deal may go bad')}")


VARIANT_CONTROL = ("control", "dot")
VARIANT_TELL = ("damage_type", "immunity")


def cmd_variant(a):
    """Monster variant cards: base, axis (what changed), keeps, tell, counter, role. One axis at a time reads best."""
    cards = load_list(a.file, "variants")
    errs, warns = [], []
    for v in cards:
        n = v.get("name") or "?"
        axis = v.get("axis") or []
        axis = [axis] if isinstance(axis, str) else axis
        if not v.get("base"):
            errs.append(f"{n}: no base creature")
        if not axis:
            errs.append(f"{n}: no axis (what the variant changes)")
        if any(x in VARIANT_CONTROL for x in axis) and not v.get("counter"):
            errs.append(f"{n}: adds control or damage over time with no counter the players can use")
        if any(x in VARIANT_TELL for x in axis) and not v.get("tell"):
            errs.append(f"{n}: changes damage type or immunity with no tell the players can see first")
        if len(axis) > 1:
            warns.append(f"{n}: {len(axis)} axes changed ({', '.join(axis)}); one reads as a twist, more as a new monster")
        for f in ("keeps", "role"):
            if not v.get(f):
                warns.append(f"{n}: no {f}")
    report(errs, warns, f"{len(cards)} variant(s)")


CR_LADDER = list(CR_XP)


def cr_value(cr):
    num, _, den = cr.partition("/")
    return int(num) / int(den) if den else float(cr)


def cmd_template(a):
    """Apply a template to a 5e CR: step along the ladder (0, 1/8, 1/4, 1/2, 1, 2...) or scale and round up."""
    if a.adjust:
        return template_pf2e(a)
    if a.cr is None:
        die("give --cr (5e) or --adjust elite|weak --level N (pf2e/sf2e)")
    cr = {"0.125": "1/8", "0.25": "1/4", "0.5": "1/2"}.get(a.cr, a.cr)
    if cr not in CR_XP:
        die(f"unknown challenge rating: {a.cr}")
    if (a.delta is None) == (a.scale is None):
        die("give --delta N or --scale X")
    i = CR_LADDER.index(cr)
    if a.delta is not None:
        j = i + a.delta
        if j < 0:
            print(f"CR {cr} {a.delta:+d} steps falls below 0; pick a smaller step")
            sys.exit(1)
        new = CR_LADDER[min(j, len(CR_LADDER) - 1)]
    else:
        want = cr_value(cr) * a.scale
        new = next((c for c in CR_LADDER if cr_value(c) >= want - 1e-9), CR_LADDER[-1])
    if len(a.template or []) > 1:
        print(f"warn: {len(a.template)} templates stacked ({', '.join(a.template)}); the math drifts, playtest it")
    print(f"CR {cr} ({CR_XP[cr]} XP) -> CR {new} ({CR_XP[new]} XP)")


def template_pf2e(a):
    """PF2e elite or weak: the creature counts one level up or down, two from the edge levels
    (Pathfinder Monster Core, ORC; the same shift serves sf2e)."""
    if a.level is None:
        die("--adjust needs --level N (the creature's level)")
    if a.adjust == "elite":
        new = a.level + (2 if a.level <= 0 else 1)
    else:
        new = a.level - (2 if a.level == 1 else 1)
    print(f"level {a.level} {a.adjust} -> counts as level {new} for XP")
    if a.party_level is not None:
        for lv in (a.level, new):
            xp, note = foe_xp("pf2e", str(lv), a.party_level)
            print(f"level {lv} against a level {a.party_level} party: " + (f"{xp} XP" if xp is not None else note))
    if len(a.template or []) > 1:
        print(f"warn: {len(a.template)} adjustments stacked; elite twice is not a rule, build a higher-level creature")


POISON_FIELDS = ("delivery", "save", "interval", "onset", "stages")


HAUL_REMOVE = ("theft", "tax", "upkeep", "spend")
HAUL_BAND = (0.7, 1.3)  # our band: within 70% to 130% of the plan is on track


def cmd_haul(a):
    """Treasure log JSON {entries: [{session, level, gp, kind}]}: income against a planned rate."""
    d = json.loads(Path(a.log).read_text(encoding="utf-8"))
    es = d.get("entries", []) if isinstance(d, dict) else d
    if not es:
        die("no entries")
    errs, warns, inc, used = [], [], {}, {}
    key = "level" if a.per == "level" else "session"
    for e in es:
        k, gp = e.get("kind", "treasure"), e.get("gp")
        if not isinstance(gp, (int, float)) or gp < 0:
            errs.append(f"entry {e}: gp must be a number 0 or more")
            continue
        if k == "treasure":
            if e.get(key) is None:
                errs.append(f"treasure entry with no {key}: {e}")
                continue
            inc[e[key]] = inc.get(e[key], 0) + gp
        elif k in HAUL_REMOVE:
            used[k] = used.get(k, 0) + 1
        elif k == "magic-shop":
            if not a.magic_shops:
                warns.append(f"magic shop entry ({gp:g} gp): bought magic makes treasure a shopping list; "
                             "pass --magic-shops if your table wants them")
        else:
            errs.append(f"kind {k!r}, use treasure, magic-shop or " + ", ".join(HAUL_REMOVE))
    lo, hi = HAUL_BAND
    for k in sorted(inc, key=str):
        r = inc[k] / a.plan
        line = f"{key} {k}: {inc[k]:g} gp of {a.plan:g} planned ({r:.0%})"
        if r > hi:
            warns.append(line + "; over plan, the party will outgrow your threats")
        elif r < lo:
            warns.append(line + "; under plan, gear will lag the threats")
        else:
            print(line)
    for k, n in used.items():
        if n > 1:
            warns.append(f"removal {k} used {n} times; vary it ({', '.join(HAUL_REMOVE)}) so it does not feel like a tax")
    if a.xp_for_gold:
        print(f"xp for gold: {sum(inc.values()):g} XP (1 XP per gp brought home)")
    report(errs, warns, f"{sum(inc.values()):g} gp in over {len(inc)} {key}(s), band {lo:.0%}-{hi:.0%} (our numbers)")


GUT_DC = {"5e": {"sure": 10, "maybe": 15, "no": 20}}
GUT_PF = {"sure": -5, "maybe": 0, "no": 5}  # our offsets on a level DC of 15 + level


def cmd_improvise(a):
    """A GM gut call to a DC. Our numbers, not any book's table."""
    if a.system in ("pf2e", "sf2e"):
        if a.level is None:
            die("--level is needed for pf2e and sf2e")
        dc = 15 + a.level + GUT_PF[a.gut]
    else:
        dc = GUT_DC["5e"][a.gut]
    print(f"ok: gut {a.gut} -> DC {dc} ({a.system or '5e'}{f', level {a.level}' if a.level is not None else ''}; tablewright's own numbers)")


def cmd_endgame(a):
    """Board or card game endgame JSON: runaway leader, kingmaking, slowdown near the goal."""
    d = json.loads(Path(a.file).read_text(encoding="utf-8"))
    errs, warns = [], []
    if not d.get("goal"):
        errs.append("no goal: what ends the game")
    if d.get("leader_reward") and not d.get("catch_up"):
        warns.append("leading earns more (leader_reward) and there is no catch_up; a runaway leader ends the contest early")
    if d.get("out_of_contention_can_act") and not d.get("hidden_score"):
        warns.append("players who cannot win can still swing the result and scores are open; kingmaking risk")
    tm = d.get("turn_minutes") or {}
    early, late = tm.get("early"), tm.get("late")
    if isinstance(early, (int, float)) and isinstance(late, (int, float)) and early > 0:
        if late > early * 1.5:
            warns.append(f"late turns take {late:g} min against {early:g} early; the game drags near the goal "
                         "(cut choices, add an accelerator)")
    elif tm:
        errs.append("turn_minutes wants numbers early and late")
    if d.get("leader_reward") is None:
        warns.append("no leader_reward: say whether being ahead pays more")
    report(errs, warns, "endgame checked (runaway leader, kingmaking, slowdown)")


def cmd_scout(a):
    """Contested scouting: d20 + scout mods against d20 + hider mods; a bad loss is a false report."""
    import random
    rng = random.Random(a.seed)
    sm, hm = sum(a.scout_mod or []), sum(a.hide_mod or [])
    sr, hr = rng.randint(1, 20), rng.randint(1, 20)
    margin = (sr + sm) - (hr + hm)
    print(f"scout {sr}{sm:+d} = {sr + sm} vs hide {hr}{hm:+d} = {hr + hm} (margin {margin:+d})")
    if margin >= 5:
        print("ok: true report, full: numbers, kind and where they are headed")
    elif margin >= 0:
        print("ok: true report, partial: where they are and roughly how many")
    elif margin > -5:
        print("warn: false report: give the player wrong numbers or a wrong place, stated as fact")
    else:
        print("warn: no report; the scouts were seen, the enemy knows it is watched")
    print("(contested d20 with bands of 5 is tablewright's own scheme)")


def cmd_poison(a):
    """Poison cards: delivery, save, interval, onset, stages and an end condition; DC 10-20."""
    ps = load_list(a.file, "poisons")
    errs, warns = [], []
    for p in ps:
        n = p.get("name") or "?"
        for f in POISON_FIELDS:
            if not p.get(f):
                errs.append(f"{n}: no {f}")
        if not p.get("end"):
            warns.append(f"{n}: no end condition (saves in a row, a cure, a time); it could run forever")
        dc = p.get("dc")
        if dc is not None and (not isinstance(dc, int) or not 10 <= dc <= 20):
            warns.append(f"{n}: DC {dc!r} is outside 10-20")
        pot = p.get("potency")
        if pot is not None:
            if pot not in POTENCY:
                errs.append(f"{n}: potency {pot!r}, use up or down")
            elif isinstance(dc, int):
                print(f"{n}: potency {pot}, DC {dc} -> {dc + POTENCY[pot]}")
        life, age = p.get("shelf_life"), p.get("age")
        if isinstance(life, (int, float)) and isinstance(age, (int, float)) and age > life:
            warns.append(f"{n}: dose is {age:g} days old, past its {life:g}-day shelf life; it has lost its bite")
    report(errs, warns, f"{len(ps)} poison(s)")


POTENCY = {"up": 2, "down": -2}  # our step: a stronger or weaker dose moves the DC by 2


PORTAL_FIELDS = ("location", "destination", "key", "direction", "timing")
PORTAL_DIRS = ("two-way", "one-way", "intermittent")


def cmd_handouts(a):
    """Handouts JSON {sessions_away, recap, handouts: [{name, purpose, sender}]}."""
    d = json.loads(Path(a.file).read_text(encoding="utf-8"))
    hs = d.get("handouts", []) if isinstance(d, dict) else d
    errs, warns = [], []
    if not hs:
        die("no handouts")
    for h in hs:
        n = h.get("name") or "?"
        if not h.get("purpose"):
            errs.append(f"{n}: no purpose (the clue, lead or feeling it delivers)")
        if not h.get("sender"):
            errs.append(f"{n}: no sender (who in the world wrote or sent it)")
    if isinstance(d, dict) and (d.get("sessions_away") or 0) >= 2 and not d.get("recap"):
        warns.append(f"{d['sessions_away']} sessions since this thread came up and no recap handout; remind them first")
    report(errs, warns, f"{len(hs)} handout(s) with a purpose and a sender")


RISKS = ("low", "mid", "high")
MISSION = ("objective", "location", "group", "threat", "object", "complication")


def jrow(r):
    return r if isinstance(r, dict) else {"text": str(r)}


def jroll(rng, rows, picked):
    """Pick a row; reroll (up to 20 times) when it clashes with a part already picked."""
    rows = [jrow(r) for r in rows]
    for _ in range(20):
        r = rng.choice(rows)
        bad = {c.lower() for p in picked for c in p.get("clashes", [])} | {c.lower() for c in r.get("clashes", [])}
        if not any(p.get("text", "").lower() in bad for p in picked) and r.get("text", "").lower() not in bad:
            return r
    return r


def cmd_journey(a):
    """Roll journey leads from your own tables, or --check a lead slate."""
    import random
    d = json.loads(Path(a.file).read_text(encoding="utf-8"))
    if a.check:
        return journey_check(d.get("leads", []) if isinstance(d, dict) else d)
    rng = random.Random(a.seed)
    need = ["destination", "patron", "motive", "arrival"] + (["purpose"] if a.kind == "simple" else [])
    miss = [k for k in need if not d.get(k)] + ([f"mission.{k}" for k in MISSION if not (d.get("mission") or {}).get(k)]
                                                if a.kind == "complex" else [])
    if miss:
        die("tables missing: " + ", ".join(miss))
    for i in range(1, a.leads + 1):
        picked, out = [], []
        dest = jroll(rng, d["destination"], picked)
        picked.append(dest)
        place = jroll(rng, dest["places"], picked) if dest.get("places") else None
        if place:
            picked.append(place)
        out.append("destination: " + dest["text"] + (f" / {place['text']}" if place else ""))
        parts = ["patron", "motive"] + (["purpose"] if a.kind == "simple" else [])
        for k in parts:
            r = jroll(rng, d[k], picked)
            picked.append(r)
            out.append(f"{k}: {r['text']}")
        if a.kind == "complex":
            for k in MISSION:
                r = jroll(rng, d["mission"][k], picked)
                picked.append(r)
                out.append(f"{k}: {r['text']}")
        r = jroll(rng, d["arrival"], picked)
        out.append(f"arrival: {r['text']}")
        risks = [p["risk"] for p in picked if p.get("risk") in RISKS]
        risk = max(risks, key=RISKS.index) if risks else "unrated"
        print(f"lead {i} (risk {risk}):")
        for o in out:
            print("  " + o)


def journey_check(leads):
    errs, warns = [], []
    if len(leads) < 2:
        warns.append(f"{len(leads)} lead(s); offer 2 or more so the party chooses")
    rs = [l.get("risk") for l in leads]
    for l in leads:
        n = l.get("name") or "?"
        if l.get("risk") not in RISKS:
            warns.append(f"{n}: no risk label (low, mid, high) the players can weigh")
        if not l.get("moral") and not l.get("reward"):
            warns.append(f"{n}: neither a moral stake nor a reward; nothing to weigh")
        if l.get("kind") == "complex":
            m = l.get("mission") or {}
            for k in MISSION:
                if not m.get(k):
                    (errs if k in ("objective", "location", "threat") else warns).append(f"{n}: mission has no {k}")
        elif not l.get("constraint"):
            warns.append(f"{n}: simple purpose with no travel constraint (deadline, fragile charge, quarry)")
        arr = l.get("arrival") or []
        arr = [arr] if isinstance(arr, str) else arr
        if not arr or all(any(w in str(x).lower() for w in ("pay", "paid", "fee")) for x in arr):
            warns.append(f"{n}: payment is the only arrival outcome; add a bonus, delay or a too-late result")
    if len(leads) >= 2 and len(set(rs)) == 1 and rs[0] in RISKS:
        warns.append(f"every lead is {rs[0]} risk; vary it so the choice means something")
    report(errs, warns, f"{len(leads)} lead(s)")


TRADE_BAND = "down20,down10,flat,up10,up20"  # ours, flatter than the source
TRADE_WEIGHTS = "2,4,8,4,2"  # out of 20, a d20
SECOND_BATCH = 0.8  # our cut for a batch sold into a filled market


def band_pct(step):
    step = step.strip().lower()
    if step == "flat":
        return 0
    for pre, sign in (("down", -1), ("up", 1)):
        if step.startswith(pre) and step[len(pre):].isdigit():
            return sign * int(step[len(pre):])
    die(f"band step {step!r}: use flat, upN or downN")


def cmd_trade(a):
    """Price of a regional haul: one compounding step per --step road hexes."""
    if a.route:
        return trade_route(a)
    if a.week:
        return trade_week(a)
    if a.price is None or a.hexes is None:
        die("trade needs --price and --hexes (or --week N)")
    import random
    rng = random.Random(a.seed)
    band = [band_pct(x) for x in a.band.split(",")]
    try:
        weights = [int(x) for x in a.weights.split(",")]
    except ValueError:
        die("--weights as numbers, e.g. 2,4,8,4,2")
    if len(weights) != len(band) or sum(weights) < 1:
        die("--weights needs one positive number per band step")
    if a.price <= 0 or a.hexes < 0 or a.step < 1:
        die("price above 0, hexes 0 or more, step 1 or more")
    price = float(a.price)
    if not a.regional:
        print("warn: goods sold in many regions have nearer sources; no distance markup (add --regional for local goods)")
    else:
        for i in range(a.hexes // a.step):
            pct = rng.choices(band, weights)[0]
            price *= 1 + pct / 100
            print(f"step {i + 1}: {pct:+d}% -> {price:.0f}")
    if a.capacity is not None and (a.sold or 0) >= a.capacity:
        price *= SECOND_BATCH
        print(f"market filled ({a.sold} of {a.capacity}): next batch at {SECOND_BATCH:.0%}")
    print(f"price: {price:.0f} (from {a.price:g} over {a.hexes} hexes)")


CADENCE_SLACK = 1.2  # our 20% slack


def cmd_cadence(a):
    """Prep phases (name=hours) against the hours you have between sessions, with 20% slack."""
    total = 0.0
    for ph in a.phase:
        n, _, h = ph.partition("=")
        try:
            total += float(h)
        except ValueError:
            die(f"phase as name=hours, got {ph!r}")
    need = total * CADENCE_SLACK
    print(f"phases {total:g} h, with 20% slack {need:g} h; you have {a.hours:g} h every {a.every_days} days")
    if need <= a.hours:
        print("ok: it fits")
        return
    days = math.ceil(need / (a.hours / a.every_days) - 1e-9)
    print(f"error: does not fit; the shortest interval that fits at this rate is {days} days")
    sys.exit(1)


RIVAL_WATCH = ("healer", "caster", "terrain", "support", "friction", "none")
RIVAL_TACTICS = ("separate", "lure", "deny", "deceive", "attack")


def cmd_rival(a):
    """A rival party racing the PCs: members, principles, tactics with tells, a dated timeline."""
    d = json.loads(Path(a.file).read_text(encoding="utf-8"))
    errs, warns = [], []
    ms, tl = d.get("members", []), d.get("timeline", [])
    if len(ms) < 2:
        errs.append(f"{len(ms)} member(s); a rival party wants 2 or more")
    if not d.get("principles"):
        errs.append("no principles (the rules the rivals act by)")
    for m in ms:
        n = m.get("name") or "?"
        if m.get("watches") not in RIVAL_WATCH:
            warns.append(f"{n}: no watches (" + "|".join(RIVAL_WATCH) + "): which PC strength they answer")
        if not m.get("bond"):
            warns.append(f"{n}: no bond to the others")
    tac = d.get("tactics", [])
    if tac and all(t.get("kind") == "attack" for t in tac):
        warns.append("every tactic is attack; add separate, lure, deny or deceive")
    for t in tac:
        if not t.get("tell"):
            warns.append(f"tactic {t.get('name', '?')}: no tell the players can read")
    arr = d.get("arrival_day")
    if arr is not None and not any(isinstance(e.get("day"), int) and e["day"] < arr for e in tl):
        warns.append(f"no timeline entry before arrival_day {arr}; the rivals should leave traces first")
    if not any(e.get("site") and e.get("state") for e in tl):
        warns.append("no timeline entry changes a site's state")
    if not d.get("foreshadow"):
        warns.append("no foreshadow: where the party first sees them")
    if a.day is not None:
        state = {}
        for e in sorted(tl, key=lambda e: e.get("day", 0)):
            if e.get("day", 0) <= a.day:
                print(f"day {e.get('day')}: {e.get('event', '')}")
                if e.get("site"):
                    state[e["site"]] = e.get("state", "")
        for k, v in state.items():
            print(f"{k}: {v}")
    report(errs, warns, f"{len(ms)} rivals, {len(tl)} timeline entries")


CASCADE_OFFERS = ("money", "info", "gear")


def cmd_cascade(a):
    """A disaster opening: rows of events with fates and next links, a timer, patrons with offers."""
    d = json.loads(Path(a.file).read_text(encoding="utf-8"))
    rows = d.get("rows", [])
    errs, warns = [], []
    if not rows:
        die("no rows")
    ids = {e.get("id") for r in rows for e in r}
    for i, r in enumerate(rows):
        if len(r) < 2:
            warns.append(f"row {i + 1}: {len(r)} event; give the party a choice of 2 or more")
        for e in r:
            if not e.get("fate"):
                errs.append(f"{e.get('id', '?')}: no fate (what happens if nobody helps)")
            for n in e.get("next", []):
                if n not in ids:
                    errs.append(f"{e.get('id', '?')}: next {n!r} is not an event")
            if i and not any(e.get("id") in p.get("next", []) for r2 in rows for p in r2):
                warns.append(f"{e.get('id', '?')}: nothing leads to it")
    kinds = {p.get("offer") for p in d.get("patrons", []) if p.get("offer") in CASCADE_OFFERS}
    if len(kinds) < 2:
        warns.append(f"{len(kinds)} patron offer kind(s); want 2+ of " + ", ".join(CASCADE_OFFERS))
    print(f"timer: {d.get('timer', 'd4 minutes')} per row")
    report(errs, warns, f"{len(rows)} rows, {len(ids)} events")


TALK_KINDS = {"trade": "something for something", "bribe": "a gift that buys the answer", "threat": "or else",
              "love": "do it because you care for me", "guilt": "you owe it for what you did", "debt": "you owe me a favour",
              "duty": "your role demands it", "identity": "someone like you would", "appearance": "think how it looks",
              "approval": "others will think well of you", "etiquette": "custom requires it", "plea": "I beg you"}


def cmd_talk(a):
    """Petitions: who asks whom for what, the opening leverage, fallbacks and a bottom line."""
    if getattr(a, "address", False):
        return talk_address(a)
    if getattr(a, "rapport", False):
        return talk_rapport(a)
    if a.list:
        for k, v in TALK_KINDS.items():
            print(f"{k}: {v}")
        return
    if not a.file:
        die("talk FILE.json, or --list")
    ts = load_list(a.file, "talks")
    errs, warns = [], []
    for t in ts:
        n = f"{t.get('petitioner', '?')} -> {t.get('granter', '?')}"
        for k in ("petitioner", "granter", "want"):
            if not t.get(k):
                errs.append(f"{n}: no {k}")
        if t.get("opening") not in TALK_KINDS:
            warns.append(f"{n}: opening {t.get('opening')!r} is not a leverage kind (talk --list)")
        fb = t.get("fallback") or []
        if str(t.get("resist", "yes")).lower() == "no":
            if fb:
                warns.append(f"{n}: resist: no with fallbacks; make it a quick answer")
        else:
            if len(fb) < 2:
                warns.append(f"{n}: {len(fb)} fallback(s); want 2 or more")
            if not t.get("bottom_line"):
                warns.append(f"{n}: no bottom_line (what the granter will never give)")
    report(errs, warns, f"{len(ts)} petition(s)")


ISLAND_BANDS = ("start", "middle", "end")


def cmd_islands(a):
    """Floating prep: islands placed where the players go. 'islands move FILE NAME --to PLACE' re-places one."""
    if a.args[0] == "move":
        if len(a.args) != 3 or not a.to:
            die("islands move FILE NAME --to PLACE")
        p = Path(a.args[1])
        d = json.loads(p.read_text(encoding="utf-8"))
        isl = d["islands"] if isinstance(d, dict) else d
        x = next((i for i in isl if i.get("name", "").lower() == a.args[2].lower()), None)
        if not x:
            die(f"no island named {a.args[2]}")
        old = x.get("at")
        x["at"] = a.to
        x.setdefault("moved", []).append(old)
        p.write_text(json.dumps(d, indent=2), encoding="utf-8", newline="\n")
        print(f"{x['name']}: {old or 'unplaced'} -> {a.to}")
        return
    isl = load_list(a.args[0], "islands")
    warns = []
    for b in ISLAND_BANDS:
        if not any(i.get("band") == b for i in isl):
            warns.append(f"no island in band {b}" + ("; the players need a goal to reach" if b == "end" else ""))
    for i in isl:
        n = i.get("name", "?")
        if len(i.get("entries") or []) < 2:
            warns.append(f"{n}: {len(i.get('entries') or [])} entry; give 2 or more ways to reach it")
        if i.get("kind") == "fight" and i.get("at") and str(i["at"]).lower() in n.lower():
            warns.append(f"{n}: fight named for its place; name it for what happens so it can move")
    report([], warns, f"{len(isl)} islands")


def cmd_portal(a):
    """Portal cards: location, destination, key, direction, timing; one-way or intermittent needs a way back."""
    ps = load_list(a.file, "portals")
    errs = []
    for p in ps:
        n = p.get("name") or "?"
        for f in PORTAL_FIELDS:
            if not p.get(f):
                errs.append(f"{n}: no {f}")
        d = p.get("direction")
        if d and d not in PORTAL_DIRS:
            errs.append(f"{n}: direction {d!r}, use {', '.join(PORTAL_DIRS)}")
        if d in ("one-way", "intermittent") and not p.get("return") and p.get("strand") != "intended":
            errs.append(f"{n}: {d} with no return route; add return or strand: intended")
    report(errs, [], f"{len(ps)} portal(s) with all five attributes")


def cmd_short(a):
    """One site, several tiers: each tier's encounter against its budget; the cache should grow tier to tier."""
    d = json.loads(Path(a.file).read_text(encoding="utf-8"))
    errs, warns = [], []
    if not d.get("site"):
        errs.append("no site")
    tiers = d.get("tiers") or []
    if len(tiers) < 2:
        errs.append(f"{len(tiers)} tier(s); a short runs at two or more")
    system = d.get("system", "5e")
    last = None
    for t in tiers:
        lvl, party = t.get("level"), t.get("party", 4)
        if not isinstance(lvl, int):
            errs.append(f"tier with level {lvl!r}")
            continue
        budgets = pf_budgets(party) if system != "5e" else dnd_budgets(party, lvl)
        total = 0
        for f in t.get("foes", []):
            xp, _ = foe_xp(system, str(f), lvl)
            total += xp or 0
        c = t.get("cache")
        print(f"level {lvl}: {total} XP, threat {band_for(total, budgets)}; cache {c}")
        if not isinstance(c, (int, float)):
            warns.append(f"level {lvl}: no cache value")
            continue
        if last is not None and c <= last:
            warns.append(f"level {lvl}: cache {c} does not grow from {last}")
        last = c
    report(errs, warns, f"{d.get('site')}: {len(tiers)} tiers")


def cmd_vote(a):
    """Council roll call: factions vote for, against or undecided (hidden ones show ?); the margin adds to a d20."""
    import random
    fs = load_list(a.file, "factions")
    rng = random.Random(a.seed)
    if not any(f.get("support") == "undecided" for f in fs):
        print("warn: no undecided faction; nothing for the party to win over")

    def tally(r):
        m = 0
        for f in fs:
            s = f.get("support")
            if s == "undecided":
                s = r.choice(("for", "against"))
            m += f.get("votes", 1) * (1 if s == "for" else -1 if s == "against" else 0)
        return m

    for f in fs:
        shown = "?" if f.get("hidden") else f.get("support")
        print(f"{f.get('name')}: {f.get('votes', 1)} vote(s), {shown}")
    m = tally(rng)
    r = rng.randint(1, 20)
    print(f"margin {m:+d}; d20 {r} {m:+d} = {r + m} vs DC {a.dc}: {'passes' if r + m >= a.dc else 'fails'}")
    if a.odds:
        sim = random.Random(a.seed)
        n = 10000
        wins = sum(1 for _ in range(n) if sim.randint(1, 20) + tally(sim) >= a.dc)
        print(f"odds: {100 * wins / n:.1f}% over {n} trials")


def cmd_hoard(a):
    """Treasure hoard parcels: 3 to 5, at least one magic item, at least 3 kinds."""
    ps = load_list(a.file, "parcels")
    errs, warns = [], []
    if not 3 <= len(ps) <= 5:
        warns.append(f"{len(ps)} parcels; 3 to 5 keeps a hoard memorable without a ledger")
    if not any(p.get("magic") for p in ps):
        errs.append("no magic item parcel")
    kinds = {p.get("type") for p in ps if p.get("type")}
    if len(kinds) < 3:
        errs.append(f"{len(kinds)} treasure type(s), want 3 or more (coins, gems, art, magic...)")
    report(errs, warns, f"{len(ps)} parcels, {len(kinds)} types")


GROUP_TIERS = ("all start well placed", "split start: successes ahead, failures behind", "everyone starts on the back foot")


def cmd_groupcheck(a):
    """Group check: more than half succeed, some succeed, or none; where each result starts the next scene."""
    import random
    if a.roll:
        if a.dc is None:
            die("--roll needs --dc")
        bon = [int(x) for x in (a.bonus or "0").split(",")]
        bon = (bon * a.party)[:a.party]
        rng = random.Random(a.seed)
        k = 0
        for i, b in enumerate(bon, 1):
            r = rng.randint(1, 20)
            ok = r + b >= a.dc
            k += ok
            print(f"PC {i}: d20 {r} + {b} = {r + b} {'success' if ok else 'fail'}")
    else:
        if a.successes is None:
            die("give --successes K or --roll --dc N")
        k = a.successes
    if not 0 <= k <= a.party:
        die(f"successes {k} outside 0 to {a.party}")
    tier = 0 if k * 2 > a.party else 1 if k else 2
    print(f"{k} of {a.party} succeed: {('more than half', 'some', 'none')[tier]}")
    print(f"start: {GROUP_TIERS[tier]}")
    if tier == 1:
        print(f"  {k} succeeding PC(s) pick their spot; {a.party - k} failing PC(s) start where the GM puts them")


def cmd_threshold(a):
    """Damage the party must deal in one round to break a set piece, as a guide: party x (4 + level), +20% per shield."""
    if a.apl < 1:
        die("apl must be at least 1")
    if a.shield < 0:
        die("shield must be 0 or more")
    base = a.party * (4 + a.apl)
    total = round(base * (1 + 0.2 * a.shield))
    print(f"threshold: {total} damage in one round (party {a.party} x {4 + a.apl}"
          + (f", +{a.shield * 20}% for {a.shield} shield(s)" if a.shield else "") + ")")
    print("guide only: tune it to your party's real round damage")


def cmd_convert(a):
    """Old-edition foes to stand-ins: name, treat_as, cr, tweaks, boss; flags clones and over-level foes."""
    ents = load_list(a.file, "entries")
    lo, _, hi = a.levels.partition("-")
    top = int(hi or lo)
    errs, warns, by = [], [], {}
    for e in ents:
        n = e.get("name") or "?"
        if not e.get("treat_as"):
            errs.append(f"{n}: no treat_as (the stat block it borrows)")
        cr = str(e.get("cr", "")).strip()
        cr = {"0.125": "1/8", "0.25": "1/4", "0.5": "1/2"}.get(cr, cr)
        if not cr:
            errs.append(f"{n}: no cr")
        elif cr not in CR_XP:
            errs.append(f"{n}: cr {cr!r} not on the 5e ladder")
        else:
            e["_cr"] = cr
            if cr_value(cr) > top + 2 and e.get("boss") is not True:
                warns.append(f"{n}: CR {cr} is over level {top} + 2 with no boss: true (a party of {a.levels} may not survive it)")
        if e.get("treat_as"):
            by.setdefault(e["treat_as"], []).append(e)
    for t, es in by.items():
        if len(es) >= 3 and sum(1 for e in es if e.get("tweaks")) < len(es) - 1:
            warns.append(f"{len(es)} foes use {t} with too few tweaks; they will play identically (tweak all but one)")
        crs = sorted({e["_cr"] for e in es if "_cr" in e}, key=cr_value)
        if crs:
            print(f"{t}: {len(es)} stand-in(s), " + ", ".join(f"CR {c} {CR_XP[c]} XP" for c in crs))
    report(errs, warns, f"{len(ents)} entries, {len(by)} stand-ins")


def cmd_develop(a):
    """Develop a hook into an adventure: origin, why_now, if_ignored, 2+ tier variants with encounters and rewards."""
    d = json.loads(Path(a.file).read_text(encoding="utf-8"))
    errs, warns = [], []
    for k, why in (("origin", "where the trouble began"), ("why_now", "why it comes to a head now")):
        if not d.get(k):
            errs.append(f"no {k} ({why})")
    if not d.get("if_ignored"):
        warns.append("no if_ignored (what happens if the party walks away)")
    vs = d.get("variants", [])
    if len(vs) < 2:
        warns.append(f"{len(vs)} variant(s); give 2+ tiers so the hook fits more than one party level")
    tiers = [v.get("tier") for v in vs]
    for t in sorted({t for t in tiers if tiers.count(t) > 1}, key=str):
        warns.append(f"tier {t} used twice")
    for v in vs:
        vn = f"tier {v.get('tier', '?')}"
        if not v.get("encounters"):
            errs.append(f"{vn}: no encounters")
        if not v.get("rewards"):
            errs.append(f"{vn}: no rewards")
        for e in v.get("encounters", []):
            en = e.get("name", "?")
            if not e.get("warning"):
                warns.append(f"{vn} {en}: no warning (a sign before it hits)")
            if not e.get("bystanders"):
                warns.append(f"{vn} {en}: no bystanders (who else is at risk)")
        for r in v.get("rewards", []):
            if not (r.get("where") or r.get("from")):
                warns.append(f"{vn} reward {r.get('name', '?')}: neither where nor from (how the party gets it)")
    report(errs, warns, f"{len(vs)} variants")


def cmd_realm(a):
    """Kingdom or region card: ruler, relations with deterrent and posture, entry, an uncontrolled place, hooks, a custom."""
    d = json.loads(Path(a.file).read_text(encoding="utf-8"))
    errs, warns = [], []
    if a.turn or a.food:
        if a.turn:
            realm_turn(d)
        if a.food:
            realm_food(d, a)
        return
    if a.changing_times:
        realm_changing_times(d, errs, warns)
        return report(errs, warns, "realm changing times")
    ru = d.get("ruler") or {}
    if not ru.get("name"):
        errs.append("no ruler.name")
    if not d.get("relations"):
        errs.append("no relations (neighbours and how the realm stands with them)")
    if not ru.get("chosen_by"):
        warns.append("no ruler.chosen_by (how the ruler got the seat)")
    if not ru.get("goal"):
        warns.append("no ruler.goal")
    for r in d.get("relations", []):
        for k in ("deterrent", "posture"):
            if not r.get(k):
                warns.append(f"relation {r.get('name', '?')}: no {k}")
    if not d.get("entry"):
        warns.append("no entry (how the party arrives and what they see first)")
    places = d.get("places", [])
    if not any(p.get("controlled") is False for p in places):
        warns.append("no place with controlled: false (a hole in the crown's reach)")
    for p in places:
        if not p.get("hook"):
            warns.append(f"place {p.get('name', '?')}: no hook")
    if not (d.get("culture") or {}).get("custom"):
        warns.append("no culture.custom (one local custom the party will notice)")
    if a.government:
        realm_government(d, errs, warns)
    if a.grant:
        realm_grants(d, errs, warns)
    if a.check:
        realm_header(d, errs, warns)
    realm_patron(d, errs)
    if a.strict:
        errs, warns = errs + warns, []
    report(errs, warns, f"realm with {len(places)} places")


DOOM_ADVANCE = ("encounter", "rest", "switch", "scene")
DOOM_MAX = 7  # more spaces than this and the track stops feeling close; our number


def cmd_doomtrack(a):
    """Doom track JSON: spaces with an event and a shown_by, scenes with fail_cost and cap, outcomes per solved paths."""
    import itertools
    if a.hours is not None:
        return doom_rests(a)
    if a.stages or a.renewal:
        if a.stages:
            doom_stages(a)
        if a.renewal:
            doom_renewal(a)
        return
    if not a.file:
        die("doomtrack needs a file, or --stages / --renewal")
    d = load_json(a.file)
    errs, warns = [], []
    spaces = d.get("spaces") or []
    if not spaces:
        die("no spaces")
    for i, s in enumerate(spaces, 1):
        n = s.get("n", i)
        if not s.get("event"):
            errs.append(f"space {n}: no event (what happens off-screen when the track lands here)")
        elif not s.get("shown_by"):
            warns.append(f"space {n}: no shown_by; show the off-screen event through a messenger or a visible sign")
    if len(spaces) > DOOM_MAX:
        warns.append(f"{len(spaces)} spaces; over {DOOM_MAX} the doom feels far off")
    adv = d.get("advance_on")
    adv = [adv] if isinstance(adv, str) else (adv or [])
    if not adv:
        warns.append("no advance_on: say what moves the track (" + ", ".join(DOOM_ADVANCE) + ")")
    for x in adv:
        if x not in DOOM_ADVANCE:
            errs.append(f"advance_on {x!r}; use " + ", ".join(DOOM_ADVANCE))
    scenes = d.get("scenes") or []
    worst = 0
    for s in scenes[:-1]:
        cost, cap = s.get("fail_cost"), s.get("cap")
        if cost and cap is None:
            warns.append(f"{s.get('name', '?')}: fail_cost {cost} with no cap; a bad run can eat the whole track")
        worst += cap if isinstance(cap, int) else (cost or 0)
    if scenes and worst >= len(spaces):
        warns.append(f"worst case the scenes before {scenes[-1].get('name', 'the last')} cost {worst} spaces of"
                     f" {len(spaces)}; the party can lose before it reaches the last scene")
    for st in d.get("states") or []:
        b = st.get("by_space")
        if not isinstance(b, int) or not 1 <= b <= len(spaces):
            errs.append(f"state {st.get('place', '?')}: by_space {b!r}, want 1 to {len(spaces)}")
    paths, outs = d.get("paths") or [], d.get("outcomes")
    if outs is not None:
        if not paths:
            errs.append("outcomes with no paths: list the problem paths the party can solve")
        keys = {"+".join(sorted(str(p).strip() for p in k.split("+"))) if k != "none" else "none" for k in outs}
        for r in range(len(paths) + 1):
            for combo in itertools.combinations(sorted(paths), r):
                k = "+".join(combo) or "none"
                if k not in keys:
                    errs.append(f"no outcome for solved paths: {k}")
    elif len(paths) > 1:
        warns.append(f"{len(paths)} paths and no outcomes; map each mix of solved paths to a finale")
    report(errs, warns, f"{len(spaces)} spaces, {len(scenes)} scenes, worst-case scene cost {worst}")


def cmd_rumors(a):
    """Rumour or lead list JSON: each lead has a skill, a dc, what it reveals and where it points; mixed skills and DCs."""
    if getattr(a, "pacts", None):
        return rumor_pacts(a)
    if a.calendar:
        return rumor_calendar(a)
    if a.retold:
        rumor_retold(a)
        if not a.file:
            return
    if getattr(a, "venue", None):
        rumor_venue(a)
        if not a.file:
            return
    if a.spread is not None:
        rumor_spread(a)
        if not a.file:
            return
    if not a.file:
        die("rumors needs a file, or --spread BLOCKS")
    d = load_json(a.file)
    if isinstance(d, dict) and "rumors" in d:
        return rumor_quests(d, a)
    if a.truth:
        die("--truth wants {quests, rumors} with true: yes|no|partial|later")
    leads = d.get("leads") if isinstance(d, dict) else d
    errs, warns = [], []
    if not leads:
        die("no leads")
    for i, l in enumerate(leads, 1):
        n = l.get("name", f"lead {i}")
        for k in ("reveals", "points_to"):
            if not l.get(k):
                errs.append(f"{n}: no {k}")
        if not l.get("free") and (not l.get("skill") or not isinstance(l.get("dc"), int)):
            errs.append(f"{n}: needs a skill and an integer dc, or free: true")
        if l.get("gives_answer"):
            warns.append(f"{n}: gives the answer away; make it a clue toward it")
    skills = {l.get("skill") for l in leads if l.get("skill")}
    dcs = {l.get("dc") for l in leads if isinstance(l.get("dc"), int)}
    if len(leads) > 1 and len(skills) < 2:
        errs.append("every lead uses one skill; spread them over 2+ so more players can find one")
    if len(leads) > 1 and len(dcs) < 2:
        warns.append("every lead has the same dc; mix easy and hard ones")
    if not any(l.get("free") for l in leads):
        errs.append("no free lead (no roll): a failed set of checks must still point somewhere")
    facts = d.get("facts") if isinstance(d, dict) else None
    for f in facts or []:
        c = sum(1 for l in leads if l.get("reveals") == f)
        if c < 2:
            errs.append(f"fact {f!r}: {c} lead(s); give each key fact 2+ so one missed roll does not hide it")
    if facts:
        share = sum(1 for l in leads if l.get("reveals") in facts) / len(leads)
        if not 0.3 <= share <= 0.7:
            warns.append(f"{share:.0%} of leads point at key facts; keep it between 30% and 70% (the rest colour and false leads)")
    report(errs, warns, f"{len(leads)} leads over {len(skills)} skills and {len(dcs)} dcs")


def rumor_quests(d, a=None):
    """{quests: [id or {id}], rumors: [{text, quest, true: yes|no|later}]}: each rumour tied to a known quest."""
    quests = [q.get("id") if isinstance(q, dict) else q for q in d.get("quests") or []]
    rumors = d.get("rumors") or []
    errs, warns = [], []
    if not rumors:
        die("no rumors")
    for i, r in enumerate(rumors, 1):
        n = r.get("name", f"rumor {i}")
        q = r.get("quest")
        if not q:
            errs.append(f"{n}: no quest")
        elif quests and q not in quests:
            warns.append(f"{n}: quest {q} is not in quests")
        t = r.get("true")
        t = {True: "yes", False: "no"}.get(t, t)
        if t not in ("yes", "no", "partial", "later"):
            errs.append(f"{n}: true must be yes, no or later (or partial)")
    for q in quests:
        if not any(r.get("quest") == q for r in rumors):
            warns.append(f"quest {q} has no rumour pointing at it")
    if a is not None and a.truth:
        rumor_truth(rumors, a.max_true, warns)
    report(errs, warns, f"{len(rumors)} rumours over {len(quests)} quests")


def cmd_rest(a):
    """Hourly d20 interruption: an event on TARGET or more; each quiet hour the target drops by STEP."""
    if a.sleep_log:
        return rest_sleep_log(a)
    if a.awake is not None:
        return rest_awake(a.awake, a.allowance)
    if a.interrupt is None:
        die("give --interrupt or --awake")
    if not 1 <= a.interrupt <= 21 or a.step < 0 or a.hours < 1:
        die("--interrupt 1 to 21, --step 0 or more, --hours 1 or more")
    quiet, exp, target = 1.0, 0.0, a.interrupt
    for h in range(1, a.hours + 1):
        p = min(max(21 - target, 0), 20) / 20
        first = quiet * p
        exp += h * first
        quiet *= 1 - p
        print(f"hour {h}: event on {max(target, 1)}+ ({p:.0%}); first event this hour {first:.1%}, quiet so far {quiet:.1%}")
        target -= a.step
    hit = 1 - quiet
    if hit:
        print(f"expected first event at hour {exp / hit:.1f} (when one comes); {hit:.1%} chance of an event in {a.hours} hours")
    else:
        print(f"no event can come in {a.hours} hours")


def rest_awake(hours, allowance):
    """Sleep-deprivation ladder (our numbers): past the allowance a Con save every 4 h, DC 10 rising 2 a save;
    the first failure is just tired, each later one a level of exhaustion; from 8 h over, a doze check."""
    if hours < 0 or allowance < 1:
        die("--awake 0 or more, --allowance 1 or more")
    over = hours - allowance
    if over <= 0:
        print(f"{hours:g} h awake of {allowance:g} allowed: no saves yet")
        return
    saves = int(over // 4)
    print(f"{hours:g} h awake, {over:g} past the {allowance:g} h allowance: {saves} Con save(s)")
    for i in range(saves):
        print(f"  save {i + 1} at hour {allowance + 4 * (i + 1):g}: DC {10 + 2 * i}; a failure is "
              + ("tired (disadvantage on Wisdom checks)" if i == 0 else "one level of exhaustion"))
    if over >= 8:
        print("  doze: when resting still or on watch, a Wis save DC 10 or fall asleep")
    print("a long rest clears it; numbers are ours")


def cmd_burst(a):
    """Party round-one damage JSON against one target: expected damage with hit chance, first-strike bonus, HP share."""
    d = load_json(a.file)
    t = d.get("target") or {}
    ac, hp = t.get("ac"), t.get("hp")
    if not isinstance(ac, int) or not isinstance(hp, int) or hp < 1:
        die("target needs integer ac and hp")
    total = 0.0
    attackers = d.get("attackers") or []
    if not attackers:
        die("no attackers")
    for at in attackers:
        p = min(0.95, max(0.05, (21 - (ac - at.get("bonus", 0))) / 20))
        dmg = at.get("damage", 0) + (at.get("first_strike", 0) if at.get("acts_first", True) else 0)
        e = p * dmg * at.get("attacks", 1)
        total += e
        print(f"  {at.get('name', '?')}: {p:.0%} to hit, {e:.1f} expected")
    share = total / hp
    errs, warns = [], []
    if share >= 1:
        errs.append(f"round one expects {total:.1f} of {hp} HP; the target dies before it acts")
    elif share >= 0.75:
        warns.append(f"round one expects {total:.1f} of {hp} HP ({share:.0%}); it may never act")
    report(errs, warns, f"round one expects {total:.1f} of {hp} HP ({share:.0%})")


def cmd_rollout(a):
    """Staged rollout JSON for disruptive content (rumour, remnant, teacher): 3+ stages in session order, each with a gate."""
    d = load_json(a.file)
    st = d.get("stages") or []
    errs, warns = [], []
    if len(st) < 3:
        errs.append(f"{len(st)} stages; bring disruptive content in over 3+ (rumour, remnant, teacher)")
    last = 0
    for x in st:
        n, ses = x.get("name", "?"), x.get("session")
        if not isinstance(ses, int):
            errs.append(f"{n}: no session number")
        elif ses <= last:
            errs.append(f"{n}: session {ses} not after {last}")
        else:
            last = ses
        if not x.get("gate"):
            errs.append(f"{n}: no gate (what the players must do to reach the next stage)")
    if not d.get("off_switch"):
        warns.append("no off_switch: say how the GM can stop the rollout if the table dislikes it")
    report(errs, warns, f"{len(st)} stages over sessions up to {last}")


def cmd_recurring(a):
    """Recurring villain JSON: a stage per act, threat rising, an escape on every stage but the last, an end condition."""
    d = load_json(a.file)
    st = d.get("stages") or []
    errs, warns = [], []
    if len(st) < 2:
        die("need 2+ stages")
    acts = d.get("acts")
    if isinstance(acts, int) and len({x.get("act") for x in st}) < acts:
        warns.append(f"stages cover {len({x.get('act') for x in st})} of {acts} acts")
    prev = None
    for i, x in enumerate(st):
        n, th = x.get("name", f"stage {i + 1}"), x.get("threat")
        if not isinstance(th, (int, float)):
            errs.append(f"{n}: no numeric threat")
        elif prev is not None and th <= prev:
            errs.append(f"{n}: threat {th} not above the stage before ({prev})")
        else:
            prev = th
        if i < len(st) - 1 and not x.get("escape"):
            errs.append(f"{n}: no escape; say how the villain gets away so the return is fair")
    if st[-1].get("escape"):
        warns.append("the last stage has an escape; the final meeting should be able to end it")
    if not d.get("ends_when"):
        errs.append("no ends_when: what finally stops the villain")
    report(errs, warns, f"{len(st)} stages, threat rising")


def cmd_casefile(a):
    """Investigation case file JSON: leads with closed_by, minutes, beat and points_to; fits the slot, beats vary."""
    d = load_json(a.file)
    leads = d.get("leads") or []
    errs, warns = [], []
    if not leads:
        die("no leads")
    total, prev = 0, None
    for i, l in enumerate(leads, 1):
        n = l.get("name", f"lead {i}")
        if not l.get("closed_by"):
            errs.append(f"{n}: nothing closes it (closed_by)")
        if not l.get("points_to") and i < len(leads):
            warns.append(f"{n}: points nowhere; say which lead it opens")
        total += l.get("minutes", 0)
        b = l.get("beat")
        if b and b == prev:
            warns.append(f"{n}: second {b} beat in a row; vary talk, fight and explore")
        prev = b
    slot = d.get("slot_minutes")
    if isinstance(slot, int) and total > slot:
        warns.append(f"leads take {total} minutes of a {slot}-minute slot")
    report(errs, warns, f"{len(leads)} leads, {total} minutes")


def cmd_lore(a):
    """Knowledge-check ladder JSON: 3 to 5 tiers, DCs rising by 5, one tier that turns the lower ones around."""
    if a.seeds:
        return lore_seeds(a)
    if not a.file:
        die("lore FILE, or --seeds saga|myth")
    d = load_json(a.file)
    tiers = d.get("tiers") if isinstance(d, dict) else d
    errs, warns = [], []
    if not tiers or not 3 <= len(tiers) <= 5:
        errs.append(f"{len(tiers or [])} tiers; use 3 to 5")
    dcs = [t.get("dc") for t in tiers or []]
    for x, y in zip(dcs, dcs[1:]):
        if not (isinstance(x, int) and isinstance(y, int)) or y - x != 5:
            errs.append(f"dc {x} then {y}; step each tier up by 5")
    for t in tiers or []:
        if not t.get("reveals"):
            errs.append(f"dc {t.get('dc')}: no reveals")
    if tiers and not any(t.get("twist") for t in tiers[1:]):
        warns.append("no tier with twist: true; a high roll should change what the lower tiers meant")
    report(errs, warns, f"{len(tiers or [])} tiers")


def cmd_arc(a):
    """Adventure arc JSON: chapters with level and gold; levels never drop, rise at most 2 a chapter, finale gold share."""
    d = load_json(a.file)
    ch = d.get("chapters") or []
    errs, warns = [], []
    if not ch:
        die("no chapters")
    for x, y in zip(ch, ch[1:]):
        lx, ly = x.get("level"), y.get("level")
        if isinstance(lx, int) and isinstance(ly, int):
            if ly < lx:
                errs.append(f"{y.get('name', '?')}: level {ly} below the chapter before ({lx})")
            elif ly - lx > 2:
                warns.append(f"{y.get('name', '?')}: level jumps {ly - lx}; at most 2 a chapter")
    gold = sum(c.get("gold", 0) for c in ch)
    if gold and ch[-1].get("gold", 0) > gold / 2:
        warns.append(f"finale holds {ch[-1].get('gold', 0)} of {gold} gold; players cannot spend it during the adventure")
    report(errs, warns, f"{len(ch)} chapters, {gold} gold")


def cmd_hazard(a):
    """Multi-problem hazard round JSON: counters rising each round, deadlines, a goal and an order to read them out."""
    import math
    d = load_json(a.file)
    errs, warns = [], []
    if not d.get("goal"):
        errs.append("no goal: what the party is trying to save or stop")
    counters = d.get("counters") or []
    if len(counters) < 2:
        warns.append(f"{len(counters)} counters; a hazard round wants 2+ problems pulling the party apart")
    if not d.get("order"):
        warns.append("no order: say which counter goes up first each round")
    party = getattr(a, "party", None)
    for c in counters:
        n = c.get("name", "?")
        start, cap, per = c.get("start", 0), c.get("cap"), c.get("per_round", 0)
        for k in ("start_per_pc", "cap_per_pc"):
            if c.get(k) is None:
                continue
            if not party:
                errs.append(f"{n}: {k} needs --party N")
            elif k == "start_per_pc":
                start += c[k] * party
            else:
                cap = (cap or 0) + c[k] * party
        if party and (c.get("start_per_pc") or c.get("cap_per_pc")):
            print(f"{n}: start {start}, cap {cap} for {party} PCs")
        nd, idd = c.get("notice_dc"), c.get("identify_dc")
        if isinstance(nd, int) and isinstance(idd, int) and idd <= nd:
            warns.append(f"{n}: identify_dc {idd} is not above notice_dc {nd}; knowing what it is should be harder than seeing it")
        if c.get("banish") and not c.get("on_fail"):
            warns.append(f"{n}: banish with no on_fail (what a failed banishing costs)")
        if c.get("idle_until"):
            print(f"{n}: idle until {c['idle_until']}, then rises")
        if not isinstance(cap, int):
            errs.append(f"{n}: no cap (the value at which it is lost)")
            continue
        if per and per > 0:
            rnd = max(1, math.ceil((cap - start) / per))
            extra = f" (faster if {c['extra_if']})" if c.get("extra_if") else ""
            print(f"{n}: caps in round {rnd} if nobody acts{extra}")
            if rnd < 2:
                warns.append(f"{n}: caps in round {rnd}; the party gets no turn to answer it")
        else:
            print(f"{n}: does not rise on its own")
        if not c.get("lowered_by"):
            warns.append(f"{n}: no lowered_by; name a PC action that pushes it down")
    for dl in d.get("deadlines") or []:
        print(f"deadline round {dl.get('round', '?')}: {dl.get('what', '?')}")
    report(errs, warns, f"{len(counters)} counters")


INTERROGATE_TRUTH = ("true", "half", "believed", "false")


def cmd_interrogate(a):
    """Interrogation ladder JSON: rungs of ascending dc, each with a fact and a truth tag; non-true rungs want real and revealed_at."""
    d = load_json(a.file)
    rungs = d.get("rungs", []) if isinstance(d, dict) else d
    if not rungs:
        die("no rungs")
    errs, warns, last = [], [], None
    for r in rungs:
        dc, t = r.get("dc"), str(r.get("truth", "")).lower()
        label = f"DC {dc}"
        if not isinstance(dc, int):
            errs.append(f"{label}: dc must be a number")
        elif last is not None and dc <= last:
            errs.append(f"{label}: DCs must go up rung by rung (after DC {last})")
        last = dc if isinstance(dc, int) else last
        if not r.get("fact"):
            errs.append(f"{label}: no fact")
        if t not in INTERROGATE_TRUTH:
            errs.append(f"{label}: truth {t or 'missing'}; use " + ", ".join(INTERROGATE_TRUTH))
        elif t != "true":
            for k, why in (("real", "what is actually so"), ("revealed_at", "where the party learns the real story")):
                if not r.get(k):
                    warns.append(f"{label}: {t} with no {k} ({why})")
    report(errs, warns, f"{len(rungs)} rungs")


SITE_SIGNS = 2


def cmd_site(a):
    """Site prep JSON: location, entries, upkeep, ecology, visitors; doors, drops, treasure, rumours; a clock with signs."""
    if a.bluffs is not None:
        return site_bluffs(a)
    if a.signs:
        return site_signs(load_json(a.file))
    if a.recorrupt is not None:
        return site_recorrupt(a)
    if a.edge or a.ward:
        return site_edge_ward(a)
    if a.lint or a.upkeep or a.threats:
        return site_stronghold_extra(a)
    if not a.file:
        die("site needs a file, or --recorrupt DAYS")
    d = load_json(a.file)
    errs, warns = [], []
    if not d.get("location"):
        errs.append("no location: where the site is and how the party hears of it")
    entries = d.get("entries") or []
    if not entries:
        errs.append("no entries: how the party gets in")
    elif len(entries) < 2:
        warns.append("one entry; give a second way in (or out)")
    for k, why in (("upkeep", "who keeps the light and order"), ("ecology", "what eats, drinks and sleeps here"),
                   ("visitors", "who comes and goes")):
        if not d.get(k):
            warns.append(f"no {k} ({why})")
    for x in d.get("doors") or []:
        if x.get("locked") and not (x.get("lock") and x.get("beyond")):
            warns.append(f"door {x.get('name', '?')}: locked, wants lock (who holds the key) and beyond (why it is locked)")
    for x in d.get("drops") or []:
        if not (x.get("depth") and x.get("bottom")):
            warns.append(f"drop {x.get('name', '?')}: wants depth and bottom")
    for x in d.get("treasure") or []:
        if not x.get("guard"):
            warns.append(f"treasure {x.get('name', '?')}: no guard")
    for x in d.get("rumours") or []:
        if not isinstance(x.get("true"), bool):
            warns.append(f"rumour {x.get('text', '?')!r}: mark true: true or false")
    clock = d.get("clock")
    if clock is not None:
        turns, signs = clock.get("turns"), clock.get("signs") or []
        if not isinstance(turns, int) or turns < 1:
            errs.append(f"clock turns {turns!r}, want 1 or more")
        else:
            if len(signs) < SITE_SIGNS:
                warns.append(f"clock has {len(signs)} signs; give {SITE_SIGNS}+ so the party sees it coming")
            for s in signs:
                at = s.get("turn") if isinstance(s, dict) else None
                if isinstance(at, int) and at >= turns:
                    warns.append(f"sign at turn {at} is at or past the end ({turns}); a sign must come before it")
    if d.get("lair") or d.get("owner"):
        site_lair(d, errs, warns)
    if a.snitch:
        site_snitch(d, warns)
    prior_party_check(d.get("prior_party"), "site", warns)
    site_factions(d, warns)
    site_castle(d, warns)
    if a.food:
        site_food(d, a, warns)
    if a.purpose:
        site_purpose(d, a.purpose, warns)
    if a.water:
        site_water(d, warns)
    if a.stronghold:
        site_stronghold(d, warns)
    if a.access:
        site_access(d, a.access, warns)
    report(errs, warns, f"site {d.get('location', '?')}, {len(entries)} entries")


def cmd_carry(a):
    """Carry-over foes per named group between fights: next wave is start minus killed; fleers come back as a return wave."""
    f = Path(a.file)
    d = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    g = d.get(a.group)
    if a.start is not None:
        g = {"start": a.start, "killed": 0, "fled": 0}
    if g is None:
        die(f"no group {a.group!r}; set it with --start N")
    g["killed"] += a.killed
    g["fled"] += a.fled
    if g["killed"] + g["fled"] > g["start"]:
        die(f"{a.group}: killed and fled ({g['killed'] + g['fled']}) exceed the start ({g['start']})")
    d[a.group] = g
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(d, indent=1), encoding="utf-8")
    left = g["start"] - g["killed"]
    print(f"{a.group}: started {g['start']}, killed {g['killed']}, fled {g['fled']}; next wave {left}")
    if g["fled"]:
        print(f"  {g['fled']} of them fled: they come back as a return wave, warned")
    if a.resources:
        carry_resources(a, g)
        f.write_text(json.dumps(d, indent=1), encoding="utf-8")


def chase_pursuit(a, rng):
    """Overland pursuit: each hour (station) d20+pursuer vs d20+quarry track; pursuers win, lead -1; quarry wins, +1."""
    if a.lead < 1 or a.stations < 1:
        die("--lead and --stations at least 1")
    pw = sum(1 for x in range(1, 21) for y in range(1, 21) if x + a.pursuer > y + a.quarry) / 400
    qw = sum(1 for x in range(1, 21) for y in range(1, 21) if y + a.quarry > x + a.pursuer) / 400
    dist, caught = {a.lead: 1.0}, 0.0
    for h in range(1, a.stations + 1):
        nxt = {}
        for lead, p in dist.items():
            for d, q in ((-1, pw), (1, qw), (0, 1 - pw - qw)):
                nxt[lead + d] = nxt.get(lead + d, 0) + p * q
        caught += nxt.pop(0, 0.0)
        dist = nxt
        print(f"station {h}: caught by now {caught:.1%}")
    print(f"pursuers win an hour {pw:.0%}, quarry {qw:.0%}; catch odds over {a.stations} stations {caught:.1%} (exact)")
    lead = a.lead
    for h in range(1, a.stations + 1):
        x, y = rng.randint(1, 20) + a.pursuer, rng.randint(1, 20) + a.quarry
        lead += (y > x) - (x > y)
        if lead <= 0:
            print(f"sample: caught at station {h}")
            return
    print(f"sample: not caught; lead {lead} after {a.stations} stations")


def chase_legs(a, rng):
    """Legged chase: each PC runs each leg; a failed approach costs a round, an attack or damage; complications pass on."""
    d = load_json(a.legs)
    legs = d.get("legs", []) if isinstance(d, dict) else d
    if not legs:
        die("no legs")
    names = [l.get("name") for l in legs]
    if a.start:
        if a.start not in names:
            die(f"--start {a.start!r} is not a leg: " + ", ".join(map(str, names)))
        legs = legs[names.index(a.start):]
    totals = []
    for pc in range(1, a.party + 1):
        rounds, notes, pending = 0, [], 0
        for leg in legs:
            aps = leg.get("approaches") or []
            if not aps:
                die(f"leg {leg.get('name')}: no approaches")
            ap = min(aps, key=lambda x: x.get("dc", 99))
            rounds += leg.get("rounds", 1)
            roll = rng.randint(1, 20)
            ok = roll + a.bonus >= ap.get("dc", 10) + pending
            pending = 0
            if not ok:
                fail = str(ap.get("fail", "round"))
                if fail == "round":
                    rounds += 1
                elif fail == "attack":
                    notes.append(f"{leg.get('name')}: takes an attack")
                elif fail.startswith("damage:"):
                    dice = fail[7:]
                    try:
                        n, _, s = dice.partition("d")
                        dmg = sum(rng.randint(1, int(s)) for _ in range(int(n or 1)))
                    except ValueError:
                        die(f"bad fail {fail!r}; use round, attack or damage:XdY")
                    notes.append(f"{leg.get('name')}: {dmg} damage")
                if leg.get("complications"):
                    pending = 2
                    notes.append(f"{leg.get('name')}: complication passed on (+2 DC to the next check)")
        totals.append(rounds)
        print(f"PC {pc}: {rounds} rounds" + ("; " + "; ".join(notes) if notes else ""))
    print(f"slowest PC: {max(totals)} rounds since the alarm"
          f" (feed it to: tt.py alert waves --since-alarm {max(totals)} --schedule ...)")


def alert_noise(a):
    """Noise before the alarm: hidden for --quiet rounds, a checker sets off at --check, arrives at --arrive."""
    if a.quiet is None or a.check is None or a.arrive is None or a.round is None:
        die("alert noise wants --quiet, --check, --arrive and --round")
    if not 0 <= a.quiet < a.check <= a.arrive:
        die("want --quiet < --check <= --arrive")
    r = a.round
    if r <= a.quiet:
        state = f"hidden; {a.check - r} round(s) of noise before someone comes to check"
    elif r < a.check:
        state = f"heard; a checker sets off in round {a.check}"
    elif r < a.arrive:
        state = f"checker coming; here in round {a.arrive}"
    else:
        state = "checker here: bluff them or the alarm goes up (alert raise)"
    print(f"round {r}: {state}")


def alert_waves(a):
    """What has arrived by --since-alarm R from a 'ROUND:what' schedule; COUNTxFOE entries get XP via plan_waves."""
    import re
    from types import SimpleNamespace
    if a.pool is not None:
        return alert_pool(a)
    if a.since_alarm is None or not a.schedule:
        die("alert waves wants --since-alarm and --schedule 'ROUND:what,...'")
    items = []
    for part in a.schedule.split(","):
        rnd, _, what = part.strip().partition(":")
        if not rnd.strip().isdigit() or not what.strip():
            die(f"bad schedule entry {part!r}; write ROUND:what")
        items.append((int(rnd), what.strip()))
    items.sort()
    here = [w for w in items if w[0] <= a.since_alarm]
    for rnd, what in here:
        print(f"arrived (round {rnd}): {what}")
    nxt = [w for w in items if w[0] > a.since_alarm]
    if nxt:
        print(f"next: round {nxt[0][0]}: {nxt[0][1]}")
    if not here:
        print(f"nothing has arrived by round {a.since_alarm}")
    counted = [f"{r}:{w}" for r, w in here if re.fullmatch(r"\d+x\S+", w)]
    if counted and a.level and a.system:
        ns = SimpleNamespace(wave=counted, prep=None, pool=None, morale="-", smart=False, escape=None,
                             system=a.system, level=a.level)
        _, xp, _ = plan_waves(ns)
        print(f"arrived XP: {xp} (add it to the last fight)")


# ---- 0.26.0 additions live next to the commands they extend (pacing, puzzle, prep, rest, wander).
# ---- 0.25.0: routes, schedules, noise, teleports, hooks, boons, rituals and clocks (all numbers ours) ----

ROUTE_CAP = 200  # stop listing paths past this many; our number


def route_errors(rooms):
    """--routes: every simple path from an entry to a goal room (goal: true; else exit: true), with the XP met
    on it (room xp) and the biggest single fight once alarm_to foes join their target room."""
    by = {r.get("name", "?"): r for r in rooms}
    errs, warns = [], []
    goals = {n for n, r in by.items() if r.get("goal")} or {n for n, r in by.items() if r.get("exit")}
    if not goals:
        return ["--routes: mark a room goal: true (or exit: true)"], []
    joined = {n: int(r.get("xp", 0)) for n, r in by.items()}
    for n, r in by.items():
        t = r.get("alarm_to")
        if not t:
            continue
        if t not in by:
            errs.append(f"{n}: alarm_to {t}, no such room")
            continue
        joined[t] += int(r.get("xp", 0))
        warns.append(f"{n}: on alarm its foes join {t}; that fight becomes {joined[t]} XP")
    paths = []

    def walk(path):
        if len(paths) >= ROUTE_CAP:
            return
        if path[-1] in goals:
            paths.append(path)
            return
        for nx in by[path[-1]].get("exits") or []:
            if nx in by and nx not in path:
                walk(path + [nx])

    for e in entry_rooms(rooms):
        if e in by:
            walk([e])
    if not paths:
        errs.append("--routes: no path from an entry reaches " + ", ".join(sorted(goals)))
    for p in paths:
        xp = sum(int(by[x].get("xp", 0)) for x in p)
        top = max(joined[x] for x in p)
        print(f"route {' > '.join(p)}: {xp} XP, biggest fight {top} XP")
    return errs, warns


SCHEDULE_SURPRISE = {"asleep": "party surprises them", "idle": "normal initiative",
                     "patrol": "they are alert, no surprise", "rite": "busy, party surprises them"}
SCHEDULE_LETHAL = 1 / 3  # warn when a lethal activity comes up this often or more; our number


def schedule_errors(rooms):
    """--schedule: room schedule {activity: weight}, lethal: [activities]; print odds and surprise per result."""
    errs, warns = [], []
    for r in rooms:
        s = r.get("schedule")
        if not s:
            continue
        n = r.get("name", "?")
        if not isinstance(s, dict) or not all(isinstance(v, int) and v > 0 for v in s.values()):
            errs.append(f"{n}: schedule wants {{activity: weight}} with whole weights above 0")
            continue
        tot = sum(s.values())
        for act, w in s.items():
            print(f"{n}: {act} {w}/{tot} ({100 * w / tot:.0f}%), {SCHEDULE_SURPRISE.get(act, 'normal initiative')}")
        lethal = [x for x in r.get("lethal") or [] if x in s]
        for x in r.get("lethal") or []:
            if x not in s:
                errs.append(f"{n}: lethal {x} is not in its schedule")
        odds = sum(s[x] for x in lethal) / tot
        if lethal and odds >= SCHEDULE_LETHAL:
            warns.append(f"{n}: arrival lands in a lethal window ({', '.join(lethal)}) {100 * odds:.0f}% of the time;"
                         " give a warning sign or lower the weight")
    return errs, warns


def muffle_report(rooms):
    """--muffle: a room with noise: true is heard one exit away unless either room has muffled: true."""
    by = {r.get("name", "?"): r for r in rooms}
    adj = {n: set() for n in by}
    for n, r in by.items():
        for x in r.get("exits") or []:
            if x in by:
                adj[n].add(x)
                adj[x].add(n)
    for n, r in by.items():
        if not r.get("noise"):
            continue
        if r.get("muffled"):
            print(f"{n}: noise stays in the room (muffled)")
            continue
        heard = sorted(x for x in adj[n] if not by[x].get("muffled"))
        damp = sorted(x for x in adj[n] if by[x].get("muffled"))
        print(f"{n}: noise heard in {', '.join(heard) or 'no room'}" + (f"; damped by {', '.join(damp)}" if damp else ""))
    if not any(r.get("noise") for r in rooms):
        return ["--muffle: no room has noise: true"], []
    return [], []


def teleport_errors(rooms):
    """--teleport: room teleport: [targets] is a random table; every target must still reach a room with
    exit: true by exits or more teleports, and the node should name a bypass the party can learn."""
    by = {r.get("name", "?"): r for r in rooms}
    errs, warns = [], []
    exits = {n for n, r in by.items() if r.get("exit")}
    if not exits:
        return ["--teleport: mark a room exit: true"], []

    def reach(start):
        seen, todo = set(), [start]
        while todo:
            x = todo.pop()
            if x in seen or x not in by:
                continue
            seen.add(x)
            todo += list(by[x].get("exits") or []) + list(by[x].get("teleport") or [])
        return seen

    nodes = 0
    for n, r in by.items():
        tbl = r.get("teleport")
        if not tbl:
            continue
        nodes += 1
        print(f"{n}: {len(tbl)} results, each {100 / len(tbl):.0f}%")
        for t in tbl:
            if t not in by:
                errs.append(f"{n}: teleport target {t}, no such room")
            elif not reach(t) & exits:
                errs.append(f"{n}: a roll of {t} strands the party; no way from it to an exit")
        if not r.get("bypass"):
            warns.append(f"{n}: teleport node with no bypass; let the party learn a way to steer or skip it")
    if not nodes:
        errs.append("--teleport: no room has a teleport table")
    return errs, warns


def hook_errors(rooms):
    """--hooks: room hooks [{name, dc, later}]; a hook the party must notice (dc) needs later: what happens if
    they miss or ignore it, so the event still fires or resolves on its own."""
    errs, warns, n_hooks = [], [], 0
    for r in rooms:
        for h in r.get("hooks") or []:
            n_hooks += 1
            nm = f"{r.get('name', '?')}: hook {h.get('name', '?')}"
            if h.get("later"):
                continue
            if h.get("dc") is not None:
                warns.append(f"{nm} is gated by a check (dc {h['dc']}) with no later; let it fire or resolve on its own")
            else:
                warns.append(f"{nm} has no later; say how it resolves if ignored")
    if not n_hooks:
        errs.append("--hooks: no room has hooks")
    return errs, warns


def rooms_extras(a, rooms):
    errs, warns = [], []
    for flag, fn in (("routes", route_errors), ("schedule", schedule_errors), ("muffle", muffle_report),
                     ("teleport", teleport_errors), ("hooks", hook_errors)):
        if getattr(a, flag, False):
            e, w = fn(rooms)
            errs += e
            warns += w
    return errs, warns


BUFF_MULT = 1.5  # foes with advantage from a standing object count this much more XP; our number


def scale_foes(spec, party):
    """'3:0,6:1,8:2': foes added at each party-size breakpoint; the highest breakpoint at or under the party wins."""
    try:
        pts = sorted((int(p), int(q)) for p, q in (x.split(":") for x in spec.split(",") if x.strip()))
    except ValueError:
        die(f"bad --scale {spec!r} (use SIZE:ADD,..., e.g. 3:0,6:1,8:2)")
    best = 0
    for size, add in pts:
        if party >= size:
            best = add
    return best


TREASURE_PAR = 100  # par wealth a PC = this x level squared, in gp; our own curve


def cmd_treasure_gap(a):
    """Gold to pay out per PC so the party reaches par wealth for its level (our curve)."""
    if not 1 <= a.level <= 20:
        die("level must be 1 to 20")
    par = TREASURE_PAR * a.level * a.level
    each = a.party_gold / a.party
    gap = max(0, par - each)
    print(f"par wealth at level {a.level}: {par} gp a PC (our curve, {TREASURE_PAR} x level squared)")
    print(f"party has {a.party_gold} gp, {each:.0f} a PC; pay out {gap:.0f} a PC ({gap * a.party:.0f} total)")
    if each > par * 1.5:
        print(f"warn: {each:.0f} a PC is over 1.5 x par; hold treasure back for a while")


RITUAL_TIERS = ("minor", "moderate", "serious", "grave", "dire")


def cmd_ritual(a):
    """Misfortune check for a ritual attempt: rolled when untrained, interrupted or level 5+; the target and the
    severity tier climb with level and with each of those. Our own ladder."""
    if not 1 <= a.level <= 10:
        die("ritual level must be 1 to 10")
    if not (a.untrained or a.interrupted or a.level >= 5):
        print(f"level {a.level} ritual, trained, uninterrupted: no misfortune roll")
        return
    tier = min((a.level - 1) // 3 + int(a.untrained) + int(a.interrupted), len(RITUAL_TIERS) - 1)
    target = min(19, 2 + a.level + 2 * int(a.untrained) + 3 * int(a.interrupted))
    why = [w for w, on in (("untrained", a.untrained), ("interrupted", a.interrupted), ("level 5+", a.level >= 5)) if on]
    print(f"level {a.level} ritual ({', '.join(why)}): misfortune on d20 {target} or less"
          f" ({100 * target / 20:.0f}%), severity {RITUAL_TIERS[tier]}")


def doom_stages(a):
    """--stages birth:7,growth:90,formed: days per stage; --acts N --accelerant D cuts D days per act from each
    timed stage (1 day floor). The last stage has no length; once there the threat spreads."""
    day = 0
    parts = [x.strip() for x in a.stages.split(",") if x.strip()]
    if len(parts) < 2:
        die("--stages wants 2+ stages, e.g. birth:7,growth:90,formed")
    for i, p in enumerate(parts):
        name, _, d = p.partition(":")
        if i == len(parts) - 1:
            print(f"{name}: from day {day}; spreads outward from here")
            break
        if not d.isdigit():
            die(f"stage {p!r} wants NAME:DAYS (only the last stage has no days)")
        d = max(1, int(d) - a.acts * a.accelerant)
        print(f"{name}: day {day} to {day + d}")
        day += d
    if a.acts:
        print(f"{a.acts} evil act(s) inside it, each cutting {a.accelerant} day(s) from every timed stage")


def doom_renewal(a):
    """--renewal PERIOD --streak K: the binding is recast every PERIOD days; each recast gives the prisoner a save,
    a missed recast frees it, K unbroken recasts make it permanent."""
    p, k = a.renewal, a.streak
    if p < 1 or k < 1:
        die("--renewal and --streak must be 1 or more")
    for i in range(1, k + 1):
        print(f"recast {i} by day {i * p}: the prisoner gets a save; missed, it goes free")
    print(f"permanent after {k} unbroken recasts (day {k * p})")


def chase_collapse(a):
    """--collapse FEET to safety; the edge starts --head-start feet behind, moves --edge-speed a round and
    --accel more each round; the party moves --speed a round."""
    if min(a.collapse, a.speed) < 1:
        die("--collapse and --speed must be 1 or more")
    rounds_safe = -(-a.collapse // a.speed)
    gap, edge, caught = a.head_start, a.edge_speed, None
    for r in range(1, rounds_safe + 1):
        gap += a.speed - edge
        if gap <= 0 and r < rounds_safe:
            caught = r
            break
        edge += a.accel
    print(f"safety in {rounds_safe} round(s) at {a.speed} ft a round")
    if caught:
        print(f"warn: the edge catches the party in round {caught}; give a dash, a shortcut or a closer safe spot")
    else:
        print(f"the edge does not catch them ({max(gap, 0)} ft behind when they reach safety)")


def cmd_boons(a):
    """Boons JSON {boons: [{name, once_per_pc, xp}], pcs: [{name, level, xp, boons: [names]}]}: a once-per-PC
    boon taken twice fails (--once-per-pc makes every boon once); boon XP lifting a PC 2+ levels (5e) warns."""
    d = load_json(a.file)
    defs = {b.get("name"): b for b in d.get("boons") or []}
    errs, warns = [], []
    for pc in d.get("pcs") or []:
        n, got = pc.get("name", "?"), pc.get("boons") or []
        for b in sorted(set(got)):
            if b not in defs:
                errs.append(f"{n}: boon {b} is not in boons")
            elif got.count(b) > 1 and (defs[b].get("once_per_pc") or a.once_per_pc):
                errs.append(f"{n}: {b} taken {got.count(b)} times; it is once per character (redraw)")
        lump = sum(int(defs.get(b, {}).get("xp", 0)) for b in got)
        lv = max(1, min(20, int(pc.get("level", 1))))
        xp = int(pc.get("xp", LEVEL_XP_5E[lv - 1]))
        old = sum(1 for t in LEVEL_XP_5E if t <= xp)
        new = sum(1 for t in LEVEL_XP_5E if t <= xp + lump)
        if new - old >= 2:
            warns.append(f"{n}: boon XP {lump} jumps level {old} to {new}; spread it over sessions")
    report(errs, warns, f"{len(d.get('pcs') or [])} PC(s), {len(defs)} boon(s)")


ADVENTURE_PILLARS = ("combat", "social", "explore", "either")


def cmd_adventure(a):
    """Adventure JSON {scenes: [{name, pillar, optional}]}: --pillars counts required and optional scenes per
    pillar; warns when combat or social is missing, one pillar holds over half, or nothing is optional."""
    if a.kinds:
        return adventure_kinds(a)
    if a.false_patron:
        return adventure_false_patron(a)
    if a.matrix:
        return adventure_matrix(a)
    if a.day:
        return adventure_day(a)
    if a.elements or a.info or a.twists or a.epilogue or a.hook:
        d = load_json(a.file)
        errs, warns = [], []
        if a.elements:
            adventure_elements(d, warns)
        if a.info:
            adventure_info(d, warns)
        adventure_seed(d, a, errs, warns)
        return report(errs, warns, "adventure" + "".join(" " + k for k in ("elements", "info", "twists", "epilogue", "hook")
                                                         if getattr(a, k)))
    scenes = load_list(a.file, "scenes")
    errs, warns, req, opt = [], [], {}, {}
    for s in scenes:
        p = s.get("pillar")
        if a.pacing and p is None:
            continue
        if p not in ADVENTURE_PILLARS:
            errs.append(f"{s.get('name', '?')}: pillar {p!r}, use " + ", ".join(ADVENTURE_PILLARS))
            continue
        box = opt if s.get("optional") else req
        box[p] = box.get(p, 0) + 1
    if a.pillars:
        for p in ADVENTURE_PILLARS:
            print(f"{p}: {req.get(p, 0)} required, {opt.get(p, 0)} optional")
    for s in scenes:
        c = s.get("check")
        if isinstance(c, dict) and c.get("success") and c.get("success") == c.get("fail"):
            warns.append(f"{s.get('name', '?')}: both outcomes of the check lead to {c['success']}; "
                         "a fake choice, give failure its own place or cost")
    tot = len(scenes)
    pillarless = a.pacing and not any(s.get("pillar") for s in scenes)
    for p in () if pillarless else ("combat", "social"):
        if not req.get(p, 0) + opt.get(p, 0) + req.get("either", 0) + opt.get("either", 0):
            warns.append(f"no {p} scene; a player who likes {p} gets nothing")
    for p in ("combat", "social", "explore"):
        v = req.get(p, 0) + opt.get(p, 0)
        if tot >= 4 and v * 2 > tot:
            warns.append(f"{v} of {tot} scenes are {p}; mix in the other pillars")
    if not opt and not a.pacing:
        warns.append("no optional scene; give the players a choice of what to skip")
    if a.pacing:
        adventure_pacing(scenes, a.pacing, errs, warns)
    report(errs, warns, f"{tot} scenes")


def adventure_pacing(scenes, shape, errs, warns):
    """Fight difficulties against a shape. pendulum: hard and easy swing back and forth; pit: an easy run,
    one spike, then a plateau (a spike two bands over the run needs escape: true); vise: never easier, no rest."""
    ds = [(s.get("name", "?"), DIFF_RANK[s["difficulty"]]) for s in scenes
          if s.get("difficulty") in DIFF_RANK and not s.get("rest")]
    rests = [s.get("name", "?") for s in scenes if s.get("rest")]
    if len(ds) < 3:
        errs.append(f"{len(ds)} rated scenes; --pacing wants 3+ with difficulty:")
        return
    r = [v for _, v in ds]
    print(f"{shape}: " + " > ".join(f"{n} ({v})" for n, v in ds))
    if shape == "pendulum":
        if max(r) - min(r) < 2:
            warns.append("pendulum swings less than two bands; make the hard fights hard and the easy ones easy")
        for i in range(2, len(r)):
            if (r[i] - r[i - 1]) * (r[i - 1] - r[i - 2]) > 0:
                warns.append(f"{ds[i][0]}: third step the same way in a row; a pendulum should swing back")
    elif shape == "pit":
        top = r.index(max(r))
        if top == 0:
            warns.append("pit opens on its hardest fight; start with an easy run")
        if any(v > r[0] + 1 for v in r[:top]):
            warns.append("the run before the spike is not easy; keep it within a band of the opening fight")
        if any(v < max(r) - 1 for v in r[top + 1:]):
            warns.append("after the spike the fights drop back down; a pit keeps a plateau near the spike")
        sp = next(s for s in scenes if s.get("name", "?") == ds[top][0])
        if top and max(r) - min(r[:top]) >= 2 and not sp.get("escape"):
            warns.append(f"{ds[top][0]}: spike two bands over the run with no escape: true; give a way out")
    else:
        for i in range(1, len(r)):
            if r[i] < r[i - 1]:
                warns.append(f"{ds[i][0]}: easier than {ds[i - 1][0]}; a vise only tightens")
        if rests:
            warns.append(f"vise with a rest ({', '.join(rests)}); the squeeze should not let up")


WANDER_KINDS = ("nothing (near miss: a sound, a track)", "encounter", "event", "discovery")


def wander_split(spec):
    """--split 3/2/2/1: one die whose faces divide into nothing, encounter, event, discovery."""
    try:
        parts = [int(x) for x in spec.split("/")]
    except ValueError:
        parts = []
    if len(parts) != 4 or min(parts) < 0 or sum(parts) < 2:
        die("--split wants four counts like 3/2/2/1")
    n, lo = sum(parts), 1
    print(f"one d{n}:")
    for k, c in zip(WANDER_KINDS, parts):
        if c:
            print(f"  {lo}{'-' + str(lo + c - 1) if c > 1 else ''}: {k} ({c / n:.0%})")
        lo += c
    if parts[1] * 2 > n:
        print(f"warn: encounters are {parts[1] / n:.0%} of results; most checks become fights")


PUZZLE_COST = {"minor": 0.1, "moderate": 0.3, "deadly": 0.6}  # share of max HP per wrong try, our numbers


def cmd_puzzle(a):
    """Puzzle rooms JSON {puzzles: [...]}: a deadly puzzle needs a warning; parts and the order clue are placed;
    3+ hints, not all GM-voiced at the start; needed items are in --have; K wrong tries cannot kill a PC of
    --hp; a critical-path puzzle opens a door or has fail_forward."""
    if a.encode is not None:
        print(puzzle_encode(a.encode, a.shift))
        return
    if not a.file:
        die("puzzle needs a file, or --encode TEXT")
    pz = load_list(a.file, "puzzles")
    places = {q.get("at") for q in pz if q.get("at")} | {pt.get("at") for q in pz for pt in q.get("parts") or []}
    have = {x.strip().lower() for x in (a.have or "").split(",") if x.strip()}
    errs, warns = [], []
    for q in pz:
        n = q.get("name", "?")
        puzzle_kinds(q, places, errs, warns)
        if q.get("deadly") and not q.get("warning"):
            errs.append(f"{n}: deadly with no warning: (a sign or safe test the party can find first)")
        parts = q.get("parts") or []
        for pt in parts:
            if not pt.get("at"):
                errs.append(f"{n}: part {pt.get('name', '?')} has no at: (where the party finds it)")
        if parts and q.get("order_clue_at") is None:
            warns.append(f"{n}: parts with no order_clue_at; how do players learn the order?")
        elif q.get("order_clue_at") in {pt.get("at") for pt in parts}:
            warns.append(f"{n}: the order clue sits with a part; place it apart so finding it is its own step")
        hints = q.get("hints") or []
        if len(hints) < 3 and q.get("kind") not in ("cipher", "riddle"):
            warns.append(f"{n}: {len(hints)} hint(s); want 3 rising ones (all is here, most things matter, things combine)")
        if len(hints) >= 2 and all(h.get("source", "gm") == "gm" for h in hints[:2]):
            warns.append(f"{n}: first hints are the GM talking; let an NPC or the room give them first")
        if a.stall_after and hints:
            print(f"{n}: " + ", ".join(f"hint {i + 1} after {a.stall_after * (i + 1)} wrong tries" for i in range(len(hints))))
        if have:
            for it in q.get("needs") or []:
                if it.lower() not in have:
                    errs.append(f"{n}: needs {it} and the party cannot have it before this room")
        cost, tries = q.get("wrong_cost"), q.get("tries")
        if cost:
            if cost not in PUZZLE_COST:
                errs.append(f"{n}: wrong_cost {cost!r}, use " + ", ".join(PUZZLE_COST))
            elif not tries:
                warns.append(f"{n}: wrong tries cost {cost} with no tries: limit; flailing can kill")
            elif a.hp and PUZZLE_COST[cost] * a.hp * tries >= a.hp:
                errs.append(f"{n}: {tries} wrong tries at {cost} take {PUZZLE_COST[cost] * a.hp * tries:.0f} of {a.hp} HP")
        if q.get("critical") and q.get("reward") != "door" and not q.get("fail_forward"):
            warns.append(f"{n}: on the critical path with no door reward and no fail_forward; a stuck table stops here")
    report(errs, warns, f"{len(pz)} puzzles")


def wander_from_rooms(path):
    """Foes with patrol: true leave their room for the wandering table and drop out of the room's total."""
    rooms = load_list(path, "rooms")
    rows = []
    for r in rooms:
        for f in r.get("foes") or []:
            if f.get("patrol"):
                rows.append(f"{len(rows) + 1}: {f.get('name', '?')} (from {r.get('name', '?')}, {f.get('xp', 0)} XP)")
    if not rows:
        die("--from-rooms: no foe has patrol: true")
    print("wandering table from patrols (not counted in their rooms):")
    for x in rows:
        print("  " + x)
    for r in rooms:
        foes = r.get("foes") or []
        stay = [f for f in foes if not f.get("patrol")]
        if len(stay) < len(foes):
            print(f"{r.get('name', '?')}: {len(stay)} foe(s) stay, {sum(int(f.get('xp', 0)) for f in stay)} XP")


def site_recorrupt(a):
    """A cleansed node reverts after DAYS, N days sooner per living villain (1 day floor); an interrupted
    ritual restarts the clock."""
    if a.recorrupt < 1:
        die("--recorrupt must be 1 or more")
    for live in range(a.live, -1, -1):
        print(f"{live} villain(s) alive: the node reverts on day {max(1, a.recorrupt - a.minus_per_live * live)}")
    print("interrupting the ritual restarts the clock")


def trap_reset_errors(traps):
    """--reset: a trap with guards: PUZZLE must say how it resets (reset) and whether the party may try again (retry)."""
    out = []
    for t in traps:
        if t.get("guards"):
            for f in ("reset", "retry"):
                if not t.get(f):
                    out.append(f"{t.get('name') or '?'}: guards {t['guards']} with no {f}; say how a failed try plays out")
    return out



# ---- 0.28.0: vehicles, reward ladder, spell forge, market bands, tax, city change clocks (numbers ours) ----

VEHICLE_ROLL = "d6: 1-2 first part, 3-4 second, 5-6 third"


def vehicle_parts(card):
    parts = card.get("parts") or {}
    if len(parts) != 3:
        die(f"a vehicle wants exactly three parts (e.g. hull, drive, crew), found {len(parts)}")
    return parts


def cmd_vehicle(a):
    """Vehicle card JSON {name, parts: {part: {hp, max, function}}}: three parts; a part at 0 loses its function."""
    f = Path(a.card)
    card = load_json(f)
    parts = vehicle_parts(card)
    names = list(parts)
    errs, warns = [], []
    if a.action == "hit":
        if a.damage is None or a.damage < 0:
            die("vehicle hit needs --damage N (0 or more)")
        if a.part:
            if a.part not in parts:
                die(f"part {a.part!r} not on the card; parts: {', '.join(names)}")
            name = a.part
        else:
            import random
            r = random.Random(a.seed).randint(1, 6)
            name = names[(r - 1) // 2]
            print(f"hit location d6 {r}: {name}")
        p = parts[name]
        p["hp"] = max(0, int(p.get("hp", 0)) - a.damage)
        print(f"{name} takes {a.damage}: {p['hp']}/{p.get('max', '?')}")
        if p["hp"] == 0:
            print(f"{name} disabled: no {p.get('function') or name} until repaired")
        f.write_text(json.dumps(card, indent=2), encoding="utf-8")
    for name, p in parts.items():
        hp, mx = p.get("hp"), p.get("max")
        if not isinstance(mx, int) or mx < 1:
            errs.append(f"{name}: no max above 0")
            continue
        if not isinstance(hp, int) or not 0 <= hp <= mx:
            errs.append(f"{name}: hp {hp!r} not between 0 and {mx}")
            continue
        if not p.get("function"):
            warns.append(f"{name}: no function (what stops working at 0)")
        print(f"{name}: {hp}/{mx}" + (f" DISABLED ({p.get('function') or name})" if hp == 0 else ""))
        if hp == 0:
            warns.append(f"{name} is at 0: {p.get('function') or name} is out")
    if all(isinstance(p.get("hp"), int) and p["hp"] == 0 for p in parts.values()):
        warns.append("every part is at 0: the vehicle is a wreck")
    report(errs, warns, f"{card.get('name', 'vehicle')}: {len(parts)} parts ({VEHICLE_ROLL})")


LADDER_STEPS = 10


def cmd_ladder(a):
    """Reward ladder from logs: each 'ladder: why' line climbs one step; step 10 pays the big reward and wraps to 1."""
    step, laps, rows = a.start, 0, []
    if not 0 <= step < LADDER_STEPS:
        die(f"--start must be 0 to {LADDER_STEPS - 1}")
    for f in a.logs:
        for line in Path(f).read_text(encoding="utf-8").splitlines():
            k, _, v = line.lstrip("-* ").partition(":")
            if k.strip().lower() != "ladder":
                continue
            step += 1
            pay = a.big if step == LADDER_STEPS else a.small
            rows.append((Path(f).name, step, v.strip() or "no note", pay))
            if step == LADDER_STEPS:
                laps += 1
                step = 0
    for name, st, why, pay in rows:
        print(f"{name}: step {st}/{LADDER_STEPS} {why} -> {pay}" + (" (wraps to 1)" if st == LADDER_STEPS else ""))
    warns = [] if rows else ["no 'ladder:' lines found"]
    report([], warns, f"{len(rows)} step(s), {laps} big reward(s) paid, now on step {step} "
           f"(next is {step + 1}{', the big one' if step + 1 == LADDER_STEPS else ''})")


# Our own prompt deck and push-your-luck odds for spell forging.
FORGE_PROMPTS = ("ember", "tide", "thorn", "echo", "veil", "iron", "gale", "bloom", "shard", "hollow", "spark",
                 "root", "mirror", "ash", "frost", "chain", "whisper", "storm", "lantern", "bone")
FORGE_RISK = 15  # mishap chance in percent added by each draw past the first


def spell_forge(a):
    """Draw prompts face down; each extra draw adds 1 power and FORGE_RISK% mishap; stop at --draws or bust."""
    import random
    if not 1 <= a.draws <= 6:
        die("--draws must be 1 to 6")
    deck = list(FORGE_PROMPTS)
    if a.file:
        deck = [l.strip() for l in Path(a.file).read_text(encoding="utf-8").splitlines()
                if l.strip() and not l.startswith("#")]
        if len(deck) < a.draws:
            die(f"deck has {len(deck)} prompts, need {a.draws}")
    rng = random.Random(a.seed)
    rng.shuffle(deck)
    drawn = []
    for i in range(a.draws):
        drawn.append(deck[i])
        risk = FORGE_RISK * i
        if risk:
            r = rng.randint(1, 100)
            if r <= risk:
                print(f"draw {i + 1}: {deck[i]} (risk {risk}%, d100 {r}): BUST, the spell goes wild; "
                      f"prompts {', '.join(drawn)} turn on the caster")
                sys.exit(1)
            print(f"draw {i + 1}: {deck[i]} (risk {risk}%, d100 {r}): holds, power {i + 1}")
        else:
            print(f"draw 1: {deck[i]} (no risk), power 1")
    nxt = FORGE_RISK * a.draws
    print(f"ok: forged with power {a.draws} from {', '.join(drawn)}; one more draw would risk {nxt}% "
          "(tablewright's own odds)")


def cmd_market(a):
    """What a settlement's market stocks, by size band: price ceiling, rare goods odds; check prices against it."""
    b = size_band(name=a.band) if a.band else size_band(population=a.population) if a.population else None
    if b is None:
        die("market needs --band NAME or --population N")
    print(f"{b['name']} ({b['lo']} to {b['hi'] if b['hi'] < 10 ** 9 else 'more'}): {b['wealth']} market, "
          f"shelf goods up to {b['ceiling']} gp, rare goods {b['rare']} (tablewright's own numbers)")
    errs, warns = [], []
    mult = 1 + AVAILABILITY[a.availability] * a.step if a.availability else 1
    if a.availability:
        print(f"availability {a.availability}: prices x{mult:g}")
    for it in a.price or []:
        name, _, cost = it.rpartition("=")
        try:
            cost = round(float(cost) * mult, 2)
        except ValueError:
            die(f"--price wants item=gp, got {it!r}")
        name = name or "item"
        if cost <= b["ceiling"]:
            print(f"{name} {cost:g} gp: on the shelf")
        elif cost <= 2 * b["ceiling"]:
            warns.append(f"{name} {cost:g} gp: above the {b['ceiling']} gp ceiling; special order, a week and a roll")
        else:
            errs.append(f"{name} {cost:g} gp: over twice the ceiling; not sold in a {b['name']}, go to a bigger place")
    report(errs, warns, f"{b['name']} market")


# Our own base upkeep in gp per day per person by lifestyle, scaled by the band's tax multiplier.
LIFESTYLE_UPKEEP = {"wretched": 0, "squalid": 0.1, "poor": 0.2, "modest": 1, "comfortable": 2, "wealthy": 4,
                    "aristocratic": 10}
TAX_SHARE = {"wretched": 0, "squalid": 0.05, "poor": 0.05, "modest": 0.1, "comfortable": 0.1, "wealthy": 0.15,
             "aristocratic": 0.2}
PERIOD_DAYS = {"day": 1, "week": 7, "month": 30, "season": 90}


def cmd_tax(a):
    """Upkeep and tax per lifestyle tier per period, scaled by the size band (or --mult)."""
    if a.collect is not None:
        return tax_collect(a)
    if a.mult is not None:
        mult, where = a.mult, f"x{a.mult:g}"
    elif a.band or a.population:
        b = size_band(name=a.band) if a.band else size_band(population=a.population)
        mult, where = b["tax"], f"{b['name']} x{b['tax']:g}"
    else:
        mult, where = 1.0, "x1"
    if a.people < 1:
        die("--people must be at least 1")
    days = PERIOD_DAYS[a.period]
    tiers = [a.lifestyle] if a.lifestyle else list(LIFESTYLE_UPKEEP)
    for t in tiers:
        up = LIFESTYLE_UPKEEP[t] * mult * days * a.people
        tax = up * (a.rate if a.rate is not None else TAX_SHARE[t])
        print(f"{t}: upkeep {up:.2f} gp, tax {tax:.2f} gp, total {up + tax:.2f} gp per {a.period}"
              f" for {a.people} ({where}; tablewright's own numbers)")


def cmd_citychange(a):
    """City change deck JSON list of clocks {name, trigger, segments, filled, active, event}: check, draw, advance."""
    if a.festival or a.yearly:
        return citychange_extra(a)
    if not a.deck:
        die("citychange ACTION DECK, or --festival / --yearly")
    f = Path(a.deck)
    d = load_json(f)
    cards = d.get("cards", []) if isinstance(d, dict) else d
    if not cards:
        die("no cards")
    errs, warns = [], []
    for c in cards:
        n = c.get("name", "?")
        if not c.get("trigger"):
            errs.append(f"{n}: a clock with no trigger (what starts it ticking)")
        if not isinstance(c.get("segments"), int) or c["segments"] < 2:
            errs.append(f"{n}: segments {c.get('segments')!r}, want 2 or more")
        if not c.get("event"):
            warns.append(f"{n}: no event (what changes in the city when it fills)")
    if a.action != "check" and errs:
        report(errs, warns, "")
    changed = False
    if a.action == "draw":
        pool = [c for c in cards if not c.get("active") and not c.get("done")]
        if not pool:
            die("every card is drawn")
        import random
        c = random.Random(a.seed).choice(pool)
        c["active"], c["filled"] = True, c.get("filled", 0)
        print(f"drawn: {c['name']} (trigger: {c['trigger']}), 0/{c['segments']}")
        changed = True
    elif a.action == "advance":
        for c in cards:
            if not c.get("active"):
                continue
            c["filled"] = min(c["segments"], c.get("filled", 0) + a.by)
            if c["filled"] >= c["segments"]:
                c["active"], c["done"] = False, True
                print(f"FILLED: {c['name']}: {c.get('event') or 'the city changes'}")
            changed = True
    if changed:
        f.write_text(json.dumps(d, indent=2), encoding="utf-8")
    for c in cards:
        state = "done" if c.get("done") else "active" if c.get("active") else "in the deck"
        print(f"{c.get('name', '?')}: {c.get('filled', 0)}/{c.get('segments', '?')} {state}")
    report(errs, warns, f"{len(cards)} city change clock(s), {sum(bool(c.get('active')) for c in cards)} active")


# 0.31.0: retreats, allies, captures, outnumbered morale, exposure, endings, legacy items. Numbers are ours.
def retreat_ally(a, res, notes):
    """--retreat FOE:SHARE awards a share of a foe's XP when it leaves; --ally-at R:NAME joins at round R."""
    warns = []
    for spec in a.retreat or []:
        foe, _, share = spec.partition(":")
        try:
            share = float(share)
        except ValueError:
            die(f"bad --retreat {spec!r} (use FOE:SHARE, e.g. 5:0.5 leaves at half HP)")
        if not 0 < share < 1:
            die("--retreat SHARE is between 0 and 1 (HP share left when the foe leaves)")
        if foe not in a.foe:
            warns.append(f"--retreat {foe}: no --foe {foe} in this fight")
            continue
        xp, _ = foe_xp(a.system, foe, a.level)
        got = round((xp or 0) * (1 - share))
        res.setdefault("retreat", []).append({"foe": foe, "share": share, "xp_now": got, "xp_later": (xp or 0) - got})
        notes.append(f"retreat {foe} at {share:.0%} HP: award {got} XP now, {(xp or 0) - got} when it returns"
                     f" (log it with carry as a returner)")
    for spec in a.ally_at or []:
        rnd, _, name = spec.partition(":")
        if not rnd.isdigit() or not name:
            die(f"bad --ally-at {spec!r} (use ROUND:NAME)")
        cond = f" if {a.ally_if}" if a.ally_if else ""
        notes.append(f"ally {name} joins at round {rnd}{cond}")
        if int(rnd) > a.rounds:
            warns.append(f"ally {name} joins at round {rnd}, after the {a.rounds} rounds the fight should last;"
                         " bring them in sooner or they never matter")
        if not a.ally_if:
            warns.append(f"ally {name} with no --ally-if: name the flag (a rescue, a deal) that earns the help")
    return warns


def capture_outcome(a):
    """tpk --capture ROOM: the party wakes as prisoners instead of dying."""
    print(f"capture: the party wakes in {a.capture}, alive, at 1 HP, bound or locked in")
    if a.taken:
        print("taken: " + ", ".join(a.taken) + "; say where each item is kept")
    else:
        print("warn: no --taken: say what the captors took (weapons, spell focus, coin) and where it is kept")
    print("hook: leave one way out (a guard to bribe, a loose bar, a rival who wants them free)")
    print("why: a capture keeps the characters and turns the loss into the next scene")


def morale_outnumbered(a):
    """Break on a condition, no roll: foes at RATIO times their own number or more."""
    if a.allies is None or a.foes is None or a.allies < 1 or a.foes < 0:
        die("--outnumbered RATIO needs --allies N (still standing) and --foes N (their enemies)")
    if a.outnumbered <= 0:
        die("--outnumbered RATIO must be positive")
    need = a.outnumbered * a.allies
    breaks = a.foes >= need
    print(f"{a.allies} standing against {a.foes}: breaks at {need:g} enemies; "
          + ("breaks (flee or surrender), no roll" if breaks else "holds"))


def cmd_exposure(a):
    """Failed saves against an exposure per PC; each threshold reached adds a stage, a cure resets the count."""
    try:
        stages = [int(x) for x in a.stages.split(",")]
    except ValueError:
        die("--stages wants increasing numbers, e.g. 1,3,7,11,15")
    if not stages or any(b <= c for c, b in zip(stages, stages[1:])) or stages[0] < 1:
        die("--stages wants increasing numbers from 1, e.g. 1,3,7,11,15")
    cured = set(a.cured or [])
    warns = []
    for spec in a.fails or []:
        pc, _, n = spec.partition("=")
        if not n.isdigit():
            die(f"bad --fails {spec!r} (use PC=N)")
        n = 0 if pc in cured else int(n)
        stage = sum(n >= t for t in stages)
        nxt = next((t for t in stages if t > n), None)
        line = f"{pc}: {n} failed save(s), stage {stage} of {len(stages)}"
        line += f", next stage at {nxt}" if nxt else ", final stage"
        print(line + (" (cured, reset)" if pc in cured else ""))
        if stage == len(stages):
            warns.append(f"{pc} is at the final stage; make sure a cure was reachable")
    report([], warns, f"exposure with {len(stages)} stages")


def cmd_endings(a):
    """Endings JSON {flags, removes: {flag: [foes]}, endings: [{when: {flag: bool}, uses: [foes]}]}: every combination covered."""
    import itertools
    d = load_json(a.file)
    flags = d.get("flags") or []
    if not flags:
        die("no flags")
    errs, warns = [], []
    rows = d.get("endings") or []
    seen = {}
    for i, e in enumerate(rows, 1):
        w = e.get("when") or {}
        bad = set(w) - set(flags)
        if bad:
            errs.append(f"ending {i}: unknown flag(s) {', '.join(sorted(bad))}")
        for f, gone in (d.get("removes") or {}).items():
            if w.get(f) is True:
                for foe in sorted(set(e.get("uses") or []) & set(gone)):
                    warns.append(f"ending {i}: uses {foe}, but {f} removes them")
        for combo in itertools.product((True, False), repeat=len(flags)):
            if all(w.get(f, v) == v for f, v in zip(flags, combo)):
                seen.setdefault(combo, []).append(i)
    for combo in itertools.product((True, False), repeat=len(flags)):
        tag = ", ".join(f"{f}={'yes' if v else 'no'}" for f, v in zip(flags, combo))
        if combo not in seen:
            errs.append(f"no ending for {tag}")
        elif len(seen[combo]) > 1:
            warns.append(f"{tag} matches endings {', '.join(map(str, seen[combo]))}; the first wins")
    report(errs, warns, f"{len(rows)} ending(s) cover {len(seen)} of {2 ** len(flags)} flag combinations")


LEGACY_CAP = (1, 6, 3)  # item bonus cap: 1 + level // 6, at most 3; our rule of thumb


def cmd_legacy(a):
    """Legacy item JSON {item, tiers: [{level, bonus, deed, world_event, planned}]}: tiers rise, bonus fits the level."""
    d = load_json(a.file)
    tiers = d.get("tiers") or []
    if not tiers:
        die("no tiers")
    errs, warns = [], []
    last_lvl, last_bonus = 0, None
    for i, t in enumerate(tiers, 1):
        lvl, bonus = t.get("level"), t.get("bonus", 0)
        if not isinstance(lvl, int) or lvl <= last_lvl:
            errs.append(f"tier {i}: level {lvl} does not rise above {last_lvl}")
        else:
            cap = min(LEGACY_CAP[2], LEGACY_CAP[0] + lvl // LEGACY_CAP[1])
            if bonus > cap:
                warns.append(f"tier {i}: +{bonus} at level {lvl} is over our cap of +{cap}")
            last_lvl = lvl
        if last_bonus is not None and bonus < last_bonus:
            errs.append(f"tier {i}: bonus +{bonus} drops below the last tier's +{last_bonus}")
        last_bonus = bonus
        if not t.get("deed"):
            warns.append(f"tier {i}: no deed; say what the wielder does to unlock it")
        elif t.get("world_event") and not t.get("planned"):
            warns.append(f"tier {i}: deed needs a world event that is not planned; schedule it or the tier never opens")
    report(errs, warns, f"{d.get('item', 'item')}: {len(tiers)} tier(s)")


WANDER_CALM_MIN = 0.3  # non-combat share of a wandering table under this warns; our floor


def wander_table(path):
    """Table JSON [{name, combat, weight}]: warn when non-combat entries are under 30% of the weight."""
    rows = load_json(path)
    if not isinstance(rows, list) or not rows:
        die("--table wants a JSON list of {name, combat, weight}")
    total = sum(r.get("weight", 1) for r in rows)
    calm = sum(r.get("weight", 1) for r in rows if not r.get("combat"))
    share = calm / total if total else 0
    print(f"table: {len(rows)} entries, non-combat share {share:.0%}")
    out = wander_table_v033(rows)
    if share < WANDER_CALM_MIN:
        out.append(f"non-combat share {share:.0%} under {WANDER_CALM_MIN:.0%}: add signs, travellers or events so not every roll is a fight")
    return out


def doom_rests(a):
    """--hours H --rest R: long rests that fit before a hidden deadline."""
    if a.hours <= 0 or a.rest <= 0:
        die("--hours and --rest must be positive")
    n = int(a.hours // a.rest)
    print(f"{a.hours:g} h to the deadline: {n} long rest(s) of {a.rest:g} h fit")
    warns = []
    if n == 0:
        warns.append("no rest fits: the party must push through; tell them the clock is tight")
    elif n >= 2 and a.free_rest:
        warns.append(f"{n} rests fit and resting costs nothing; the deadline has no bite (make rests cost time or noise)")
    report([], warns, "deadline rests")


# ---- 0.32.0: lair cards, reinforcement pools, tally chases, nine elements, ciphers, fight cards, sandboxes ----

SITE_RESOLVE = ("parley", "bribe", "recruit", "capture", "trade", "trick", "sneak")


def site_lair(d, errs, warns):
    """Lair card fields: owner, level, party_size, a non-fight resolution, and who holds the site after."""
    for k, why in (("owner", "who lives here and runs it"), ("level", "the party level it is built for"),
                   ("party_size", "how many PCs it is built for"), ("after", "who holds the site once the party is done")):
        if d.get(k) in (None, ""):
            warns.append(f"lair: no {k} ({why})")
    res = [str(x).lower() for x in d.get("resolutions") or []]
    if not any(x in SITE_RESOLVE for x in res):
        warns.append("lair: no non-fight resolution; list one of " + ", ".join(SITE_RESOLVE) + " under resolutions")


def site_snitch(d, warns):
    """--snitch: every resident who is not hostile needs if_left: what happens when the party leaves them be."""
    for r in d.get("residents") or []:
        if not r.get("hostile") and not r.get("if_left"):
            warns.append(f"resident {r.get('name', '?')}: not hostile and no if_left: (warns the boss, joins the defence, flees)")


def site_factions(d, warns):
    """Factions in a site: truce_with must name another faction and carry a price; every faction needs after:."""
    fs = d.get("factions") or []
    names = {f.get("name") for f in fs}
    for f in fs:
        n = f.get("name", "?")
        for t in f.get("truce_with") or []:
            if t not in names:
                warns.append(f"faction {n}: truce_with {t!r} is not a faction here")
        if f.get("truce_with") and not f.get("price"):
            warns.append(f"faction {n}: a truce with no price (what keeps it, what breaks it)")
        if not f.get("after"):
            warns.append(f"faction {n}: no after: (its move once the party has acted)")


def alert_pool(a):
    """--pool N: reinforcements of --size every --every rounds after the alarm until N are spent."""
    if a.pool < 1 or a.every < 1 or a.size < 1:
        die("--pool, --every and --size at least 1")
    left, rnd, out = a.pool, a.every, []
    while left > 0:
        k = min(a.size, left)
        left -= k
        out.append((rnd, k, left))
        rnd += a.every
    for r, k, l in out:
        mark = " (arrived)" if a.since_alarm is not None and r <= a.since_alarm else ""
        print(f"round {r}: {k} arrive, {l} left in the pool{mark}")
    print(f"pool spent in round {out[-1][0]}; no more reinforcements after it")
    if a.since_alarm is not None:
        came = sum(k for r, k, _ in out if r <= a.since_alarm)
        print(f"by round {a.since_alarm}: {came} arrived, {a.pool - came} defenders still to come")


TALLY_AHEAD = 2  # net successes at or above this: ahead; at or below minus this: behind (our band, closed both ends)


def chase_tally(a):
    """--tally PC:sfs,...: fixed rounds of skill checks; net successes per PC against closed bands of +-2."""
    pcs = []
    for part in a.tally.split(","):
        n, _, rolls = part.strip().partition(":")
        rolls = rolls.strip().lower()
        if not n or not rolls or set(rolls) - {"s", "f"}:
            die(f"--tally {part!r}: write PC:sfs (s success, f failure, one letter per round)")
        pcs.append((n.strip(), rolls))
    if len({len(r) for _, r in pcs}) > 1:
        print("warn: PCs rolled a different number of rounds; a tally chase has fixed rounds")
    lead = next((n for n, r in pcs if r[0] == "s"), None)
    print(f"leader: {lead or 'nobody (every first roll failed)'}")
    ahead = behind = 0
    for n, r in pcs:
        net = r.count("s") - r.count("f")
        band = "ahead" if net >= TALLY_AHEAD else "behind" if net <= -TALLY_AHEAD else "even"
        ahead += band == "ahead"
        behind += band == "behind"
        print(f"{n}: {r.count('s')} success, {r.count('f')} failure, net {net:+d}: {band}")
    print(f"defenders removed before the fight: {ahead}")
    print("surprise: no, the defenders are alerted" if behind else
          "surprise: yes" if ahead * 2 > len(pcs) else "surprise: no")


ELEMENT_KINDS = ("fight", "talk", "sneak", "skill", "magic", "item")


def adventure_elements(d, warns):
    """--elements: backstory reveal, a unique foe, obstacles with 2+ solution kinds, a clock, milestones that differ
    from the last adventure, and a lead onward."""
    bs = d.get("backstory") or {}
    if not bs.get("reveal_at"):
        warns.append("no backstory reveal_at: where the party can find out what happened here")
    if not d.get("unique_foe"):
        warns.append("no unique_foe: one foe the party meets nowhere else")
    for o in d.get("obstacles") or []:
        ks = {str(k).lower() for k in o.get("solutions") or []}
        if len(ks) < 2:
            warns.append(f"obstacle {o.get('name', '?')}: {len(ks)} kind(s) of solution; give 2+ ("
                         + ", ".join(ELEMENT_KINDS) + ")")
    if not d.get("obstacles"):
        warns.append("no obstacles listed")
    if not d.get("clock"):
        warns.append("no clock: even a small one (a patrol due back, a candle burning down) adds pressure")
    m, last = d.get("milestones"), d.get("last_milestones")
    if m and last and list(m) == list(last):
        warns.append("milestones follow the same pattern as the last adventure; change the order or the kinds")
    if not d.get("lead_on"):
        warns.append("no lead_on: a thread that points to the next adventure")


def adventure_info(d, warns):
    """--info: what the party knows at the start, learns during, understands at the end."""
    info = d.get("info") or {}
    for k in ("known", "learned", "understood"):
        print(f"{k}: " + ("; ".join(info.get(k) or []) or "(empty)"))
    if not info.get("understood"):
        warns.append("info.understood is empty: the party should end knowing what really went on")
    if not info.get("learned"):
        warns.append("info.learned is empty: nothing is found out during play")


def puzzle_kinds(q, places, errs, warns):
    """Cipher and riddle kinds: a cipher needs key_at placed in the adventure; either on the critical path needs bypass."""
    n, k = q.get("name", "?"), str(q.get("kind") or "").lower()
    if k == "cipher":
        if not q.get("key_at"):
            errs.append(f"{n}: cipher with no key_at: (where the party finds the key)")
        elif places and q["key_at"] not in places:
            warns.append(f"{n}: key_at {q['key_at']!r} is not a place in the puzzles' at: list")
    if k in ("cipher", "riddle") and q.get("critical") and not q.get("bypass"):
        warns.append(f"{n}: {k} on the critical path with no bypass: (a costly way past for a stuck table)")


def puzzle_encode(text, shift):
    out = []
    for ch in text:
        if ch.isascii() and ch.isalpha():
            base = ord("A") if ch.isupper() else ord("a")
            out.append(chr((ord(ch) - base + shift) % 26 + base))
        else:
            out.append(ch)
    return "".join(out)


def cmd_fightcard(a):
    """Fight card JSON {name, boss, tiers: [{name, tactics, roster: {foe: count}, hp}], hatches: [{trigger, effect}]}:
    tiers must differ in tactics or roster kinds, not only HP or counts; a boss fight wants 2+ escape hatches."""
    d = load_json(a.file)
    if a.template:
        return fightcard_template(d)
    errs, warns = [], []
    tiers = d.get("tiers") or []
    for i, t in enumerate(tiers):
        for u in tiers[i + 1:]:
            same_tac = str(t.get("tactics") or "").strip().lower() == str(u.get("tactics") or "").strip().lower()
            if same_tac and set(t.get("roster") or {}) == set(u.get("roster") or {}):
                warns.append(f"tiers {t.get('name', '?')} and {u.get('name', '?')} differ only in HP or count; "
                             "change a tactic or who shows up")
    hatches = d.get("hatches") or []
    for h in hatches:
        if not (h.get("trigger") and h.get("effect")):
            errs.append(f"hatch {h.get('name', '?')}: wants trigger (after N rounds, when X is hit) and effect")
    if d.get("boss") and len(hatches) < 2:
        warns.append(f"boss fight with {len(hatches)} hatch(es); hide 2+ ways for it to end early "
                     "(minions turn, a hold breaks)")
    report(errs, warns, f"fight {d.get('name', '?')}: {len(tiers)} tier(s), {len(hatches)} hatch(es)")


def oneshot_party(c, pre, errs, warns):
    """party {min, max}, required pregens, roles_min {role: N}, thefts [{item, pc, heads_up}]."""
    party = c.get("party") or {}
    lo, hi = party.get("min"), party.get("max")
    names = {p.get("name") for p in pre}
    req = c.get("required") or []
    for r in req:
        if r not in names:
            errs.append(f"required pregen {r} is not in pregens")
    if isinstance(lo, int):
        if isinstance(hi, int) and hi < lo:
            errs.append(f"party max {hi} below min {lo}")
        if len(req) > lo:
            errs.append(f"{len(req)} required pregens but the party can be {lo}; required must fit the smallest table")
    if isinstance(hi, int) and len(pre) < hi:
        warns.append(f"{len(pre)} pregens for up to {hi} players")
    role_of = {p.get("name"): str(p.get("role") or "").lower() for p in pre}
    for role, n in (c.get("roles_min") or {}).items():
        have = sum(1 for r in req if role_of.get(r) == role.lower())
        if have < n:
            warns.append(f"role {role}: {have} required pregen(s), want {n}; at the smallest table it may be missing")
    for t in c.get("thefts") or []:
        if t.get("pc") and not t.get("heads_up"):
            warns.append(f"theft of {t.get('item', '?')} from {t['pc']}: tell that player first (heads_up: true)")


SANDBOX_HORDE = 5  # fighters per PC beyond which a faction is too big for one fight (our number)


def sandbox_hex(h):
    s = str(h)
    if len(s) != 4 or not s.isdigit():
        return None
    return int(s[:2]) - 1, int(s[2:]) - 1


def cmd_sandbox(a):
    """sandbox.json kit (mapwright gen hexcrawl, or by hand): keys inside the map, encounter homes keyed, rumors
    true, false and half with true and half on keyed hexes, a clash entry, groups tied to factions, faction sizes."""
    d = load_json(a.file)
    errs, warns = [], []
    g = (d.get("overview") or {}).get("grid") or {}
    cols, rows = g.get("cols"), g.get("rows")
    if not cols or not rows:
        die("overview.grid needs cols and rows")

    def inside(h, what):
        q = sandbox_hex(h)
        if q is None:
            errs.append(f"{what}: hex {h!r}, use four digits, column then row (0307)")
            return False
        if not (0 <= q[0] < cols and 0 <= q[1] < rows):
            errs.append(f"{what}: hex {h} is outside the {cols}x{rows} map")
            return False
        return True
    keys = d.get("keys") or []
    ids = [k.get("hex") for k in keys]
    for k in keys:
        inside(k.get("hex"), f"key {k.get('title', '?')}")
    for h in sorted({x for x in ids if ids.count(x) > 1}):
        warns.append(f"hex {h} is keyed more than once")
    keyed = set(ids)
    enc = d.get("encounters") or []
    for e in enc:
        if e.get("home") is not None and inside(e["home"], f"encounter {e.get('roll')}") and e["home"] not in keyed:
            warns.append(f"encounter {e.get('roll')}: home hex {e['home']} is not keyed")
    if enc and not any(e.get("kind") == "clash" for e in enc):
        warns.append("no clash entry on the encounter chart (two local groups meet)")
    fac = {f.get("name") for f in d.get("factions") or []}
    groups = [e for e in enc if e.get("kind", "group") == "group"]
    if fac and groups:
        tied = sum(1 for e in groups if e.get("faction") in fac or e.get("group") in fac)
        if tied * 2 <= len(groups):
            warns.append(f"{tied} of {len(groups)} encounter groups tied to a local faction; tie most of them")
    for f in d.get("factions") or []:
        n = f.get("name", "?")
        if f.get("noncombatants") is None:
            warns.append(f"faction {n}: no noncombatants count (the old, the young, the captives)")
        if isinstance(f.get("fighters"), int) and f["fighters"] > SANDBOX_HORDE * a.party:
            warns.append(f"faction {n}: {f['fighters']} fighters is too many for one fight with {a.party} PCs; "
                         "split it into bands or make it a battle")
    rum = d.get("rumors") or []
    kinds = {x.get("truth") for x in rum}
    for x in rum:
        if x.get("hex") is not None and inside(x["hex"], f"rumor {x.get('roll')}") \
                and x.get("truth") in ("true", "half") and x["hex"] not in keyed:
            warns.append(f"rumor {x.get('roll')} ({x['truth']}) points at unkeyed hex {x['hex']}")
    for want in ("true", "false", "half") if rum else ():
        if want not in kinds:
            warns.append(f"rumor chart has no {want} entry")
    sandbox_kit(d, warns)
    report(errs, warns, f"sandbox {(d.get('overview') or {}).get('name', '?')}: {len(keys)} keyed hexes, "
                        f"{len(enc)} encounters, {len(rum)} rumors")


# ---- 0.33.0: clue payloads, district visits, trap fields and clocks, newbie one-shots, process XP, table origins ----

CLUE_PAYLOAD = {"foe": 2, "backstory": 2, "work": 1, "lead": 1}  # payload value per tag; our weights
CLUE_COST = {"easy": 1, "medium": 2, "hard": 3}  # what a difficulty costs the table; our scale


def mystery_payload(m, clues, errs, warns):
    """--payload: each clue's tags (foe, backstory, work, lead) and difficulty; fake clues need planted_by and why."""
    hard, facts = 0, {}
    for i, c in enumerate(clues, 1):
        n = c.get("id") or c.get("name") or f"clue {i}"
        tags = c.get("payload") or []
        tags = [tags] if isinstance(tags, str) else tags
        bad = [t for t in tags if t not in CLUE_PAYLOAD]
        if bad:
            errs.append(f"{n}: payload {', '.join(map(str, bad))}; use " + ", ".join(CLUE_PAYLOAD))
        if not tags:
            warns.append(f"{n}: no payload (what finding it lets the party do)")
        if c.get("fake"):
            for k, why in (("planted_by", "who left it"), ("why", "what they want the party to think")):
                if not c.get(k):
                    errs.append(f"{n}: fake clue with no {k} ({why})")
        if "backstory" in tags and c.get("fact"):
            facts[c["fact"]] = n
        diff = str(c.get("difficulty", "medium")).lower()
        if diff not in CLUE_COST:
            errs.append(f"{n}: difficulty {diff!r}; use " + ", ".join(CLUE_COST))
            continue
        value = sum(CLUE_PAYLOAD.get(t, 0) for t in tags)
        hard += diff == "hard"
        if tags and CLUE_COST[diff] > value:
            warns.append(f"{n}: {diff} (cost {CLUE_COST[diff]}) for a payload worth {value}; make it easier or make it carry more")
    if clues and hard * 2 > len(clues):
        warns.append(f"{hard} of {len(clues)} clues are hard; most should be easy or medium")
    for f in m.get("backstory") or []:
        if f not in facts:
            warns.append(f"backstory fact {f!r} has no clue (payload backstory with fact: that text)")


DISTRICT_VISIT = {  # prep depth per visit type; our lists
    "shopping": ("goods", "prices"),
    "mission": ("contact", "obstacle", "exit"),
    "exploration": ("sights", "rumour", "neighbours"),
}


def district_visit(ds, kind):
    """--visit: the fields this kind of visit needs, plus a first-visit capsule (one image, one risk or benefit)."""
    need = DISTRICT_VISIT[kind]
    print(f"{kind} visit: prep " + ", ".join(need) + "; first visit: one image, one personal risk or benefit")
    warns = []
    for x in ds:
        n = x.get("name") or "?"
        miss = [k for k in need if not (x.get(k) or (k == "neighbours" and x.get("neighbors")))]
        if miss:
            warns.append(f"{n}: {kind} visit with no {', '.join(miss)}")
        fv = x.get("first_visit") or {}
        if not fv.get("image"):
            warns.append(f"{n}: first_visit has no image (one thing they see, hear or smell)")
        if not (fv.get("risk") or fv.get("benefit")):
            warns.append(f"{n}: first_visit has no risk or benefit for a PC")
    return warns


def trap_fields_v033(traps, a, errs, warns):
    """kind mechanical|magical, detect_dc/confirm_dc/tell, built traps' bypass, failed disarm, save every turn; --complex."""
    for t in traps:
        n = t.get("name") or "?"
        k = t.get("kind")
        if k == "magical":
            dis = t.get("disable")
            ways = [w for w in (dis if isinstance(dis, list) else [dis]) if w]
            if ways and all("thiever" in str(w).lower() for w in ways):
                warns.append(f"{n}: magical trap countered only by thievery; add a dispel or arcane route")
        dd, cd = t.get("detect_dc"), t.get("confirm_dc")
        if isinstance(dd, int) and isinstance(cd, int) and cd < dd:
            warns.append(f"{n}: confirm_dc {cd} below detect_dc {dd}; knowing what it does should not be easier than spotting it")
        tell = t.get("tell")
        if isinstance(tell, dict) and isinstance(dd, int) and isinstance(tell.get("dc"), int) and tell["dc"] >= dd:
            warns.append(f"{n}: tell DC {tell['dc']} is not under detect_dc {dd}; a tell is the easy hint")
        if t.get("built") and not t.get("bypass"):
            warns.append(f"{n}: built trap with no bypass (how its makers get past; write 'none' if they cannot)")
        if (k in ("mechanical", "magical") or t.get("built") or dd is not None) and t.get("disable") and not t.get("disarm_fail"):
            warns.append(f"{n}: no disarm_fail (what a failed disarm does)")
        if t.get("save_every_turn") and not t.get("immunity"):
            warns.append(f"{n}: a save every turn with no immunity (a pass should end it or protect a while)")
        if t.get("lockdown"):
            door = t.get("door") or {}
            miss = [x for x in ("ac", "hp", "pick_dc") if door.get(x) is None]
            if miss:
                errs.append(f"{n}: lockdown door has no {', '.join(miss)}")
            if not t.get("exit"):
                errs.append(f"{n}: lockdown with no exit (the way out besides the door)")
        if getattr(a, "complex", False):
            trap_clock(t, n, errs, warns)


def trap_clock(t, n, errs, warns):
    """Round clock: start, per_round, harm_at; prints the round harm starts (the hazard counter math)."""
    c = t.get("complex")
    if not isinstance(c, dict):
        warns.append(f"{n}: --complex but no complex clock")
        return
    per, at, start = c.get("per_round"), c.get("harm_at"), c.get("start", 0)
    if not (isinstance(per, int) and per > 0 and isinstance(at, int)):
        errs.append(f"{n}: complex wants per_round (above 0) and harm_at as numbers")
        return
    rnd = max(1, math.ceil((at - start) / per))
    print(f"{n}: harm starts in round {rnd} if nobody acts")
    if rnd < 2:
        warns.append(f"{n}: harm in round {rnd}; the party gets no turn first")
    for k, why in (("delay_action", "what a PC does to push the clock back"), ("end", "what stops it for good")):
        if not c.get(k):
            warns.append(f"{n}: complex with no {k} ({why})")


NEWBIE_FIELDS = (("teaches", "the one rule it shows"), ("soft_fail", "what failing costs, short of death"),
                 ("retry_easier_by", "how much easier a second try is"), ("debrief", "what to say after"),
                 ("ally_gain", "who or what the party gains"))


def oneshot_newbies(c, roles, errs, warns):
    """--newbies: each scenario has the teaching fields; instant death at level 1 needs backups; every role a spotlight."""
    sc = c.get("scenarios") or []
    if not sc:
        errs.append("--newbies: no scenarios")
    lit = set()
    for i, x in enumerate(sc, 1):
        n = x.get("name") or f"scenario {i}"
        for k, why in NEWBIE_FIELDS:
            if x.get(k) in (None, ""):
                warns.append(f"{n}: no {k} ({why})")
        if x.get("instant_death") and c.get("level", 1) <= 1 and not c.get("backups"):
            warns.append(f"{n}: instant death at level 1 with no backup characters")
        sp = x.get("spotlight") or []
        lit |= {str(r).lower() for r in ([sp] if isinstance(sp, str) else sp)}
    for r in sorted(roles):
        if r not in lit:
            warns.append(f"role {r}: no scenario puts it in the spotlight")


AWARD_PROCESS = ("camp", "investigation", "roleplay", "ambush")
AWARD_ENDS = ("killed", "fled-without", "fled-with")


def awards_v033(k, v, path, ln, procs, errs, warns):
    """'process: player | kind | xp' (ambush is per spotter) and 'end: state | xp' with graded end states."""
    f = [x.strip() for x in v.split("|")] + ["", "", ""]
    if k == "process":
        pl, kind, xp = f[:3]
        if kind.lower() not in AWARD_PROCESS:
            warns.append(f"{path}: process kind {kind!r}; use " + ", ".join(AWARD_PROCESS))
        try:
            procs[kind.lower()] = procs.get(kind.lower(), 0) + int(xp)
        except ValueError:
            errs.append(f"{path}: process line wants 'player | kind | xp': {ln.strip()}")
        return
    state, xp = f[0].lower(), f[1]
    if state not in AWARD_ENDS:
        errs.append(f"{path}: end {state!r}; use " + ", ".join(AWARD_ENDS))
    print(f"{path}: end state {state} ({xp or 'no'} XP)")


def wander_table_v033(rows):
    """Entries may carry from (hex) and purpose, meets [A, B], soft with complication % (1 to 100)."""
    out, names = [], {r.get("name") for r in rows}
    for r in rows:
        n = r.get("name", "?")
        if r.get("from") and not r.get("purpose"):
            out.append(f"{n}: comes from {r['from']} with no purpose (why are they on the road)")
        m = r.get("meets")
        if m is not None:
            if not (isinstance(m, list) and len(m) == 2):
                out.append(f"{n}: meets wants two entry names [A, B]")
            else:
                out += [f"{n}: meets {x!r}, not on the table" for x in m if x not in names]
        if r.get("soft"):
            p = r.get("complication")
            if not (isinstance(p, int) and 1 <= p <= 100):
                out.append(f"{n}: soft entry with no complication % (1 to 100)")
    return out


ROOM_ALARM = ("fight", "flee", "warn", "hide", "parley")


def rooms_v033(rooms, errs, warns):
    """Per-room alarm stance and lookout rounds; prior_party."""
    for r in rooms:
        n = r.get("name", "?")
        al = r.get("alarm")
        if al is not None and str(al).lower() not in ROOM_ALARM:
            warns.append(f"{n}: alarm {al!r}; use " + ", ".join(ROOM_ALARM))
        lo = r.get("lookout")
        if lo is not None and not (isinstance(lo, int) and lo >= 0):
            errs.append(f"{n}: lookout {lo!r}; rounds before the lookout raises the alarm, a whole number")
        if str(al).lower() == "warn" and lo is None:
            warns.append(f"{n}: alarm warn with no lookout rounds")
        prior_party_check(r.get("prior_party"), n, warns)


def prior_party_check(pp, where, warns):
    """prior_party {fate, left}: an earlier group that came through; what happened to them and what they left."""
    if pp is None:
        return
    pp = pp if isinstance(pp, dict) else {}
    for k, why in (("fate", "what became of them"), ("left", "what they left for the party to find")):
        if not pp.get(k):
            warns.append(f"{where}: prior_party with no {k} ({why})")


def staff_check(t, warns):
    """Tavern staff: each with role, secret and one tie to another named NPC on the card."""
    staff = t.get("staff") or []
    names = {x.get("name") for x in staff} | {x.get("name") for x in t.get("npcs") or [] if isinstance(x, dict)}
    for x in staff:
        n = x.get("name", "?")
        for k in ("role", "secret"):
            if not x.get(k):
                warns.append(f"staff {n}: no {k}")
        tie = x.get("tie")
        if not tie:
            warns.append(f"staff {n}: no tie to another NPC")
        elif tie not in names or tie == n:
            warns.append(f"staff {n}: tie {tie!r} is not another NPC on this card")


# ---- 0.34.0: caster-proof armies, site food, water and purpose, market availability, recurring NPCs,
# farmland, government ladders, land grants. All numbers ours and settable. ----
CASTER_ABSORB = 3      # an army should outlast the caster's whole area output this many times over
CASTER_PER_SPELL = 6   # foes one area spell takes out, when the plan does not say


def battle_caster(a):
    """caster {area_spells, per_spell}; enemy size from enemy_size or the count of sides[1] units."""
    d = load_json(a.plan)
    c = d.get("caster") or {}
    spells = c.get("area_spells")
    if not isinstance(spells, int) or spells < 0:
        die("--caster wants caster: {area_spells: N, per_spell: K} in the plan")
    per = c.get("per_spell", CASTER_PER_SPELL)
    size = d.get("enemy_size")
    if size is None:
        sides = d.get("sides") or []
        if len(sides) < 2:
            die("--caster wants enemy_size or two sides")
        size = sum(u.get("count", 1) for u in sides[1].get("units") or [])
    out = spells * per
    want = out * a.absorb
    print(f"caster removes about {out} foes a battle ({spells} area spells x {per}); enemy has {size}")
    warns = []
    if size < want:
        warns.append(f"enemy of {size} cannot absorb the caster; suggest {want}+ ({a.absorb}x the area output), "
                     "or spread it into groups the caster cannot catch together")
    report([], warns, f"enemy {size} absorbs {out} ({size / max(1, out):.1f}x)")


PREY_PER_PREDATOR = 4  # prey a predator needs to live on; ours


def site_food(d, a, warns):
    """creatures [{name, diet: predator|prey|guardian, count, food, hoard_origin}]."""
    cr = d.get("creatures") or []
    if not cr:
        warns.append("--food: no creatures list")
        return

    def n(kind):
        return sum(x.get("count", 1) for x in cr if x.get("diet") == kind)
    pred, prey = n("predator"), n("prey")
    if pred and pred * a.prey_per > prey:
        warns.append(f"{pred} predators need {pred * a.prey_per} prey ({a.prey_per} each), the site has {prey}; "
                     "add prey, a hunting ground outside, or fewer predators")
    for x in cr:
        if x.get("diet") == "guardian" and not x.get("food") and not x.get("hoard_origin"):
            warns.append(f"guardian {x.get('name', '?')}: no food source and no hoard_origin")


SITE_PURPOSE = {"defensive": ("guard", "barracks", "armory"), "residential": ("sleeping", "kitchen", "privy"),
                "storage": ("storeroom", "loading"), "temple": ("shrine", "priest", "vestry")}


def site_purpose(d, purpose, warns):
    """areas [{name, kind}]: the keyed areas should carry the kit the site's purpose needs."""
    areas = d.get("areas") or []
    if not areas:
        warns.append(f"--purpose {purpose}: no keyed areas")
        return
    kinds = " ".join(str(x.get("kind", "")).lower() for x in areas)
    for k in SITE_PURPOSE[purpose]:
        if k not in kinds:
            warns.append(f"{purpose} site with no {k} area")
    print(f"{purpose} site: " + ", ".join(f"{x.get('name', '?')} ({x.get('kind', '?')})" for x in areas))


WATER_FLOW = {"trickle": 20, "well": 150, "spring": 300, "stream": 2000, "river": 10 ** 6, "lake": 10 ** 6}


def site_water(d, warns):
    """settlements and camps [{name, heads, water: {source, flow}}]; flow grade must cover the head count."""
    places = (d.get("settlements") or []) + (d.get("camps") or [])
    if not places:
        warns.append("--water: no settlements or camps")
    for x in places:
        nm, w = x.get("name", "?"), x.get("water") or {}
        if not w.get("source"):
            warns.append(f"{nm}: no water source")
            continue
        flow = w.get("flow")
        if flow not in WATER_FLOW:
            warns.append(f"{nm}: flow {flow!r}, use " + ", ".join(WATER_FLOW))
        elif x.get("heads", 0) > WATER_FLOW[flow]:
            warns.append(f"{nm}: {x.get('heads')} heads on a {flow} (ours: up to {WATER_FLOW[flow]}); "
                         "a bigger source or fewer people")


AVAILABILITY = {"abundant": -1, "common": 0, "rare": 1}

RECURRING_KEYS = ("reacts", "danger", "questions", "survival")


def npcs_recurring(rows, pcs):
    """rows: (name, extra). Recurring NPCs want reacts (PC=..|..), danger, questions, survival; names not reused."""
    w = []
    rec = [(n, e) for n, e in rows if e.get("recurring", "").lower() in ("true", "yes")]
    if not rec:
        w.append("--recurring: no NPC marked recurring: yes")
    for n, e in rec:
        for k in RECURRING_KEYS:
            if not e.get(k):
                w.append(f"{n}: recurring NPC with no {k}:")
        got = {x.split("=", 1)[0].strip().lower() for x in e.get("reacts", "").split("|") if "=" in x}
        for pc in pcs:
            if pc.lower() not in got:
                w.append(f"{n}: no reaction to {pc}")
    first = {}
    for n, _ in rows:
        f = n.split()[0].lower() if n.split() else ""
        first.setdefault(f, []).append(n)
    for f, ns in first.items():
        if f and len(ns) > 1:
            w.append(f"name {f!r} reused: " + ", ".join(ns))
    return w


FED_PER_ACRE = 0.5  # people one acre of farmland feeds a year; ours, set with --per-acre


def realm_government(d, errs, warns):
    """government {type, gained, titles [{title, rank}] ruler first, local lord last}."""
    g = d.get("government") or {}
    if not g.get("type"):
        errs.append("no government.type (monarchy, theocracy, council, ...)")
    if not g.get("gained"):
        warns.append("no government.gained (how power was won: inheritance, election, conquest, ...)")
    t = g.get("titles") or []
    if len(t) < 2:
        errs.append("government.titles wants 2+ ranks, ruler to local lord")
        return
    ranks = [x.get("rank") for x in t]
    if all(isinstance(r, int) for r in ranks):
        rs = sorted(ranks)
        for lo, hi in zip(rs, rs[1:]):
            if hi - lo > 1:
                errs.append(f"title ladder gap between rank {lo} and {hi}")
            if hi == lo:
                warns.append(f"two titles at rank {lo}")
    else:
        warns.append("titles without a whole-number rank; the ladder order is taken as written")
    rt = (d.get("ruler") or {}).get("title")
    if rt and rt != t[0].get("title"):
        warns.append(f"ruler.title {rt!r} is not the top of the ladder ({t[0].get('title')!r})")
    print("titles: " + " > ".join(str(x.get("title", "?")) for x in t))


def realm_grants(d, errs, warns):
    """grants [{owner, yield, service, opt_out}]: a land reward card per grant."""
    gs = d.get("grants") or []
    if not gs:
        warns.append("--grant: no grants")
    for x in gs:
        nm = x.get("land") or x.get("name") or "?"
        for k in ("owner", "yield", "service"):
            if not x.get(k):
                errs.append(f"grant {nm}: no {k}")
        if not x.get("opt_out"):
            warns.append(f"grant {nm}: no opt_out (what a player who skips domain play takes instead)")
        print(f"grant {nm}: owner {x.get('owner', '?')}; yields {x.get('yield', '?')}; owes {x.get('service', '?')}"
              + (f"; or {x['opt_out']}" if x.get("opt_out") else ""))


ENC_TYPES = ("combat", "roleplay", "puzzle")
ENC_FUNCTIONS = ("hook", "obstacle", "prospect")
ENC_POINTS = ("endpoint", "turning", "intermediate")


def encounter_card(path):
    """encounters [{name, type, function [hook|obstacle|prospect], point, arc, random, outlives}]."""
    encs = load_list(path, "encounters")
    errs, warns, arcs = [], [], {}
    for i, e in enumerate(encs, 1):
        n = e.get("name", f"encounter {i}")
        if e.get("type") not in ENC_TYPES:
            errs.append(f"{n}: type {e.get('type')!r}, use " + "|".join(ENC_TYPES))
        fn = e.get("function") or []
        fn = [fn] if isinstance(fn, str) else fn
        if not fn:
            warns.append(f"{n}: no function (hook, obstacle or prospect); why is it in the adventure")
        for f in fn:
            if f not in ENC_FUNCTIONS:
                errs.append(f"{n}: function {f!r}, use " + "|".join(ENC_FUNCTIONS))
        if e.get("point") not in ENC_POINTS:
            errs.append(f"{n}: point {e.get('point')!r}, use " + "|".join(ENC_POINTS))
        arcs.setdefault(e.get("arc") or "main", []).append(e.get("point"))
        if e.get("random") and e.get("type") == "combat" and "hook" in fn and not e.get("outlives"):
            warns.append(f"{n}: a random fight tagged hook with nothing that outlives it (outlives: a clue, a survivor, a map)")
    for arc, pts in arcs.items():
        if "endpoint" not in pts:
            warns.append(f"arc {arc}: no endpoint; say where it ends")
    report(errs, warns, f"{len(encs)} encounters over {len(arcs)} arc(s)")


NPC_ROLES = ("patron", "ally", "neutral", "hinderer", "competitor", "enemy", "wild card")


def npcs_roles(rows):
    """rows: (name, extra). role: one or more of NPC_ROLES (a | b), activates: when it comes into play."""
    w = []
    for n, e in rows:
        rs = [x.strip().lower() for x in e.get("role", "").split("|") if x.strip()]
        if not rs:
            w.append(f"{n}: no role: (" + ", ".join(NPC_ROLES) + ")")
            continue
        for r in rs:
            if r not in NPC_ROLES:
                w.append(f"{n}: role {r!r} is not one of " + ", ".join(NPC_ROLES))
        if not e.get("activates"):
            w.append(f"{n}: no activates: (the condition that brings the role into play)")
        if "hinderer" in rs and not e.get("tell"):
            w.append(f"{n}: hinderer with no tell: (a sign players can spot before it bites)")
        if e.get("central", "").lower() in ("true", "yes"):
            w.append(f"{n}: central: yes, more central than the PCs; let the PCs drive the story")
    return w


def cmd_triggers(a):
    """triggers [{if, then, bound: true|false, offstage, visible}]: every THEN shows the PCs something."""
    ts = load_list(a.file, "triggers")
    errs, warns, nb = [], [], 0
    for i, t in enumerate(ts, 1):
        n = t.get("name", f"trigger {i}")
        for k in ("if", "then"):
            if not t.get(k):
                errs.append(f"{n}: no {k}")
        if not isinstance(t.get("bound"), bool):
            errs.append(f"{n}: bound must be true (tied to a place or time) or false (fires wherever the PCs are)")
        nb += t.get("bound") is True
        if not t.get("visible"):
            warns.append(f"{n}: THEN has no visible result for the PCs" + (" (offstage)" if t.get("offstage") else "")
                         + "; add visible: what they see, hear or find")
        print(f"IF {t.get('if', '?')} THEN {t.get('then', '?')}"
              + (" [bound]" if t.get("bound") else " [unbound]") + (" [offstage]" if t.get("offstage") else ""))
    report(errs, warns, f"{len(ts)} triggers, {nb} bound, {len(ts) - nb} unbound")


NEWS_RATE = 1.0  # city blocks hot news travels an hour; ours


def rumor_spread(a):
    """Hot news moves a.rate blocks an hour from where it breaks."""
    if a.rate <= 0:
        die("--rate must be positive")
    print(f"news at {a.rate:g} block(s) an hour")
    print(f"district edge ({a.spread:g} blocks): {a.spread / a.rate:g} hours")
    if a.edge is not None:
        if a.edge < a.spread:
            print(f"warn: --edge {a.edge:g} is closer than the district ({a.spread:g})")
        print(f"city edge ({a.edge:g} blocks): {a.edge / a.rate:g} hours")


RUMOR_TRUE_MAX = 0.25  # share of wholly true rumours, ours; set with --max-true


def rumor_truth(rumors, ratio, warns):
    vals = [{True: "yes", False: "no"}.get(r.get("true"), r.get("true")) for r in rumors]
    yes, part = vals.count("yes"), vals.count("partial")
    print(f"truth: {yes} true, {part} partial, {len(vals) - yes - part} false or later")
    if rumors and yes / len(rumors) > ratio:
        warns.append(f"{yes} of {len(rumors)} rumours are true, over {ratio:.0%}; keep true ones a small minority")
    if not part:
        warns.append("no partial rumours (true: partial); half-truths make players weigh them")


NEWS_TIERS = (1, 1, 1, 2, 2, 3, 3, 4)  # news channels wanted per size band, thorp to metropolis; ours
LAW_TIERS = (0, 0, 1, 1, 2, 3, 4, 5)  # law officers wanted per size band; ours


def settlement_news(c, i, warns):
    news = [str(x).lower() for x in c.get("news") or []]
    law = [str(x).lower() for x in c.get("law") or []]
    print(f"news: {len(news)} channel(s), want {NEWS_TIERS[i]}; law: {len(law)} officer(s), want {LAW_TIERS[i]}")
    if len(news) < NEWS_TIERS[i]:
        warns.append(f"{len(news)} news channels, a {c.get('size')} wants {NEWS_TIERS[i]}+ (crier, board, gossip hub, ...)")
    if len(law) < LAW_TIERS[i]:
        warns.append(f"{len(law)} law officers, a {c.get('size')} wants {LAW_TIERS[i]}+")
    if i >= 5:
        if not any("crier" in x for x in news):
            warns.append(f"{c.get('size')} with no crier among news")
        if not any("constable" in x for x in law):
            warns.append(f"{c.get('size')} with no constable among law")


TEMPLE_TIERS = (("shrine", 0, 99), ("chapel", 100, 499), ("temple", 500, 4999), ("cathedral", 5000, 10 ** 9))  # ours


def settlement_temples(c, warns):
    ts = c.get("temples") or []
    pop = c.get("population") if isinstance(c.get("population"), int) else 0
    if not ts:
        warns.append("--temples: no temples")
        return
    tot = 0
    for t in ts:
        n, k, f = t.get("name", "?"), t.get("kind"), t.get("faithful")
        if not isinstance(f, int) or f < 0:
            warns.append(f"temple {n}: faithful wants a number")
            continue
        tot += f
        tier = next(x for x in TEMPLE_TIERS if x[1] <= f <= x[2])
        print(f"temple {n}: {f} faithful, fits a {tier[0]}")
        if k and k != tier[0]:
            warns.append(f"temple {n}: a {k} with {f} faithful; that fits a {tier[0]} ({tier[1]} to {tier[2]})")
    if tot > pop:
        warns.append(f"{tot} faithful across temples, more than the population {pop}")


def settlement_justice(c, warns):
    js = c.get("justice") or []
    d = c.get("defence") if isinstance(c.get("defence"), dict) else {}
    guards = c.get("law") or c.get("guards") or d.get("patrol")
    for j in js:
        if not j.get("sentence"):
            warns.append(f"offence {j.get('offence', '?')}: no sentence")
        else:
            print(f"{j.get('offence', '?')}: {j['sentence']}")
    if guards and not js:
        warns.append("guards but no justice: say what each offence costs (justice [{offence, sentence}])")
    warns += settlement_courts(c)


STRONGHOLD_CONDITIONS = ("ruin", "poor", "worn", "sound", "pristine")


def site_stronghold(d, warns):
    s = d.get("stronghold") or {}
    for k in ("purpose", "builder", "age", "condition"):
        if not s.get(k):
            warns.append(f"stronghold: no {k}")
    if s.get("condition") and s["condition"] not in STRONGHOLD_CONDITIONS:
        warns.append(f"stronghold: condition {s['condition']!r}, use " + "|".join(STRONGHOLD_CONDITIONS))
    if s.get("purpose") in SITE_PURPOSE:
        site_purpose(d, s["purpose"], warns)
    if "adventurer" in str(s.get("builder", "")).lower() and not d.get("traps") and not d.get("odd_guards"):
        warns.append("built by a retired adventurer with no traps and no odd_guards; they know what thieves try")
    age = s.get("age")
    if isinstance(age, int) and age > 100 and s.get("condition") == "pristine":
        warns.append(f"pristine at {age} years; say who keeps it up")
    print("stronghold: " + ", ".join(f"{k} {s.get(k, '?')}" for k in ("purpose", "builder", "age", "condition")))


SITE_ACCESS = ("secret", "controlled", "fluctuating", "public")


def site_access(d, access, warns):
    if access == "controlled" and not d.get("test_at"):
        warns.append("controlled access with no test_at: name where the entry test happens")
    for h in d.get("halls") or []:
        acc = h.get("access", access)
        if acc in ("secret", "controlled") and h.get("door") == "open" and not h.get("test"):
            warns.append(f"hall {h.get('name', '?')}: {acc} with an open door and no entry test")
    print(f"access {access}" + (f", tested at {d['test_at']}" if d.get("test_at") else ""))


GUILD_PROOF = ("trophy", "item", "witness")


def cmd_guild(a):
    """Quest board JSON {ranks: [...], quests: [{title, location, distance, contact, proof, no_proof, voucher_by, posted_by, rank}]}."""
    d = load_json(a.file)
    qs = d.get("quests") if isinstance(d, dict) else d
    ranks = (d.get("ranks") or []) if isinstance(d, dict) else []
    if not qs:
        die("no quests")
    errs, warns = [], []
    for i, q in enumerate(qs, 1):
        n = q.get("title", f"quest {i}")
        for k, why in (("location", "where"), ("distance", "how far"), ("contact", "who knows more")):
            if not q.get(k):
                errs.append(f"{n}: no {k} ({why})")
        if q.get("proof") not in GUILD_PROOF:
            errs.append(f"{n}: proof {q.get('proof')!r}, use " + "|".join(GUILD_PROOF))
        if not q.get("no_proof"):
            warns.append(f"{n}: no no_proof fallback (what is paid when the proof is lost)")
        if not q.get("voucher_by"):
            warns.append(f"{n}: no voucher_by (who pays out)")
        elif q.get("voucher_by") == q.get("posted_by"):
            warns.append(f"{n}: voucher paid by {q['voucher_by']}, who posted it; let a different NPC pay")
        if ranks and q.get("rank") not in ranks:
            warns.append(f"{n}: rank {q.get('rank')!r} is not in ranks; ranks gate who may take it")
    report(errs, warns, f"{len(qs)} quest card(s)" + (f", {len(ranks)} ranks" if ranks else ""))


def rooms_shift(rooms, warns):
    for r in rooms:
        n = r.get("name", "?")
        day, night = r.get("day"), r.get("night")
        if bool(day) != bool(night):
            warns.append(f"{n}: only a {'day' if day else 'night'} shift; who is here the other half")
        elif not day:
            warns.append(f"{n}: no day or night occupants")
        if r.get("stairs_rank") and not r.get("guard"):
            warns.append(f"{n}: stairs gated to rank {r['stairs_rank']} with no guard")
        print(f"{n}: day {day or '-'}; night {night or '-'}")


# 0.36.0: wilderness, underground, strongholds, borderlands, seeds. Structure from the books; every number is ours.
WEATHER_LADDER = "freezing,cold,cool,mild,warm,hot"
WIND_STEPS = ("calm", "breeze", "wind", "strong wind", "gale", "storm")


def weather_days(a):
    """Daily drift: one step at most inside the band; days stuck at an edge push back toward the middle."""
    import random
    band = [x.strip() for x in a.band.split(",") if x.strip()]
    if len(band) < 2:
        die("--band needs two or more steps, e.g. cold,cool,mild")
    if a.days < 1:
        die("--days must be 1 or more")
    rng = random.Random(a.seed)
    i = band.index(a.start) if a.start in band else len(band) // 2
    edge_run = 0
    rows = []
    for day in range(1, a.days + 1):
        at_edge = i in (0, len(band) - 1)
        edge_run = edge_run + 1 if at_edge else 0
        r = rng.randint(1, 6)
        push = min(edge_run - 1, 3) if edge_run > 1 else 0
        inward = 1 if i == 0 else -1
        if at_edge and r <= 2 + push:
            i += inward
            move = "pushed back from the edge" if push else "off the edge"
        elif not at_edge and r <= 2:
            i -= 1
            move = "down a step"
        elif not at_edge and r >= 5:
            i += 1
            move = "up a step"
        else:
            move = "holds"
        peak = rng.randint(0, len(WIND_STEPS) - 1)
        rows.append((day, band[i], move, peak, peak // 2, r))
    gm = a.view == "gm"
    for day, sky, move, peak, rest, r in rows:
        if gm:
            print(f"day {day}: {sky} ({move}, d6 {r}); gust peak {WIND_STEPS[peak]}, then {WIND_STEPS[rest]} the rest of the day")
        else:
            print(f"day {day}: {sky}; " + ("gusty at times" if peak >= 3 else "steady air"))
    if gm:
        print("player view: run again with --view player for what the party sees")
    print(f"ok: {a.days} day(s) inside {band[0]}..{band[-1]}")


TRAVEL_LIGHT = {"day": 1.0, "moon": 0.5, "dark": 0.25}
TRAVEL_OBSCURE = {"fog": 0.5, "snow": 0.75, "blizzard": 0.25, "dust": 0.5}
LIGHT_NAV_DC = {"day": 0, "moon": 2, "dark": 5}


def travel_light_frac(a):
    frac = TRAVEL_LIGHT[a.light or "day"] * (TRAVEL_OBSCURE[a.obscure] if a.obscure else 1)
    if frac < 1:
        shown = min(1.0, frac * 2) if a.push else frac
        print(f"light {a.light or 'day'}" + (f", {a.obscure}" if a.obscure else "") + f": speed x{frac:g}, applied last"
              + (f"; pushing: x{shown:g} (capped at double), one obstacle check per hour" if a.push else ""))
        if a.light in ("moon", "dark"):
            print("night: probe the ground ahead; a fall or a wrong turn on a failed obstacle check")
        return shown
    return 1.0


def travel_navigators(a, whole):
    """Secret roll per navigator a day: failure veers 90 degrees; the worst roll, failed by 5+, reverses."""
    import random
    rng = random.Random(a.seed)
    dc = NAV_DC[a.terrain] + LIGHT_NAV_DC[a.light or "day"]
    if a.known or not NAV_DC[a.terrain]:
        print("navigation: no checks (known route or road)")
        return
    print(f"navigation (GM only): {a.navigators} navigator(s), d20 {a.navigate:+d} vs {dc}")
    for day in range(1, whole + 1):
        rolls = [rng.randint(1, 20) + a.navigate for _ in range(a.navigators)]
        worst = min(rolls)
        calls = []
        for n, r in enumerate(rolls, 1):
            if r >= dc:
                call = "on course"
            elif r == worst and dc - r >= 5:
                call = "reversed (heading back the way you came)"
            else:
                call = "veered 90 degrees " + rng.choice(("left", "right"))
            calls.append(call)
            print(f"day {day}: navigator {n} {r} vs {dc}: {call}")
        if len(set(calls)) > 1:
            print(f"day {day}: navigators disagree; the players choose whose heading to follow")


def travel_road_segment(a):
    """Two stages a watch: none, mundane or dangerous, then that band's table for the segment."""
    import random
    rng = random.Random(a.seed)
    try:
        lo, hi = (int(x) for x in a.segment_odds.split("/"))
    except ValueError:
        die("--segment-odds wants MUNDANE/DANGEROUS d20 floors, e.g. 13/19")
    segs = load_json(a.road_segment) if a.road_segment else [{"name": "road"}]
    if isinstance(segs, dict):
        segs = segs.get("segments", [])
    for s in segs:
        name = s.get("name", "?")
        for watch in ("morning", "afternoon", "night"):
            r = rng.randint(1, 20)
            band = "dangerous" if r >= hi else "mundane" if r >= lo else "none"
            line = f"{name} {watch}: d20 {r}: {band}"
            tab = s.get(band) if band != "none" else None
            if tab:
                line += f" -> {rng.choice(tab)}"
            elif band == "mundane":
                line += " (mostly locals)"
            print(line)
    print(f"ok: {len(segs)} segment(s), none under {lo}, mundane {lo}-{hi - 1}, dangerous {hi}+")


SPOIL_TABLE = {1: "poisonous", 2: "spoiled (half the amount)", 3: "filler (looks right, no use)"}


def forage_spoil(rng, mod, i):
    """Second roll per find; skill adds safety (+1 per 4 of --mod), never more finds."""
    r = rng.randint(1, 6)
    bonus = max(0, mod) // 4
    print(f"  find {i + 1} spoil d6 {r}" + (f"+{bonus}" if bonus else "") + f": {SPOIL_TABLE.get(r + bonus, 'good')}")


def rest_sleep_log(a):
    """No penalty until the second short night running; the run's average sleep sets it; one full night clears."""
    try:
        hrs = [float(x) for x in a.sleep_log.split(",") if x.strip()]
    except ValueError:
        die("--sleep-log wants hours per night, e.g. 8,5,4,8")
    run, penalty = [], 0
    for n, h in enumerate(hrs, 1):
        if h >= a.full:
            note = "full night: debt cleared" if penalty or run else "full night"
            run, penalty = [], 0
        elif h < a.short:
            run.append(h)
            if len(run) >= 2:
                avg = sum(run) / len(run)
                penalty = 1 if avg >= 4 else 2 if avg >= 2 else 3
                note = f"short night {len(run)} running (average {avg:.1f} h): -{penalty} to checks"
            else:
                note = "short night: no effect yet"
        else:
            note = f"middling night: debt held at -{penalty}" if penalty else "middling night"
        print(f"night {n}: {h:g} h; {note}")
    print(f"ok: sleep debt now -{penalty}")


AIR_DRAIN = {"rest": 1, "work": 2, "fight": 3}
AIR_FIRE = 6
AIR_VENT = {"sealed": 0, "poor": 2, "fair": 5, "good": 999}
SMOKE_FT = {"sealed": 1.0, "poor": 0.5, "fair": 0.25, "good": 0.0}


def cmd_air(a):
    """Sealed-space air: a pool of air units drained per breather by effort and per fire; vents refill; smoke drops."""
    drain = 0
    for part in (a.breathers or "").split(","):
        if not part.strip():
            continue
        eff, _, n = part.partition(":")
        if eff not in AIR_DRAIN or not n.isdigit():
            die(f"bad breathers {part!r} (use rest:2,work:1,fight:1)")
        drain += AIR_DRAIN[eff] * int(n)
    drain += AIR_FIRE * a.fires
    if a.volume <= 0:
        die("--volume must be above 0")
    pool = a.volume / 10
    net = drain - AIR_VENT[a.vent]
    print(f"air: {pool:g} units ({a.volume:g} cu ft), drain {drain}/turn, vent {a.vent} refills {min(AIR_VENT[a.vent], drain)}")
    if net <= 0:
        print("air holds: the vents keep up")
    else:
        print(f"air out in {pool / net:.1f} turn(s); after that a save each turn: failure costs 1d6 HP and a fatigue step, not death")
    if a.fires:
        rate = SMOKE_FT[a.vent] * a.fires
        if rate:
            t = max(0.0, (a.ceiling - a.head) / rate)
            print(f"smoke layer drops {rate:g} ft/turn from the {a.ceiling:g} ft ceiling: head height ({a.head:g} ft) in {t:.1f} turn(s)")
        else:
            print("smoke clears through the vents")
    print("ok: air")


COLLAPSE_WHERE = ("ahead: the way on is blocked, find a detour", "ahead: the way on is blocked, find a detour",
                  "behind: the way back is cut", "a side passage closes", "a side passage closes",
                  "overhead: a save or 2d6 damage, then dig out (never instant death)")


def cmd_collapse(a):
    """Cave-in cascade over an adjacency JSON, chance falling per step (flat if rotten); --daily places one by direction."""
    import random
    rng = random.Random(a.seed)
    if a.daily:
        r = rng.randint(1, a.odds)
        if r != 1:
            print(f"daily d{a.odds} {r}: no collapse today")
        else:
            print(f"daily d{a.odds} 1: collapse {rng.choice(COLLAPSE_WHERE)} (placed relative to travel: it reroutes)")
        return print("ok: collapse daily")
    if not a.file or not a.start:
        die("collapse needs FILE and --start CELL (or --daily)")
    d = load_json(a.file)
    cells = d.get("cells", d) if isinstance(d, dict) else {}
    if a.start not in cells:
        die(f"start {a.start!r} not in cells")
    bad = sorted({n for v in cells.values() for n in v if n not in cells})
    if bad:
        report([f"unknown neighbour {n}" for n in bad], [], "")
    fallen, front, step = {a.start}, [a.start], 0
    print(f"step 0: {a.start} falls")
    while front:
        step += 1
        chance = a.chance if a.rotten else a.chance - a.step * (step - 1)
        if chance <= 0:
            break
        nxt = []
        for c in front:
            for n in cells[c]:
                if n in fallen:
                    continue
                r = rng.randint(1, 100)
                if r <= chance:
                    fallen.add(n)
                    nxt.append(n)
                    print(f"step {step}: {n} falls (d100 {r} <= {chance})")
        front = nxt
    print(f"ok: {len(fallen)} of {len(cells)} cell(s) fell" + (" (rotten rock: flat chance)" if a.rotten else ""))


STRONG_STAFF = {"chapel": "priest", "library": "scribe", "forge": "smith", "stable": "groom", "kennel": "handler",
                "lab": "alchemist", "garden": "gardener", "kitchen": "cook"}
UPKEEP_BAND = (0.01, 0.03)
INCOME_BAND = (0.005, 0.02)
NEIGHBOUR_REACT = ("raids before the walls are done", "demands tribute", "sends a spy among the workers",
                   "waits and watches", "offers trade", "offers an alliance, with strings")
WHY_NOT_BUILT = ("the ground floods in spring", "an old curse the locals still fear", "a monster's lair lies under it",
                 "a lord already claims it", "the last builder vanished", "nobody needed it before the new road")


def stronghold_lint(d, warns):
    if not d.get("water_inside"):
        warns.append("hook: no water inside the walls; a siege ends fast")
    if not d.get("food_inside"):
        warns.append("hook: no food store inside")
    if d.get("interior") == "wood" and d.get("shell", "stone") == "stone":
        warns.append("hook: wooden interior in a stone shell; one fire guts it")
    if d.get("defence_scale") == "army":
        warns.append("hook: defences sized only for armies; a small strike team walks past them")
    for e in d.get("secret_exits") or []:
        if e.get("known_to_former"):
            warns.append(f"hook: secret exit {e.get('name', '?')} is known to former owners")
    for o in d.get("outposts") or []:
        if not o.get("signal"):
            warns.append(f"hook: outpost {o.get('name', '?')} cannot signal home")
        if d.get("hidden") and o.get("lit"):
            warns.append(f"hook: lit outpost {o.get('name', '?')} gives the hidden site away")
    for w in d.get("watch_posts") or []:
        if w.get("watchers", 1) < 2:
            warns.append(f"hook: watch post {w.get('name', '?')} has one watcher")
    for t in d.get("traps") or []:
        if isinstance(t, dict) and not t.get("tender"):
            warns.append(f"hook: trap {t.get('name', '?')} has no one to tend it")


def stronghold_upkeep(d, errs, warns):
    staff = d.get("staff") or []
    roles = [str(s.get("role", "")).lower() for s in staff]
    if "steward" not in roles:
        errs.append("no steward: hire the steward first, it sizes the rest of the staff")
    rooms = d.get("rooms") or []
    want = max(1, math.ceil(len(rooms) / 2))
    servants = sum(1 for r in roles if r not in ("steward", "guard captain"))
    print(f"staff: {len(staff)} ({servants} beyond steward and captain); about {want} for {len(rooms)} room(s), one per two")
    if servants < want:
        warns.append(f"{servants} staff for {len(rooms)} rooms; about {want} wanted")
    for r in rooms:
        need = STRONG_STAFF.get(str(r.get("kind", "")).lower())
        if need and need not in roles:
            warns.append(f"room {r.get('name', '?')} ({r.get('kind')}) wants a {need}")
    lv = {str(s.get("role", "")).lower(): s.get("level") for s in staff}
    if lv.get("steward") is not None and lv.get("steward") == lv.get("guard captain"):
        warns.append("hook: steward and guard captain are the same level; they clash over who runs the place")
    v = d.get("value")
    if isinstance(v, (int, float)):
        print(f"upkeep {v * UPKEEP_BAND[0]:g}-{v * UPKEEP_BAND[1]:g} gp a month; income {v * INCOME_BAND[0]:g}-{v * INCOME_BAND[1]:g}")
    else:
        warns.append("no value (build cost) for the upkeep bands")
    if len(d.get("income") or []) > 1:
        warns.append("income from more than one source; pick the one that pays and make the rest colour")


def stronghold_threats(d, seed):
    import random
    rng = random.Random(seed)
    for n in d.get("neighbours") or []:
        print(f"neighbour {n.get('name', '?')}: {rng.choice(NEIGHBOUR_REACT)}")
    print(f"why nobody built here before: {rng.choice(WHY_NOT_BUILT)}")


def site_stronghold_extra(a):
    if not a.file:
        die("site --lint/--upkeep/--threats need a file")
    d = load_json(a.file)
    sd = dict(d.get("stronghold") or {})
    for k, v in d.items():
        if k != "stronghold":
            sd.setdefault(k, v)
    errs, warns = [], []
    if a.lint:
        stronghold_lint(sd, warns)
    if a.upkeep:
        stronghold_upkeep(sd, errs, warns)
    if a.threats:
        stronghold_threats(sd, a.seed)
    report(errs, warns, "stronghold " + " ".join(k for k in ("lint", "upkeep", "threats") if getattr(a, k)))


WANDER_RISK = {"low": (0, "inside a patrol radius"), "medium": (1, "on a high road"),
               "high": (2, "off the road"), "extreme": (4, "cursed or abandoned ground")}
PURCHASE_BASE = 50


def settlement_purchase(c, base):
    """Monthly cap on what a settlement buys from the party: base times 2 per size class above thorp."""
    names = [b["name"] for b in SIZE_BANDS]
    if c.get("size") not in names:
        die(f"size {c.get('size')!r}, use " + ", ".join(names))
    cap = base * 2 ** names.index(c["size"])
    print(f"{c['size']}: buys up to {cap:g} gp a month from the party (doubles each size class)")
    return cap


REALM_TEMPLATE = ("name", "ruler", "capital", "population", "law", "faith", "trade", "threats", "changing_times")
JURISDICTION = ("roads", "courts", "cities", "villages")


def realm_changing_times(d, errs, warns):
    for k in REALM_TEMPLATE:
        if not d.get(k):
            warns.append(f"template: no {k}")
    ct = d.get("changing_times") or {}
    if ct:
        segs, filled = ct.get("clock"), ct.get("filled", 0)
        if not isinstance(segs, int) or segs < 2:
            errs.append("changing_times.clock wants a whole number of segments, 2 or more")
        else:
            print(f"tension clock: {filled}/{segs} '{ct.get('trend', '?')}'" + (f"; sign to watch: {ct['sign']}" if ct.get("sign") else ""))
            if filled >= segs:
                warns.append("tension clock is full: the trend lands now")
        if not ct.get("sign"):
            warns.append("changing_times: no sign for the players to watch")
    j = d.get("jurisdiction") or {}
    for k in JURISDICTION:
        if not j.get(k):
            warns.append(f"jurisdiction: who answers for {k}?")
        else:
            print(f"jurisdiction {k}: {j[k]}")


CASCADE_EVERY = {"wilds": 4, "road": 4, "city": 2, "dungeon": 1}


def cascade_range(spec):
    lo, _, hi = str(spec).partition("-")
    return int(lo), int(hi or lo)


def encounter_cascade(a):
    """Master table by context to a category, then the category's terrain column; 'twice' rolls twice more on a smaller die."""
    import random
    d = load_json(a.cascade)
    rng = random.Random(a.seed)
    ctx = a.context or "wilds"
    master = (d.get("master") or {}).get(ctx)
    if not master:
        die(f"no master table for context {ctx!r}")
    cats = d.get("categories") or {}
    errs = [f"master {ctx}: unknown category {m.get('to')}" for m in master if m.get("to") not in cats and m.get("to") != "twice"]
    if errs:
        report(errs, [], "")
    big = max(cascade_range(m["roll"])[1] for m in master)
    small = max([cascade_range(m["roll"])[1] for m in master if m.get("to") != "twice"] or [big])
    print(f"context {ctx}: check every {CASCADE_EVERY.get(ctx, 4)} h; master d{big}")

    def pick(die_n, depth):
        r = rng.randint(1, die_n)
        pad = "  " * depth
        m = next((m for m in master if cascade_range(m["roll"])[0] <= r <= cascade_range(m["roll"])[1]), None)
        if m is None:
            return print(f"{pad}d{die_n} {r}: no row")
        if m["to"] == "twice":
            print(f"{pad}d{die_n} {r}: roll twice more on d{small}")
            for _ in range(2):
                pick(small, depth + 1)
            return
        cat = cats[m["to"]]
        col = cat.get(a.terrain) if isinstance(cat, dict) else cat
        if col in (None, "-", []):
            return print(f"{pad}d{die_n} {r}: {m['to']}: never in {a.terrain} (dash); nothing")
        print(f"{pad}d{die_n} {r}: {m['to']}: {rng.choice(col) if isinstance(col, list) else col}")
    pick(big, 0)
    print("ok: cascade")


TWIST_TYPES = ("sympathetic", "framed", "backer", "weak_point", "originator", "pc_keyed")


def adventure_seed(d, a, errs, warns):
    if a.twists:
        tw = d.get("twists") or []
        if not tw:
            import random
            pick = random.Random(a.seed).sample(TWIST_TYPES, min(a.twists, len(TWIST_TYPES)))
            print("twists to write (rival answers to one core question): " + ", ".join(pick))
        else:
            if len(tw) != a.twists:
                warns.append(f"{len(tw)} twist(s), want {a.twists}")
            types = [t.get("type") for t in tw]
            for t in types:
                if t not in TWIST_TYPES:
                    errs.append(f"twist type {t!r}, use " + ", ".join(TWIST_TYPES))
            for t in sorted({t for t in types if t and types.count(t) > 1}):
                warns.append(f"two twists of type {t}; make them rival answers of different kinds")
            if not d.get("question"):
                warns.append("no question: the twists should answer one core question")
    if a.epilogue:
        ep = d.get("epilogue") or {}
        if not ep.get("text"):
            errs.append("no epilogue.text: what follows because the PCs won")
        elif "escape" in ep["text"].lower():
            warns.append("epilogue leans on the villain escaping; build it from what the win changed")
        need = ep.get("twist")
        if need and need not in [t.get("type") for t in d.get("twists") or []]:
            warns.append(f"epilogue assumes twist {need}, which is not among the twists")
    if a.hook:
        if not (d.get("patron") or {}).get("selfish"):
            warns.append("hook: the patron has no selfish motive")
        if not any(str(r.get("kind", "")).lower() != "combat" for r in d.get("routes") or []):
            warns.append("hook: no non-combat route")
        if not d.get("pc_slot"):
            warns.append("hook: no slot tied to a PC's backstory")


# 0.37.0: spotlight, pacing, finales, prophecies, escorts, curses. Structure from the books; every number is ours.

SPOTLIGHT_MAX = 0.40  # one PC may own at most this share of threads; our number
NONPLOT_MAX = 0.50  # non-plot scenes per session; our number
COMBAT_MAX = 0.70  # combat share of all scenes; our number
FINALE_STEPS = ("mayhem", "duel", "resolution")


def bullets_of(lines):
    return [l[2:].strip() for l in lines if l[:2] in ("- ", "* ")]


def names_list(v):
    return [x.strip() for x in str(v or "").replace("|", ",").split(",") if x.strip()]


def threads_spotlight(a):
    """## Threads bullets 'name; pc: A; kind: conflict; opposes: X' and ## PCs (or --pcs): spotlight spread."""
    sec = prep_sections(Path(a.card).read_text(encoding="utf-8"))
    th = bullets_of(sec.get("threads", []))
    if not th:
        die("no ## Threads bullets")
    pcs = names_list(a.pcs) if a.pcs else [b.split(";")[0].strip() for b in bullets_of(sec.get("pcs", []))]
    if not pcs:
        die("--spotlight needs ## PCs bullets or --pcs A,B,C")
    errs, warns, own = [], [], {p.lower(): 0 for p in pcs}
    for t in th:
        name = t.split(";")[0].strip()
        owners = names_list(tag(t, "pc"))
        if not owners:
            warns.append(f"{name}: no pc: owner")
        for o in owners:
            if o not in own:
                warns.append(f"{name}: pc {o} is not in the party")
            else:
                own[o] += 1
        if tag(t, "kind") == "conflict" and not tag(t, "opposes"):
            errs.append(f"{name}: conflict thread with no opposes: (who or what it is against)")
    for p in pcs:
        n = own[p.lower()]
        share = n / len(th)
        print(f"{p}: {n} thread(s), {share:.0%}")
        if n == 0:
            errs.append(f"{p} owns no thread; give them one")
        elif share > SPOTLIGHT_MAX and len(pcs) > 1:
            warns.append(f"{p} owns {share:.0%} of threads, over {SPOTLIGHT_MAX:.0%}; share the spotlight")
    report(errs, warns, f"{len(th)} threads over {len(pcs)} PCs")


def party_stakes(a):
    """Each PC needs goal, stake, blocker (what stops them walking away) and 2+ threads."""
    pcs = load_list(a.file, "pcs")
    errs = []
    for p in pcs:
        n = p.get("name", "?")
        miss = [k for k in ("goal", "stake", "blocker") if not p.get(k)]
        if miss:
            errs.append(f"{n}: no " + ", ".join(miss))
        t = p.get("threads") or []
        if len(t) < 2:
            errs.append(f"{n}: {len(t)} thread(s), want 2+ so one stalled thread does not bench them")
    report(errs, [], f"{len(pcs)} PCs have goal, stake, blocker and threads")


def campaign_pacing(c):
    """sessions: [{name, advances, stake_raise, hook, finale, scenes: [{kind plot|side|combat, deadly, warning}]}]."""
    ss = c.get("sessions") or []
    if not ss:
        die("--pacing needs sessions: [...]")
    errs, warns = [], []
    fin = next((i for i, s in enumerate(ss) if s.get("finale")), len(ss) - 1)
    if not any(s.get("stake_raise") for s in ss[:fin]):
        errs.append("no stake_raise in a session before the finale; raise the stakes first")
    allsc, warned = [], False
    for i, s in enumerate(ss):
        n = s.get("name", f"session {i + 1}")
        sc = s.get("scenes") or []
        if not s.get("advances"):
            errs.append(f"{n}: no advances: (what moves the plot this session)")
        side = [x for x in sc if x.get("kind") == "side"]
        if sc and len(side) / len(sc) >= NONPLOT_MAX:
            warns.append(f"{n}: {len(side)}/{len(sc)} non-plot scenes, at or over {NONPLOT_MAX:.0%}")
        if i != fin and not s.get("hook"):
            warns.append(f"{n}: no hook: to end on")
        for x in sc:
            if x.get("warning"):
                warned = True
            if x.get("deadly") and not warned:
                errs.append(f"{n}: deadly scene {x.get('name', '?')} with no earlier warning: scene")
        allsc += sc
    fights = [x for x in allsc if x.get("kind") == "combat"]
    if allsc:
        share = len(fights) / len(allsc)
        print(f"combat {share:.0%} of {len(allsc)} scenes")
        if share >= COMBAT_MAX:
            warns.append(f"combat is {share:.0%} of scenes, at or over {COMBAT_MAX:.0%}")
    report(errs, warns, f"{len(ss)} sessions paced")


def prep_players(a):
    """--players JSON [{name, wants: [tags], engagement}]; ## Scenes bullets carry serves: and lead:."""
    sec = prep_sections(Path(a.card).read_text(encoding="utf-8"))
    pl = load_list(a.players, "players")
    sc = bullets_of(sec.get("scenes", []))
    if not sc:
        die("no ## Scenes bullets")
    warns = []
    for p in pl:
        n = p.get("name", "?")
        keys = {n.lower()} | {w.lower() for w in p.get("wants") or []}
        hit = [s.split(";")[0] for s in sc if keys & {x.lower() for x in names_list(tag(s, "serves"))}]
        print(f"{n}: served by {len(hit)} scene(s)")
        if not hit:
            warns.append(f"{n}: no scene serves them (wants: {', '.join(p.get('wants') or []) or 'none listed'})")
        if str(p.get("engagement", "")).lower() == "low":
            for s in sc:
                if n.lower() in [x.lower() for x in names_list(tag(s, "lead"))]:
                    warns.append(f"{n}: low engagement but leads {s.split(';')[0]}; give them a side role first")
    report([], warns, f"{len(pl)} players over {len(sc)} scenes")


def prep_finale(a):
    """Every conflict: tag in ## Scenes needs a ## Finale beat; beats mayhem, duel, resolution in order; a duel per PC."""
    sec = prep_sections(Path(a.card).read_text(encoding="utf-8"))
    fb = bullets_of(sec.get("finale", []))
    if not fb:
        die("no ## Finale bullets (beat: mayhem|duel|resolution; conflict: X; pc: A; opponent: Y)")
    errs, warns = [], []
    conf = {tag(s, "conflict") for k, v in sec.items() if k != "finale" for s in bullets_of(v)} - {""}
    done = {tag(b, "conflict") for b in fb}
    for c in sorted(conf - done):
        errs.append(f"conflict {c} has no finale beat")
    beats = [tag(b, "beat") for b in fb]
    bad = [b for b in beats if b not in FINALE_STEPS]
    if bad:
        errs.append(f"beat values {bad}; use {', '.join(FINALE_STEPS)}")
    order = [FINALE_STEPS.index(b) for b in beats if b in FINALE_STEPS]
    if order != sorted(order):
        warns.append("finale beats out of order; run mayhem, then duels, then resolution")
    for s in FINALE_STEPS:
        if s not in beats:
            warns.append(f"no {s} beat")
    pcs = names_list(a.pcs) if a.pcs else [b.split(";")[0].strip() for b in bullets_of(sec.get("pcs", []))]
    for p in pcs:
        if not any(tag(b, "beat") == "duel" and p.lower() in names_list(tag(b, "pc")) and tag(b, "opponent") for b in fb):
            warns.append(f"{p} has no personal opponent in a duel beat")
    report(errs, warns, f"{len(fb)} finale beats, {len(conf)} conflicts")


def villain_clues(sec, clues_file, warns, errs):
    """stimuli: and weakness: lines each need a clue: bullet with reveals: that key; --clues counts pointing clues."""
    ext = load_list(clues_file, "clues") if clues_file else []
    for name, lines in sec.items():
        b = bullets_of(lines)
        planted = {tag(x, "reveals") for x in b if x.lower().startswith("clue:")}
        planted |= {str(c.get("reveals", "")).lower() for c in ext if str(c.get("points_to", "")).lower() == name}
        for k in ("stimuli", "weakness"):
            if any(x.lower().startswith(k + ":") for x in b) and k not in planted:
                errs.append(f"{name}: {k}: with no planted clue (clue: ...; reveals: {k})")
        if clues_file:
            n = sum(1 for c in ext if str(c.get("points_to", "")).lower() == name)
            print(f"{name}: {n} clue(s) point at them")
            if n < 3:
                warns.append(f"{name}: {n} clue(s) point at them; 3+ so one missed clue does not hide them")


def twist_prophecy(a):
    """Prophecies JSON [{text, kind if|when, goal, symbols: [{symbol, referent, hints: [..]}]}]."""
    ps = load_list(a.twists, "prophecies")
    errs, warns = [], []
    for i, p in enumerate(ps, 1):
        n = p.get("name") or f"prophecy {i}"
        k = p.get("kind")
        if k not in ("if", "when"):
            errs.append(f"{n}: kind {k!r}; tag it if (may happen) or when (will happen)")
        if k == "when" and not p.get("goal"):
            errs.append(f"{n}: a when prophecy needs a goal: the PCs can pursue, or they only watch fate")
        syms = p.get("symbols") or []
        if not syms:
            warns.append(f"{n}: no symbols")
        for s in syms:
            sn = s.get("symbol", "?")
            if not s.get("referent"):
                errs.append(f"{n}: symbol {sn} has no referent (what it really means)")
            if len(s.get("hints") or []) < 2:
                warns.append(f"{n}: symbol {sn} has {len(s.get('hints') or [])} hint(s); a ladder of 2+ from vague to plain")
    report(errs, warns, f"{len(ps)} prophecies")


CHECK_FAIL = ("safe", "hazardous", "fateful")
UNCERTAIN_PARTIAL = 5  # missing by less than this is a partial truth; our number


def check_lint(a):
    """Check cards JSON [{name, mods: [..], fail: safe|hazardous|fateful}]."""
    cs = load_list(a.character, "checks")
    errs, warns = [], []
    for c in cs:
        n = c.get("name", "?")
        if len(c.get("mods") or []) >= 2:
            warns.append(f"{n}: {len(c['mods'])} stacked modifiers; fold them into one")
        if c.get("fail") not in CHECK_FAIL:
            errs.append(f"{n}: no fail tag ({', '.join(CHECK_FAIL)}): what failing costs")
    report(errs, warns, f"{len(cs)} checks")


def check_uncertain(a):
    """Hidden GM d20 + bonus against DC: full truth, partial truth (miss by under 5) or false belief."""
    import random
    if a.dc is None:
        die("--uncertain needs --dc")
    b = a.bonus or 0
    full = min(20, max(0, 21 - (a.dc - b))) / 20
    part = min(20, max(0, 21 - (a.dc - UNCERTAIN_PARTIAL + 1 - b))) / 20 - full
    print(f"odds: full {full:.0%}, partial {part:.0%}, false {1 - full - part:.0%} (d20{b:+d} vs DC {a.dc})")
    r = random.Random(a.seed).randint(1, 20)
    m = r + b - a.dc
    out = "full" if m >= 0 else ("partial" if m > -UNCERTAIN_PARTIAL else "false")
    print(f"GM only: rolled {r}{b:+d} = {r + b}, {out}")
    print({"full": "player hears: you are sure, and you are right",
           "partial": "player hears: you are sure; tell part of the truth",
           "false": "player hears: you are sure; tell them something wrong they believe"}[out])


def table_roll(a):
    """Roll a CSV table: d1000 as three d10s; --columns rolls each column on its own."""
    import random
    if len(a.tables) != 1:
        die("table roll FILE.csv [--columns] [--count N] [--seed N]")
    rows, covered, errs = read_table(a.tables[0])
    if errs:
        die("; ".join(errs))
    top, rnd = max(covered), random.Random(a.seed)
    cols = [k for k in rows[0] if k != "roll"]

    def one():
        if top == 1000:
            h, t, u = rnd.randint(0, 9), rnd.randint(0, 9), rnd.randint(0, 9)
            v = h * 100 + t * 10 + u or 1000
            return v, f"d1000 {h}{t}{u}"
        v = rnd.randint(1, top)
        return v, f"d{top} {v}"

    def row(v):
        return next(r for r in rows if roll_range(r)[0] <= v <= roll_range(r)[1])

    for _ in range(a.count or 1):
        if a.columns:
            parts = []
            for k in cols:
                v, txt = one()
                parts.append(f"{k}={row(v)[k]} ({txt})")
            print("; ".join(parts))
        else:
            v, txt = one()
            print(f"{txt}: " + ", ".join(row(v)[k] for k in cols))


ESCORT_SURVIVAL = 0.25  # survival XP as a share of the route's room XP; our number


def shortest(by, start, goal, extra=()):
    from collections import deque
    q, prev = deque([start]), {start: None}
    while q:
        n = q.popleft()
        if n == goal:
            path = []
            while n:
                path.append(n)
                n = prev[n]
            return path[::-1]
        for nx in list(by.get(n, {}).get("exits") or []) + [t for f, t in extra if f == n]:
            if nx in by and nx not in prev:
                prev[nx] = n
                q.append(nx)
    return None


def rooms_skip(a, rooms):
    """--skip DOOR: rooms with shortcuts: [{door, to}]; rooms and awards on the normal route cut when it opens first."""
    by = {r.get("name", "?"): r for r in rooms}
    sc = [(n, s.get("to")) for n, r in by.items() for s in r.get("shortcuts") or [] if s.get("door") == a.skip]
    if not sc:
        die(f"no room has a shortcut door {a.skip}")
    goal = next((n for n, r in by.items() if r.get("goal")), None)
    if not goal:
        die("--skip: mark a room goal: true")
    start = entry_rooms(rooms)[0]
    base, cut = shortest(by, start, goal), shortest(by, start, goal, sc)
    if not base or not cut:
        die("--skip: no path from the entry to the goal")
    gone = [n for n in base if n not in cut]
    xp = sum(int(by[n].get("xp", 0)) for n in gone)
    aw = [x for n in gone for x in by[n].get("awards") or []]
    print(f"normal route: {' > '.join(base)}")
    print(f"door {a.skip} first: {' > '.join(cut)}")
    print(f"cut off: {', '.join(gone) or 'nothing'}; {xp} XP" + (f"; awards {', '.join(aw)}" if aw else ""))
    if aw:
        print("warn: awards past the shortcut are lost; move one or give the shortcut its own reward")


def rooms_rally(a, rooms):
    """--rally ALLY: foes with flee_to (or flees: true) join the room holding foe ALLY for the finale."""
    home = next((r for r in rooms for f in r.get("foes") or [] if f.get("name") == a.rally), None)
    if not home:
        die(f"no foe named {a.rally}")
    base = sum(int(f.get("count", 1)) for f in home.get("foes") or [])
    join = [(r.get("name", "?"), f) for r in rooms if r is not home for f in r.get("foes") or []
            if f.get("flee_to") or f.get("flees")]
    extra = sum(int(f.get("count", 1)) for _, f in join)
    for rn, f in join:
        print(f"{rn}: {f.get('name', 'foe')} x{f.get('count', 1)} flees to {a.rally}")
    print(f"{a.rally}'s finale force: min {base} (every fleer cut down), max {base + extra} (all escape)")


def cmd_escort(a):
    """Escort NAME along --route over a rooms JSON: flee-and-rejoin per foe room, patience for lingering, survival XP."""
    rooms = load_list(a.file, "rooms")
    by = {r.get("name", "?"): r for r in rooms}
    route = names_list(a.route)
    miss = [x for x in route if x not in by]
    if miss:
        die(f"--route rooms not found: {miss}")
    left, xp = a.patience, 0
    for i, rn in enumerate(route):
        r = by[rn]
        xp += int(r.get("xp", 0))
        nxt = route[i + 1] if i + 1 < len(route) else "the exit"
        notes = []
        if r.get("foes") or r.get("threat"):
            notes.append(f"{a.name} flees on the first blow and rejoins in {nxt}")
        lin = int(r.get("linger", 0))
        if lin:
            left -= lin
            notes.append(f"lingering costs {lin} patience, {max(left, 0)} left")
            if left < 0:
                notes.append(f"{a.name} runs out of patience and goes on alone")
        print(f"{rn}: " + ("; ".join(notes) or "quiet"))
    bonus = round(xp * ESCORT_SURVIVAL)
    print(f"route XP {xp}; {a.name} alive at the end adds {bonus} XP ({ESCORT_SURVIVAL:.0%}, ours)")


def tracker_curse(a, d):
    """curse NAME CURSE [STEPS] --stack N [--clear-flag F] [--upkeep 24h]; curse clear NAME CURSE FLAG."""
    if a.args[:1] == ["clear"]:
        if len(a.args) != 4:
            die("curse clear NAME CURSE FLAG")
        c = find(d, a.args[1])
        x = next((x for x in c.get("curses", []) if x["name"].lower() == a.args[2].lower()), None)
        if not x:
            die(f"{c['name']} has no curse {a.args[2]}")
        if x.get("clear") and x["clear"].lower() != a.args[3].lower():
            die(f"{x['name']} is cleared by {x['clear']}, not {a.args[3]}")
        c["curses"].remove(x)
        d["log"].append(f"r{d['round']} {c['name']}: {x['name']} cleared by {a.args[3]}")
        print(f"{c['name']}: {x['name']} cleared")
        return
    if len(a.args) not in (2, 3):
        die("curse NAME CURSE [STEP1,STEP2,...] --stack N")
    c = find(d, a.args[0])
    labels = names_list(a.args[2]) if len(a.args) == 3 else []
    n = len(labels) or a.stack or 3
    x = next((x for x in c.get("curses", []) if x["name"].lower() == a.args[1].lower()), None)
    if not x:
        x = {"name": a.args[1], "steps": labels or [f"step {i}" for i in range(1, n + 1)], "step": 0}
        if a.clear_flag:
            x["clear"] = a.clear_flag
        if a.upkeep:
            x["upkeep"] = a.upkeep
        c.setdefault("curses", []).append(x)
        print(f"{c['name']}: first dose of {x['name']}: save now{dc_text({'dc': a.dc})}; a pass leaves no curse. "
              "Later doses get no save.")
    elif x["step"] + 1 >= len(x["steps"]):
        print(f"{c['name']}: {x['name']} is already at its last step")
    else:
        x["step"] += 1
        print(f"{c['name']}: dose {x['step'] + 1}, no save")
    k = len(x["steps"])
    print(f"{x['name']} step {x['step'] + 1}/{k}: {x['steps'][x['step']]}"
          + (f" (permanent until {x.get('clear', 'cleared')})" if x["step"] == k - 1 else ""))
    d["log"].append(f"r{d['round']} {c['name']}: {x['name']} step {x['step'] + 1}")


def tracker_rest(a, d):
    """rest NAME [--failed]: curses with --upkeep need a save; a failed one voids the rest (no healing)."""
    if len(a.args) != 1:
        die("rest NAME [--failed]")
    c = find(d, a.args[0])
    up = [x for x in c.get("curses", []) if x.get("upkeep")]
    for x in up:
        print(f"{c['name']}: save against {x['name']} (every {x['upkeep']})")
    if a.failed and up:
        print(f"{c['name']}: rest voided; no HP or recovery from it")
        d["log"].append(f"r{d['round']} {c['name']}: rest voided")
    else:
        c["hp"] = c["max_hp"]
        print(f"{c['name']}: rested to {c['hp']}")


def encounter_phase(a):
    """--phase TERRAIN: changes on the boss's first action, ends at her death; --summons are removed then."""
    print(f"phase: on the boss's first action the field becomes {a.phase}")
    print("phase ends when the boss dies; the terrain reverts")
    if a.summons:
        print(f"stranded summons removed at her death: {', '.join(names_list(a.summons))}")
    if a.hazard:
        print("warn: --phase terrain is part of the boss fight, not a hazard; do not also count it as --hazard XP")


# 0.38.0: daily load, exploring tasks, shops and stashes, task pace, clue tiers, bribes, repair, trade weeks,
# hire rates, forcing doors, eras, edges and wards, quest gates, rematch resources, PC files, magic. Every number is ours.

DAY_WEIGHT = {"easy": 1, "medium": 2, "hard": 3, "deadly": 4}  # fight load per difficulty; ours
DAY_CAP = 12  # load a party can take between long rests; ours (about six medium fights)


def adventure_day(a):
    """scenes in play order with difficulty, and rest: short|long markers: load per day and hard runs."""
    scenes = load_list(a.file, "scenes")
    errs, warns, day, load, run, days = [], [], 1, 0, 0, []
    for s in scenes:
        r = str(s.get("rest", "")).lower()
        if r in ("short", "long"):
            run = 0
            if r == "long":
                days.append((day, load))
                day += 1
                load = 0
            continue
        d = str(s.get("difficulty", "")).lower()
        if d not in DAY_WEIGHT:
            errs.append(f"{s.get('name', '?')}: difficulty {d or 'missing'}, use " + ", ".join(DAY_WEIGHT))
            continue
        load += DAY_WEIGHT[d]
        run = run + 1 if d in ("hard", "deadly") else 0
        if run == 3:
            warns.append(f"day {day}: three hard or deadly fights in a row at {s.get('name', '?')}; put a short rest between")
    if load:
        days.append((day, load))
    for n, l in days:
        print(f"day {n}: load {l} of {a.cap:g}")
        if l > a.cap:
            warns.append(f"day {n}: load {l} over {a.cap:g}; expect a retreat or a death")
        elif l < a.cap / 3:
            warns.append(f"day {n}: load {l} under a third of {a.cap:g}; casters can spend freely")
    report(errs, warns, f"{len(days)} adventuring day(s)")


EXPLORE_TASKS = ("watch", "map", "navigate", "sneak", "forage", "none")


def cmd_explore(a):
    """turns [{pace fast|normal|slow, tasks {pc: [task]}}]: what each turn can and cannot do."""
    turns = load_list(a.file, "turns")
    errs, warns = [], []
    for i, t in enumerate(turns, 1):
        pace = str(t.get("pace", "normal")).lower()
        if pace not in ("fast", "normal", "slow"):
            errs.append(f"turn {i}: pace {pace}, use fast, normal or slow")
            continue
        done = set()
        for pc, ts in (t.get("tasks") or {}).items():
            ts = [x for x in (ts if isinstance(ts, list) else [ts]) if x != "none"]
            for x in ts:
                if x not in EXPLORE_TASKS:
                    errs.append(f"turn {i}: {pc} task {x}, use " + ", ".join(EXPLORE_TASKS))
            if pace == "fast" and ts:
                errs.append(f"turn {i}: {pc} does {', '.join(ts)} at a fast pace; fast allows no tasks")
            if "sneak" in ts and pace != "slow":
                warns.append(f"turn {i}: {pc} sneaks at a {pace} pace; sneaking needs slow")
            if len(ts) >= 2:
                warns.append(f"turn {i}: {pc} does two tasks; disadvantage on both")
            done.update(ts)
        dc = a.lost_dc - (a.map_cut if "map" in done else 0)
        line = f"turn {i} ({pace}): " + (", ".join(sorted(done)) or "no tasks")
        line += f"; lost DC {dc}" if "navigate" in done else "; no navigator, the GM decides if they stray"
        print(line)
        if "watch" not in done:
            warns.append(f"turn {i}: no watch; hidden things and ambushes go unseen")
    report(errs, warns, f"{len(turns)} exploring turn(s)")


STASH_ROOM = ("bedroom", "study", "kitchen", "cellar", "shop floor", "storeroom", "attic", "shrine corner")
STASH_SPOT = ("under the floor", "inside a wall", "up in the ceiling", "behind a hearth stone", "under the stairs",
              "in plain sight")
STASH_PART = ("a false bottom", "a hollow leg", "a loose panel", "the lid lining", "a hollow handle", "a sewn seam")
STASH_BOX = ("a pouch", "a small chest", "a sealed jar", "a rolled cloth", "a tin box", "a book with cut pages")


def cmd_stash(a):
    """Where a keeper hides valuables: room, spot, object part, container, maybe a ward, 1 in N a special find."""
    import random
    rng = random.Random(a.seed)
    for n in range(1, a.count + 1):
        line = (f"stash {n}: {rng.choice(STASH_ROOM)}, {rng.choice(STASH_SPOT)}, in {rng.choice(STASH_PART)} "
                f"of the furniture, held in {rng.choice(STASH_BOX)}")
        if rng.randint(1, 100) <= a.magic:
            line += "; magically warded"
        if rng.randint(1, a.special) == 1:
            line += "; a special find beside it (write one)"
        print(line)


SHOP_PRICE = ("min_order", "lead_time", "trade_ins", "buy_back")


def cmd_shop(a):
    """shops [{name, quarter, keepers [{name, role}], customers, price {min_order, lead_time, trade_ins, buy_back}, quirk, hook}]."""
    shops = load_list(a.file, "shops")
    errs, warns = [], []
    for s in shops:
        n = s.get("name", "?")
        for k, why in (("quarter", "which part of town"), ("customers", "who shops here, poorest to richest")):
            if not s.get(k):
                errs.append(f"{n}: no {k} ({why})")
        ks = s.get("keepers") or []
        if not ks:
            errs.append(f"{n}: no keepers; list them most important first")
        elif not all(isinstance(k, dict) and k.get("role") for k in ks):
            warns.append(f"{n}: keepers want a role each (owner, clerk, apprentice)")
        p = s.get("price") or {}
        if not any(p.get(k) for k in SHOP_PRICE):
            errs.append(f"{n}: price line has none of " + ", ".join(SHOP_PRICE))
        for k in ("quirk", "hook"):
            v = s.get(k)
            if not v:
                errs.append(f"{n}: no {k}")
            elif isinstance(v, list) and len(v) > 1:
                warns.append(f"{n}: {len(v)} {k}s; one is easier to remember")
    report(errs, warns, f"{len(shops)} shop(s)")


HASTE = (0.5, 4)  # haste: time times 0.5, DC +4; ours
CAUTION = (2.0, -4)  # caution: time times 2, DC -4; ours


def d20_odds(dc, bonus):
    return max(0, min(20, 21 - (dc - bonus))) / 20


def check_pace(a):
    if a.dc is None:
        die("--haste/--caution need --dc")
    mul, shift = HASTE if a.haste else CAUTION
    print(f"normal: {a.time:g} min at DC {a.dc}: {d20_odds(a.dc, a.bonus):.0%}")
    word = "haste" if a.haste else "caution"
    print(f"{word}: {a.time * mul:g} min at DC {a.dc + shift}: {d20_odds(a.dc + shift, a.bonus):.0%}")


CLUE_TIERS = ("known", "cheap", "costly", "never")


def cmd_clues(a):
    """facts [{fact, core, clues [{name, tier known|cheap|costly|never, cost}]}]: core facts need a known or cheap clue."""
    facts = load_list(a.file, "facts")
    errs, warns, count = [], [], {t: 0 for t in CLUE_TIERS}
    for f in facts:
        n = f.get("fact", "?")
        tiers = []
        for c in f.get("clues") or []:
            t = str(c.get("tier", "")).lower()
            if t not in CLUE_TIERS:
                errs.append(f"{n}: clue {c.get('name', '?')} tier {t or 'missing'}, use " + ", ".join(CLUE_TIERS))
                continue
            count[t] += 1
            tiers.append(t)
            if t == "costly" and not c.get("cost"):
                errs.append(f"{n}: costly clue {c.get('name', '?')} names no cost (time, money, risk)")
        if f.get("core") and not ({"known", "cheap"} & set(tiers)):
            errs.append(f"{n}: core fact with no known or cheap clue; the party can stall here")
        if tiers and all(t == "never" for t in tiers):
            warns.append(f"{n}: every clue is never; the fact cannot be learned")
    print(", ".join(f"{t} {count[t]}" for t in CLUE_TIERS))
    report(errs, warns, f"{len(facts)} fact(s)")


BRIBE_BANDS = ((0.1, None, "an insult: talks move down one step"), (0.5, 2, "a sweetener"),
               (1.0, 4, "a real temptation"), (float("inf"), 6, "too much: they wonder what you are buying"))  # ours


def bribe_mod(a):
    """Modifier for the first exchange, or None for a step down."""
    if a.wealth is None or a.wealth <= 0:
        die("--bribe needs --wealth W (their usual monthly take)")
    r = a.bribe / a.wealth
    if a.honest:
        print(f"bribe {a.bribe:g} ({r:.0%} of a month): an honest NPC takes offence; one step down")
        return None
    for top, mod, word in BRIBE_BANDS:
        if r < top:
            print(f"bribe {a.bribe:g} ({r:.0%} of a month): {word}" + (f"; {mod:+d} to the first exchange" if mod else ""))
            return mod


REPAIR_TIER = {"minor": (12, 1.0), "major": (16, 4.0)}  # DC and hours; ours
DIAG = (12, 0.25)  # diagnosis DC and hours; a miss adds +2 DC to the first repair; ours
REPAIR_ORDER = ("destroyed", "major", "minor")


def cmd_repair(a):
    """--stack minor,major,destroyed: diagnose first, worst first, a d20 per try."""
    import random
    rng = random.Random(a.seed)
    items = [x.strip().lower() for x in (a.stack or "").split(",") if x.strip()]
    if not items or any(x not in REPAIR_ORDER for x in items):
        die("repair --stack with tiers minor, major, destroyed")
    r = rng.randint(1, 20)
    found = r + a.bonus >= DIAG[0]
    hours, extra = DIAG[1], 0 if found else 2
    print(f"diagnose: d20 {r} {a.bonus:+d} vs DC {DIAG[0]}: " + ("found" if found else "wrong guess, first repair +2 DC"))
    for x in sorted(items, key=REPAIR_ORDER.index):
        if x == "destroyed":
            print("destroyed: replace the part; no roll fixes it")
            continue
        dc, h = REPAIR_TIER[x]
        for t in range(1, a.tries + 1):
            r = rng.randint(1, 20)
            hours += h
            need, extra = dc + extra, 0
            if r + a.bonus >= need:
                print(f"{x}: fixed on try {t} (d20 {r}, DC {need})")
                break
        else:
            print(f"{x}: not fixed after {a.tries} tries")
    print(f"time: {hours:g} hours")


TRADE_SWING = {2: -30, 3: -20, 4: -20, 5: -10, 6: -10, 7: 0, 8: 10, 9: 10, 10: 20, 11: 20, 12: 30}  # 2d6 -> %; ours


def trade_week(a):
    import random
    rng = random.Random(a.seed)
    if a.price is None or a.price <= 0:
        die("--week needs --price above 0")
    best = None
    for w in range(1, a.week + 1):
        r = rng.randint(1, 6) + rng.randint(1, 6)
        p = a.price * (1 + TRADE_SWING[r] / 100)
        net = p - a.upkeep * w
        print(f"week {w}: 2d6 {r} {TRADE_SWING[r]:+d}% -> {p:.0f}, net {net:.0f} after {a.upkeep * w:g} upkeep")
        if best is None or net > best[1]:
            best = (w, net)
    print(f"best: sell in week {best[0]} for net {best[1]:.0f}")


HIRE_LONG = 0.8  # a month's hire costs this share of 30 day wages; ours


def cmd_hire(a):
    """Day wage by skill level: base times (level + 1), doubled for danger; a month is cheaper per day."""
    if a.rate < 0:
        die("--rate is a skill level 0 or more")
    day = a.base * (a.rate + 1) * (2 if a.danger else 1)
    print(f"skill {a.rate}{' (danger)' if a.danger else ''}: {day:g} a day, {day * 7:g} a week, "
          f"{day * 30 * HIRE_LONG:g} a month (long hire)")
    if a.days:
        print(f"{a.days} days: {day * a.days * (HIRE_LONG if a.days >= 30 else 1):g}")


def rooms_force(a):
    """doors [{name, force {dc, minutes, noise}, lock {dc, minutes, noise}}]: tries until open, a wander roll each."""
    import random
    rng = random.Random(a.seed)
    d = load_json(a.file)
    door = next((x for x in d.get("doors") or [] if x.get("name") == a.force), None)
    if not door:
        die(f"no door {a.force!r} in doors")
    how = door.get("lock") if a.pick else door.get("force")
    if not how:
        die(f"{a.force}: no {'lock' if a.pick else 'force'} block")
    loud = (how.get("noise") or ("quiet" if a.pick else "loud")) == "loud"
    n = max(2, a.chance // 2) if loud else a.chance
    dc, mins, met = how.get("dc", 15), 0, 0
    for t in range(1, a.tries + 1):
        r = rng.randint(1, 20)
        mins += how.get("minutes", 1)
        w = rng.randint(1, n) == 1
        met += w
        print(f"try {t}: d20 {r} {a.bonus:+d} vs DC {dc}, {mins} min" + (f"; wandering monster (1 in {n})" if w else ""))
        if r + a.bonus >= dc:
            print(f"open after {t} tries, {mins} minutes, {met} wandering roll(s) hit")
            return
    print(f"still shut after {a.tries} tries, {mins} minutes, {met} wandering roll(s) hit")


ERA_ORDER = ("past", "present", "future")


def rooms_eras(a, rooms):
    """rooms [{name, eras {past|present|future: {treasure [..], portal}}}]: visit order; claimed loot gone later."""
    visits = [e.strip().lower() for e in a.eras.split(",") if e.strip()]
    if any(e not in ERA_ORDER for e in visits):
        die("eras are " + ", ".join(ERA_ORDER))
    errs, warns, claimed = [], [], {}
    for e in visits:
        here = [r for r in rooms if e in (r.get("eras") or {})]
        if not any((r["eras"][e] or {}).get("portal") for r in here):
            errs.append(f"{e}: no room with portal: true; where does the party arrive?")
        for r in here:
            for t in (r["eras"][e] or {}).get("treasure") or []:
                key = (r.get("name"), t)
                if key in claimed and ERA_ORDER.index(e) >= ERA_ORDER.index(claimed[key]):
                    print(f"{e}: {r.get('name')}: {t} gone (taken in the {claimed[key]})")
                elif key in claimed:
                    warns.append(f"{e}: {r.get('name')}: {t} is here again before it was taken; decide if it can be taken twice")
                else:
                    claimed[key] = e
                    print(f"{e}: {r.get('name')}: {t}")
    for r in rooms:
        for e in r.get("eras") or {}:
            if e not in ERA_ORDER:
                warns.append(f"{r.get('name')}: unknown era {e}")
            elif e not in visits:
                warns.append(f"{r.get('name')}: {e} is never visited")
    report(errs, warns, "visit order " + " -> ".join(visits))


def site_edge_ward(a):
    """areas in order [{name, edge lethal, fall_safe, ward [flight, teleport], routes [{name, magic}]}]."""
    areas = load_list(a.file, "areas")
    errs, warns = [], []
    if a.edge:
        safe = False
        for x in areas:
            safe = safe or bool(x.get("fall_safe"))
            if str(x.get("edge", "")).lower() == "lethal":
                if not safe:
                    warns.append(f"{x.get('name', '?')}: first lethal edge with no fall-safety item before it")
                break
    if a.ward:
        for x in areas:
            if x.get("ward") and not any(not r.get("magic") for r in x.get("routes") or []):
                errs.append(f"{x.get('name', '?')}: warded against {', '.join(x['ward'])} with no non-magical route in")
    report(errs, warns, f"{len(areas)} area(s)")


def cmd_act(a):
    """{system 5e|pf2e, pcs, split, start_level, quests [{name, xp, gate, min_level}]}: can each gate be reached?"""
    d = load_json(a.file)
    qs = d.get("quests") or []
    pcs = max(1, int(d.get("pcs", 4)))
    lv = int(d.get("start_level", 1))
    gates = [q for q in qs if q.get("gate")]
    if not gates:
        die("no quest with gate: true")
    xp = sum(q.get("xp", 0) for q in qs if not q.get("gate"))
    each = xp / pcs if d.get("split") else xp
    if d.get("system", "pf2e") == "5e":
        reach = sum(1 for t in LEVEL_XP_5E if t <= LEVEL_XP_5E[lv - 1] + each)
    else:
        reach = lv + int(each // 1000)
    errs = []
    for g in gates:
        need = int(g.get("min_level", lv))
        print(f"{g.get('name', '?')}: other quests give {each:g} XP a PC, reach level {reach}, gate wants {need}")
        if reach < need:
            errs.append(f"{g.get('name', '?')}: level {reach} from the other quests, gate needs {need}; add XP or lower it")
    report(errs, [], f"{len(gates)} gate quest(s) reachable")


def carry_resources(a, g):
    if a.hp_lost is not None:
        g["hp_lost"] = max(0, min(100, a.hp_lost))
    if a.slots_spent is not None:
        g["slots_spent"] = a.slots_spent
    left = g["start"] - g["killed"]
    hp = g.get("hp_lost", 0)
    print(f"  rematch: {left} of {g['start']} with {hp}% HP lost and {g.get('slots_spent', 0)} slot(s) spent (no rest)")
    if a.xp:
        print(f"  rematch XP: {a.xp * left / max(1, g['start']) * (1 - hp / 100):.0f} of {a.xp:g}")


PC_FILE = ("secrets", "devices", "owed", "writeout")


def cmd_pcs(a):
    """pcs [{name, level, secrets, devices, owed, writeout}]: file completeness; --drift levels against the median."""
    pcs = load_list(a.file, "pcs")
    errs, warns = [], []
    if not a.drift:
        for p in pcs:
            miss = [k for k in PC_FILE if not p.get(k)]
            if miss:
                errs.append(f"{p.get('name', '?')}: no " + ", ".join(miss))
    else:
        lv = sorted(int(p.get("level", 1)) for p in pcs)
        mid = lv[len(lv) // 2]
        for p in pcs:
            dv = int(p.get("level", 1)) - mid
            print(f"{p.get('name', '?')}: level {p.get('level', 1)} ({dv:+d})")
            if abs(dv) >= 4:
                errs.append(f"{p.get('name', '?')}: {dv:+d} levels from the party; catch them up or split the XP")
            elif abs(dv) >= 2:
                warns.append(f"{p.get('name', '?')}: {dv:+d} levels from the party; watch the spotlight")
    report(errs, warns, f"{len(pcs)} PC file(s)")


def world_magic(a):
    """## Magic bullets abundance:, cost_per_use:, finite:, controller:, lever: (1 to 3)."""
    sec = prep_sections(Path(a.card).read_text(encoding="utf-8"))
    b = bullets_of(sec.get("magic", []))
    if not b:
        die("--magic needs a ## Magic section")
    kv = {}
    for x in b:
        k, _, v = x.partition(":")
        kv.setdefault(k.strip().lower(), []).append(v.strip())
    errs, warns = [], []
    for k in ("abundance", "cost_per_use"):
        if not kv.get(k):
            errs.append(f"magic: no {k}:")
    if kv.get("finite") and not kv.get("controller"):
        errs.append("magic: finite with no controller: (who holds the supply)")
    n = len(kv.get("lever", []))
    if not 1 <= n <= 3:
        warns.append(f"magic: {n} lever: lines, want 1 to 3 feel levers")
    report(errs, warns, "magic block")


# 0.39.0: rulings log, table jobs, open choices, dice norms, venue rumours, rapport, patrol styles, officials,
# court cards. Ideas from the Slayer's Guide to Rules Lawyers and the JG Guidebook to the City; numbers ours.
OPEN_WORDS = ("decide later", "tbd", "to be decided", "todo", "not sure", "undecided", "pick later", "??")


def open_choices(v, path=""):
    """Paths whose string value reads as a choice left for later."""
    out = []
    if isinstance(v, dict):
        for k, x in v.items():
            out += open_choices(x, f"{path}.{k}" if path else str(k))
    elif isinstance(v, list):
        for i, x in enumerate(v):
            out += open_choices(x, f"{path}[{i}]")
    elif isinstance(v, str):
        t = v.strip().lower()
        if t in ("?", "") and path:
            out.append((path, v))
        elif any(w in t for w in OPEN_WORDS):
            out.append((path, v))
    return out


def check_open(a):
    if not a.character:
        die("check CHARACTER.json --open-choices")
    c = load_json(a.character)
    found = open_choices(c)
    warns = [f"{p}: {v!r} left open; settle it before play so it is not chosen mid-fight" for p, v in found]
    report([], warns, f"{c.get('name', 'character')}: {len(found)} open choice(s)")


DICE_NORMS = ("in_view", "cocked", "ambiguous")


def dice_norms_check(norms, rules):
    """Warn when house rules exist with no dice_norms, or a norm is missing."""
    if not norms:
        return ["house rules with no dice_norms (in_view, cocked, ambiguous): say how rolls count before a dispute"] if rules else []
    if not isinstance(norms, dict):
        return ["dice_norms wants {in_view, cocked, ambiguous}"]
    return [f"dice_norms: no {k}" for k in DICE_NORMS if not norms.get(k)]


ROLE_MARSHAL = "rules marshal (initiative order, conditions, encumbrance)"
ROLE_JOBS = ("map keeper", "note taker", "loot and coin", "snacks and timekeeping")


def attendance_roles(pcs, session):
    """Rules marshal plus rotating jobs; each session shifts everyone one job along."""
    jobs = [ROLE_MARSHAL] + list(ROLE_JOBS)
    n = len(pcs)
    print(f"table jobs, session {session}:")
    for i, job in enumerate(jobs[:max(n, 1)]):
        print(f"  {job}: {pcs[(i + session - 1) % n]}")
    for job in jobs[n:]:
        print(f"  {job}: GM (more jobs than players)")


RUMOR_VENUE = {"eatery": 0.5, "inn": 1.0, "tavern": 3.0}  # rumours an hour, rounded from the JG city guide
RUMOR_VENUE_TRUE = 0.5


def rumor_venue(a):
    import random
    rng = random.Random(a.seed)
    rate = RUMOR_VENUE[a.venue]
    total = 0
    for h in range(1, int(math.ceil(a.hours)) + 1):
        span = min(1.0, a.hours - (h - 1))
        exp = rate * span
        k = int(exp) + (1 if rng.random() < exp - int(exp) else 0)
        total += k
        heard = ["true" if rng.random() < RUMOR_VENUE_TRUE else "false" for _ in range(k)]
        print(f"hour {h}: {k} rumour(s)" + (" (" + ", ".join(heard) + ")" if heard else ""))
    print(f"{a.venue}: about {rate:g} an hour, expect {rate * a.hours:g} in {a.hours:g} h, heard {total}; about half true")


RAPPORT = [("stranger", "neutral", "nothing yet"),
           ("acquaintance", "open", "spend coin or time with them (buy a meal, a round, a purchase)"),
           ("friend", "open", "do them a favour or keep a promise"),
           ("confidant", "helpful", "share a risk or a secret with them"),
           ("ally", "helpful", "stand by them at a cost (back them in trouble)")]
RAPPORT_ACTS = {"coin": 1, "favour": 2, "favor": 2, "promise": 2, "secret": 3, "risk": 3, "cost": 4, "stand": 4}


def talk_rapport(a):
    """Four steps up from stranger, each earned by a concrete act in order; maps to negotiate --start."""
    acts = [x.strip().lower() for x in (a.acts or "").split(",") if x.strip()]
    step, warns = 0, []
    for x in acts:
        if x not in RAPPORT_ACTS:
            die(f"act {x!r}, use " + ", ".join(RAPPORT_ACTS))
        need = RAPPORT_ACTS[x]
        if need == step + 1:
            step = need
        elif need > step + 1:
            warns.append(f"{x} skips a step (at {RAPPORT[step][0]}); it counts once the steps below are earned")
        else:
            print(f"{x}: already at {RAPPORT[step][0]}, keeps the step")
    for i, (name, att, act) in enumerate(RAPPORT):
        mark = "*" if i == step else " "
        print(f"{mark} {i} {name} (negotiate --start {att}): {act if i else 'start here'}")
    for w in warns:
        print("warn: " + w)
    print(f"rapport: {RAPPORT[step][0]}; use negotiate --start {RAPPORT[step][1]}")


PATROL_STYLES = ("heavy-handed", "biased", "hands-off", "eccentric")


def district_patrol(x):
    n = x.get("name") or "?"
    if x.get("watch") in (None, ""):
        return []
    ps = str(x.get("patrol_style") or "").lower()
    if not ps:
        return [f"{n}: watch with no patrol_style ({', '.join(PATROL_STYLES)}): how the watch treats people"]
    if ps not in PATROL_STYLES:
        return [f"{n}: patrol_style {ps!r}, use " + ", ".join(PATROL_STYLES)]
    return []


def npc_official(name, extra):
    w = []
    if not extra.get("controls"):
        w.append(f"{name}: official with no controls: (the permit, licence or levy they grant or collect)")
    if not (extra.get("skim") or extra.get("aim")):
        w.append(f"{name}: official with no skim: or aim: (what they take on the side, or what they really want)")
    return w


COURT_SPEED = ("swift", "steady", "slow")
COURT_PREDICT = ("strict", "fair", "erratic", "bought")


def settlement_courts(c):
    """courts [{case, judge, speed, predictability, tip}]: who hears what, how fast, how sure, how to behave."""
    warns = []
    cs = c.get("courts") or []
    if c.get("justice") and not cs:
        warns.append("justice but no courts: name a judge per case type (courts [{case, judge, speed, predictability, tip}])")
    for x in cs:
        n = x.get("case") or "?"
        for k in ("judge", "speed", "predictability", "tip"):
            if not x.get(k):
                warns.append(f"court {n}: no {k}")
        if x.get("speed") and x["speed"] not in COURT_SPEED:
            warns.append(f"court {n}: speed {x['speed']!r}, use " + ", ".join(COURT_SPEED))
        if x.get("predictability") and x["predictability"] not in COURT_PREDICT:
            warns.append(f"court {n}: predictability {x['predictability']!r}, use " + ", ".join(COURT_PREDICT))
        print(f"court {n}: {x.get('judge', '?')} | {x.get('speed', '?')} | {x.get('predictability', '?')} | "
              f"tip: {x.get('tip', '?')}")
    return warns


def cmd_rulings(a):
    """Append-only ruling log (JSON list in TABLEWRIGHT_HOME): add one, list, --revisit, --find."""
    import datetime
    f = Path(a.file)
    log = json.loads(f.read_text(encoding="utf-8")) if f.exists() else []
    if a.action == "add":
        if not a.question or not a.call:
            die("rulings add --question Q --call C [--source S] [--revisit]")
        e = {"date": a.date or datetime.date.today().isoformat(), "question": a.question, "call": a.call,
             "source": a.source or "", "revisit": bool(a.revisit)}
        log.append(e)
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes((json.dumps(log, indent=1) + "\n").encode("utf-8"))
        print(f"ruling {len(log)} logged" + ("" if e["source"] else "; warn: no source (page or rule it rests on)"))
        return
    rows = list(enumerate(log, 1))
    if a.revisit:
        rows = [(i, e) for i, e in rows if e.get("revisit")]
    if a.find:
        t = a.find.lower()
        rows = [(i, e) for i, e in rows if t in (e.get("question", "") + " " + e.get("call", "") + " " + e.get("source", "")).lower()]
    for i, e in rows:
        print(f"{i}. {e.get('date', '?')} {e.get('question', '')} -> {e.get('call', '')}"
              + (f" [{e['source']}]" if e.get("source") else "") + (" (revisit)" if e.get("revisit") else ""))
    print(f"{len(rows)} of {len(log)} ruling(s)")


# 0.40.0: realm header, habitation, route origins, castle kinds, villain schemes, street, pockets, building,
# district street bits. Ideas from the Guide to the World of Greyhawk, the Villain Design Handbook and the
# FR City System. Every table, number and word below is ours.
REALM_HEADER = (("ruler.title", "the ruler's title"), ("capital", "the seat of rule"),
                ("population", "a head count or band"), ("main_population", "who most people are"),
                ("minorities", "friendly and hostile minorities"), ("exports", "what leaves the realm"),
                ("militia_arms", "what the levy carries"), ("standing_force", "the paid troops"))
MINORITY_BANDS = {"many": 0.25, "some": 0.15, "few": 0.05}  # share ceilings; ours


def realm_header(d, errs, warns):
    """Header fields, minority bands with share ceilings, backers or threats."""
    for k, why in REALM_HEADER:
        top, _, sub_ = k.partition(".")
        v = (d.get(top) or {}).get(sub_) if sub_ else d.get(top)
        if v in (None, "", [], {}):
            warns.append(f"no {k} ({why})")
    if not (d.get("backers") or d.get("threats")):
        warns.append("no backers or threats (who props the realm up or wants it gone)")
    mins = d.get("minorities") or []
    att = set()
    for m in mins:
        n, band = m.get("name", "?"), str(m.get("band", "")).lower()
        if band not in MINORITY_BANDS:
            errs.append(f"minority {n}: band {m.get('band')!r} undefined; use " +
                        ", ".join(f"{b} (up to {c:.0%})" for b, c in MINORITY_BANDS.items()))
        elif isinstance(m.get("share"), (int, float)) and m["share"] > MINORITY_BANDS[band]:
            warns.append(f"minority {n}: share {m['share']:.0%} is over the {band} ceiling {MINORITY_BANDS[band]:.0%}")
        att.add(str(m.get("attitude", "")).lower())
    if mins:
        for want in ("friendly", "hostile"):
            if want not in att:
                warns.append(f"no {want} minority (attitude: {want})")


def realm_patron(d, errs):
    p = d.get("patron")
    if not p:
        return
    p = p if isinstance(p, dict) else {"name": p}
    for k, why in (("pays", "what the patron pays"), ("if_stops", "what happens if the payment stops")):
        if not p.get(k):
            errs.append(f"patron {p.get('name', '?')}: no {k} ({why})")


HABITATION_RATE = {"fertile": 1.0, "rough": 0.5, "harsh": 0.25}  # holdings per 100 sq leagues; ours
HABITATION_ROBBER = {"fertile": 0.0, "rough": 0.25, "harsh": 0.5}  # share of holdings that are robber forts; ours


def cmd_habitation(a):
    """Expected settlements and strongholds in a blank area; leftovers in rough or harsh land are robber forts."""
    if a.area <= 0:
        die("--area must be above 0 (square leagues)")
    n = a.area / 100 * HABITATION_RATE[a.terrain]
    total = round(n)
    robbers = round(total * HABITATION_ROBBER[a.terrain])
    print(f"{a.terrain} land, {a.area:g} sq leagues: about {n:.1f} holdings, place {total}")
    print(f"  settlements or lords' strongholds: {total - robbers}")
    print(f"  robber forts (the leftovers): {robbers}")
    if total == 0:
        print("  none expected; one lone holding here is a story in itself")


ROUTE_WORDS = ("route", "road", "water", "sea", "river", "coast", "lake")
ROUTE_KINDS = ("trader", "merchant", "raider", "pirate", "caravan", "ship", "smuggler", "pilgrim")


def table_origins(rows, warns):
    """Route or water rows of travellers should name where they came from (origin column)."""
    bare = []
    for r in rows:
        where = " ".join(str(r.get(k) or "") for k in ("where", "terrain")).lower()
        kind = " ".join(str(r.get(k) or "") for k in ("kind", "result", "name")).lower()
        if any(w in where for w in ROUTE_WORDS) or any(w in kind for w in ROUTE_KINDS):
            if not (r.get("origin") or "").strip():
                bare.append(r.get("roll", "?"))
    if bare:
        warns.append(f"route or water rows {', '.join(bare)} have no origin (traders between named ports, raiders "
                     "from a named base)")


CASTLE_KINDS = ("ruler seat", "vassal seat", "border fort", "bandit hold")


def site_castle(d, warns):
    if not (d.get("castle") or str(d.get("kind", "")).lower() in ("castle", "keep", "fort", "stronghold")):
        return
    k = str(d.get("castle_kind", "")).lower()
    if not k:
        warns.append("castle with no castle_kind (" + ", ".join(CASTLE_KINDS) + ")")
    elif k not in CASTLE_KINDS:
        warns.append(f"castle_kind {k!r}; use " + ", ".join(CASTLE_KINDS))


SCHEME_EMOTIONS = ("anger", "envy", "fear", "grief", "greed", "hate", "jealousy", "love", "pride", "shame",
                   "spite", "despair", "ambition", "revenge", "humiliation", "loneliness")
FOLLOWER_TIERS = ("hireling", "henchman", "lackey")


def villain_scheme(name, lines, key, warns):
    """Motive (emotion and event), a non-evil side goal, 3+ steps with interrupts, if_wins, 2+ ways to stop it."""
    mot = " ".join(key("motive")).lower()
    if not mot:
        warns.append(f"{name}: no motive: (an emotion plus the event behind it)")
    elif not any(e in mot for e in SCHEME_EMOTIONS) or " because " not in f" {mot} ":
        warns.append(f"{name}: motive wants an emotion and the event behind it ('envy because ...')")
    side = key("side_goal")
    if not side:
        warns.append(f"{name}: no side_goal: (something they want that is not evil)")
    steps = [x for x in key("step")]
    if len(steps) < 3:
        warns.append(f"{name}: {len(steps)} step: lines, want 3+ ordered method steps")
    for i, st in enumerate(steps, 1):
        if "interrupt:" not in st.lower():
            warns.append(f"{name}: step {i} has no interrupt: (where the party can break in)")
    if not key("if_wins"):
        warns.append(f"{name}: no if_wins: (what the world looks like if the plan works)")
    stops = key("stop")
    if len(stops) < 2:
        warns.append(f"{name}: {len(stops)} stop: line(s); a plan with one way to stop it is a railroad, give 2+")
    if key("followers"):
        warns.append(f"{name}: followers: is one lump; split into hireling:, henchman:, lackey:")
    tiers = {t: len(key(t)) for t in FOLLOWER_TIERS}
    print(f"[{name}] steps {len(steps)}, stops {len(stops)}, " + ", ".join(f"{t}s {n}" for t, n in tiers.items()))


# Street table (ours): (who, night_only). Night rows sit last so a run reaches them only late in the list.
STREET_ROWS = [("a porter bent under a crate", False), ("two children chasing a hoop", False),
               ("a hawker crying hot pies", False), ("a clerk late for the counting house", False),
               ("a priest collecting alms", False), ("a watch pair on their round", False),
               ("a cart driver swearing at a mule", False), ("a laundress with a full basket", False),
               ("a beggar with a painted sign", False), ("a courier running with a sealed tube", False),
               ("a drunk singing off key", True), ("a lamplighter with a long pole", True),
               ("a cloaked figure who will not meet your eye", True), ("a cutpurse working the shadows", True)]
STREET_TIME = {"dawn": -1, "day": 1, "dusk": 0, "night": -2}
STREET_SEASON = {"spring": 0, "summer": 1, "autumn": 0, "winter": -1}
STREET_DISTRICT = {"market": 2, "docks": 1, "slum": 1, "temple": 0, "residential": 0, "noble": -1, "warehouse": -1}


def cmd_street(a):
    """Who is around you: d4 plus time, season and district, then one roll takes a run of rows."""
    import random
    rng = random.Random(a.seed)
    d4 = rng.randint(1, 4)
    n = max(0, d4 + STREET_TIME[a.time] + STREET_SEASON.get(a.season, 0) + STREET_DISTRICT[a.district])
    rows = [r for r in STREET_ROWS if a.time in ("night", "dusk") or not r[1]]
    print(f"{a.district}, {a.time}" + (f", {a.season}" if a.season else "") + f": d4 {d4} -> {n} around you")
    if not n:
        print("  the street is empty")
        return
    start = rng.randint(1, len(rows))
    for i in range(min(n, len(rows))):
        who, night = rows[(start - 1 + i) % len(rows)]
        print(f"  {(start - 1 + i) % len(rows) + 1}. {who}" + (" (night)" if night else ""))


POCKET_COUNT = {"rich": (3, 6), "common": (2, 5), "rough": (1, 4)}  # item range per district; ours
POCKET_MUNDANE = ["a stub of candle", "a bone comb", "a twist of tobacco", "a dented tin cup", "a ball of twine",
                  "a crust of bread in a cloth", "a cheap wooden die", "a bent nail", "a lucky pebble",
                  "a scrap of chalk", "a pair of worn gloves", "a small knife for fruit"]
POCKET_VALUE = {"rich": ["a silver ring", "a purse of gold", "a pearl stud"],
                "common": ["a few silver coins", "a brass locket", "a good steel razor"],
                "rough": ["a single silver coin", "a stolen spoon", "a copper bracelet"]}
POCKET_NOTE = "a folded note naming a meeting that never happens (a red herring)"
POCKET_TRAP = "a purse sewn with fish hooks inside (an anti-thief trap: the hand that reaches in bleeds)"


def cmd_pockets(a):
    """1-6 carried items by district wealth: mostly mundane, a few valuables, one note row, one trap row."""
    import random
    rng = random.Random(a.seed)
    lo, hi = POCKET_COUNT[a.district]
    n = rng.randint(lo, hi)
    print(f"{a.who} ({a.district} district): {n} item(s)")
    for _ in range(n):
        r = rng.randint(1, 20)
        if r <= 14:
            item = rng.choice(POCKET_MUNDANE)
        elif r <= 18:
            item = rng.choice(POCKET_VALUE[a.district])
        elif r == 19:
            item = POCKET_NOTE
        else:
            item = POCKET_TRAP
        print(f"  d20 {r:>2}: {item}")


BUILDING_CLASS = {  # weights per district; ours
    "market": {"shop": 5, "workshop": 2, "house": 2, "warehouse": 1, "hall": 1},
    "docks": {"warehouse": 5, "workshop": 2, "hovel": 2, "shop": 1, "hall": 1},
    "slum": {"hovel": 6, "house": 2, "workshop": 1, "shop": 1},
    "noble": {"manor": 4, "house": 3, "temple": 1, "hall": 1},
    "temple": {"temple": 4, "house": 2, "shop": 1, "hall": 1},
    "residential": {"house": 6, "shop": 2, "workshop": 1, "hovel": 1},
}
BUILDING_STOREYS = {"hovel": (1, 1), "house": (1, 3), "shop": (1, 3), "workshop": (1, 2), "warehouse": (1, 3),
                    "hall": (1, 2), "manor": (2, 4), "temple": (1, 3)}
BUILDING_USE = {"hovel": ["family home", "squat", "fence's drop"], "house": ["family home", "boarding house", "doctor"],
                "shop": ["baker", "chandler", "cloth seller", "pawnbroker"],
                "workshop": ["smith", "cooper", "dyer", "bookbinder"],
                "warehouse": ["grain store", "bonded goods", "empty and for rent"],
                "hall": ["guild hall", "tavern", "meeting house"], "manor": ["town house", "merchant prince", "shut up"],
                "temple": ["shrine", "chapel", "almshouse"]}


def cmd_building(a):
    """Building class by district weight, then storeys, then use; --promote numbers it in a side ledger."""
    import random
    rng = random.Random(a.seed)
    w = BUILDING_CLASS[a.district]
    kind = rng.choices(list(w), weights=list(w.values()))[0]
    lo, hi = BUILDING_STOREYS[kind]
    st = rng.randint(lo, hi)
    use = rng.choice(BUILDING_USE[kind])
    line = f"{kind}, {st} storey{'s' if st > 1 else ''}, {use}"
    print(f"{a.district}: {line}")
    if a.promote:
        f = Path(a.ledger)
        led = json.loads(f.read_bytes()) if f.exists() else []
        num = max((x.get("n", 0) for x in led), default=0) + 1
        led.append({"n": num, "district": a.district, "building": line, "note": a.promote})
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes((json.dumps(led, indent=1) + "\n").encode("utf-8"))
        print(f"promoted: building {num} in {f}")


STREET_BITS = (3, 6)  # recurring street bits per city; ours


def district_bits(d, ds):
    """Recurring street bits: 3-6 per city, each with hidden and if_harmed."""
    bits = list((d.get("street_bits") or []) if isinstance(d, dict) else [])
    for x in ds:
        bits += x.get("street_bits") or []
    if not bits and not (isinstance(d, dict) and "street_bits" in d) and not any("street_bits" in x for x in ds):
        return []
    warns = []
    lo, hi = STREET_BITS
    if not lo <= len(bits) <= hi:
        warns.append(f"{len(bits)} street bits in the city, want {lo} to {hi}")
    for b in bits:
        for k, why in (("hidden", "what is really going on"), ("if_harmed", "what happens if the party harms it")):
            if not b.get(k):
                warns.append(f"street bit {b.get('name', '?')}: no {k} ({why})")
    return warns


# ---- 0.41.0: trial, blaze, haggle, bribe price, populate, invest, realm turn and food, tax collect, trade route,
# plague, session-log roster and sheet, reaction rank gap, sandbox start kit. All numbers and words ours. ----

TRIAL_CRIME = {"minor": (1, 10, "the fine only"), "serious": (3, 50, "the fine and a week in the stocks or the lash"),
               "grave": (7, 200, "the fine and prison for d6 years, or exile")}  # days held per d6, fine base; ours
TRIAL_EVIDENCE = {"none": 0, "weak": 2, "strong": 4}
TRIAL_RANKS = ("bonded", "poor", "commoner", "guild", "merchant", "noble")


def cmd_trial(a):
    """Opposed court roll: defence and prosecution 2d6 plus advocate, witnesses, evidence and rank gap."""
    import random
    rng = random.Random(a.seed)
    per, base, sentence = TRIAL_CRIME[a.crime]
    held = rng.randint(1, 6) * per
    if a.rank_gap >= 2:
        held = held // 2
    print(f"held before trial: {held} day(s)" + (" (halved: the accused outranks the accuser)" if a.rank_gap >= 2 else ""))
    d1, d2 = rng.randint(1, 6) + rng.randint(1, 6), rng.randint(1, 6) + rng.randint(1, 6)
    dfn = d1 + a.advocate + a.witnesses + max(a.rank_gap, 0)
    pro = d2 + a.prosecutor + a.against + TRIAL_EVIDENCE[a.evidence] + max(-a.rank_gap, 0)
    print(f"defence 2d6 {d1} +{a.advocate} advocate +{a.witnesses} witnesses +{max(a.rank_gap, 0)} rank = {dfn}")
    print(f"prosecution 2d6 {d2} +{a.prosecutor} advocate +{a.against} witnesses +{TRIAL_EVIDENCE[a.evidence]} "
          f"evidence +{max(-a.rank_gap, 0)} rank = {pro}")
    if dfn > pro or (dfn == pro and a.rank_gap > 0):
        print("verdict: acquitted" + (" (tie goes to the higher rank)" if dfn == pro else ""))
        return
    fine = base * (a.rank + 1)
    print(f"verdict: guilty ({a.crime}); fine {fine:g} ({base} x rank {a.rank} {TRIAL_RANKS[a.rank]} + 1); "
          "a month to pay")
    print(f"sentence: {sentence}")
    if a.purse is not None and a.purse < fine:
        owed = fine - a.purse
        months = math.ceil(owed / a.wage)
        print(f"unpaid after a month: {owed:g} owed; debt servitude for {months} month(s) at {a.wage:g} a month")


def blaze_graph(d):
    b = d.get("buildings", d)
    g = {}
    for n, v in b.items():
        near = v if isinstance(v, list) else (v or {}).get("near", [])
        oil = False if isinstance(v, list) else bool((v or {}).get("oil"))
        g.setdefault(n, {"near": set(), "oil": False})
        g[n]["near"] |= set(near)
        g[n]["oil"] = g[n]["oil"] or oil
        for m in near:
            g.setdefault(m, {"near": set(), "oil": False})["near"].add(n)
    return g


BLAZE_BURN = 3  # hours a building burns before it is gutted; ours


def cmd_blaze(a):
    """Fire over a building adjacency list: each hour a burning building may catch each neighbour on a d6."""
    import random
    rng = random.Random(a.seed)
    g = blaze_graph(load_json(a.file))
    if a.start not in g:
        die(f"--start {a.start!r} is not a building in the file")
    burning, gutted = {a.start: 0}, []
    cut = a.brigade // 2
    print(f"fire starts in {a.start}; bucket brigade of {a.brigade} crew(s): -{cut} to each spread target")
    for h in range(1, a.hours + 1):
        caught = []
        for b in sorted(burning):
            for n in sorted(g[b]["near"]):
                if n in burning or n in gutted or n in caught:
                    continue
                t = max(0, 2 + (2 if g[n]["oil"] else 0) - cut)
                if rng.randint(1, 6) <= t:
                    caught.append(n)
        for b in list(burning):
            burning[b] += 1
            if burning[b] >= BLAZE_BURN:
                gutted.append(b)
                del burning[b]
        for n in caught:
            burning[n] = 0
        print(f"hour {h}: caught {', '.join(caught) or 'none'}; burning {', '.join(sorted(burning)) or 'none'}; "
              f"gutted {len(gutted)}")
        if not burning:
            print("the fire is out")
            break
    print(f"lost: {', '.join(gutted) or 'none'}" + (f"; still burning: {', '.join(sorted(burning))}" if burning else ""))


HAGGLE_FLOOR = {1: 70, 2: 75, 3: 80, 4: 85, 5: 90, 6: 95}  # vendor floor as % of base on a d6; ours
HAGGLE_MOD = {"foreign": 10, "wealthy": 15, "vital": 20, "unaware": 10}  # points added to the floor; ours


def cmd_haggle(a):
    """Hidden vendor price floor; shopping a district is one best-of roll over the stalls."""
    import random
    rng = random.Random(a.seed)
    if a.base <= 0 or a.stalls < 1:
        die("--base above 0 and --stalls 1 or more")
    add = sum(v for k, v in HAGGLE_MOD.items() if getattr(a, k))
    rolls = [rng.randint(1, 6) for _ in range(a.stalls)]
    r = min(rolls)
    pct = HAGGLE_FLOOR[r] + add
    floor = a.base * pct / 100
    tags = ", ".join(f"{k} +{v}" for k, v in HAGGLE_MOD.items() if getattr(a, k)) or "no modifiers"
    if a.stalls > 1:
        print(f"shopping {a.stalls} stalls: d6 {', '.join(map(str, rolls))}, best {r}")
    print(f"floor (GM only): {floor:.0f} ({HAGGLE_FLOOR[r]}% of {a.base:g}, {tags})")
    print(f"opening ask: {max(floor, a.base) * 1.3:.0f}")
    if a.offer is not None:
        print(f"offer {a.offer:g}: " + ("deal" if a.offer >= floor else "refused; one more try, then the vendor stops"))


BRIBE_PRICE = 0.25  # base price as a share of a month's take, per danger, exposure and urgency point; ours


def bribe_price(a):
    """--ask: what the NPC wants for the risk, and an auction when a rival bids."""
    import random
    rng = random.Random(a.seed)
    if a.wealth is None or a.wealth <= 0:
        die("--ask needs --wealth W (their usual monthly take)")
    for k in ("danger", "exposure", "urgency"):
        if not 0 <= getattr(a, k) <= 3:
            die(f"--{k} is 0 to 3")
    price = a.wealth * BRIBE_PRICE * (1 + a.danger + a.exposure) * (1 + a.urgency / 2)
    print(f"asking price: {price:.0f} (danger {a.danger}, social exposure {a.exposure}, urgency {a.urgency})")
    if a.rival:
        bid = max(price, a.rival)
        rounds = 0
        while rounds < 3 and rng.randint(1, 6) >= 3:
            rounds += 1
            bid *= 1.1
            print(f"auction round {rounds}: the rival raises; to win, beat {bid:.0f}")
        price = bid * 1.1
        print(f"auction: the rival stops; {price:.0f} wins it")
    return price


POPULATE_LAIRS = {1: 0, 2: 0, 3: 1, 4: 1, 5: 2, 6: 3}  # lairs per hex on a d6; ours
POPULATE_KINDS = (("goblins", "orcs"), ("orcs", "goblins"), ("bandits", "outlaws"), ("outlaws", "bandits"),
                  ("wolves", None), ("ghouls", None), ("lizardfolk", None), ("hobgoblins", "orcs"))  # kind, ally


def populate_rivals(k1, k2):
    a1 = dict(POPULATE_KINDS).get(k1)
    return k1 != k2 and a1 != k2 and dict(POPULATE_KINDS).get(k2) != k1


def cmd_populate(a):
    """Lairs per hex, home share, splinters, clashes as pre-play history; --migrate for a season's movement."""
    import random
    rng = random.Random(a.seed)
    if a.hexes < 1:
        die("--hexes 1 or more")
    if a.migrate:
        return populate_migrate(a, rng)
    lairs = []
    for h in range(1, a.hexes + 1):
        for _ in range(POPULATE_LAIRS[rng.randint(1, 6)]):
            kind = rng.choice(POPULATE_KINDS)[0]
            n = rng.randint(2, 12) * 5 if kind in ("orcs", "goblins", "hobgoblins", "bandits") else rng.randint(3, 12)
            split = rng.randint(1, 6) == 1 and any(k == kind for _, k, _, _ in lairs)
            lairs.append((h, kind, n, split))
    for h, kind, n, split in lairs:
        print(f"hex {h}: {kind} {n}, {n // 2} at home" + (" (a splinter of a bigger group)" if split else ""))
    print(f"{len(lairs)} lairs in {a.hexes} hexes")
    clashes = 0
    for i, (h1, k1, n1, _) in enumerate(lairs):
        for h2, k2, n2, _ in lairs[i + 1:]:
            if abs(h1 - h2) <= 1 and populate_rivals(k1, k2) and clashes < 3:
                clashes += 1
                w = (h1, k1) if n1 + rng.randint(1, 6) >= n2 + rng.randint(1, 6) else (h2, k2)
                print(f"history: {k1} (hex {h1}) and {k2} (hex {h2}) fought; the {w[1]} of hex {w[0]} hold the field")
    print("each year: groups recover a sixth of their losses and grow a tenth if no rival is next door")


POPULATE_SEASON = {"spring": 2, "summer": 1, "autumn": 1, "winter": 3}  # newcomer groups per season; ours


def populate_migrate(a, rng):
    if not a.season:
        die("--migrate needs --season")
    cleared = [int(x) for x in (a.cleared or "").split(",") if x.strip()]
    for i in range(POPULATE_SEASON[a.season]):
        kind = rng.choice(POPULATE_KINDS)[0]
        print(f"newcomers: {kind} arrive at the outer edge, hex side {rng.randint(1, 6)} of hex {a.hexes}")
    for c in cleared:
        if rng.randint(1, 6) >= 4:
            print(f"hex {c} (cleared): a neighbouring group drifts in from hex {max(1, c - 1)}")
        else:
            print(f"hex {c} (cleared): stays empty this season")
    print("where two groups want one hex, roll a clash: higher number plus d6 holds it")


INVEST = {  # man-days per 100 gp, yearly upkeep share, yearly yield share; ours
    "road": (40, 0.05, 0.06), "bridge": (30, 0.03, 0.10), "canal": (60, 0.08, 0.12),
    "inn": (20, 0.10, 0.15), "farm": (25, 0.05, 0.08), "tourism": (10, 0.02, 0.05)}
INVEST_DECAY = 0.2  # value lost a year with upkeep unpaid; ours
INVEST_SETTLERS = 500  # gp per settler group to escort; ours


def cmd_invest(a):
    """Building in the realm: labour, yearly upkeep or decay, yield; farms bring settlers, tourism compounds."""
    if a.gp <= 0 or a.years < 1:
        die("--gp above 0 and --years 1 or more")
    md, up, y = INVEST[a.kind]
    print(f"{a.kind} for {a.gp:g} gp: {a.gp / 100 * md:.0f} man-days of work; upkeep {a.gp * up:.0f} a year")
    if a.kind == "farm":
        print(f"settlers: {int(a.gp // INVEST_SETTLERS)} group(s) to escort in (escort jobs)")
    value, total = float(a.gp), 0.0
    rate = y
    for yr in range(1, a.years + 1):
        if a.no_upkeep:
            value *= 1 - INVEST_DECAY
        got = value * rate
        total += got
        print(f"year {yr}: yield {got:.0f}" + (f", value decays to {value:.0f}" if a.no_upkeep else ""))
        if a.kind == "tourism":
            rate *= 1.25
    print(f"total yield over {a.years} year(s): {total:.0f}")


REGIME_DEFICIT = 5  # Control lost per point of class goodwill below 0; ours
REGIME_UPROAR = -3  # a class at or below this starts an uproar; ours
REGIME_FALL = 30


def realm_turn(d):
    r = d.get("regime") or die("--turn needs a regime block {control, corruption, classes {name: goodwill}}")
    c, cor = float(r.get("control", 60)), float(r.get("corruption", 0))
    for name, gw in (r.get("classes") or {}).items():
        if gw < 0:
            c -= REGIME_DEFICIT * -gw
            print(f"{name}: goodwill {gw}, Control -{REGIME_DEFICIT * -gw}")
        if gw <= REGIME_UPROAR:
            c -= 10
            print(f"{name}: uproar (riots, a petition, a march), Control -10")
    if cor > 25:
        lost = (cor - 25) // 5
        c -= lost
        print(f"corruption {cor:g}%: Control -{lost:g}; a bribe works on d100 under {cor:g}")
    print(f"Control {r.get('control', 60)}% -> {c:g}%")
    if c < REGIME_FALL:
        print(f"below {REGIME_FALL}%: the regime falls (coup, revolt or abdication)")


FOOD_HARVEST = {2: 0.5, 3: 0.5, 4: 0.75, 5: 1.0, 6: 1.0, 7: 1.0, 8: 1.0, 9: 1.0, 10: 1.1, 11: 1.25, 12: 1.25}  # ours


def realm_food(d, a):
    import random
    rng = random.Random(a.seed)
    f = d.get("food") or die("--food needs a food block {population, stock, harvest}")
    pop, stock, crop = float(f["population"]), float(f.get("stock", 0)), float(f.get("harvest", 0))
    for m in range(1, a.months + 1):
        eat = pop / 1000
        stock = stock * 0.95 - eat
        line = f"month {m}: eat {eat:.1f} units, spoil 5%"
        if m % 12 == 9:
            r = rng.randint(1, 6) + rng.randint(1, 6)
            stock += crop * FOOD_HARVEST[r]
            line += f", harvest 2d6 {r}: {crop * FOOD_HARVEST[r]:.0f}"
        if m % 12 == 0:
            pop *= 1.02
            line += ", yearly growth 2%"
        if stock < 0:
            pop *= 0.95
            line += f"; starving: 5% die, Control -10"
            stock = 0
        print(line + f"; stock {stock:.0f}, people {pop:.0f}")


TAX_CLASS = {"land": "nobles", "trade": "merchants", "head": "peasants", "toll": "merchants", "tithe": "clergy"}


def tax_collect(a):
    if a.control is None or not 0 <= a.control <= 100:
        die("--collect needs --control 0 to 100")
    got = a.collect * a.control / 100
    print(f"owed {a.collect:g}, Control {a.control:g}%: collected {got:.0f}")
    print(f"{a.kind} tax: {TAX_CLASS[a.kind]} goodwill -1")


ROUTE_MODS = {"road": -3, "war": 10, "escort": -5, "privateers": 8, "fort": -3, "stops": -2}  # loss % points; ours


def trade_route(a):
    import random
    rng = random.Random(a.seed)
    mods = [x.strip() for x in (a.mods or "").split(",") if x.strip()]
    bad = [m for m in mods if m not in ROUTE_MODS]
    if bad:
        die("--mods from " + ", ".join(ROUTE_MODS))
    p = max(1, 10 + sum(ROUTE_MODS[m] for m in mods))
    print(f"loss chance {p}% a month (base 10, {', '.join(mods) or 'no modifiers'})")
    lost = 0
    for m in range(1, a.route + 1):
        r = rng.randint(1, 100)
        lost += r <= p
        print(f"month {m}: d100 {r}: " + ("shipment lost" if r <= p else "arrives"))
    if a.price:
        print(f"delivered {a.route - lost} of {a.route}: worth {(a.route - lost) * a.price:g}")


PLAGUE_RANGE = 20  # miles; ours


def cmd_plague(a):
    """Plague spreads between settlements within 20 miles; fire and abandonment as sub-modes."""
    import random
    rng = random.Random(a.seed)
    d = load_json(a.file)
    towns = {t["name"]: dict(t) for t in d.get("settlements", [])}
    if a.start and a.start not in towns:
        die(f"--start {a.start!r} is not a settlement")

    def near(n, r):
        return [m for m, mi in (towns[n].get("miles") or {}).items() if mi <= r and m in towns]
    if a.mode == "abandon":
        for n, t in towns.items():
            was, now = t.get("was", t.get("pop", 0)), t.get("pop", 0)
            if was and now < was / 2:
                r = rng.randint(1, 6)
                print(f"{n}: {now} of {was} left; d6 {r}: " + ("abandoned" if r <= 3 else "holds on"))
            else:
                print(f"{n}: holds")
        return
    if not a.start:
        die(f"--mode {a.mode} needs --start")
    if a.mode == "fire":
        r = rng.randint(1, 6)
        print(f"{a.start}: fire takes {r * 10}% of buildings, {towns[a.start].get('pop', 0) * r // 20} homeless")
        for m in near(a.start, 5):
            print(f"{m}: " + ("sparks carry: it burns too" if rng.randint(1, 6) == 1 else "spared"))
        return
    sick = {a.start: rng.randint(1, 3)}
    for mo in range(1, a.months + 1):
        new = []
        for n in list(sick):
            t = towns[n]
            dead = t["pop"] // 3
            t["pop"] -= dead
            print(f"month {mo}: {n} loses {dead}, {t['pop']} left")
            for m in near(n, PLAGUE_RANGE):
                if m not in sick and m not in new and rng.randint(1, 6) >= (6 if a.quarantine else 4):
                    new.append(m)
            sick[n] -= 1
            if sick[n] <= 0:
                del sick[n]
                print(f"month {mo}: {n} is past it")
        for m in new:
            sick[m] = rng.randint(1, 3)
            print(f"month {mo}: it reaches {m}")
        if not sick:
            break
    if a.quarantine:
        print("quarantine: spread needs a 6 instead of 4+")


def roster(spec):
    out = []
    for i, x in enumerate([x.strip() for x in spec.split(",") if x.strip()], 1):
        name, _, b = x.partition(":")
        out.append((i, name, int(b) if b.strip().lstrip("-").isdigit() else 0))
    return out


def sessionlog_roster(a):
    rs = roster(a.roster)
    print("| # | character | hidden check (d20 vs 15) |\n|---|---|---|")
    for i, n, b in rs:
        print(f"| {i} | {n} | {min(100, max(0, (6 + b) * 5))}% |")
    print(f"\nvictim roll: d{len(rs)} on the numbers above; marching order and lights use the same numbers")


def sessionlog_sheet(a):
    rs = roster(a.roster) if a.roster else []
    nums = [str(i) for i, _, _ in rs] or ["_"] * (a.width * 3)
    print(f"## Marching order (corridor {a.width} wide)")
    print("| " + " | ".join(f"file {i + 1}" for i in range(a.width)) + " |\n|" + "---|" * a.width)
    for r in range(0, max(len(nums), a.width), a.width):
        print("| " + " | ".join((nums[r:r + a.width] + ["_"] * a.width)[:a.width]) + " |")
    print("\n## Lights\n| # | light | turn lit | burns out |\n|---|---|---|---|\n|  |  |  |  |")
    print("\n## Foes\n| foe # | kind | where | treasure |\n|---|---|---|---|\n| 1 |  |  |  |")
    print("\n## Treasure found\n| type | what | who took it |\n|---|---|---|\n|  |  |  |")
    print("\n## Unusual events\n- ")


def reaction_rank(gap):
    m = max(-2, min(2, gap))
    print(f"rank gap {gap:+d}: {m:+d} to the reaction")
    if gap >= 2:
        print(f"the watch looks away from a small offence on d6 1-{min(5, gap)}")
    return m


SANDBOX_KIT = 7  # one hex and its six neighbours


def sandbox_kit(d, warns):
    s = d.get("start") or {}
    kit, home = s.get("kit") or [], sandbox_hex(s.get("hex"))
    if not kit:
        return
    if len(kit) > SANDBOX_KIT:
        warns.append(f"starting kit spans {len(kit)} hexes; keep it to one hex and its 6 neighbours")
    if home:
        far = [h for h in kit if sandbox_hex(h) and (abs(sandbox_hex(h)[0] - home[0]) > 1
                                                     or abs(sandbox_hex(h)[1] - home[1]) > 1)]
        if far:
            warns.append(f"starting kit hexes {', '.join(far)} are not next to the start hex {s['hex']}")


# 0.42.0: GURPS 4e Campaigns, DMGR5, DMGR1, DMGR2, DMGR6, DM's Guide to Immortals ideas. Numbers and wording are ours.
REACTION_ORDER = [b for _, b in REACTION_BANDS]


def reaction_asked(n):
    """Penalty for asking the same NPC again: -1 per earlier ask, -2 each from the third (ours)."""
    return -sum(1 if i < 2 else 2 for i in range(max(0, n)))


def reaction_clamp(band, best, worst):
    i = REACTION_ORDER.index(band)
    if best and i > REACTION_ORDER.index(best):
        return best, f"capped at best case {best}"
    if worst and i < REACTION_ORDER.index(worst):
        return worst, f"floored at worst case {worst}"
    return band, ""


ODDS = {"likely": 75, "even": 50, "unlikely": 25}


def cmd_odds(a):
    """A yes/no fact oracle: d100 against GM-set odds; a roll far inside or outside adds 'and' or 'but'."""
    import random
    k = "likely" if a.likely else "unlikely" if a.unlikely else "even"
    t = ODDS[k]
    roll = a.roll if a.roll is not None else random.Random(a.seed).randint(1, 100)
    yes = roll <= t
    edge = ""
    if yes and roll <= max(1, t // 5):
        edge = ", and more than you asked"
    elif not yes and roll > 100 - (100 - t) // 5:
        edge = ", and something worse is true"
    elif yes and roll > t - 5:
        edge = ", but with a catch"
    elif not yes and roll <= t + 5:
        edge = ", but there is a near miss"
    print(f"{a.question}: {k} ({t}%), d100 {roll}: {'yes' if yes else 'no'}{edge}")
    print("for facts the GM has not decided; a fact already written stays as written")
    if a.shown:
        odds_shown(a, t)


CUT_ENDS = ("cliffhanger", "resolved", "pause", "decision")


def cmd_cuts(a):
    """Split-party cut plan JSON {pcs, knowledge_rule, cuts: [{group, tag, ends}]}."""
    d = load_json(a.file)
    pcs, cuts = d.get("pcs", []), d.get("cuts", [])
    if not cuts:
        die("no cuts")
    errs, warns, off = [], [], {p: 0 for p in pcs}
    worst = {p: 0 for p in pcs}
    for i, c in enumerate(cuts, 1):
        g = c.get("group", [])
        if not c.get("tag"):
            errs.append(f"cut {i}: no tag (where and when, so players follow the jump)")
        if c.get("ends") not in CUT_ENDS:
            errs.append(f"cut {i}: ends {c.get('ends')!r}, use {', '.join(CUT_ENDS)}")
        for p in g:
            if p not in off:
                errs.append(f"cut {i}: {p} is not in pcs")
        for p in pcs:
            off[p] = 0 if p in g else off[p] + 1
            worst[p] = max(worst[p], off[p])
        print(f"cut {i} [{c.get('tag', '?')}]: {', '.join(g)} -> {c.get('ends')}")
    for p, w in worst.items():
        if w > a.max_off:
            warns.append(f"{p} is off stage for {w} cuts in a row, want {a.max_off} or fewer")
    if all(c.get("ends") == "cliffhanger" for c in cuts) and len(cuts) > 1:
        warns.append("every cut ends on a cliffhanger; mix in a resolved or decision end so it does not wear out")
    if not d.get("knowledge_rule"):
        warns.append("no knowledge_rule: (what off-stage players may know and act on)")
    report(errs, warns, f"{len(cuts)} cut(s), {len(pcs)} PC(s)")


CONTEST_PRESETS = {"joust": {"rounds": 3, "die": 20, "unhorse": 10, "score": "passes won"},
                   "archery": {"rounds": 3, "die": 10, "unhorse": None, "score": "ring points"}}
CONTEST_HOOKS = ["the loser demands a rematch on harder terms", "the loser's patron wants to hire the winner",
                 "the loser blames sabotage and names a suspect", "the loser owes a debt the bet did not cover",
                 "the loser's friend picks a quarrel with the winner", "the loser offers a secret for a second chance"]


def cmd_contest(a):
    """Indirect contest: rounds of die + bonus each; the margin decides; the loser becomes a hook."""
    import random
    rng = random.Random(a.seed)
    p = CONTEST_PRESETS.get(a.preset, {"rounds": a.rounds, "die": 20, "unhorse": None, "score": "rounds won"})
    sa = sb = 0
    for r in range(1, p["rounds"] + 1):
        x, y = rng.randint(1, p["die"]) + a.a, rng.randint(1, p["die"]) + a.b
        if a.preset == "archery":
            sa, sb = sa + x, sb + y
            print(f"end {r}: A {x}, B {y} (total A {sa}, B {sb})")
            continue
        sa += x > y
        sb += y > x
        print(f"round {r}: A {x}, B {y}" + ("" if x != y else " (tie)"))
        if p["unhorse"] and abs(x - y) >= p["unhorse"]:
            print(f"{'B' if x > y else 'A'} is unhorsed")
            sa, sb = (1, 0) if x > y else (0, 1)
            break
    if sa == sb:
        print(f"tie on {p['score']}: one more round decides")
        return
    lose = "B" if sa > sb else "A"
    print(f"winner: {'A' if lose == 'B' else 'B'} ({p['score']} {max(sa, sb)} to {min(sa, sb)})")
    print(f"hook: {lose}: {rng.choice(CONTEST_HOOKS)}")


RETELL_BIAS = ["blames outsiders", "adds a monster", "moves it closer to home", "adds treasure",
               "names a culprit", "reads it as an omen"]


def rumor_retold(a):
    import random
    rng = random.Random(a.seed)
    size = a.size
    print(f"what happened: {a.event or 'the event'} (scale {size})")
    for i in range(1, a.retold + 1):
        size = math.ceil(size * 1.5)
        print(f"retelling {i}: scale {size}, the teller {rng.choice(RETELL_BIAS)}")
    print("hand players the last line; the first one is the truth")


TPK_REPRIEVE = [("a stranger drags you out and nurses you", "you owe them a task you cannot refuse"),
                ("you wake in a temple, healed", "the temple keeps your best item as the fee"),
                ("a power answers your last breath", "it marks you; its foes can find you"),
                ("you come to among the dead foe's captives", "you lost a week and the trail has gone cold"),
                ("the enemy spares you to carry a message", "your name now stands for their victory"),
                ("you return, but changed", "a scar, a lost memory or a lasting -1 the player picks")]


def tpk_reprieve(a):
    import random
    back, price = random.Random(a.seed).choice(TPK_REPRIEVE)
    print(f"reprieve: {back}")
    print(f"price: {price}")
    print("use it once per campaign at most; a free return makes death meaningless")


LEAVE_OPTIONS = ["the PC slips away with an in-world reason (a message, an errand) and rejoins later",
                 "the group runs the PC as a quiet helper, with the player's consent, making no big choices",
                 "pause the scene for that PC: they stand in the background and take no harm",
                 "end the session at the next natural stop if the PC is central to the scene"]


def attendance_leaves(a):
    print("a player leaving mid-session, best first:")
    for i, o in enumerate(LEAVE_OPTIONS, 1):
        print(f"  {i}. {o}")
    if a.combat:
        print("warn: in combat: finish the round, then move the PC out of reach; do not leave them standing for foes")
    print("warn: do not kill, rob or split the loot of a PC whose player is away")


READALOUD_CERTAIN = ("obviously", "clearly", "definitely", "certainly", "you realize", "you realise",
                     "you know", "you decide", "you feel", "undoubtedly")


def rooms_readaloud(rooms):
    import re
    warns = []
    for r in rooms:
        t = r.get("read_aloud") or ""
        n = r.get("name", "?")
        for m in re.findall(r"\b\d+\s*(?:feet|foot|ft|')", t):
            warns.append(f"{n}: exact distance {m.strip()!r} in read-aloud; say about, a stone's throw, two spear lengths")
        low = t.lower()
        for w in READALOUD_CERTAIN:
            if re.search(r"\b" + w + r"\b", low):
                warns.append(f"{n}: {w!r} tells players what they think or know; describe what they see")
    report([], warns, f"{sum(1 for r in rooms if r.get('read_aloud'))} read-aloud text(s)")


def rooms_surrender(rooms):
    errs, warns, occ = [], [], 0
    for r in rooms:
        if not (r.get("enemies") or r.get("occupants")):
            continue
        occ += 1
        n = r.get("name", "?")
        if not r.get("schedule"):
            warns.append(f"{n}: occupied with no schedule: (where they are by time of day)")
        if not (r.get("surrender") or r.get("flee")):
            errs.append(f"{n}: occupied with no surrender: or flee: (when they give up or run, and where)")
    report(errs, warns, f"{occ} occupied room(s)")


def cmd_war(a):
    """War plan JSON {cause, goals, stop, met}: lint; --peace rolls a weekly sue-for-peace check."""
    import random
    d = load_json(a.file)
    errs, warns = [], []
    for k, why in (("cause", "why it started"), ("goals", "what each side wants"), ("stop", "what ends it")):
        if not d.get(k):
            errs.append(f"no {k}: ({why})")
    if isinstance(d.get("goals"), list) and len(d["goals"]) < 2:
        warns.append("one goal; give each side its own")
    if a.peace and not errs:
        rng, met = random.Random(a.seed), len(d.get("met", []))
        for w in range(1, a.weeks + 1):
            t = min(90, 5 * w + 15 * met + 10 * d.get("losses", 0))
            r = rng.randint(1, 100)
            print(f"week {w}: sue for peace on {t}%, d100 {r}" + (": talks open" if r <= t else ""))
            if r <= t:
                break
        else:
            print(f"no talks in {a.weeks} week(s)")
    report(errs, warns, "war plan")


def siege_phases(d, seed):
    import random
    rng = random.Random(seed)
    s = d.get("assault")
    if not s or not s.get("attackers") or not s.get("defenders"):
        die('--phases wants "assault": {"attackers": N, "defenders": N, "waves": N, "walls": true}')
    at, de = s["attackers"], s["defenders"]
    a0, d0, ma, md = at, de, 10, 10
    wall = 2 if s.get("walls", True) else 1
    for w in range(1, s.get("waves", 3) + 1):
        dl = min(de, round(at * rng.randint(1, 6) / 20))
        al = min(at, round(de * wall * rng.randint(1, 6) / 10))
        at, de = at - al, de - dl
        ma += (1 if dl > al else 0) - math.ceil(10 * al / a0)
        md += (1 if al > dl else 0) - math.ceil(10 * dl / d0)
        print(f"wave {w}: attackers lose {al} ({at} left, morale {ma}), defenders lose {dl} ({de} left, morale {md})")
        if de <= 0:
            return print("the walls fall: no defenders left")
        if md <= 0:
            return print("the defenders surrender")
        if ma <= 0 or at * 4 < a0:
            return print("the assault is called off")
    print("the waves are spent; the siege goes on")


def morale_recover(a):
    pen, day = a.recover, a.day
    print(f"day {day}: {-pen:+d}")
    while pen > 0:
        pen -= 1
        day += 1
        print(f"day {day}: {-pen:+d}")
    print(f"back to base on day {day}")


HOLIDAY_KINDS = [("religious", 4), ("farming", 3), ("political", 2), ("private", 1)]
HOLIDAY_SEEDS = {"religious": ["a fast day", "a saint's procession", "the night of lamps"],
                 "farming": ["first sowing", "the harvest home", "the shearing fair"],
                 "political": ["the founding day", "a victory feast", "the lord's birthday"],
                 "private": ["a guild's feast", "a great family's wedding", "a temple's own rite"]}


def calendar_holidays(a):
    import random
    rng = random.Random(a.seed)
    n = 0
    for m in range(1, a.months + 1):
        if rng.random() < 0.5:
            k = rng.choices([k for k, _ in HOLIDAY_KINDS], [w for _, w in HOLIDAY_KINDS])[0]
            n += 1
            print(f"month {m}, day {rng.randint(1, 28)}: {k}: {rng.choice(HOLIDAY_SEEDS[k])}")
    print(f"{n} holiday(s) in {a.months} month(s); about one every two months")


ORG_KEYS = (("delivers", "what it gives its members or clients"), ("resources", "money, people, places"),
            ("structure", "hierarchy or network"), ("edge", "why rivals cannot copy it"),
            ("change", "its plan when things change"), ("conformity", "how much members must fit in"))


def villain_org(sec):
    errs, warns = [], []
    for name, lines in sec.items():
        b = [l[2:].strip() for l in lines if l[:2] in ("- ", "* ")]
        key = lambda k: [x.split(":", 1)[1].strip() for x in b if x.lower().startswith(k + ":")]
        for k, why in ORG_KEYS:
            if not key(k):
                errs.append(f"{name}: no {k}: ({why})")
        st = (key("structure") or [""])[0].lower()
        if st and st not in ("hierarchy", "network"):
            errs.append(f"{name}: structure {st!r}, use hierarchy or network")
        if st == "hierarchy" and not key("procedure"):
            warns.append(f"{name}: a hierarchy with no procedure: lines (how orders, pay and punishment move)")
        if len(key("audience")) < 3:
            warns.append(f"{name}: {len(key('audience'))} audience: lines, want 3+ (who it shows a face to)")
        for c in key("committee"):
            try:
                n = int(c)
            except ValueError:
                die(f"{name}: committee wants a member count, got {c!r}")
            print(f"{name}: a committee of {n} takes {n}d6 days to decide (about {n * 3.5:g})")
    report(errs, warns, f"{len(sec)} organisation(s)")


INTERVIEW_KEYS = ("occupation", "success", "if_fails", "obstacle", "trust", "leisure", "home")


def villain_interview(name, key, errs, warns):
    for k in INTERVIEW_KEYS:
        if not key(k):
            warns.append(f"{name}: interview has no {k}:")
    for k, why in (("twist", "one trait that contradicts the rest"), ("excess", "one trait taken too far")):
        if len(key(k)) != 1:
            warns.append(f"{name}: want exactly one {k}: ({why}), found {len(key(k))}")
    for w in key("weakness"):
        if "from:" not in w.lower():
            warns.append(f"{name}: weakness {w!r} does not say from: which low score it comes")


def villain_key(name, key, errs):
    keys, lairs = key("key"), [x.lower() for x in key("lair")]
    if not keys:
        errs.append(f"{name}: no key: (the tool that exploits the weakness, with kept: where)")
    for k in keys:
        kept = k.lower().split("kept:", 1)[1].strip() if "kept:" in k.lower() else ""
        if not kept:
            errs.append(f"{name}: key {k!r} has no kept: place")
        elif "lair" in kept or any(l and l in kept for l in lairs):
            errs.append(f"{name}: key kept in the villain's lair ({kept}); put it where the party can reach it first")


MATRICES = ("linear", "space", "time", "power")


def adventure_matrix(a):
    d = load_json(a.file)
    ev, sc = d.get("events", []), d.get("scenes", [])
    errs, warns = [], []
    for e in ev:
        n = e.get("name", "?")
        if a.matrix == "time" and e.get("date") is None:
            errs.append(f"event {n}: no date (a time matrix runs on a clock)")
        if a.matrix == "space" and not e.get("where"):
            errs.append(f"event {n}: no where (a space matrix is a map of places)")
        if len(e.get("readings", [])) >= 3:
            warns.append(f"event {n}: {len(e['readings'])} readings; players will stall, cut it to two")
    if a.matrix == "power":
        early = sc[:max(1, math.ceil(len(sc) / 3))]
        if not any(s.get("villain") for s in early):
            warns.append("power matrix with no villain scene in the first third; let players meet the villain early")
    if a.matrix == "linear" and any(s.get("branch") for s in sc):
        warns.append("linear matrix with branch: scenes; call it space or time")
    report(errs, warns, f"{a.matrix} matrix, {len(ev)} event(s), {len(sc)} scene(s)")


EPIC_ROLES = ("observer", "controller")


def campaign_epic(c):
    e = c.get("epic")
    if not e:
        die('--epic wants "epic": {pcs, jobs, goals, judge}')
    errs, warns = [], []
    for p in e.get("pcs", []):
        n = p.get("name", "?")
        if not p.get("identity"):
            errs.append(f"{n}: no identity (the local life they borrow)")
        if p.get("cover_risk") is None:
            warns.append(f"{n}: no cover_risk (what exposes them)")
    for i, j in enumerate(e.get("jobs", [])):
        n = j.get("name", f"job {i + 1}")
        if j.get("role") not in EPIC_ROLES:
            errs.append(f"{n}: role {j.get('role')!r}, use observer or controller")
        if i == 0 and not j.get("superior_hidden"):
            warns.append(f"{n}: the first job shows its superior; keep them hidden early (superior_hidden: true)")
    g = e.get("goals", [])
    if len(g) < 2:
        warns.append(f"{len(g)} goal(s); give a ranked ladder of 2+ from near to far")
    if not e.get("judge"):
        errs.append("no judge: (who decides whether the epic PCs did well)")
    report(errs, warns, f"epic: {len(e.get('pcs', []))} PC(s), {len(e.get('jobs', []))} job(s)")


# 0.43.0: Greyhawk Adventures and Forgotten Realms Campaign Set ideas. Tables, numbers and words are ours.
def adventure_false_patron(a):
    """{patron: {name, motive, knows, intermediaries, betrayal_trigger, escape}}: a patron secretly behind the problem."""
    d = load_json(a.file)
    p = d.get("patron") if isinstance(d, dict) else None
    if not isinstance(p, dict):
        die("--false-patron wants {patron: {motive, knows, intermediaries, betrayal_trigger, escape}}")
    errs, warns = [], []
    for k, why in (("motive", "the real reason they hired the party"), ("knows", "what they know and hide"),
                   ("betrayal_trigger", "what makes them turn on the party"), ("escape", "how they get away when found out")):
        if not p.get(k):
            errs.append(f"no {k}: ({why})")
    if not p.get("intermediaries"):
        warns.append("no intermediaries: one go-between keeps the patron deniable and gives the party a trail")
    if not p.get("tell"):
        warns.append("no tell: a small slip the party can notice before the betrayal")
    report(errs, warns, f"false patron {p.get('name', '?')}")


BLUFF_KINDS = ("a painted warning", "bones on stakes", "a tale of a curse", "noises in the dark",
               "a harmless illusion", "a dead scout left as a sign", "a sealed door with dire runes", "fake tracks of a beast")


def site_bluffs(a):
    """N layered deterrents, mostly fakes, one real guard hidden among them, then a guardian that breaks after losses."""
    import random
    if a.bluffs < 2:
        die("--bluffs wants 2 or more layers")
    rng = random.Random(a.seed)
    picks = rng.sample(range(max(a.bluffs, len(BLUFF_KINDS))), a.bluffs)
    real = rng.randint(1, a.bluffs)
    for i, k in enumerate(picks, 1):
        print(f"layer {i}: {BLUFF_KINDS[k % len(BLUFF_KINDS)]}" + (" (REAL: a true guard behind it)" if i == real else " (fake)"))
    breaks = max(1, a.guardian // 3)
    print(f"guardian layer: {a.guardian} defenders; they break and flee after {breaks} fall")
    print("after a fake or two the party stops believing; the real one lands because it looks like the rest")


WHEREABOUTS = {"morning": (60, 30, 10), "day": (20, 60, 20), "evening": (40, 30, 30), "night": (70, 10, 20)}


def npcs_whereabouts(a):
    """Where a key NPC is by time of day: home, out on business, or in the crowd in disguise. Percentages ours."""
    import random
    home, out, hid = WHEREABOUTS[a.whereabouts]
    print(f"{a.whereabouts}: home {home}%, out {out}%, disguised in the crowd {hid}%")
    roll = a.roll if a.roll is not None else random.Random(a.seed).randint(1, 100)
    where = "home" if roll <= home else "out on business" if roll <= home + out else "disguised in the crowd"
    print(f"d100 {roll}: {where}")


DEN_GAMES = ("high-low: call over or under 4 on a d6, pays even",
             "lucky seven: 2d6, a 7 pays four to one",
             "odd or even: a d6, pays even, the house takes ties on 1")
DEN_FLOOR = ("a cheat caught at the next table", "a debtor begging a stake", "a guard off duty and losing",
             "a rival betting big", "a pickpocket working the crowd", "a fight over a pot",
             "an informer selling a rumour", "the owner's enforcer watching the party")


def venues_den(a):
    """A gambling den night: crowd size, the house's payout cap, the games, two floor encounters in no fixed order."""
    import random
    rng = random.Random(a.seed)
    crowd = (rng.randint(1, 6) + rng.randint(1, 6)) * 5
    print(f"crowd: {crowd} gamblers tonight")
    print(f"house cap: pays out at most {a.cap} gp a night; past that it closes the tables or calls the enforcer")
    for g in DEN_GAMES:
        print("game: " + g)
    for e in rng.sample(DEN_FLOOR, 2):
        print("floor: " + e + " (any order)")


ODDS_SHOWN = {"safe": 75, "risky": 50, "deadly": 25}


def odds_shown(a, true):
    """Pair the true chance with how it is played: describe the shown level, roll against the true one."""
    print(f"shown as {a.shown}, true chance {true}%: describe it as {a.shown}, roll against {true}%")
    if ODDS_SHOWN[a.shown] > true:
        print(f"warn: shown {a.shown} is safer than the true odds; the point is to play danger above the real chance")


def travel_carry(a, per_day, days):
    """Day by day hexes: the part-hex left at day's end carries over; the goal in the current hex means push on."""
    hexm = a.hex_miles
    pos = 0.0
    for d in range(1, days + 1):
        left = a.miles - pos
        if left <= per_day:
            print(f"day {d}: arrive after {left:.1f} miles")
            return
        pos += per_day
        h, frac = divmod(pos, hexm)
        print(f"day {d}: {pos:.1f} miles, hex {int(h)} plus {frac / hexm:.2f} carried to tomorrow")
        if a.miles - pos <= per_day / 4:
            print(f"day {d}: goal is in this hex, {a.miles - pos:.1f} miles on: push on and arrive tonight, or camp")
            return


def travel_transition(a):
    """Rest-of-day miles change with the terrain: harder x0.5 (x0.25 at 4x as hard), easier x1.5 (x2 at 4x)."""
    try:
        f, t = a.transition.split("-", 1)
        rf, rt = TERRAIN[f], TERRAIN[t]
    except (ValueError, KeyError):
        die(f"--transition FROM-TO, each one of {', '.join(TERRAIN)}")
    ratio = rt / rf
    mult = 0.25 if ratio <= 0.25 else 0.5 if ratio < 1 else 2 if ratio >= 4 else 1.5 if ratio > 1 else 1
    left = a.left if a.left is not None else a.pace * rf / 2
    print(f"{f} to {t}: {left:g} miles left today become {left * mult:g} (x{mult:g})")


WANDER_STATUS = {"civilized": 12, "border": 8, "wild": 6}
WANDER_TERRAIN_ORDER = ("mountain", "swamp", "forest", "hills", "desert", "plains", "road")


def wander_per_hex(a):
    """A check on each hex entered: civilized within 18 mi of a city or 6 of a town, border to double that, else wild."""
    st = a.status
    if not st:
        if a.city_miles is None and a.town_miles is None:
            die("--per-hex wants --status, or --city-miles / --town-miles")
        c = a.city_miles if a.city_miles is not None else 1e9
        t = a.town_miles if a.town_miles is not None else 1e9
        st = "civilized" if c <= 18 or t <= 6 else "border" if c <= 36 or t <= 12 else "wild"
    n = WANDER_STATUS[st]
    print(f"{st}: one check per hex entered, 1 in {n}; {a.hexes} hex(es): about {a.hexes / n:.1f} encounters")
    if a.mixed:
        ts = [x.strip() for x in a.mixed.split(",") if x.strip()]
        bad = [x for x in ts if x not in WANDER_TERRAIN_ORDER]
        if bad:
            die(f"--mixed terrain {bad[0]!r}, use {', '.join(WANDER_TERRAIN_ORDER)}")
        top = min(ts, key=WANDER_TERRAIN_ORDER.index)
        print(f"mixed hex: roll on the {top} table (the harder terrain wins)")


def wander_build(a):
    """A bell table from two different dice summed: rare edges, common middle; one common slot may hold two rares."""
    try:
        x, y = (int(s.strip().lstrip("d")) for s in a.build.lower().split("+"))
    except ValueError:
        die("--build wants two dice like d6+d8")
    if x == y or min(x, y) < 2:
        die("--build wants two different dice (d4+d6, d6+d8, d8+d12 ...)")
    counts = {}
    for i in range(1, x + 1):
        for j in range(1, y + 1):
            counts[i + j] = counts.get(i + j, 0) + 1
    top = max(counts.values())
    for s, c in sorted(counts.items()):
        band = "common" if c == top else "uncommon" if c * 2 > top else "rare"
        print(f"{s:>3}: {c / (x * y) * 100:4.1f}%  {band}")
    print("rare beasts on the edges, everyday ones in the middle; a common slot may hold two rares (roll again to pick)")


def rumor_calendar(a):
    """{items: [{id, happened, month, text, updates, dead_end, cancelled_by}]}: news by month with its lag."""
    d = load_json(a.calendar)
    items = d.get("items") if isinstance(d, dict) else d
    if not items:
        die("--calendar wants {items: [{id, happened, month, text}]}")
    errs, warns, seen = [], [], {}
    for it in sorted(items, key=lambda i: i.get("month", 0) if isinstance(i.get("month"), int) else 0):
        iid, m, h = it.get("id", "?"), it.get("month"), it.get("happened", it.get("month"))
        if not isinstance(m, int) or not isinstance(h, int):
            errs.append(f"{iid}: month and happened want whole numbers")
            continue
        if m < h:
            errs.append(f"{iid}: heard in month {m} before it happened in month {h}")
        up = it.get("updates")
        if up and seen.get(up, 10 ** 9) >= m:
            errs.append(f"{iid}: updates {up}, which is not an earlier item")
        seen[iid] = m
        if it.get("cancelled_by"):
            print(f"month {m}: {iid}: cancelled by {it['cancelled_by']}, do not tell it")
            continue
        tag = (f", updates {up}" if up else "") + (" [dead end]" if it.get("dead_end") else "")
        print(f"month {m}: {iid}: {it.get('text', '')} (lag {m - h}){tag}")
    if not any(it.get("dead_end") for it in items):
        warns.append("no dead_end item; some news should lead nowhere")
    report(errs, warns, f"{len(items)} news item(s)")


# 0.44.0: Starfinder 2e GM Core subsystems (ORC numbers), DM's Option High-Level Campaigns and Dungeonscape ideas.
SF2E_ORC = "Starfinder 2e GM Core, Paizo, ORC License"
VP_DURATION = {"quick": (3, 5, []), "long": (7, 10, [4]), "session": (15, 25, [5, 10, 15]),
               "sideline": (15, 20, [5, 10, 15]), "forefront": (25, 50, None)}
DEGREE = {"cs": 2, "s": 1, "f": 0, "cf": -1}


def split_rolls(text):
    out = [x.strip().lower() for x in (text or "").split(",") if x.strip()]
    for x in out:
        if x.split(":")[-1] not in DEGREE:
            die(f"roll {x!r}: want cs, s, f or cf")
    return out


def cmd_vp(a):
    """Victory points scaled by duration; tally degree-of-success rolls into a named track."""
    lo, hi, th = VP_DURATION[a.duration]
    end = a.end or lo
    if th is None:
        th = list(range(10, end, 10))
    print(f"{a.duration}: end point {lo}-{hi} (pick the low end when DCs run high); "
          f"thresholds {', '.join(map(str, th)) or 'none'}  [{SF2E_ORC}]")
    print("give a partial benefit or a twist at each threshold")
    if not a.rolls:
        return
    pts = 0 if a.mode == "accumulate" else end
    hit = set()
    for i, r in enumerate(split_rolls(a.rolls), 1):
        d = DEGREE[r]
        pts = pts + d if a.mode == "accumulate" else pts - d
        pts = max(0, pts)
        line = f"roll {i} {r}: {a.name} {pts}"
        for t in th:
            past = pts >= t if a.mode == "accumulate" else end - pts >= t
            if past and t not in hit:
                hit.add(t)
                line += f" (threshold {t})"
        print(line)
        if (a.mode == "accumulate" and pts >= end) or (a.mode == "diminish" and pts <= 0):
            print(f"done: {a.name} reached the end point after {i} roll(s)")
            return
    print(f"not done: {a.name} at {pts} of {end if a.mode == 'accumulate' else 0}")


def cmd_influence(a):
    """Influence NPC card {name, perception, will, discovery {skill: dc}, skills {skill: dc}, thresholds
    [{points, concession}], resistances, weaknesses, rounds, phases}; --rolls influence:s,discover:cf."""
    d = load_json(a.file)
    errs, warns = [], []
    for k in ("perception", "will", "discovery", "skills", "thresholds"):
        if not d.get(k):
            errs.append(f"no {k}")
    sk = d.get("skills") or {}
    if sk and list(sk.values()) != sorted(sk.values()):
        warns.append("skills not ordered by DC, lowest first")
    th = [t.get("points", 0) for t in d.get("thresholds") or []]
    if th != sorted(th):
        errs.append("thresholds not rising")
    for t in d.get("thresholds") or []:
        if not t.get("concession"):
            errs.append(f"threshold {t.get('points')}: no concession")
    for k in ("resistances", "weaknesses"):
        if not d.get(k):
            warns.append(f"no {k} (topics at +2 or -2 DC)")
    ph = d.get("phases") or []
    if not ph:
        warns.append("no phases: tie rounds to the event (courses of a dinner, speeches)")
    elif d.get("rounds") and d["rounds"] != len(ph):
        warns.append(f"{d['rounds']} rounds but {len(ph)} phases")
    pts = 0
    for i, r in enumerate(split_rolls(a.rolls), 1):
        act, _, deg = r.rpartition(":")
        if act.startswith("disc"):
            print(f"roll {i} discover {deg}: " + {"cs": "learn two facts", "s": "learn one fact", "f": "nothing",
                                                    "cf": "FALSE INFO: give a wrong fact"}[deg])
        else:
            pts = max(0, pts + DEGREE[deg])
            got = [t.get("concession") for t in d.get("thresholds") or [] if pts >= t.get("points", 0)]
            print(f"roll {i} influence {deg}: {pts} point(s)" + (f", concedes: {got[-1]}" if got else ""))
    report(errs, warns, f"influence {d.get('name', '?')} [{SF2E_ORC}]")


def cmd_research(a):
    """Research library {topic, thresholds [{rp, reveal, backstory}], locations [{name, max_rp, checks [{skill, dc}]}],
    clock or rival, events [{at, text}]}; --rolls Loc:s,... tracks RP per time unit."""
    d = load_json(a.file)
    errs, warns = [], []
    th = sorted(d.get("thresholds") or [], key=lambda t: t.get("rp", 0))
    locs = d.get("locations") or []
    if not th or not locs:
        die("research wants thresholds and locations")
    top = th[-1].get("rp", 0)
    cap = sum(l.get("max_rp", 0) for l in locs)
    if cap < top:
        errs.append(f"location caps sum to {cap}, below the top threshold {top}")
    for l in locs:
        if not l.get("max_rp"):
            errs.append(f"{l.get('name', '?')}: no max_rp (cap so players move on)")
    dcs = [c.get("dc", 0) for l in locs for c in l.get("checks") or []]
    if dcs and min(dcs) > max(dcs) - 5:
        warns.append(f"no low-DC way in: lowest check DC {min(dcs)} is within 5 of the highest")
    for t in th[(len(th) + 1) // 2:]:
        if t.get("backstory"):
            warns.append(f"threshold {t.get('rp')}: backstory belongs in the low tiers, give crucial clues here")
    if not (d.get("clock") or d.get("rival")):
        warns.append("no clock or rival: research without pressure is a single roll")
    if a.rolls:
        got, total = {}, 0
        events = {e.get("at"): e.get("text") for e in d.get("events") or []}
        caps = {l.get("name", "").lower(): l.get("max_rp", 0) for l in locs}
        for i, r in enumerate(split_rolls(a.rolls), 1):
            loc, _, deg = r.rpartition(":")
            if loc not in caps:
                die(f"roll {r!r}: no location {loc!r}")
            before = got.get(loc, 0)
            got[loc] = max(0, min(caps[loc], before + DEGREE[deg]))
            total += got[loc] - before
            note = " (false discovery)" if deg == "cf" else " (capped, move on)" if got[loc] == caps[loc] else ""
            print(f"unit {i} {loc} {deg}: RP {total}{note}")
            if i in events:
                print(f"event at {i}: {events[i]}")
        print("reveals: " + ("; ".join(str(t.get("reveal")) for t in th if t.get("rp", 0) <= total) or "none"))
    report(errs, warns, f"research {d.get('topic', '?')}: top {top} RP, caps {cap} [{SF2E_ORC}]")


def cmd_infiltration(a):
    """Plan {objectives [{name, needed, obstacles [{name, points}]}], prep {days_cap, activities_cap, days}};
    --round s,f,cf (repeat) runs the awareness track; --prep runs the heist prep ledger."""
    d = load_json(a.file)
    if a.prep:
        return infiltration_prep(d)
    errs, warns = [], []
    need = 0
    for o in d.get("objectives") or []:
        n = o.get("needed", 0)
        need += n
        offered = sum(x.get("points", 1) for x in o.get("obstacles") or [])
        if offered <= n:
            warns.append(f"{o.get('name', '?')}: obstacles offer {offered} point(s) for {n} needed; offer more")
    if not need:
        die("infiltration wants objectives with needed points")
    fail = 2 * need
    aw = d.get("awareness", 0)
    for i, rnd in enumerate(a.round or [], 1):
        rs = split_rolls(rnd)
        before = aw
        aw += 1 + sum(1 for r in rs if r == "f") + 2 * sum(1 for r in rs if r == "cf")
        line = f"round {i}: awareness {aw}"
        if aw // 5 > before // 5:
            line += " (raise DCs by 1 or add a complication)"
        print(line)
        if aw >= fail:
            print(f"failed: awareness {aw} reached {fail} (twice the {need} points needed)")
            break
    report(errs, warns, f"infiltration: {need} point(s) needed, fails at awareness {fail} [{SF2E_ORC}]")


def infiltration_prep(d):
    p = d.get("prep") or {}
    errs, warns = [], []
    days = p.get("days") or []
    if p.get("days_cap") and len(days) > p["days_cap"]:
        errs.append(f"{len(days)} prep days past the cap of {p['days_cap']}")
    acts = [x.get("activity") for x in days]
    if p.get("activities_cap") and len(set(acts)) > p["activities_cap"]:
        errs.append(f"{len(set(acts))} kinds of activity past the cap of {p['activities_cap']}")
    edge = 0
    for i, x in enumerate(days, 1):
        r = str(x.get("result", "")).lower()
        if r not in DEGREE:
            die(f"day {i}: result wants cs, s, f or cf")
        gain = {"cs": 2, "s": 1, "f": 1, "cf": 1}[r]
        edge += gain
        secret = {"f": " (GM only: dud, fails when spent)", "cf": " (GM only: poisoned, backfires when spent)"}.get(r, "")
        print(f"day {i} {x.get('activity')}: +{gain} edge{secret}")
    every = max(3, 5 - edge // 3)
    print(f"edge {edge}: each edge point turns a failed check into a success")
    print(f"awareness thresholds every {every} (5, one sooner per 3 edge, min 3; our scaling)")
    report(errs, warns, f"heist prep: {len(days)} day(s), {edge} edge [{SF2E_ORC}]")


STARSHIP_XP = {-4: 10, -3: 15, -2: 20, -1: 30, 0: 40, 1: 60, 2: 80, 3: 100, 4: 120}


def cmd_starship(a):
    """Starship scene card {name, roles, victory, ending, threats [{name, routine}], level, party_level}."""
    d = load_json(a.file)
    errs, warns = [], []
    if len(d.get("roles") or []) < 4:
        errs.append(f"{len(d.get('roles') or [])} role(s); offer at least four each round")
    for k in ("victory", "ending"):
        if not d.get(k):
            errs.append(f"no {k}")
    if not d.get("threats"):
        errs.append("no threats")
    for t in d.get("threats") or []:
        if not t.get("routine"):
            errs.append(f"threat {t.get('name', '?')}: no routine")
    lv, pl = d.get("level"), a.party_level if a.party_level is not None else d.get("party_level")
    if lv is None or pl is None:
        errs.append("no level (ship grade) or party_level")
        report(errs, warns, "starship scene")
    off = lv - pl
    if off not in STARSHIP_XP:
        errs.append(f"scene level {lv} is {off:+d} from the party; keep it within -4 to +4")
    elif abs(off) > 1:
        warns.append(f"scene at {off:+d}; design at party level -1 to +1")
    if not errs:
        print(f"scene XP: {STARSHIP_XP[off]} (level {lv} vs party {pl})")
    report(errs, warns, f"starship scene {d.get('name', '?')} [{SF2E_ORC}]")


def load_party(path):
    d = load_json(path)
    return d.get("pcs", []) if isinstance(d, dict) else d


def cmd_subsystem(a):
    """Spotlight check: every PC trains at least one listed skill; --checks Pc:skill,... flags repeats."""
    skills = [s.strip().lower() for s in a.skills.split(",") if s.strip()]
    errs, warns = [], []
    pcs = load_party(a.party)
    for p in pcs:
        has = {k.lower() for k in (p.get("skills") or {})}
        if not has & set(skills):
            errs.append(f"{p.get('name', '?')}: none of the listed skills; add one they have")
    last = None
    for c in (a.checks or "").split(","):
        c = c.strip().lower()
        if c and c == last:
            warns.append(f"{c} repeats back to back; push the spotlight to another PC or skill")
        last = c or last
    report(errs, warns, f"subsystem: {len(pcs)} PC(s), {len(skills)} skill(s) [{SF2E_ORC}]")


DEFEAT_OPTS = ("surrender", "feigned surrender", "flee", "reversal", "fight on")
DEFEAT_W = {"coerced": (10, 15, 10, 15, 50), "compelled": (25, 10, 0, 25, 40), "home": (15, 10, 40, 20, 15),
            "loot": (25, 10, 50, 5, 10), "pride": (5, 15, 10, 50, 20)}
MERCY_SHIFT = {"low": -10, "mid": 0, "high": 15}


def cmd_defeat(a):
    """A losing foe's response by motive, shifted by the party's mercy reputation. Weights ours."""
    import random
    w = list(DEFEAT_W[a.motive])
    sh = MERCY_SHIFT[a.mercy_rep]
    w[0] = max(0, w[0] + sh)
    w[4] = max(0, w[4] - sh)
    tot = sum(w)
    print(f"{a.motive}, mercy {a.mercy_rep}: " + ", ".join(f"{o} {round(100 * x / tot)}%" for o, x in zip(DEFEAT_OPTS, w)))
    pick = random.Random(a.seed).choices(DEFEAT_OPTS, weights=w)[0]
    print(f"result: {pick}")
    if pick == "flee":
        print("break line of sight, change direction, block pursuit")


def cmd_foeprep(a):
    """Foe card {name, weaknesses [{what, shield, why}], strengths [{what, use, why}]}."""
    d = load_json(a.file)
    errs, warns = [], []
    for k, need in (("weaknesses", "shield"), ("strengths", "use")):
        xs = d.get(k) or []
        if not xs:
            errs.append(f"no {k}")
        for x in xs:
            if not x.get(need):
                errs.append(f"{k[:-1] if k == 'strengths' else 'weakness'} {x.get('what', '?')}: no {need}")
            if not x.get("why"):
                warns.append(f"{x.get('what', '?')}: no why (the in-world reason)")
    report(errs, warns, f"foe {d.get('name', '?')}")


ENC_KINDS = ("combat", "deception", "delay", "dilemma", "event", "guardian", "interaction", "obstacle",
             "puzzle", "skirmish", "surprise", "trap")


def adventure_kinds(a):
    """scenes [{name, kind, hinders}]: count the twelve kinds and lint the mix."""
    sc = load_list(a.file, "scenes")
    errs, warns = [], []
    n = {}
    for s in sc:
        k = str(s.get("kind", "")).lower()
        if k not in ENC_KINDS:
            errs.append(f"{s.get('name', '?')}: kind {k!r} not one of {', '.join(ENC_KINDS)}")
        n[k] = n.get(k, 0) + 1
        if k == "trap" and (a.level or 0) >= 11 and not s.get("hinders"):
            warns.append(f"{s.get('name', '?')}: a damage-only trap at level {a.level}; make it hinder (split, delay)")
    for k in ENC_KINDS:
        if n.get(k):
            print(f"{k}: {n[k]}")
    if len([k for k in n if k in ENC_KINDS]) < min(4, len(sc)):
        warns.append(f"only {len(n)} kind(s); mix in more")
    if n.get("surprise", 0) > 1:
        warns.append(f"{n['surprise']} surprises; use them sparingly, each with a way to spot it")
    if n.get("deception") and not n.get("interaction"):
        warns.append("deception with no honest interaction; lies only work beside truth")
    report(errs, warns, f"adventure: {len(sc)} scene(s), {len(n)} kind(s)")


def cmd_threats(a):
    """Plan {threats [{name, source}], partial_failure}: two independent sources and a survivable loss."""
    d = load_json(a.file)
    errs, warns = [], []
    src = {str(t.get("source") or t.get("name")).lower() for t in d.get("threats") or []}
    if len(src) < 2:
        warns.append(f"{len(src)} threat source(s); add a second, independent one so the plot outlives one win")
    if not d.get("partial_failure"):
        warns.append("no partial_failure: what the world looks like if the party half-loses")
    report(errs, warns, f"threats: {len(src)} source(s)")


def villain_proxies(sec):
    errs = []
    for name, b in sec.items():
        key = lambda k: [x.split(":", 1)[1].strip() for x in b if x.lower().startswith(k + ":")]
        if not (key("proxy") or key("remote")):
            errs.append(f"{name}: no proxy: or remote: (how it acts without risking itself)")
        for k, why in (("target", "an off-stage target: home, friends, business"), ("diversion", "a diversion that forces a choice"),
                       ("edge", "an unknown edge it holds back")):
            if not key(k):
                errs.append(f"{name}: no {k}: ({why})")
    report(errs, [], f"{len(sec)} villain(s) with proxies")


def cmd_worldhop(a):
    """Visited world {name, time, magic, technology, ecology, quirk, powers_changed}: each rated against home."""
    d = load_json(a.file)
    errs, warns = [], []
    for k in ("time", "magic", "technology", "ecology"):
        if not d.get(k):
            errs.append(f"no {k} (rate it against home: higher, lower, same, absent, strange)")
    if not d.get("quirk"):
        errs.append("no quirk")
    if not d.get("powers_changed"):
        warns.append("no powers_changed: which PC powers work differently here")
    report(errs, warns, f"world {d.get('name', '?')}")


def fightcard_template(d):
    fights = d.get("fights") or [d]
    errs, warns = [], []
    seen = {}
    for f in fights:
        n, t = f.get("name", "?"), f.get("template") or {}
        for k in ("focus", "entry_side", "start_spots", "supports"):
            if not t.get(k):
                errs.append(f"{n}: template has no {k}")
        for s in t.get("supports") or []:
            if not s.get("counters"):
                errs.append(f"{n}: support {s.get('role', '?')} names no party response it counters")
        sig = tuple(sorted(str(s.get("role")) for s in t.get("supports") or []))
        foc = str(t.get("focus", "")).lower()
        if foc and seen.get(foc) == sig:
            warns.append(f"{n}: focus {foc} repeats with the same template; change the supports")
        seen.setdefault(foc, sig)
        if f.get("keyed_to_pcs") and not f.get("scouted"):
            warns.append(f"{n}: tactics keyed to the real PCs but the foes never scouted them; build against a generic party")
    report(errs, warns, f"{len(fights)} fight template(s)")


def rooms_showcase(rooms):
    errs, warns = [], []
    score = lambda r: len(r.get("features") or []) + len(r.get("terrain") or [])
    fights = [(f, r) for r in rooms for f in r.get("fights") or []]
    if not fights:
        die("--showcase wants fights [{name, threat, climax}] in rooms")
    best = max(rooms, key=score)
    top = max(f.get("threat", 0) for f, _ in fights)
    if not any(f.get("threat", 0) == top for f in best.get("fights") or []):
        warns.append(f"{best.get('name', '?')} has the most features but none of the top-threat fights")
    for f, r in fights:
        if f.get("climax") and score(r) == 0:
            warns.append(f"climax {f.get('name', '?')} sits in a bare room ({r.get('name', '?')})")
    report(errs, warns, f"showcase: best room {best.get('name', '?')}")


def site_signs(d):
    errs, warns = [], []
    for f in d.get("factions") or []:
        own = {x.lower() for x in f.get("rooms") or []}
        out = [s for s in f.get("signs") or [] if str(s.get("where", "")).lower() not in own]
        if len(out) < len(f.get("signs") or []):
            warns.append(f"faction {f.get('name', '?')}: a sign inside its own rooms tells nothing new")
        if not out:
            warns.append(f"faction {f.get('name', '?')}: no signs outside its rooms; the PCs meet it blind")
    report(errs, warns, f"{len(d.get('factions') or [])} faction(s) with signs")


CAST_ROLES = ("helper", "trader", "prisoner", "seeker", "plotter", "worshipper", "hermit", "guide",
              "deserter", "collector", "keeper", "outcast")


def npcs_cast(a):
    import random
    if a.card:
        d = load_json(a.card)
        errs, warns = [], []
        cast = d.get("cast") or []
        if not any(not c.get("hostile") for c in cast):
            warns.append("no non-hostile figure in the cast; add someone to talk to")
        for c in cast:
            if not c.get("if_never"):
                warns.append(f"{c.get('name', '?')}: no if_never (what it does if the PCs never come)")
        return report(errs, warns, f"dungeon cast: {len(cast)}")
    rng = random.Random(a.seed)
    print("cast role: " + " + ".join(rng.sample(CAST_ROLES, max(1, a.roll or 1))))
    print("ask: goal, resources, what it still lacks, what it does if the PCs never come")


def prep_secret(a):
    d = load_json(a.card)
    errs, warns = [], []
    pcs = d.get("pcs") or []
    for p in pcs:
        miss = [k for k in ("ac", "fort", "ref", "will", "perception", "search") if p.get(k) is None]
        if miss:
            warns.append(f"{p.get('name', '?')}: missing {', '.join(miss)}")
        print(f"{p.get('name', '?')}: AC {p.get('ac', '?')}, Fort {p.get('fort', '?')}, Ref {p.get('ref', '?')}, "
              f"Will {p.get('will', '?')}, Perception {p.get('perception', '?')}, Search {p.get('search', '?')}")
    srch = [p["search"] for p in pcs if isinstance(p.get("search"), int)]
    t10 = max(srch) + 10 if srch else None
    if t10 is not None:
        print(f"party take-10 search: {t10}")
        for t in d.get("traps") or []:
            if t.get("dc", 0) > t10 and not t.get("reason"):
                warns.append(f"trap {t.get('name', '?')}: DC {t['dc']} above the take-10 search {t10} with no reason")
    report(errs, warns, f"secret-check card: {len(pcs)} PC(s)")


APPROACH_ORDER = {
    "world": ("world", "history", "society", "site", "character", "situation"),
    "history": ("history", "world", "society", "site", "situation", "character"),
    "society": ("society", "history", "site", "world", "character", "situation"),
    "site": ("site", "situation", "character", "society", "history", "world"),
    "character": ("character", "situation", "site", "society", "history", "world"),
    "situation": ("situation", "character", "site", "society", "history", "world"),
}
APPROACH_SKIP = {"world": (), "history": (), "society": ("world",), "site": ("world", "history"),
                 "character": ("world", "history"), "situation": ("world", "history")}
APPROACH_DO = {"world": "shape, climate, peoples on the map", "history": "three eras and the scar each left",
               "society": "who rules, who serves, what they fear", "site": "the place play starts and why it matters",
               "character": "the people the PCs meet first", "situation": "the trouble on the table today"}


def cmd_approach(a):
    """Build order of worldbuilding steps by starting point: top-down from world, or zoom out from the table."""
    order = APPROACH_ORDER[a.start]
    style = "top-down" if a.start in ("world", "history") else "zoom-out"
    print(f"start: {a.start} ({style})")
    for i, s in enumerate(order, 1):
        tag = " (can skip until play needs it)" if s in APPROACH_SKIP[a.start] else ""
        print(f"{i}. {s}: {APPROACH_DO[s]}{tag}")


CLASH_THEMES = {
    "land": ("a sea that froze in one night", "islands that drift with the seasons", "a desert of glass",
             "mountains that walk a mile a century", "a forest with no daylight under it"),
    "sky": ("two suns that never set together", "a moon close enough to climb", "stars that go out one by one",
            "rain that falls upward on holy days"),
    "magic": ("magic that ages the caster", "spells that need a stranger's consent", "magic that is mined like ore",
              "every spell leaves a ghost"),
    "people": ("the dead keep their votes", "every adult serves one year as a soldier", "names are bought and sold",
               "two peoples share one body each"),
    "history": ("an empire fell yesterday", "the gods lost a war", "a plague of forgetting",
                "a sealed century nobody records"),
    "power": ("the guilds outrank the crown", "dragons hold the banks", "priests are elected by lot",
              "the strongest city floats and can leave"),
}


def premise_clash(a):
    import random
    if not 2 <= a.clash <= 3:
        die("--clash takes 2 or 3")
    rng = random.Random(a.seed)
    themes = rng.sample(sorted(CLASH_THEMES), a.clash)
    picks = [(t, rng.choice(CLASH_THEMES[t])) for t in themes]
    for t, h in picks:
        print(f"{t}: {h}")
    print("mix: " + " and ".join(h for _, h in picks) + "; what does each change about the other?")


PANTHEON_REL = ("one pantheon, no rivals", "two pantheons at war", "an old pantheon overthrown by a new one",
                "local gods under one distant high god", "pantheons that trade worshippers like coin")
PANTHEON_THEME = ("a family with a feud", "a court with ranks", "the seasons of the year", "the elements",
                  "the stages of a life", "the trades of a city")
PANTHEON_INVOLVE = ("aloof: never answers", "distant: signs and omens", "watchful: sends servants",
                    "active: walks the world in disguise", "meddlesome: takes sides in every quarrel")
PANTHEON_PORT = ("war", "harvest", "sea", "death", "trade", "secrets", "the hearth", "storms", "the hunt",
                 "craft", "the moon", "oaths", "travel", "healing", "fire", "dreams")
PANTHEON_ALIGN = ("lawful good", "neutral good", "chaotic good", "lawful neutral", "neutral",
                  "chaotic neutral", "lawful evil", "neutral evil", "chaotic evil")
PANTHEON_MYTH = ("the world was a gift stolen from a sleeping giant", "the gods argued and the world is the scar",
                 "the first mortal dreamed the gods", "the world hatched and the shell is the sky",
                 "a god died and the world grew from the body")


def cmd_pantheon(a):
    """Seeded pantheon: relation, theme, involvement, deities as portfolio and alignment, a creation prompt."""
    import random
    if not 1 <= a.deities <= len(PANTHEON_PORT):
        die(f"--deities takes 1 to {len(PANTHEON_PORT)}")
    rng = random.Random(a.seed)
    print(f"relation: {rng.choice(PANTHEON_REL)}")
    print(f"theme: {rng.choice(PANTHEON_THEME)}")
    print(f"involvement: {rng.choice(PANTHEON_INVOLVE)}")
    for i, p in enumerate(rng.sample(PANTHEON_PORT, a.deities), 1):
        print(f"deity {i}: {p}, {rng.choice(PANTHEON_ALIGN)}")
    print(f"creation: {rng.choice(PANTHEON_MYTH)}; who tells it differently?")


SURVEY_FINDS = ("nothing of note", "fresh water", "metal ore", "fuel deposit", "ruins", "dangerous fauna",
                "fertile soil", "unstable ground")
SURVEY_ERR = {"fast": 30, "normal": 10, "careful": 0}


def cmd_survey(a):
    """Seeded survey of a hex: the GM truth, then a player report; faster care risks a wrong reading."""
    import random
    rng = random.Random(f"{a.seed}:{a.hex}")
    truth = rng.choice(SURVEY_FINDS)
    err = SURVEY_ERR[a.care] // max(1, a.repeat)
    rep = truth
    roll = random.Random(f"{a.seed}:{a.hex}:{a.care}:{a.repeat}").randint(1, 100)
    if roll <= err:
        rep = "nothing of note" if truth != "nothing of note" else rng.choice(SURVEY_FINDS[1:])
    kind = "correct" if rep == truth else ("false negative" if rep == "nothing of note" else "false positive")
    print(f"GM file: hex {a.hex} truth: {truth}; d100 {roll} vs error {err}% -> {kind}")
    print(f"player report: hex {a.hex}: {rep} (reported as certain)")


COLONY_SECTORS = ("farming", "industry", "science", "security")
COLONY_UNREST = ((1, "grumbling", "-1 output in one sector"), (2, "slowdown", "-1 output in two sectors"),
                 (3, "strike", "one sector produces nothing"), (4, "riot", "two sectors produce nothing"),
                 (5, "assassination attempt", "a leader is targeted; every sector -1"),
                 (6, "coup", "the colony government falls; no output this month"))
COLONY_EVENTS = ("quiet month", "supply drop arrives", "equipment failure", "storm season", "new births",
                 "native contact", "disease scare", "lucky find")


def colony_output(unrest, i, out):
    if unrest >= 6 or (unrest == 3 and i < 1) or (unrest == 4 and i < 2):
        return 0
    if unrest == 5 or (unrest in (1, 2) and i < unrest):
        return max(0, out - 1)
    return out


def cmd_colony(a):
    """Colony turn FILE {month, food, shelter, goods, sectors:{name: output}, unrest}; or --unrest the ladder."""
    import random
    if a.unrest is not None and not a.turn:
        for lvl, name, eff in COLONY_UNREST:
            print(f"{lvl}. {name}: {eff}" + (" <- now" if lvl == a.unrest else ""))
        return
    if not a.turn:
        die("give --turn FILE or --unrest [LEVEL]")
    d = load_json(a.turn)
    rng = random.Random(a.seed)
    mods = {k: (1 if int(d.get(k, 0)) > 0 else -1) for k in ("food", "shelter", "goods")}
    r = rng.randint(1, 6) + sum(mods.values())
    unrest = max(0, min(6, int(d.get("unrest", 0)) + (1 if r <= 2 else -1 if r >= 6 else 0)))
    print(f"month {d.get('month', 1)}: event: {rng.choice(COLONY_EVENTS)}")
    print(f"politics: d6 + food {mods['food']:+d} shelter {mods['shelter']:+d} goods {mods['goods']:+d}"
          f" = {r}; unrest {unrest}")
    sectors = d.get("sectors") or {s: 1 for s in COLONY_SECTORS}
    for i, (s, w) in enumerate(sectors.items()):
        print(f"{s}: output {colony_output(unrest, i, int(w))}")
    print(f"goods wear: {d.get('goods', 0)} -> {max(0, int(d.get('goods', 0)) - 1)}")
    if unrest:
        _, name, eff = COLONY_UNREST[unrest - 1]
        print(f"unrest: {name} ({eff})")


UPLIFT_ROLES = ("leader", "scout", "medic", "engineer", "speaker")
UPLIFT_SITES = ("river village", "hill fort", "trade camp", "temple ruin", "coastal town", "mine")
UPLIFT_TROUBLE = ("a chief who wants weapons", "a sickness the team brought", "a rival team's bribes",
                  "a prophet who calls them demons", "a feud between clans", "a broken promise from last season")


def cmd_uplift(a):
    """Field teams of five roles at separate sites plus an on-call base team; --tour for high-level PCs."""
    import random
    if not 1 <= a.teams <= len(UPLIFT_SITES):
        die(f"--teams takes 1 to {len(UPLIFT_SITES)}")
    rng = random.Random(a.seed)
    for i, s in enumerate(rng.sample(UPLIFT_SITES, a.teams), 1):
        print(f"team {i} at {s}: {', '.join(UPLIFT_ROLES)}; trouble: {rng.choice(UPLIFT_TROUBLE)}")
    print("base team: on call, reaches any site in a day")
    if a.tour:
        print("tour: the PCs visit each site in turn and settle its trouble in one session apiece")


LOOT_TIERS = (5000, 1000, 250, 50, 10)


def loot_compose(a):
    budget = a.compose
    if a.magic_first:
        prices = [int(x) for x in a.magic_first.split(",")]
        for i, p in enumerate(prices, 1):
            print(f"magic item {i}: {p} gp")
        budget -= sum(prices)
        if budget < 0:
            die(f"magic items cost {sum(prices)} gp, over the {a.compose} gp budget")
    tol = (a.tolerance if a.tolerance is not None else (20 if a.magic_first else 10)) / 100
    few, rest = [], budget
    for t in LOOT_TIERS:
        n, rest = divmod(rest, t)
        if n:
            few.append(f"{n} x {t} gp")
    print(f"budget left: {budget} gp, tolerance {tol:.0%} ({int(budget * (1 - tol))}-{int(budget * (1 + tol))} gp)")
    print("fewest rolls: " + (", ".join(few) or "none") + (f", {rest} gp loose coin" if rest else ""))
    small = [t for t in LOOT_TIERS if t <= max(10, budget // 8)]
    t = small[0] if small else 10
    n, rest = divmod(budget, t)
    print(f"many small rolls: {n} x {t} gp" + (f", {rest} gp loose coin" if rest else ""))


def loot_items(path):
    d = load_json(path)
    return d.get("items", []) if isinstance(d, dict) else d


def loot_lint(a):
    items = loot_items(a.file)
    errs, warns, total, last = [], [], 0, -1
    for it in items:
        n = it.get("name", "?")
        h = int(it.get("hidden", 0))
        if h < last:
            warns.append(f"{n}: hidden {h} after a more hidden entry; order obvious to hidden")
        last = max(last, h)
        if not it.get("read_aloud"):
            errs.append(f"{n}: no read_aloud text")
        if "value" not in it:
            errs.append(f"{n}: no value (GM-only)")
        else:
            total += int(it["value"])
            if str(it["value"]) in str(it.get("read_aloud", "")).split():
                warns.append(f"{n}: read_aloud gives away the value; keep GM fields apart")
        if it.get("magic") and not it.get("identify"):
            warns.append(f"{n}: magic with no identify clue")
    print(f"total: {total} gp over {len(items)} entries")
    report(errs, warns, "hoard")


LOOT_FIT = {"lair": ("soiled and needs cleaning", "displayed as a trophy", "worn by the leader",
                     "wielded by the foes", "given away to an ally", "hidden in bedding", "broken for parts")}


def loot_fit(a):
    import random
    rng = random.Random(a.seed)
    for it in loot_items(a.file):
        st = rng.choice(LOOT_FIT[a.fit])
        line = f"{it.get('name', '?')}: {st}"
        if st.startswith(("given away", "broken")) and "value" in it:
            line += f"; or swap for {it['value']} gp in coin instead of deleting it"
        print(line)


def cmd_loot_router(a):
    if a.compose is not None:
        return loot_compose(a)
    if a.magic_first:
        die("--magic-first needs --compose GP")
    if a.lint or a.fit:
        if not a.file:
            die("give a hoard FILE")
        return loot_lint(a) if a.lint else loot_fit(a)
    if not a.file:
        die("give a loot FILE")
    return cmd_loot(a)


HOOK_OWNER = ("a dead knight's family", "a temple that lent it out", "a thief guild that lost it",
              "a noble who claims it was stolen", "a scholar who has been tracing it", "a ghost that wants it back")
HOOK_TURN = ("someone accuses the PCs of the theft", "a reward is posted for its return",
             "a crest on it opens a door elsewhere", "its rightful heir is a child in danger",
             "a buyer offers far too much for it")


def hooks_from_loot(a):
    import random
    rng = random.Random(a.seed)
    notable = [i for i in loot_items(a.from_loot)
               if i.get("notable") or i.get("magic") or int(i.get("value", 0)) >= a.min_value]
    for it in notable:
        print(f"{it.get('name', '?')}: former owner {rng.choice(HOOK_OWNER)}; {rng.choice(HOOK_TURN)}")
    if not notable:
        print(f"no notable items (notable, magic, or value >= {a.min_value})")


def cmd_hooks_router(a):
    if a.from_loot:
        return hooks_from_loot(a)
    if not a.deck:
        die("give a hook deck FILE or --from-loot FILE")
    return cmd_hooks(a)


def cmd_premise_router(a):
    if a.clash:
        return premise_clash(a)
    if not a.card:
        die("give a premise card or --clash N")
    return cmd_premise(a)


DECK_TIERS = 3
DECK_NAMES = (("location", ("hall", "crypt", "cave", "shrine", "well", "vault")),
              ("occupant", ("rats", "guard", "ghoul", "ogre", "cultists", "nobody")),
              ("treasure", ("coins", "gem", "scroll", "blade", "trap", "nothing")))


def deckcrawl_decks(rng):
    decks = {}
    for kind, names in DECK_NAMES:
        cards = [{"tier": t, "name": f"{n} {t}", "trap": n in ("trap", "ghoul") and t == 3}
                 for t in range(1, DECK_TIERS + 1) for n in names]
        rng.shuffle(cards)
        decks[kind] = cards
    return decks


def deck_draw(deck, tier, match):
    """Match-or-retry: up to two draws for the tier, the third draw is forced."""
    if not deck:
        return None, 0
    if not match:
        return deck.pop(0), 1
    for n in (1, 2):
        c = deck.pop(0)
        if c["tier"] == tier or not deck:
            return c, n
        deck.append(c)
    return deck.pop(0), 3


def cmd_deckcrawl(a):
    """GM-less crawl from location, occupant and treasure decks; --stack plan.json pre-orders them."""
    import random
    if a.stack:
        plan = load_json(a.stack)
        print("stacked decks: reveal order")
        for k, _ in DECK_NAMES:
            cs = [c if isinstance(c, str) else c.get("name", "?") for c in plan.get(k, [])]
            print(f"{k}: " + (", ".join(f"{i}. {c}" for i, c in enumerate(cs, 1)) or "empty"))
        return
    rng = random.Random(a.seed)
    decks = deckcrawl_decks(rng)
    for room in range(1, a.rooms + 1):
        tier = min(DECK_TIERS, 1 + (room - 1) * DECK_TIERS // a.rooms)
        loc, n = deck_draw(decks["location"], tier, True)
        if loc is None:
            break
        marked = room % 3 == 0
        occ, _ = deck_draw(decks["occupant"], tier, marked)
        if marked and occ and occ["name"].startswith("nobody"):
            occ, _ = deck_draw(decks["occupant"], tier, True)
        tre, _ = deck_draw(decks["treasure"], tier, False)
        traps = [c["name"] for c in (occ, tre) if c and c.get("trap")]
        print(f"room {room} door tier {tier}: {loc['name']} (draw {n}{' forced' if n == 3 else ''})"
              + (" [marked]" if marked else "") + f"; {occ['name'] if occ else '-'}; {tre['name'] if tre else '-'}"
              + (f"; TRAP {', '.join(traps)}" if traps else ""))
    print("flight: draw a location matching any exit's tier to escape")


def objective_fallback(a):
    d = load_json(a.file)
    goals = d.get("goals") or ([d["goal"]] if d.get("goal") else [])
    errs, warns = [], []
    if not goals:
        errs.append("no goals")
    elif len(goals) == 1:
        warns.append("single goal: if it is lost the mission fails; add parts so one loss still lets it succeed")
    need = int(d.get("need", len(goals)))
    if len(goals) > 1 and need >= len(goals):
        warns.append(f"need {need} of {len(goals)}: every part is required, so there is still no fallback")
    report(errs, warns, f"{len(goals)} goals, need {need}")


# 0.46.0: Guide to the World of Greyhawk, JG157, World Builder's Guidebook, DM's Option: High-Level Campaigns,
# World Tamer's Handbook, Starfinder 2e GM Core ideas. Lists, offsets and wording are ours.
PACT_KINDS = ["a secret mutual defence pact", "a marriage alliance being arranged", "a trade pact that shuts out a rival",
              "a non-aggression treaty with a hidden expiry", "a joint war plan against a third power",
              "a bribe paid for neutrality", "a shared claim on a border fort", "a pact sealed by exchanged hostages"]
PACT_FACTIONS = ["the river league", "the iron duchy", "the temple of dawn", "the free city council", "the horse clans",
                 "the thieves' syndicate", "the wizard conclave", "the border barons", "the sea princes", "the old crown"]
PACT_SOURCE = ["a drunk courier", "a forged-looking letter", "a herald's slip of the tongue", "a merchant's gossip",
               "a captured spy", "a tavern singer's new verse"]


def rumor_pacts(a):
    import random
    rng = random.Random(a.seed)
    for i in range(1, a.pacts + 1):
        x, y = rng.sample(PACT_FACTIONS, 2)
        truth = "true" if rng.random() < 0.35 else "false or half true"
        print(f"pact rumour {i}: {x} and {y}: {rng.choice(PACT_KINDS)} (heard from {rng.choice(PACT_SOURCE)}; "
              f"unconfirmed; GM: {truth})")
    print("hook: someone pays to confirm or disprove it before the next council")


CAL_RECKONINGS = [("Imperial Reckoning", 0, "the current count, from the crowning of the first emperor"),
                  ("Elder Count", 1430, "the elves' count, from the founding of the first forest court"),
                  ("Migration Years", -511, "a refugee count, from the great crossing; kept in the hill shrines"),
                  ("Temple Cycle", 3, "a priestly count that started three years late after a calendar quarrel")]


def calendar_reckonings(a):
    import random
    rng = random.Random(a.seed)
    print("older reckonings (subtract the offset to get the current count):")
    for n, off, why in CAL_RECKONINGS:
        print(f"  {n}: offset {off:+d}: {why}")
    n, off, _ = rng.choice(CAL_RECKONINGS[1:])
    y = rng.randint(200, 900)
    print(f"clue: an old text dated year {y + off} {n} means year {y} now; a party that skips the conversion "
          "looks in the wrong century")


ADDRESS_LADDER = [("commoner", "goodman / goodwife"), ("guild master", "master"), ("knight", "sir / dame"),
                  ("baron", "my lord / my lady"), ("count", "your lordship"), ("duke", "your grace"),
                  ("monarch", "your majesty")]


def talk_address(a):
    print("forms of address, low to high:")
    for i, (r, f) in enumerate(ADDRESS_LADDER):
        print(f"  {i}. {r}: {f}")
    print("one step too low: -1 rapport; two or more: -2 and the listener's standing is insulted (a grudge)")
    print("one step too high: reads as flattery, no gain; two or more: suspicion (-1, they ask what you want)")


CITY_FESTIVALS = ["harvest fair: prices down, pickpockets up", "saint's procession: streets closed, a relic on show",
                  "masked night: anyone can be anyone, guards stretched", "founding day: the mayor speaks, rivals heckle",
                  "river blessing: boats race, bets settled with knives", "lantern vigil: curfew lifted, the dead remembered"]
YEARLY_EVENTS = ["a hard winter: food prices double until spring", "a plague in the next province: gates watched",
                 "a succession quarrel: two heirs court the nobles", "a bumper harvest: grain floods the markets",
                 "a border war flares: levies called up", "a comet seen: prophets in every square",
                 "a great fire in a rival city: refugees arrive", "a new trade road opens: strangers and coin"]


def citychange_extra(a):
    import random
    rng = random.Random(a.seed)
    if a.festival:
        print(f"festival card: {rng.choice(CITY_FESTIVALS)}")
    if a.yearly:
        print(f"yearly event: {rng.choice(YEARLY_EVENTS)} (shuffle the deck back each new year)")


TITHE_ROUTES = ["the mountain pass (3 days, rockfall)", "the river road (2 days, toll bridge)",
                "the forest track (4 days, outlaws)", "the coast road (3 days, smugglers)"]
TITHE_CARGO = ["grain and wool", "silver plate", "sealed coin chests", "relics and candles", "wine and salt pork"]
TITHE_THREAT = ["bandits who know the date", "a lord who claims the tithe is his", "a monster on the route",
                "a guard bribed to vanish at night", "a rival temple's agents", "foul weather and a broken axle"]


def upkeep_tithe(a):
    import random
    rng = random.Random(a.seed)
    v = rng.choice([200, 500, 1000, 2500])
    print(f"tithe convoy escort job: route {rng.choice(TITHE_ROUTES)}; cargo {rng.choice(TITHE_CARGO)} worth {v} gp; "
          f"threat {rng.choice(TITHE_THREAT)}; pay {v // 10} gp")


ITEM_LOOKS = ["a tarnished ring with a moving eye", "a bone flute that is warm", "a glass dagger with smoke inside",
              "a book bound in scaled leather", "a plain iron key that hums", "a cloak that never gets wet"]
ITEM_LIMITS = ["3 charges left, no way to recharge known", "cracked: breaks on a natural 1",
               "works only at night", "the user forgets a recent memory each use", "draws spirits when used",
               "half strength until its old owner's name is spoken"]
ITEM_HINTS = ["it points north when a door is near", "it glows near one creature type", "a word is engraved, worn away",
              "an old ballad describes it", "animals avoid it", "it chills near lies"]


def item_look(a):
    import random
    rng = random.Random(a.seed)
    print(f"look: {rng.choice(ITEM_LOOKS)}\nlimit: {rng.choice(ITEM_LIMITS)}\nhint: {rng.choice(ITEM_HINTS)}")


LORE_SEEDS = {"saga": ["recover a hero's lost blade from the barrow where she fell",
                       "hold the old bridge as the first king did, against a new horde",
                       "find the ruined city a famous explorer mapped and never returned from",
                       "settle a feud two clans trace back to a broken oath"],
              "myth": ["a god's tear fell to earth; three faiths want it",
                       "the sun rose late: a bargain with the dark is coming due",
                       "a sleeping titan's dream leaks into a valley",
                       "a forgotten god asks the party to be its first priests"]}


def lore_seeds(a):
    import random
    rng = random.Random(a.seed)
    stakes = "mortal deeds and real places" if a.seeds == "saga" else "gods and cosmic stakes"
    print(f"{a.seeds} seed ({stakes}): {rng.choice(LORE_SEEDS[a.seeds])}")


BRIEFING_WRONG = ["the 'empty' world is inhabited, and they were here first",
                  "the ally who should meet you is now hostile", "the map is decades out of date",
                  "the target is already gone; someone else took it", "the threat is far bigger than reported",
                  "the client lied about who owns the site"]


def twist_briefing(a):
    import random
    rng = random.Random(a.seed)
    print(f"briefing twist: {rng.choice(BRIEFING_WRONG)}; plant one clue before it lands, and give a way to recover")


# 0.46.0: Cityscape (3.5e) ideas; axes, numbers and wording ours.
LAW_LEVELS = [("none", "anything goes; nobody asks"), ("lax", "only open threats draw notice"),
              ("moderate", "a permit or a quiet word keeps you clear"), ("strict", "licence checked at gates; fines"),
              ("harsh", "caught means jail and confiscation")]


def settlement_law(a):
    """Five 0-4 axes (higher = fairer): power spread, code age, enforcement, honest share, standing ignored."""
    axes = {"power": a.power, "code": a.code_age, "enforce": a.enforce, "honest": a.honest, "blind": a.blind}
    for k, v in axes.items():
        if not 0 <= v <= 4:
            die(f"--{k} wants 0-4")
    fair = sum(axes.values()) * 5  # 0-100
    chance = 30 + fair * 6 // 10
    print(f"fairness {fair}/100 ({', '.join(f'{k} {v}' for k, v in axes.items())})")
    print(f"unattended case goes to the deserving party: {chance}%")
    if a.blind < 3:
        print(f"high-standing party: +{(3 - a.blind) * 10}% where standing sways the court")
    lvl = min(4, max(0, (a.enforce + (fair >= 50)) * 4 // 5))
    for what, off in (("weapon carry", 0), ("spell use", 1)):
        n, m = LAW_LEVELS[min(4, lvl + off)]
        print(f"{what}: {n}: {m}")
    if a.outlawry:
        print("writ of outlawry: the watch will not protect the outlaw; bounty hunters may keep the outlaw's goods")


def cmd_riot(a):
    import random
    rng = random.Random(a.seed)
    n = a.mobs or (rng.randint(5, 8) if a.citywide else rng.randint(2, 4))
    dc = 25 if a.boiling else 15
    print(f"riot: {n} mobs; calm-down DC {dc} ({'already rioting' if a.boiling else 'before it boils over'}); "
          "success disperses one mob, +1 per 10 over the DC")
    if a.roll is not None:
        gone = 0 if a.roll < dc else 1 + (a.roll - dc) // 10
        print(f"roll {a.roll}: {min(gone, n)} mob(s) dispersed, {max(0, n - gone)} left")
    if rng.random() < 0.3:
        print("counter-demonstration: a rival crowd arrives; next round the clash adds one mob")
    print(f"property damage: {n * rng.randint(50, 200)} gp a round; guard response in {rng.randint(2, 6)} rounds")


SPREE_CAUSES = {"jailed boss": (False, "a deal: lighter cell, messages out", "the boss's rivals call it betrayal"),
                "dead leader": (True, "back an heir quickly", "the heir owes the party, and others notice"),
                "new tariff": (True, "a smuggler's amnesty", "lost tax; the council resents it"),
                "poverty resentment": (False, "bread and work for a season", "costly, and it ends"),
                "leaderless gang": (True, "let one lieutenant take over", "a new, stronger boss")}


def cmd_spree(a):
    import random
    rng = random.Random(a.seed)
    cause = a.cause or rng.choice(list(SPREE_CAUSES))
    fix, patch, cost = SPREE_CAUSES[cause]
    print(f"crime spree, root cause: {cause}; {'can be truly fixed' if fix else 'can only be patched'}")
    print(f"patch: {patch}; cost: {cost}")
    print("questions: who gains from the chaos? who would replace the cause? what does the watch already know?")


TACTIC_ROLES = ("brute", "shock attacker", "sniper", "skirmisher", "artillery caster", "support caster",
                "parley-first", "avoider")
SOCIAL_SKILLS = ("deception", "intimidation", "persuasion")
BOOK_RULE = "book rule, unverified"


def tactic_role(f):
    """Role from the highest attack stat and Dex against Con (5e scores)."""
    sc = {k: int(f.get(k, 10)) for k in ABILITIES}
    skills = {k.lower() for k in f.get("skills", {})}
    if max(sc["str"], sc["dex"], sc["con"]) <= 10:
        return "avoider"
    off = max(("str", "dex", "int", "wis", "cha"), key=lambda k: sc[k])  # ties keep the earlier, physical stat
    if off in ("int", "wis", "cha"):
        if off == "cha" and skills & set(SOCIAL_SKILLS):
            return "parley-first"
        return "artillery caster" if sc["dex"] > sc["con"] else "support caster"
    if off == "str":
        return "shock attacker" if sc["dex"] > sc["con"] else "brute"
    if sc["con"] >= 14 and sc["con"] >= sc["str"]:
        return "skirmisher"
    return "sniper" if f.get("ranged") else "shock attacker"


def int_band(v):
    if v <= 7: return "instinct: one fixed routine"
    if v <= 11: return "adapts a little when losing"
    if v <= 13: return "plans and coordinates with allies"
    if v <= 18: return "plans and targets the party's weak spots"
    return "plans and finds even hidden weak spots"


def wis_band(v):
    if v <= 7: return "first foe it meets; flees too late"
    if v <= 11: return "nearest or first seen"
    if v <= 13: return "picks its target; may parley when outmatched"
    return "fights only sure or forced fights; bargains, bullies or bluffs"


def tactic_card(f):
    flags = {x.lower() for x in f.get("flags", [])}
    skills = {k.lower() for k in f.get("skills", {})}
    role = tactic_role(f)
    hp, ac = int(f.get("hp", 0)), int(f.get("ac", 10))
    speed = f.get("speed", {"walk": 30})
    if isinstance(speed, int):
        speed = {"walk": speed}
    walk = int(speed.get("walk", 0))
    if {"perception", "stealth"} <= skills:
        opening = "ambush from cover at its best range"
    elif "bonus_hide" in flags:
        opening = "hit and run: strike, then Hide as a bonus action"
    elif "pack" in flags:
        opening = "close in numbers and flank"
    elif role in ("sniper", "artillery caster"):
        opening = "open from range, keep distance"
    elif role == "parley-first":
        opening = "talk first; fight only if talk fails"
    elif role == "avoider":
        opening = "avoid the fight unless it has an edge"
    else:
        opening = "close and attack"
    if flags & {"fanatic", "mindless"}:
        retreat, at = "never", None
    else:
        aggressive = "aggressive" in flags or ("cautious" not in flags and role in ("brute", "shock attacker"))
        lost = 0.6 if aggressive else 0.3
        at = round(hp * (1 - lost))
        retreat = f"at {at} HP or less ({int(lost * 100)}% lost, {'aggressive' if aggressive else 'cautious'})"
        if role == "shock attacker":
            retreat += "; or after 3 rounds without dropping anyone"
    alt = sorted((k for k in speed if k != "walk" and int(speed[k]) > 0), key=lambda k: -int(speed[k]))
    if retreat == "never":
        style = "none: fights to the end"
    elif walk > 30:
        style = "Dash"
    elif ac > 15:
        style = "Dodge while backing off"
    elif alt:
        style = f"leave by {alt[0]} where pursuers cannot follow"
    else:
        style = "Disengage"
    warns = []
    typed = (f.get("role") or "").strip().lower()
    if typed and typed != role:
        warns.append(f"typed role {typed} but the scores read as {role}")
    if not hp:
        warns.append("no hp: retreat point cannot be set")
    return {"name": f.get("name", "foe"), "role": role, "tactics": int_band(int(f.get("int", 10))),
            "targets": wis_band(int(f.get("wis", 10))), "opening": opening, "retreat": retreat,
            "retreat_hp": at, "retreat_style": style, "warnings": warns}


def cmd_tactics(a):
    d = load_json(a.file)
    foes = d.get("foes") if isinstance(d, dict) else d
    if not isinstance(foes, list) or not foes:
        die("tactics: give a list of foes, or an object with a foes list")
    cards = [tactic_card(f) for f in foes]
    if a.json:
        print(json.dumps({"system": "5e", "thresholds": BOOK_RULE, "foes": cards}, indent=2))
    else:
        print(f"5e stat blocks only. Bands and HP bars: {BOOK_RULE}.")
        for c in cards:
            print()
            print(f"{c['name']}: {c['role']}")
            for k in ("tactics", "targets", "opening", "retreat", "retreat_style"):
                print(f"  {k.replace('_', ' ')}: {c[k]}")
            for w in c["warnings"]:
                print(f"  warn: {w}")
    sys.exit(1 if any(c["warnings"] for c in cards) else 0)


def main(argv=None):
    p = argparse.ArgumentParser(prog="tt.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name, fn in (("encounter", cmd_encounter), ("budget", cmd_budget)):
        s = sub.add_parser(name)
        s.add_argument("--system", choices=["pf2e", "sf2e", "5e"], required=name == "budget")
        s.add_argument("--party", type=int, default=4)
        s.add_argument("--level", type=int, required=name == "budget")
        if name == "encounter":
            s.add_argument("--foe", action="append", help="creature level (pf2e/sf2e) or CR (5e); repeat per foe")
            s.add_argument("--card", help="encounters JSON: type, function, point per encounter (no XP math)")
            s.add_argument("--mission", help="what the party must do: kill, rescue, hold, escape, steal, ritual...")
            s.add_argument("--clock", type=int, help="rounds before the mission fails")
            s.add_argument("--healers", type=int, default=0, help="foes that heal or grant temp HP")
            s.add_argument("--hazard", action="append", help="hazard level or CR; identical repeats count barely more than one")
            s.add_argument("--hearts", type=int, action="append", help="foe HP, repeat per foe; counted in 10-HP heart blocks")
            s.add_argument("--rounds", type=int, default=3, help="with --hearts: rounds the fight should last")
            s.add_argument("--wave", action="append", help="reinforcements ROUND:COUNTxFOE[:removed_by]")
            s.add_argument("--pool", type=int, help="total defenders the waves can draw from")
            s.add_argument("--prep", action="append", help="a prep step the party finished; removes waves naming it")
            s.add_argument("--morale", help="when the foes retreat, e.g. half or 3")
            s.add_argument("--smart", action="store_true", help="the foes are intelligent")
            s.add_argument("--escape", help="the foes' way out")
            s.add_argument("--count-foe", action="append", help="DICExLEVEL: a dice-range count of one foe, e.g. 2d4x1")
            s.add_argument("--throng", action="append", help="COUNTxFOE: COUNT weak foes fought as one crowd of level or CR FOE")
            s.add_argument("--solo", action="store_true", help="one foe against the party; wants --tactics, --fallback, --terrain")
            s.add_argument("--tactics"); s.add_argument("--fallback"); s.add_argument("--terrain")
            s.add_argument("--spike", type=int, action="append", help="one foe's max burst damage in a turn; repeat per foe")
            s.add_argument("--pc-hp", type=pc_hp_arg, help="PC full HP, one number or a,b,c (the lowest counts), for --spike and --boss-dpr")
            s.add_argument("--boss-dpr", type=int, help="the boss's damage a round if every attack hits")
            s.add_argument("--exit", help="the party's way out of a fight above the top band")
            s.add_argument("--protect", help="OBJ:COUNT:HP objects the party must protect")
            s.add_argument("--attackers", help="N:DMG for --protect: N attackers, fixed DMG each a round")
            s.add_argument("--waves", action="store_true", help="sum the fight and its --wave entries as one no-rest day")
            s.add_argument("--buff-source", help="an object granting every foe advantage; prints the band with and without it")
            s.add_argument("--scale", help="SIZE:ADD,... foes of the first --foe added per party size, e.g. 3:0,6:1,8:2")
            s.add_argument("--trigger", choices=["bloodied"], help="each --wave enters on this, not on its round")
            s.add_argument("--hazard-type", action="append", help="a hazard's damage type, e.g. fire; checked against --immune")
            s.add_argument("--immune", action="append", help="a damage type the boss is immune to; repeat")
            s.add_argument("--retreat", action="append", help="FOE:SHARE a foe leaves at this HP share; repeat")
            s.add_argument("--ally-at", action="append", help="ROUND:NAME an ally joins at this round")
            s.add_argument("--ally-if", help="the flag that earns --ally-at, e.g. rescued-smith")
            s.add_argument("--cascade", help="cascade JSON {master: {context: [{roll, to}]}, categories: {name: {terrain: [..]|'-'}}}")
            s.add_argument("--context", choices=list(CASCADE_EVERY), help="--cascade: master table and check interval")
            s.add_argument("--phase", help="terrain the field becomes on the boss's first action; ends at her death")
            s.add_argument("--summons", help="--phase: summons removed when the boss dies, a,b")
            s.add_argument("--seed", type=int)
        else:
            s.add_argument("--threat", default="moderate")
        s.add_argument("--json", action="store_true")
        s.set_defaults(fn=fn)
    t = sub.add_parser("tracker", help="initiative and HP tracker")
    t.add_argument("action", choices=["init", "add", "hit", "heal", "next", "late", "cond", "effect", "clock", "poison", "curse", "rest", "countdown", "show"])
    t.add_argument("--stack", type=int, help="curse: dose steps (default 3, or the number of step labels)")
    t.add_argument("--clear-flag", help="curse: the flag that clears it, e.g. blessed")
    t.add_argument("--upkeep", help="curse: a save every interval, e.g. 24h; a failure voids that rest")
    t.add_argument("--failed", action="store_true", help="rest: the upkeep save failed")
    t.add_argument("--owner", help="countdown: the combatant whose turn turns the die down")
    t.add_argument("--save-each", action="store_true", help="poison: a save every round, not only at a stage change")
    t.add_argument("--dc", type=int, help="poison: save DC shown with each save")
    t.add_argument("--potency", choices=["up", "down"], help="poison: a stronger or weaker dose, DC +/-2 and one die step")
    t.add_argument("--damage", help="poison: damage dice per stage (NdX); potency steps the die")
    t.add_argument("--shelf-life", type=float, help="poison: days a dose keeps")
    t.add_argument("--age", type=float, help="poison: days since the dose was made")
    t.add_argument("--unit", choices=["turn", "round"], default="round", help="clock: ticks on each next or at the round wrap")
    t.add_argument("--fail", action="store_true", help="clock tick: a failure ticks one extra")
    t.add_argument("--timer", type=int, help="init: seconds per player turn; 'late' delays whoever runs out")
    t.add_argument("args", nargs="*")
    t.add_argument("--file", default=str(Path(os.environ.get("TABLEWRIGHT_HOME") or Path.home() / ".tablewright") / "tracker.json"))
    t.add_argument("--remove", action="store_true")
    t.add_argument("--public", action="store_true", help="players' board: damage taken, no HP")
    t.set_defaults(fn=cmd_tracker)
    s = sub.add_parser("sheet", help="character JSON to markdown sheet")
    s.add_argument("character"); s.add_argument("--out"); s.set_defaults(fn=cmd_sheet)
    s = sub.add_parser("check", help="check a character JSON")
    s.add_argument("character", nargs="?")
    s.add_argument("--lint", action="store_true", help="the file is check cards: 2+ stacked mods warn, fail tag needed")
    s.add_argument("--uncertain", action="store_true", help="hidden GM roll: full, partial or false result")
    s.add_argument("--dc", type=int); s.add_argument("--bonus", type=int, default=0); s.add_argument("--seed", type=int)
    s.add_argument("--haste", action="store_true", help="half the time, DC +4 (ours): odds against normal")
    s.add_argument("--caution", action="store_true", help="double the time, DC -4 (ours): odds against normal")
    s.add_argument("--time", type=float, default=10, help="--haste/--caution: normal minutes")
    s.add_argument("--open-choices", action="store_true", help="warn on fields left 'decide later' or TBD")
    s.set_defaults(fn=cmd_check)
    s = sub.add_parser("prep", help="check a session prep card")
    s.add_argument("card"); s.add_argument("--leads", type=int, default=3)
    s.add_argument("--hours", type=float, help="session length; warns on more fights than fit (1 an hour, a 4e-grid number)")
    s.add_argument("--learning", action="store_true", help="new players: 0.75 fights an hour")
    s.add_argument("--first", action="store_true", help="first session: needs ## Prologue, ## Intros and bond: lines")
    s.add_argument("--weak", help="fields you tend to skip (description,dialog,weather,time,tactics,rules,names)")
    s.add_argument("--strong", help="fields you overwrite; warns past 40 words")
    s.add_argument("--review", action="store_true", help="proofreader, director and playtester passes over ## Scenes")
    s.add_argument("--short", action="store_true", help="with --review: print the drop order")
    s.add_argument("--party", action="append", help="with --review: a character JSON to check for bypass powers")
    s.add_argument("--secret", action="store_true", help="card is JSON {pcs [{ac, fort, ref, will, perception, search}], traps}")
    s.add_argument("--rotation", action="store_true", help="warn on two fights of one type: in a row and more than 4")
    s.add_argument("--purpose", action="store_true", help="every fight needs purpose: (show-villain, warning, ...)")
    s.add_argument("--end", help="HH:MM the session ends; prints when the climax must start")
    s.add_argument("--climax-min", type=int, default=45, help="minutes the final scene needs")
    s.add_argument("--cues", type=int, nargs="?", const=3, help="leads with a cue: line needed (default 3)")
    s.add_argument("--players", help="players JSON [{name, wants, engagement}]; scenes carry serves: and lead:")
    s.add_argument("--finale", action="store_true", help="## Finale beats: every conflict: tag paid, a duel per PC")
    s.add_argument("--pcs", help="--finale: PC names a,b (else ## PCs)")
    s.set_defaults(fn=cmd_prep)
    s = sub.add_parser("combat-log", help="turn times of a real fight from a CSV log")
    s.add_argument("log"); s.add_argument("--budget", type=float, default=90); s.add_argument("--gm", default="GM")
    s.set_defaults(fn=cmd_combatlog)
    s = sub.add_parser("threads", help="open and paid story promises")
    s.add_argument("card"); s.add_argument("--finale", action="store_true")
    s.add_argument("--session", type=int, help="the current session number (default: the latest opened)")
    s.add_argument("--stale", type=int, default=3, help="flag open threads older than this many sessions")
    s.add_argument("--spotlight", action="store_true", help="every PC owns a thread, none over 40%%, conflicts name a foe")
    s.add_argument("--pcs", help="--spotlight: PC names a,b (else ## PCs)")
    s.set_defaults(fn=cmd_threads)
    s = sub.add_parser("session-log", help="print a session log template that feeds the next prep card")
    s.add_argument("--session", type=int, default=1)
    s.add_argument("--roster", help="numbered characters, Name:bonus,Name:bonus")
    s.add_argument("--sheet", action="store_true", help="marching grid, lights, foes, treasure, unusual events")
    s.add_argument("--width", type=int, default=2, help="--sheet: corridor width"); s.set_defaults(fn=cmd_sessionlog)
    s = sub.add_parser("npcs", help="check three-line NPC cards")
    s.add_argument("card", nargs="?")
    s.add_argument("--whereabouts", choices=list(WHEREABOUTS), help="where a key NPC is at this time of day")
    s.add_argument("--cast", action="store_true", help="dungeon cast roles (--roll N mixes); with a card {cast} lint it")
    s.add_argument("--roll", type=int); s.add_argument("--seed", type=int); s.add_argument("--but", action="store_true", help="warn on NPCs with no contradiction")
    s.add_argument("--agenda", action="store_true", help="warn on NPCs without 2+ goals: and a tell:")
    s.add_argument("--recurring", action="store_true", help="recurring NPCs: reacts, danger, questions, survival, unique names")
    s.add_argument("--pcs", help="--recurring: a,b PC names each recurring NPC reacts: to")
    s.add_argument("--roles", action="store_true", help="role: patron|ally|...|wild card with activates:, hinderer tell")
    s.set_defaults(fn=cmd_npcs)
    s = sub.add_parser("world", help="check a setting card's traits")
    s.add_argument("card")
    s.add_argument("--magic", action="store_true", help="## Magic: abundance, cost, finite and controller, 1-3 levers")
    s.set_defaults(fn=cmd_world)
    s = sub.add_parser("fiveroom", help="check an adventure plan against the five-role arc")
    s.add_argument("plan"); s.set_defaults(fn=cmd_fiveroom)
    s = sub.add_parser("table", help="check a random encounter table CSV")
    s.add_argument("table", help="CSV, or 'combine' then 2 to 4 CSVs")
    s.add_argument("tables", nargs="*")
    s.add_argument("--max-fight", type=float, default=0.35)
    s.add_argument("--die", type=int, help="faces of the die the table is rolled on")
    s.add_argument("--seed", type=int); s.add_argument("--count", type=int, default=6)
    s.add_argument("--dice", help="table check: the dice rolled on it, e.g. 2d10 or d100")
    s.add_argument("--filter", action="append", help="combine: keep rows where column key=value (blank or any always match)")
    s.add_argument("--band", action="store_true", help="CSV power,severity: mishaps must not get milder as power rises")
    s.add_argument("--columns", action="store_true", help="roll: each column on its own roll")
    s.set_defaults(fn=cmd_table)
    s = sub.add_parser("mystery", help="check a mystery's clues and suspects")
    s.add_argument("file"); s.add_argument("--every-suspect", action="store_true",
                                           help="each suspect needs could_have and a clue pointing at them")
    s.add_argument("--payload", action="store_true",
                   help="clue payload tags and difficulty; backstory facts need a clue; fake clues need planted_by and why")
    s.set_defaults(fn=cmd_mystery)
    s = sub.add_parser("safety", help="check a table safety plan")
    s.add_argument("file"); s.add_argument("--party", help="party.json; every PC's player must confirm")
    s.set_defaults(fn=cmd_safety)
    s = sub.add_parser("item", help="check magic items pair each boon with a drawback")
    s.add_argument("items", nargs="?"); s.set_defaults(fn=cmd_item)
    s.add_argument("--look", action="store_true", help="roll an unknown item's look, limit and use hint")
    s.add_argument("--seed", type=int)
    s = sub.add_parser("villain", help="check villain cards")
    s.add_argument("card"); s.add_argument("--escapes", action="store_true", help="warn when an escape method repeats")
    s.add_argument("--clues", help="clues JSON [{points_to, reveals}]: counts clues pointing at each villain")
    s.add_argument("--scheme", action="store_true", help="motive, side_goal, 3+ step: with interrupt:, if_wins:, 2+ stop:")
    s.add_argument("--org", action="store_true", help="organisation cards: delivers, resources, structure, edge, change, conformity, 3+ audience")
    s.add_argument("--interview", action="store_true", help="occupation, success, if_fails, obstacle, trust, leisure, home, twist, excess")
    s.add_argument("--proxies", action="store_true", help="proxy: or remote:, target:, diversion:, edge:")
    s.add_argument("--key", action="store_true", help="key: the tool that beats the weakness, kept: outside the lair")
    s.set_defaults(fn=cmd_villain)
    s = sub.add_parser("twist", help="check a set of planned twists")
    s.add_argument("--briefing", action="store_true", help="the mission briefing is wrong")
    s.add_argument("--seed", type=int)
    s.add_argument("twists", nargs="?"); s.add_argument("--prophecy", action="store_true", help="the file is prophecies: if/when, goal, symbols")
    s.set_defaults(fn=cmd_twist)
    s = sub.add_parser("campaign", help="check a campaign plan")
    s.add_argument("plan"); s.add_argument("--signs", type=int, default=3, help="foreshadowing signs wanted per climax")
    s.add_argument("--pacing", action="store_true", help="sessions: advances, a stake raise, side share, hooks, warnings")
    s.add_argument("--epic", action="store_true", help="epic PCs: borrowed identity, observer or controller jobs, goals, judge")
    s.set_defaults(fn=cmd_campaign)
    s = sub.add_parser("hooks", help="check a city hook deck")
    s.add_argument("deck", nargs="?"); s.add_argument("--from-loot", help="hoard JSON: provenance prompts per notable item")
    s.add_argument("--min-value", type=int, default=100, help="--from-loot: items worth this much are notable")
    s.add_argument("--seed", type=int); s.set_defaults(fn=cmd_hooks_router)
    s = sub.add_parser("tavern", help="check a tavern or inn card")
    s.add_argument("card"); s.set_defaults(fn=cmd_tavern)
    s = sub.add_parser("venues", help="taverns, restaurants and inns for a population")
    s.add_argument("--population", type=int)
    s.add_argument("--den", action="store_true", help="a gambling den night: crowd, payout cap, games, floor")
    s.add_argument("--cap", type=int, default=500, help="--den: most the house pays out a night")
    s.add_argument("--seed", type=int)
    for k in ("taverns", "restaurants", "inns"):
        s.add_argument("--" + k, type=int)
    s.add_argument("--anomaly", help="the story reason for an odd count")
    s.set_defaults(fn=cmd_venues)
    s = sub.add_parser("party", help="check PC ties, plot ties and plan B for reveals")
    s.add_argument("file"); s.add_argument("--roles", help="comma list of roles the party needs (else the file's roles)")
    s.add_argument("--check-stakes", action="store_true", help="each PC: goal, stake, blocker and 2+ threads")
    s.set_defaults(fn=cmd_party)
    s = sub.add_parser("strength", help="average party level and party strength against the target")
    s.add_argument("levels", type=int, nargs="+"); s.add_argument("--target-level", type=int, required=True)
    s.add_argument("--target-size", type=int, default=5); s.set_defaults(fn=cmd_strength)
    s = sub.add_parser("loot", help="split gold and award permanent items")
    s.add_argument("file", nargs="?"); s.add_argument("--seed", type=int)
    s.add_argument("--compose", type=int, help="split a GP hoard budget into value-tier bundles")
    s.add_argument("--magic-first", help="--compose: magic item prices a,b priced first, coin fills the rest")
    s.add_argument("--tolerance", type=int, help="--compose: percent band (10, or 20 with magic)")
    s.add_argument("--lint", action="store_true", help="hoard FILE: read_aloud, GM value, identify clue, order")
    s.add_argument("--fit", choices=sorted(LOOT_FIT), help="hoard FILE: a state or placement per item")
    s.set_defaults(fn=cmd_loot_router)
    s = sub.add_parser("reaction", help="roll an improvised NPC's first reaction")
    s.add_argument("--mod", type=int, action="append")
    s.add_argument("--approach", choices=["friendly", "neutral", "hostile"], default="neutral")
    s.add_argument("--rank-gap", type=int, help="PC rank minus NPC rank")
    s.add_argument("--asked", type=int, help="times the party already asked this NPC for this")
    s.add_argument("--best-case", choices=REACTION_ORDER, help="this NPC never reacts better than this")
    s.add_argument("--worst-case", choices=REACTION_ORDER, help="this NPC never reacts worse than this")
    s.add_argument("--roll", type=int); s.add_argument("--seed", type=int); s.set_defaults(fn=cmd_reaction)
    s = sub.add_parser("heat", help="faction standing and heat ledger")
    s.add_argument("action", choices=["show", "crime", "standing", "cool", "told"]); s.add_argument("faction", nargs="?")
    s.add_argument("--told-by", help="who told the law (with crime or told)")
    s.add_argument("--law-threshold", type=int, default=5, help="warn when heat reaches this and the law was never told (0 off)")
    s.add_argument("--file", default=str(Path(os.environ.get("TABLEWRIGHT_HOME") or Path.home() / ".tablewright") / "heat.json"))
    s.add_argument("--witnesses", type=int, default=0); s.add_argument("--by", type=int, default=1); s.add_argument("--why")
    s.set_defaults(fn=cmd_heat)
    s = sub.add_parser("premise", help="check an adventure premise card")
    s.add_argument("card", nargs="?"); s.add_argument("--clash", type=int, help="roll 2 or 3 world hooks from different themes")
    s.add_argument("--seed", type=int); s.set_defaults(fn=cmd_premise_router)
    s = sub.add_parser("approach", help="worldbuilding build order for a starting point")
    s.add_argument("--start", choices=sorted(APPROACH_ORDER), required=True); s.set_defaults(fn=cmd_approach)
    s = sub.add_parser("pantheon", help="seeded pantheon: relation, theme, involvement, deities, creation prompt")
    s.add_argument("--seed", type=int); s.add_argument("--deities", type=int, default=6); s.set_defaults(fn=cmd_pantheon)
    s = sub.add_parser("survey", help="seeded hex survey: GM truth and a player report that may be wrong")
    s.add_argument("--hex", required=True); s.add_argument("--care", choices=sorted(SURVEY_ERR), default="normal")
    s.add_argument("--repeat", type=int, default=1, help="surveys of the hex so far; repeats cut the error")
    s.add_argument("--seed", type=int); s.set_defaults(fn=cmd_survey)
    s = sub.add_parser("colony", help="monthly colony turn by sectors, or the unrest ladder")
    s.add_argument("--turn", help="colony JSON"); s.add_argument("--unrest", type=int, nargs="?", const=0)
    s.add_argument("--seed", type=int); s.set_defaults(fn=cmd_colony)
    s = sub.add_parser("uplift", help="field teams at separate sites plus a base team")
    s.add_argument("--teams", type=int, required=True); s.add_argument("--tour", action="store_true")
    s.add_argument("--seed", type=int); s.set_defaults(fn=cmd_uplift)
    s = sub.add_parser("deckcrawl", help="GM-less crawl from location, occupant and treasure decks")
    s.add_argument("--seed", type=int); s.add_argument("--rooms", type=int, default=6)
    s.add_argument("--stack", help="plan JSON {location, occupant, treasure}: pre-ordered decks"); s.set_defaults(fn=cmd_deckcrawl)
    s = sub.add_parser("wander", help="random-encounter clock and resolution steps")
    s.add_argument("--every", type=float, default=60, help="minutes between checks")
    s.add_argument("--chance", type=int, default=6, help="1 in N per check")
    s.add_argument("--hours", type=float, default=4); s.add_argument("--budget", type=float, default=2)
    s.add_argument("--feet", type=int, default=10, help="distance is 2d6 times this")
    s.add_argument("--surprise", type=int, default=3, help="each side is surprised on 1 in N")
    s.add_argument("--placed", action="append", help="area with a placed population")
    s.add_argument("--from-rooms", help="rooms JSON: foes with patrol: true become the table, out of their rooms")
    s.add_argument("--split", help="N/N/N/N faces of one die: nothing, encounter, event, discovery")
    s.add_argument("--night-chance", type=int, help="1 in N per check during the night hours")
    s.add_argument("--night-hours", type=float, default=8, help="the last H hours of --hours are night")
    s.add_argument("--bump", type=int, default=0, help="after an encounter the next check's N drops by this (noise)")
    s.add_argument("--table", help="table JSON [{name, combat, weight}]: warn on a non-combat share under 30%%")
    s.add_argument("--risk", choices=list(WANDER_RISK), help="distance from authority: adds to each group's count")
    s.add_argument("--per-hex", action="store_true", help="one check per hex entered, odds by --status")
    s.add_argument("--status", choices=list(WANDER_STATUS)); s.add_argument("--hexes", type=int, default=1)
    s.add_argument("--city-miles", type=float); s.add_argument("--town-miles", type=float)
    s.add_argument("--mixed", help="--per-hex: terrains in a mixed hex, a,b")
    s.add_argument("--build", metavar="dX+dY", help="bell table from two different dice summed")
    s.add_argument("--run", action="store_true"); s.add_argument("--seed", type=int); s.set_defaults(fn=cmd_wander)
    s = sub.add_parser("battle", help="a mass battle as three representative fights")
    s.add_argument("plan"); s.add_argument("--results", help="outcome of each fight in order: won,lost,drawn")
    s.add_argument("--resolve", action="store_true", help="plan is two sides of units: resolve without a map")
    s.add_argument("--strength", action="store_true", help="plan is two sides of units: compare army strength")
    s.add_argument("--rounds", type=int, default=20); s.add_argument("--seed", type=int)
    s.add_argument("--caster", action="store_true", help="plan has caster {area_spells, per_spell}: is the enemy big enough")
    s.add_argument("--absorb", type=int, default=CASTER_ABSORB, help="--caster: times the area output the enemy should hold")
    s.set_defaults(fn=cmd_battle)
    s = sub.add_parser("review", help="merge highlights and weak points from session logs per player")
    s.add_argument("logs", nargs="+"); s.set_defaults(fn=cmd_review)
    s = sub.add_parser("houserules", help="check a house rules list")
    s.add_argument("file"); s.set_defaults(fn=cmd_houserules)
    s = sub.add_parser("challenge", help="check a skill challenge or long task card")
    s.add_argument("card"); s.set_defaults(fn=cmd_challenge)
    s = sub.add_parser("travel", help="days and fatigue for an overland trip")
    s.add_argument("--miles", type=float)
    s.add_argument("--watches", type=int, help="night watches: day roll, per-watch checks, chance of a night event")
    s.add_argument("--day-odds", default="1/6"); s.add_argument("--watch-odds", default="1/6")
    s.add_argument("--no-fire", action="store_true", help="a cold camp"); s.add_argument("--no-fire-odds", default="1/12", help="added per watch with no fire")
    s.add_argument("--weather-every", type=float, default=4, help="hours between weather checks")
    s.add_argument("--pace", type=float, default=24, help="miles per day on open road")
    s.add_argument("--terrain", default="road", help=", ".join(TERRAIN))
    s.add_argument("--hours", type=float, default=8, help="hours marched per day")
    s.add_argument("--known", action="store_true", help="the route is known (a guide or a map)")
    s.add_argument("--navigate", type=int, help="navigator's bonus; rolls a getting-lost check per day")
    s.add_argument("--track-age", type=int, help="days old the trail is; prints the tracking target")
    s.add_argument("--rain", action="store_true"); s.add_argument("--group", type=int, default=1, help="size of the tracked group")
    s.add_argument("--seed", type=int)
    s.add_argument("--oddity", help="JSON of colour events; draws one per journey, no repeats unless tagged repeat")
    s.add_argument("--navigators", type=int, default=1, help="--navigate: secret roll per navigator; veer, reverse, disagree")
    s.add_argument("--light", choices=list(TRAVEL_LIGHT), help="day, moon or dark: speed fraction applied last")
    s.add_argument("--obscure", choices=list(TRAVEL_OBSCURE), help="fog, snow, blizzard or dust: speed fraction")
    s.add_argument("--push", action="store_true", help="--light/--obscure: push to double the fraction, obstacle checks")
    s.add_argument("--road-segment", nargs="?", const="", metavar="FILE",
                   help="per watch: none, mundane or dangerous, then the band's table (FILE: segments [{name, mundane, dangerous}])")
    s.add_argument("--segment-odds", default="13/19", help="--road-segment: d20 floors for mundane/dangerous (ours)")
    s.add_argument("--carry", action="store_true", help="day by day hexes, part-hexes carried over")
    s.add_argument("--hex-miles", type=float, default=6, help="--carry: miles across a hex")
    s.add_argument("--transition", metavar="FROM-TO", help="rest-of-day miles when the terrain changes")
    s.add_argument("--left", type=float, help="--transition: miles left today on the old terrain")
    s.set_defaults(fn=cmd_travel)
    s = sub.add_parser("journey", help="roll journey leads from your tables, or --check a lead slate")
    s.add_argument("file"); s.add_argument("--kind", choices=["simple", "complex"], default="simple")
    s.add_argument("--leads", type=int, default=3); s.add_argument("--seed", type=int)
    s.add_argument("--check", action="store_true", help="file is a lead slate to check")
    s.set_defaults(fn=cmd_journey)
    s = sub.add_parser("trade", help="price of a regional haul over road hexes")
    s.add_argument("--price", type=float); s.add_argument("--hexes", type=int)
    s.add_argument("--week", type=int, help="weeks to hold the goods: a 2d6 market swing each week (ours)")
    s.add_argument("--upkeep", type=float, default=0, help="--week: storage and living cost a week")
    s.add_argument("--step", type=int, default=5); s.add_argument("--band", default=TRADE_BAND)
    s.add_argument("--weights", default=TRADE_WEIGHTS)
    s.add_argument("--capacity", type=int); s.add_argument("--sold", type=int)
    s.add_argument("--regional", action="store_true", help="goods found only in the source region")
    s.add_argument("--route", type=int, help="months of shipments: a loss check each month")
    s.add_argument("--mods", help="--route: " + ",".join(ROUTE_MODS))
    s.add_argument("--seed", type=int)
    s.set_defaults(fn=cmd_trade)
    s = sub.add_parser("cadence", help="do your prep phases fit between sessions (20% slack)")
    s.add_argument("--every-days", type=int, required=True); s.add_argument("--hours", type=float, required=True)
    s.add_argument("--phase", nargs="+", required=True, help="name=hours, e.g. brainstorm=1 select=0.5")
    s.set_defaults(fn=cmd_cadence)
    s = sub.add_parser("rival", help="check a rival party: members, principles, tactics, timeline")
    s.add_argument("file"); s.add_argument("--day", type=int, help="print events and site states up to this day")
    s.set_defaults(fn=cmd_rival)
    s = sub.add_parser("cascade", help="check a disaster opening: rows of events, fates, patrons")
    s.add_argument("file"); s.set_defaults(fn=cmd_cascade)
    s = sub.add_parser("talk", help="check petitions: leverage, fallbacks, bottom line")
    s.add_argument("file", nargs="?"); s.add_argument("--list", action="store_true", help="print the leverage kinds")
    s.add_argument("--address", action="store_true", help="forms of address by rank; too low or too high costs")
    s.add_argument("--rapport", action="store_true", help="four-step rapport ladder; maps to negotiate --start")
    s.add_argument("--acts", help="--rapport: acts done in order (coin,favour,promise,secret,risk,cost,stand)")
    s.set_defaults(fn=cmd_talk)
    s = sub.add_parser("islands", help="check floating prep islands, or move one")
    s.add_argument("args", nargs="+", help="FILE, or move FILE NAME"); s.add_argument("--to")
    s.set_defaults(fn=cmd_islands)
    s = sub.add_parser("handouts", help="check handouts: purpose, in-world sender, a recap after a gap")
    s.add_argument("file"); s.set_defaults(fn=cmd_handouts)
    s = sub.add_parser("calendar", help="world-day ledger for split groups")
    s.add_argument("file", nargs="?"); s.add_argument("--drift", type=int, default=3, help="warn when groups are this many days apart")
    s.add_argument("--holidays", action="store_true", help="roll holidays by kind, about one every two months")
    s.add_argument("--reckonings", action="store_true", help="older calendar reckonings with offsets; a dated clue")
    s.add_argument("--months", type=int, default=12); s.add_argument("--seed", type=int)
    s.set_defaults(fn=cmd_calendar)
    s = sub.add_parser("hirelings", help="hireling loyalty and loyalty checks")
    s.add_argument("file"); s.add_argument("--roll", help="hireling to check"); s.add_argument("--event")
    s.add_argument("--seed", type=int); s.add_argument("--die", type=int, help="use this d100 result")
    s.set_defaults(fn=cmd_hirelings)
    s = sub.add_parser("district", help="check city district prep cards")
    s.add_argument("file"); s.add_argument("--visit", choices=list(DISTRICT_VISIT),
                                           help="prep depth for this kind of visit plus a first-visit capsule check")
    s.set_defaults(fn=cmd_district)
    s = sub.add_parser("chase", help="city pursuit tracker")
    s.add_argument("--lead", type=int, default=3); s.add_argument("--escape", type=int, default=6)
    s.add_argument("--rounds", type=int, default=10); s.add_argument("--table", help="file of 'complication;shift' lines")
    s.add_argument("--grid", type=int, help="progress-track mode: a track this long; each side moves 1-3 a round")
    s.add_argument("--legs", help="JSON legs [{name, rounds, approaches [{skill, dc, fail}], complications}]")
    s.add_argument("--start", help="--legs: the leg where the alarm went off"); s.add_argument("--party", type=int, default=4)
    s.add_argument("--bonus", type=int, default=5, help="--legs: each PC's skill bonus")
    s.add_argument("--stations", type=int, help="pursuit mode: hourly opposed track rolls for N stations")
    s.add_argument("--pursuer", type=int, default=0, help="--stations: the pursuers' track bonus")
    s.add_argument("--quarry", type=int, default=0, help="--stations: the quarry's track bonus")
    s.add_argument("--collapse", type=int, help="collapse mode: feet to safety ahead of a shrinking zone")
    s.add_argument("--speed", type=int, default=30, help="--collapse: party feet a round")
    s.add_argument("--edge-speed", type=int, default=20, help="--collapse: edge feet a round")
    s.add_argument("--accel", type=int, default=10, help="--collapse: edge speeds up this much each round")
    s.add_argument("--head-start", type=int, default=30, help="--collapse: feet between party and edge at the start")
    s.add_argument("--tally", help="tally mode: PC:sfs,... one s or f per fixed round; net +-2 bands")
    s.add_argument("--seed", type=int); s.set_defaults(fn=cmd_chase)
    s = sub.add_parser("attendance", help="who came and what to do with absent PCs")
    s.add_argument("roster"); s.add_argument("--present", type=int)
    s.add_argument("--leaves", action="store_true", help="a player leaves mid-session: ranked options")
    s.add_argument("--combat", action="store_true", help="--leaves: it happens during a fight")
    s.add_argument("--dynamic", choices=list(ABSENT_PCS), default="collective")
    s.add_argument("--roles", action="store_true", help="rules marshal plus table jobs, rotating by --session")
    s.add_argument("--session", type=int, default=1)
    s.set_defaults(fn=cmd_attendance)
    s = sub.add_parser("trap", help="check traps: trigger, detection, disable, effect, severity")
    s.add_argument("file"); s.add_argument("--full", action="store_true", help="also want avoid, reset and alarm")
    s.add_argument("--reset", action="store_true", help="a trap with guards: PUZZLE needs reset and retry")
    s.add_argument("--complex", action="store_true", help="round clock per trap (complex {per_round, harm_at, ...})")
    s.add_argument("--rooms", type=int, help="rooms in the site: warn when traps pass about 1 in 4")
    s.set_defaults(fn=cmd_trap)
    s = sub.add_parser("downtime", help="check downtime activities: time, cost or sink, outcomes")
    s.add_argument("file", nargs="?"); s.add_argument("--preset", choices=sorted(DOWNTIME_PRESETS))
    s.set_defaults(fn=cmd_downtime)
    s = sub.add_parser("oneshot", help="check a one-shot card: bond, plot, finish, pregens")
    s.add_argument("card"); s.add_argument("--newbies", action="store_true",
                                           help="first-session card: each scenario teaches, forgives and debriefs")
    s.set_defaults(fn=cmd_oneshot)
    s = sub.add_parser("fightcard", help="check a fight card: tiers that change tactics, escape hatches")
    s.add_argument("file"); s.add_argument("--template", action="store_true", help="focus, entry side, start spots, supports that counter")
    s.set_defaults(fn=cmd_fightcard)
    s = sub.add_parser("sandbox", help="check a hex sandbox kit (sandbox.json): keys, homes, rumors, clash, factions")
    s.add_argument("file"); s.add_argument("--party", type=int, default=4); s.set_defaults(fn=cmd_sandbox)
    s = sub.add_parser("tpk", help="what to do after a total party kill, by cause")
    s.add_argument("--cause", help="gm-error, bad-luck or player-error")
    s.add_argument("--reason", choices=list(DEATH_REASONS), help="one PC died: is the death earned?")
    s.add_argument("--keep-pcs", action="store_true", help="the players want their characters back")
    s.add_argument("--capture", metavar="ROOM", help="the party is captured, not killed: where they wake")
    s.add_argument("--taken", action="append", help="with --capture: an item the captors took; repeat")
    s.add_argument("--reprieve", action="store_true", help="a cheat-death return paired with its price")
    s.add_argument("--seed", type=int)
    s.set_defaults(fn=cmd_tpk)
    s = sub.add_parser("alert", help="dungeon alert track")
    s.add_argument("action", choices=["init", "raise", "lower", "show", "noise", "waves"])
    s.add_argument("--quiet", type=int, help="noise: rounds of fighting nobody hears")
    s.add_argument("--check", type=int, help="noise: round a checker sets off"); s.add_argument("--arrive", type=int)
    s.add_argument("--round", type=int, help="noise: the round now")
    s.add_argument("--since-alarm", type=int, help="waves: rounds since the alarm")
    s.add_argument("--schedule", help="waves: 'ROUND:what,...'; COUNTxFOE entries count XP with --system and --level")
    s.add_argument("--system", choices=["pf2e", "sf2e", "5e"]); s.add_argument("--level", type=int)
    s.add_argument("--pool", type=int, help="waves: total reinforcements; stops when spent")
    s.add_argument("--every", type=int, default=2, help="waves --pool: rounds between arrivals")
    s.add_argument("--size", type=int, default=2, help="waves --pool: arrivals each time")
    s.add_argument("--tiers", type=int, default=3); s.add_argument("--why"); s.add_argument("--by", type=int, default=1)
    s.add_argument("--merge", action="append", help="init: TIER:group+group that join forces at that tier")
    s.add_argument("--file", default=str(Path(os.environ.get("TABLEWRIGHT_HOME") or Path.home() / ".tablewright") / "alert.json"))
    s.set_defaults(fn=cmd_alert)
    s = sub.add_parser("backlog", help="check a campaign hook backlog")
    s.add_argument("file"); s.add_argument("--min", type=int, default=5); s.add_argument("--max", type=int, default=15)
    s.add_argument("--retell", type=int, default=3, help="warn when a live hook was heard more times than this")
    s.add_argument("--levelup", action="store_true", help="print a what-changed prompt per open hook")
    s.set_defaults(fn=cmd_backlog)
    s = sub.add_parser("negotiate", help="multi-step negotiation, one attitude step per exchange at most")
    s.add_argument("--start", default="neutral"); s.add_argument("--goal", choices=ATTITUDES, default="helpful")
    s.add_argument("--exchange", type=int, action="append", help="modifier for one exchange; repeat per exchange")
    s.add_argument("--rolls", type=int, nargs="*", help="use these 2d6 results in order")
    s.add_argument("--bribe", type=float, help="offer this much; banded by --wealth (ours)")
    s.add_argument("--wealth", type=float, help="--bribe: the NPC's usual monthly take")
    s.add_argument("--honest", action="store_true", help="--bribe: any bribe offends")
    s.add_argument("--ask", action="store_true", help="the price they want: --danger, --exposure, --urgency, --rival")
    s.add_argument("--danger", type=int, default=0); s.add_argument("--exposure", type=int, default=0)
    s.add_argument("--urgency", type=int, default=0); s.add_argument("--rival", type=float, help="a rival's bid")
    s.add_argument("--seed", type=int); s.set_defaults(fn=cmd_negotiate)
    s = sub.add_parser("spell", help="spell cost, or check homebrew spells")
    s.add_argument("action", choices=["cost", "check", "forge"]); s.add_argument("file", nargs="?")
    s.add_argument("--draws", type=int, default=1, help="forge: prompts to draw (each past the first adds risk)")
    s.add_argument("--seed", type=int)
    s.add_argument("--tier", type=int); s.add_argument("--power", type=int); s.add_argument("--mastered", action="store_true")
    s.set_defaults(fn=cmd_spell)
    s = sub.add_parser("rewards", help="check a reward ladder: cadence lengthens, 3+ triggers, gates")
    s.add_argument("file"); s.set_defaults(fn=cmd_rewards)
    s = sub.add_parser("vendors", help="vendor tiers and reach against item prices")
    s.add_argument("vendors"); s.add_argument("prices"); s.add_argument("--wage", type=float, default=1.0)
    s.set_defaults(fn=cmd_vendors)
    s = sub.add_parser("mob", help="a mob as one stat block: big hits drop members")
    s.add_argument("--count", type=int, required=True); s.add_argument("--hp-each", type=int, required=True)
    s.add_argument("hits", nargs="*", type=int); s.set_defaults(fn=cmd_mob)
    s = sub.add_parser("hack", help="hacking difficulty from system and modifiers")
    s.add_argument("--system", choices=["own", "simple", "secure"], required=True)
    s.add_argument("--mods", nargs="*"); s.set_defaults(fn=cmd_hack)
    s = sub.add_parser("riot", help="a riot as component mobs: calm-down, counter-demo, damage")
    s.add_argument("--mobs", type=int); s.add_argument("--citywide", action="store_true")
    s.add_argument("--boiling", action="store_true", help="already rioting: calming is hard")
    s.add_argument("--roll", type=int, help="calm-down check result"); s.add_argument("--seed", type=int)
    s.set_defaults(fn=cmd_riot)
    s = sub.add_parser("spree", help="a crime spree: root cause, fix or patch, its cost, questions")
    s.add_argument("--cause", choices=list(SPREE_CAUSES)); s.add_argument("--seed", type=int)
    s.set_defaults(fn=cmd_spree)
    s = sub.add_parser("settlement", help="check a settlement card: band, civic kit, function")
    s.add_argument("card", nargs="?"); s.set_defaults(fn=cmd_settlement)
    s.add_argument("--law", action="store_true", help="justice fairness from five 0-4 axes, carry and spell levels")
    for k in ("power", "code-age", "enforce", "honest", "blind"):
        s.add_argument("--" + k, type=int, default=2, help="--law axis 0-4, higher is fairer")
    s.add_argument("--outlawry", action="store_true", help="--law: add the writ of outlawry line")
    s.add_argument("--farmland", type=float, metavar="ACRES", help="can farmland plus food_imports feed the population")
    s.add_argument("--per-acre", type=float, default=FED_PER_ACRE, help="--farmland: people fed per acre (ours)")
    s.add_argument("--news", action="store_true", help="news channels and law officers by size; a city wants a crier and constable")
    s.add_argument("--temples", action="store_true", help="temples [{name, kind, faithful}] tiered by faithful")
    s.add_argument("--justice", action="store_true", help="justice [{offence, sentence}]; guards with no sentences warn")
    s.add_argument("--purchase-limit", action="store_true", help="monthly cap on what the place buys, doubling per size")
    s.add_argument("--purchase-base", type=float, default=PURCHASE_BASE, help="--purchase-limit: a thorp's cap in gp (ours)")
    s = sub.add_parser("favor", help="ask an NPC a favor, seeded")
    s.add_argument("--relation", choices=list(FAVOR_BASE), required=True)
    s.add_argument("--risk", choices=list(FAVOR_RISK), required=True); s.add_argument("--seed", type=int)
    s.set_defaults(fn=cmd_favor)
    s = sub.add_parser("xp", help="story and foe XP award, split among survivors")
    s.add_argument("file"); s.add_argument("--award-once", action="store_true",
                                           help="each encounter's XP once, tagged how: kill, sneak, trick, parley")
    s.add_argument("--per-rescue", type=int, help="XP per rescue (the file's rescues count)")
    s.set_defaults(fn=cmd_xp)
    s = sub.add_parser("xp-gap", help="does an adventure's XP award reach the next level (5e)")
    s.add_argument("--party", type=int, default=4); s.add_argument("--level", type=int, required=True)
    s.add_argument("--award", type=int, required=True, help="total XP the adventure gives")
    s.add_argument("--each", action="store_true", help="the award is per PC, not split")
    s.add_argument("--xp", help="each PC's current XP, comma list (default: the level's floor)")
    s.set_defaults(fn=cmd_xp_gap)
    s = sub.add_parser("morale", help="2d10 morale check against a modified rating")
    s.add_argument("--rating", type=int); s.add_argument("--mod", action="append", help="NAME=V")
    s.add_argument("--break", dest="break_units", type=int, help="starting units: print the army break point")
    s.add_argument("--dice", choices=["2d10", "2d6"], default="2d10", help="2d6: odds of each band for 2d6 + rating + mods")
    s.add_argument("--bands", default="rout<=4,fall back<=7,hold", help="2d6 bands, low to high")
    s.add_argument("--leader-cumulative", type=int, metavar="N", help="after the leader falls, flee chance +N%% a round")
    s.add_argument("--outnumbered", type=float, metavar="RATIO", help="break with no roll when foes reach RATIO x allies")
    s.add_argument("--allies", type=int); s.add_argument("--foes", type=int)
    s.add_argument("--recover", type=int, metavar="N", help="a morale penalty of N: one point back a day")
    s.add_argument("--day", type=int, default=0, help="--recover: today's day number")
    s.add_argument("--seed", type=int); s.add_argument("--roll", type=int); s.set_defaults(fn=cmd_morale)
    s = sub.add_parser("awards", help="check per-player awards, milestones and coins in session logs")
    s.add_argument("logs", nargs="+"); s.set_defaults(fn=cmd_awards)
    s = sub.add_parser("rooms", help="check rooms: timer, threat, treat, stake, wonder, dials")
    s.add_argument("--keys", action="store_true", help="check locks and keys: orphans, a key behind its own lock")
    s.add_argument("--pieces", action="store_true", help="puzzle pieces (piece_of) must lie before the puzzle room")
    s.add_argument("--routes", action="store_true", help="entry-to-goal paths with XP; alarm_to foes joining a fight")
    s.add_argument("--schedule", action="store_true", help="activity odds per room, surprise, lethal windows")
    s.add_argument("--muffle", action="store_true", help="which rooms hear a noise: true room; muffled rooms damp it")
    s.add_argument("--teleport", action="store_true", help="teleport tables: every result reaches an exit; a bypass")
    s.add_argument("--hooks", action="store_true", help="hooks gated by a check need later: how they resolve")
    s.add_argument("--showcase", action="store_true", help="top-threat fights in the best rooms, no climax in a bare room")
    s.add_argument("--surrender", action="store_true", help="occupied rooms need schedule: and surrender: or flee:")
    s.add_argument("--readaloud", action="store_true", help="lint read_aloud: exact feet, words that tell players what they think")
    s.add_argument("--shift", action="store_true", help="day and night occupants per room; rank-gated stairs need a guard")
    s.add_argument("--skip", help="a shortcut door: rooms and awards cut off when it opens first")
    s.add_argument("--rally", help="a foe: fleeing foes join their finale force; min and max")
    s.add_argument("--force", metavar="DOOR", help="force (or --pick) a door: tries, minutes, a wander roll each")
    s.add_argument("--pick", action="store_true", help="--force: use the door's lock block, quiet by default")
    s.add_argument("--bonus", type=int, default=0); s.add_argument("--tries", type=int, default=5)
    s.add_argument("--chance", type=int, default=6, help="--force: wander 1 in N per try, halved when loud")
    s.add_argument("--eras", help="visit order of eras, e.g. present,past,future: loot taken once is gone later")
    s.add_argument("--seed", type=int)
    s.add_argument("file"); s.set_defaults(fn=cmd_rooms)
    s = sub.add_parser("escort", help="escort an NPC along a route: flee and rejoin, patience, survival XP")
    s.add_argument("file"); s.add_argument("name"); s.add_argument("--route", required=True)
    s.add_argument("--patience", type=int, default=3, help="linger points before the escort goes on alone (ours)")
    s.set_defaults(fn=cmd_escort)
    s = sub.add_parser("session-end", help="rounds left and the final turns")
    s.add_argument("--seed", type=int); s.add_argument("--die", type=int, default=6)
    s.add_argument("--drop", type=int, action="append"); s.add_argument("--players", required=True)
    s.set_defaults(fn=cmd_session_end)
    s = sub.add_parser("resize", help="resize an encounter for a different party size")
    s.add_argument("--system", choices=["pf2e", "sf2e", "5e"], default="pf2e")
    s.add_argument("--level", type=int, required=True); s.add_argument("--party", type=int, required=True)
    s.add_argument("--foe", action="append", required=True, help="LVL[:role]"); s.add_argument("--to", type=int, required=True)
    s.set_defaults(fn=cmd_resize)
    s = sub.add_parser("target", help="pick a monster's target")
    s.add_argument("file"); s.add_argument("--seed", type=int); s.add_argument("--smart", action="store_true")
    s.set_defaults(fn=cmd_target)
    s = sub.add_parser("playtest", help="check a blind playtest log")
    s.add_argument("file"); s.set_defaults(fn=cmd_playtest)
    s = sub.add_parser("weather", help="weather states over hours, effects, encounters to reroll")
    s.add_argument("file", nargs="?"); s.add_argument("--hours", type=float, default=24); s.add_argument("--every", type=float, default=4)
    s.add_argument("--days", type=int, help="daily drift for N days inside --band (no file needed)")
    s.add_argument("--band", default=WEATHER_LADDER, help="--days: the region and season's steps, low to high")
    s.add_argument("--view", choices=("gm", "player"), default="gm", help="--days: GM forecast or what the players see")
    s.add_argument("--start"); s.add_argument("--seed", type=int); s.set_defaults(fn=cmd_weather)
    s = sub.add_parser("unit", help="a troop type as a unit rating, or a hero at unit scale")
    s.add_argument("--hp", type=float); s.add_argument("--block", type=int, default=10, help="HP per unit point")
    s.add_argument("--attacks", type=int, default=1); s.add_argument("--ac", type=int, default=10)
    s.add_argument("--morale", type=int, default=0); s.add_argument("--enemy-hit", type=int, help="the enemy's attack bonus")
    s.add_argument("--hero", type=int, help="hero damage per hit"); s.add_argument("--scale", type=int, default=10)
    s.add_argument("--sequences", type=int, default=1, help="hero attack sequences a round")
    s.set_defaults(fn=cmd_unit)
    s = sub.add_parser("command", help="check divisions' activation cost against leadership")
    s.add_argument("file"); s.set_defaults(fn=cmd_command)
    s = sub.add_parser("march", help="army march: miles a day and week, rest debt, forced march")
    s.add_argument("--speed", type=float, required=True, help="tactical speed in feet")
    s.add_argument("--per-mile", type=float, default=5, help="feet of speed per daily mile")
    s.add_argument("--terrain-mult", type=float, default=1); s.add_argument("--road", action="store_true")
    s.add_argument("--road-mult", type=float, default=1.5); s.add_argument("--forced", action="store_true")
    s.add_argument("--days-marched", type=int, default=0); s.set_defaults(fn=cmd_march)
    s = sub.add_parser("supply", help="army weekly supply cost and line, or --forage levy|loot")
    s.add_argument("file"); s.add_argument("--forage", choices=["levy", "loot"]); s.set_defaults(fn=cmd_supply)
    s = sub.add_parser("siege", help="siege capacity, blockade, breaches, days to fall")
    s.add_argument("file"); s.add_argument("--phases", action="store_true", help="assault waves: losses, morale, end")
    s.add_argument("--seed", type=int); s.set_defaults(fn=cmd_siege)
    s = sub.add_parser("upkeep", help="weekly campaign tick: treasury against supply and wages")
    s.add_argument("file", nargs="?"); s.add_argument("--weeks", type=int, default=1); s.set_defaults(fn=cmd_upkeep)
    s.add_argument("--tithe", action="store_true", help="yearly tithe convoy as an escort job card")
    s.add_argument("--seed", type=int)
    s = sub.add_parser("forage", help="forage herbs on a terrain table, or --check the table")
    s.add_argument("terrain", nargs="?"); s.add_argument("--table"); s.add_argument("--check", action="store_true")
    s.add_argument("--mod", type=int, default=0); s.add_argument("--dc", type=int, default=15)
    s.add_argument("--night", action="store_true"); s.add_argument("--rain", action="store_true")
    s.add_argument("--spoil", action="store_true", help="second roll per find: poisonous, spoiled, filler or good")
    s.add_argument("--seed", type=int); s.set_defaults(fn=cmd_forage)
    s = sub.add_parser("craft", help="brew: one base, up to three modifiers, DC and save DC")
    s.add_argument("--recipes", required=True); s.add_argument("--base", required=True); s.add_argument("--mods")
    s.add_argument("--mod", type=int, default=0); s.add_argument("--roll", type=int); s.add_argument("--seed", type=int)
    s.set_defaults(fn=cmd_craft)
    s = sub.add_parser("identify", help="identify a brew or herb: margin tiers, retry lock")
    s.add_argument("--dc", type=int, default=10); s.add_argument("--mod", type=int, default=0); s.add_argument("--rare", action="store_true")
    s.add_argument("--roll", type=int); s.add_argument("--seed", type=int); s.set_defaults(fn=cmd_identify)
    s = sub.add_parser("sell", help="find a buyer, days to them, and the offer")
    s.add_argument("--market", required=True); s.add_argument("--rarity"); s.add_argument("--ingredients", type=int)
    s.add_argument("--mod", type=int, default=0); s.add_argument("--risky", action="store_true"); s.add_argument("--seed", type=int)
    s.set_defaults(fn=cmd_sell)
    s = sub.add_parser("variant", help="check monster variant cards: base, axis, keeps, tell, counter, role")
    s.add_argument("file"); s.set_defaults(fn=cmd_variant)
    s = sub.add_parser("template", help="5e CR after a template: ladder steps or a scale, rounded up")
    s.add_argument("--cr"); s.add_argument("--delta", type=int); s.add_argument("--scale", type=float)
    s.add_argument("--adjust", choices=("elite", "weak"), help="pf2e/sf2e: elite or weak adjustment")
    s.add_argument("--level", type=int, help="with --adjust: the creature's level")
    s.add_argument("--party-level", type=int, help="with --adjust: print XP before and after")
    s.add_argument("--template", action="append", help="template name; repeat to stack (warns)")
    s.set_defaults(fn=cmd_template)
    s = sub.add_parser("poison", help="check poison cards: delivery, save, interval, onset, stages, end")
    s.add_argument("file"); s.set_defaults(fn=cmd_poison)
    s = sub.add_parser("portal", help="check portal cards: five attributes and a way back")
    s.add_argument("file"); s.set_defaults(fn=cmd_portal)
    s = sub.add_parser("short", help="one site at several tiers: encounter per tier, cache grows")
    s.add_argument("file"); s.set_defaults(fn=cmd_short)
    s = sub.add_parser("vote", help="council roll call with hidden support; margin adds to a d20")
    s.add_argument("file"); s.add_argument("--dc", type=int, default=10); s.add_argument("--odds", action="store_true")
    s.add_argument("--seed", type=int); s.set_defaults(fn=cmd_vote)
    s = sub.add_parser("hoard", help="check hoard parcels: 3-5, a magic item, 3+ types")
    s.add_argument("file"); s.set_defaults(fn=cmd_hoard)
    s = sub.add_parser("groupcheck", help="group check tier and where each result starts")
    s.add_argument("--party", type=int, default=4); s.add_argument("--successes", type=int)
    s.add_argument("--roll", action="store_true"); s.add_argument("--dc", type=int)
    s.add_argument("--bonus", help="comma list of bonuses, one per PC (repeats if short)"); s.add_argument("--seed", type=int)
    s.set_defaults(fn=cmd_groupcheck)
    s = sub.add_parser("threshold", help="damage needed in one round to break a set piece (a guide)")
    s.add_argument("--party", type=int, default=4); s.add_argument("--apl", type=int, required=True)
    s.add_argument("--shield", type=int, default=0); s.set_defaults(fn=cmd_threshold)
    s = sub.add_parser("convert", help="check old-edition foe stand-ins: treat_as, cr, tweaks, boss")
    s.add_argument("file"); s.add_argument("--levels", default="1-3"); s.add_argument("--system", choices=["5e"], default="5e")
    s.set_defaults(fn=cmd_convert)
    s = sub.add_parser("develop", help="check a hook developed into tiered adventure variants")
    s.add_argument("file"); s.set_defaults(fn=cmd_develop)
    s = sub.add_parser("realm", help="check a kingdom or region card")
    s.add_argument("file"); s.add_argument("--strict", action="store_true", help="warnings fail too")
    s.add_argument("--government", action="store_true", help="government type, how power was gained, title ladder")
    s.add_argument("--grant", action="store_true", help="land reward cards: owner, yield, service, opt_out")
    s.add_argument("--changing-times", action="store_true", help="template lint, tension clock with a sign, jurisdiction")
    s.add_argument("--check", action="store_true", help="header fields, minority bands (many, some, few), backers or threats")
    s.add_argument("--turn", action="store_true", help="a monthly regime turn from the regime block")
    s.add_argument("--food", action="store_true", help="months of food from the food block")
    s.add_argument("--months", type=int, default=12); s.add_argument("--seed", type=int)
    s.set_defaults(fn=cmd_realm)
    s = sub.add_parser("doomtrack", help="check a doom track: spaces with events, scene costs, outcomes per solved paths")
    s.add_argument("file", nargs="?")
    s.add_argument("--stages", help="staged clock NAME:DAYS,...,LAST e.g. birth:7,growth:90,formed")
    s.add_argument("--acts", type=int, default=0, help="--stages: evil acts done inside it")
    s.add_argument("--accelerant", type=int, default=7, help="--stages: days each act cuts from each timed stage")
    s.add_argument("--renewal", type=int, metavar="PERIOD", help="renewal preset: days between recasts")
    s.add_argument("--streak", type=int, default=3, help="--renewal: unbroken recasts to make it permanent")
    s.add_argument("--hours", type=float, help="hours to a hidden deadline: how many long rests fit")
    s.add_argument("--rest", type=float, default=8, help="--hours: length of a long rest")
    s.add_argument("--free-rest", action="store_true", help="--hours: resting costs nothing (no noise, no wandering)")
    s.set_defaults(fn=cmd_doomtrack)
    s = sub.add_parser("hazard", help="check a multi-problem hazard round: counters, caps, deadlines, order")
    s.add_argument("file"); s.add_argument("--party", type=int, help="PCs, for start_per_pc and cap_per_pc")
    s.set_defaults(fn=cmd_hazard)
    s = sub.add_parser("site", help="check a site prep card: entries, upkeep, doors, drops, rumours, clock")
    s.add_argument("file", nargs="?")
    s.add_argument("--recorrupt", type=int, help="days until a cleansed node reverts")
    s.add_argument("--minus-per-live", type=int, default=1, help="--recorrupt: days sooner per living villain")
    s.add_argument("--live", type=int, default=3, help="--recorrupt: villains alive at the start")
    s.add_argument("--snitch", action="store_true", help="non-hostile residents need if_left")
    s.add_argument("--signs", action="store_true", help="factions [{name, rooms, signs [{where, what}]}]: signs outside own rooms")
    s.add_argument("--food", action="store_true", help="creatures: predators the prey can feed, guardians' food")
    s.add_argument("--prey-per", type=int, default=PREY_PER_PREDATOR, help="--food: prey each predator needs")
    s.add_argument("--purpose", choices=list(SITE_PURPOSE), help="check keyed areas against the site's purpose")
    s.add_argument("--water", action="store_true", help="settlements and camps name a water source big enough")
    s.add_argument("--stronghold", action="store_true", help="stronghold {purpose, builder, age, condition}")
    s.add_argument("--access", choices=list(SITE_ACCESS), help="halls [{name, door, test, access}] against the access type")
    s.add_argument("--lint", action="store_true", help="stronghold defence-as-design findings as GM hooks")
    s.add_argument("--upkeep", action="store_true", help="stronghold staff roster and upkeep/income bands from value")
    s.add_argument("--threats", action="store_true", help="neighbour reactions and why nobody built here before")
    s.add_argument("--edge", action="store_true", help="areas: a fall-safety item before the first lethal edge")
    s.add_argument("--ward", action="store_true", help="areas: a warded area needs a non-magical route in")
    s.add_argument("--bluffs", type=int, help="N layered deterrents, mostly fake, one real, then a guardian")
    s.add_argument("--guardian", type=int, default=6, help="--bluffs: defenders in the guardian layer")
    s.add_argument("--seed", type=int)
    s.set_defaults(fn=cmd_site)
    s = sub.add_parser("interrogate", help="check an interrogation ladder: ascending DCs, truth tags, the real story")
    s.add_argument("file"); s.set_defaults(fn=cmd_interrogate)
    s = sub.add_parser("carry", help="carry-over foes per group between fights")
    s.add_argument("group"); s.add_argument("--start", type=int, help="set the group's size")
    s.add_argument("--killed", type=int, default=0); s.add_argument("--fled", type=int, default=0)
    s.add_argument("--resources", action="store_true", help="rematch keeps lost HP and spent slots; XP scales")
    s.add_argument("--hp-lost", type=int, help="percent of the group's HP lost"); s.add_argument("--slots-spent", type=int)
    s.add_argument("--xp", type=float, help="--resources: full XP of the group")
    s.add_argument("--file", default=str(Path(os.environ.get("TABLEWRIGHT_HOME") or Path.home() / ".tablewright") / "carry.json"))
    s.set_defaults(fn=cmd_carry)
    s = sub.add_parser("rumors", help="check a lead list, or {quests, rumors} with quest and true: yes|no|later each")
    s.add_argument("file", nargs="?"); s.set_defaults(fn=cmd_rumors)
    s.add_argument("--spread", type=float, metavar="BLOCKS", help="blocks to the district edge: hours for hot news")
    s.add_argument("--edge", type=float, metavar="BLOCKS", help="--spread: blocks to the city edge")
    s.add_argument("--rate", type=float, default=NEWS_RATE, help="--spread: blocks an hour (ours)")
    s.add_argument("--truth", action="store_true", help="true rumours a small minority, some partial")
    s.add_argument("--max-true", type=float, default=RUMOR_TRUE_MAX, help="--truth: highest share of true rumours")
    s.add_argument("--venue", choices=list(RUMOR_VENUE), help="rumours heard per hour at this venue")
    s.add_argument("--retold", type=int, help="retellings: the scale grows and each teller adds a bias")
    s.add_argument("--event", help="--retold: what really happened"); s.add_argument("--size", type=int, default=4)
    s.add_argument("--hours", type=float, default=1); s.add_argument("--seed", type=int)
    s.add_argument("--pacts", type=int, help="N unconfirmed alliance or pact rumours between factions")
    s.add_argument("--calendar", metavar="FILE", help="news by month: lag, updates, dead ends, cancelled items")
    s = sub.add_parser("triggers", help="check IF/THEN triggers: bound or unbound, a visible result each")
    s.add_argument("file"); s.set_defaults(fn=cmd_triggers)
    s = sub.add_parser("guild", help="check guild quest-board cards: where, how far, contact, proof, voucher, rank")
    s.add_argument("file"); s.set_defaults(fn=cmd_guild)
    s = sub.add_parser("rest", help="hourly interruption odds for a rest whose target drops each quiet hour")
    s.add_argument("--interrupt", type=int, help="d20 target for an event in hour 1")
    s.add_argument("--awake", type=float, help="hours without sleep: the sleep-deprivation ladder instead")
    s.add_argument("--allowance", type=float, default=24, help="--awake: hours before saves start")
    s.add_argument("--step", type=int, default=1, help="target drops by this each quiet hour")
    s.add_argument("--hours", type=int, default=8)
    s.add_argument("--sleep-log", help="hours slept per night, e.g. 8,5,4,8: sleep debt from the second short night")
    s.add_argument("--short", type=float, default=6, help="--sleep-log: under this is a short night")
    s.add_argument("--full", type=float, default=8, help="--sleep-log: this or more clears the debt")
    s.set_defaults(fn=cmd_rest)
    s = sub.add_parser("objective", help="boss gates over a rooms JSON: flag counts and an any-order kill list")
    s.add_argument("file"); s.add_argument("--gate", action="append", help="FLAG:N, the boss appears after N rooms set FLAG")
    s.add_argument("--kill-list", help="a,b,c foes to kill in any order; reveal on the last")
    s.add_argument("--hold-rounds", type=int, help="the party must hold for N rounds")
    s.add_argument("--wipe-counts", action="store_true", help="--hold-rounds: a fall in the last round still counts")
    s.add_argument("--fallback", action="store_true", help="quest JSON {goals, need}: warn on a single goal")
    s.set_defaults(fn=cmd_objective)
    s = sub.add_parser("burst", help="party round-one expected damage against one target")
    s.add_argument("file"); s.set_defaults(fn=cmd_burst)
    s = sub.add_parser("rollout", help="check a staged rollout of disruptive content over sessions")
    s.add_argument("file"); s.set_defaults(fn=cmd_rollout)
    s = sub.add_parser("recurring", help="check a recurring villain: stages, rising threat, escapes, end condition")
    s.add_argument("file"); s.set_defaults(fn=cmd_recurring)
    s = sub.add_parser("casefile", help="check an investigation case file: closers, minutes, beats, links")
    s.add_argument("file"); s.set_defaults(fn=cmd_casefile)
    s = sub.add_parser("lore", help="check a knowledge-check ladder: 3-5 tiers, DCs up by 5, a twist tier")
    s.add_argument("file", nargs="?"); s.set_defaults(fn=cmd_lore)
    s.add_argument("--seeds", choices=list(LORE_SEEDS), help="a quest seed: heroic saga or divine myth")
    s.add_argument("--seed", type=int)
    s = sub.add_parser("arc", help="check an adventure arc: levels per chapter, finale gold share")
    s.add_argument("file"); s.set_defaults(fn=cmd_arc)
    s = sub.add_parser("treasure-gap", help="gold per PC to reach par wealth for the level (our curve)")
    s.add_argument("--level", type=int, required=True); s.add_argument("--party", type=int, default=4)
    s.add_argument("--party-gold", type=float, required=True, help="the party's total wealth in gp")
    s.set_defaults(fn=cmd_treasure_gap)
    s = sub.add_parser("ritual", help="does a ritual attempt roll for misfortune, and how bad (our ladder)")
    s.add_argument("--level", type=int, required=True); s.add_argument("--untrained", action="store_true")
    s.add_argument("--interrupted", action="store_true"); s.set_defaults(fn=cmd_ritual)
    s = sub.add_parser("boons", help="check boons: once-per-PC repeats, boon XP that jumps levels")
    s.add_argument("file"); s.add_argument("--once-per-pc", action="store_true", help="treat every boon as once per PC")
    s.set_defaults(fn=cmd_boons)
    s = sub.add_parser("puzzle", help="check puzzle rooms: warnings, hints, needed items, wrong-try cost")
    s.add_argument("file", nargs="?"); s.add_argument("--encode", help="shift-cipher this text for a handout")
    s.add_argument("--shift", type=int, default=3, help="--encode: letters to shift")
    s.add_argument("--have", help="a,b items the party can hold before the puzzles")
    s.add_argument("--hp", type=int, help="a PC's max HP for the wrong-try check")
    s.add_argument("--stall-after", type=int, help="wrong tries between hints")
    s.set_defaults(fn=cmd_puzzle)
    s = sub.add_parser("adventure", help="check an adventure's scenes by pillar: combat, social, explore")
    s.add_argument("file"); s.add_argument("--pillars", action="store_true", help="print the count per pillar")
    s.add_argument("--pacing", choices=("pendulum", "pit", "vise"), help="check scene difficulty: against a shape")
    s.add_argument("--elements", action="store_true", help="nine-element lint: reveal, unique foe, obstacles, clock, lead")
    s.add_argument("--info", action="store_true", help="what the party knows, learns, understands")
    s.add_argument("--twists", type=int, help="N typed rival twists: lint them, or roll N types to write")
    s.add_argument("--epilogue", action="store_true", help="epilogue {text, twist} follows from the win")
    s.add_argument("--hook", action="store_true", help="patron selfish motive, a non-combat route, a pc_slot")
    s.add_argument("--day", action="store_true", help="fight load per day between long rests; three hard in a row")
    s.add_argument("--cap", type=float, default=DAY_CAP, help="--day: load a party can take (ours)")
    s.add_argument("--matrix", choices=MATRICES, help="events and scenes against a plot matrix")
    s.add_argument("--kinds", action="store_true", help="scenes [{kind}] across twelve encounter kinds")
    s.add_argument("--level", type=int, help="--kinds: party level (11+ wants traps that hinder)")
    s.add_argument("--false-patron", action="store_true", help="patron {motive, knows, intermediaries, betrayal_trigger, escape}")
    s.add_argument("--seed", type=int)
    s.set_defaults(fn=cmd_adventure)
    s = sub.add_parser("mastery", help="mastery marks per school: 4 from one trigger kind, the 4th halves the cost")
    s.add_argument("file"); s.add_argument("--school"); s.add_argument("--trigger", help="kind of deed that earns marks")
    s.add_argument("--mark", help="add a mark: what earned it"); s.add_argument("--cost", type=int, help="cost to halve")
    s.set_defaults(fn=cmd_mastery)
    s = sub.add_parser("ties", help="PC bonds and plot ties used across session logs")
    s.add_argument("party"); s.add_argument("logs", nargs="+")
    s.add_argument("--stale", type=int, default=3, help="warn on a bond unused this many sessions")
    s.set_defaults(fn=cmd_ties)
    s = sub.add_parser("vehicle", help="vehicle damage over three parts; a part at 0 loses its function")
    s.add_argument("action", choices=["check", "hit"]); s.add_argument("card")
    s.add_argument("--damage", type=int); s.add_argument("--part"); s.add_argument("--seed", type=int)
    s.set_defaults(fn=cmd_vehicle)
    s = sub.add_parser("ladder", help="10-step reward ladder from 'ladder:' log lines; step 10 pays big and wraps")
    s.add_argument("logs", nargs="+"); s.add_argument("--start", type=int, default=0)
    s.add_argument("--small", default="small reward"); s.add_argument("--big", default="big reward")
    s.set_defaults(fn=cmd_ladder)
    s = sub.add_parser("market", help="market stock and price ceiling by settlement size band (our numbers)")
    s.add_argument("--band", choices=[b["name"] for b in SIZE_BANDS]); s.add_argument("--population", type=int)
    s.add_argument("--price", action="append", help="item=gp to check against the ceiling")
    s.add_argument("--availability", choices=list(AVAILABILITY), help="abundant and rare move prices by --step")
    s.add_argument("--step", type=float, default=0.1, help="--availability: price change (0.1 = 10%%)")
    s.set_defaults(fn=cmd_market)
    s = sub.add_parser("tax", help="upkeep and tax per lifestyle tier per period (our numbers)")
    s.add_argument("--lifestyle", choices=list(LIFESTYLE_UPKEEP))
    s.add_argument("--period", choices=list(PERIOD_DAYS), default="month")
    s.add_argument("--band", choices=[b["name"] for b in SIZE_BANDS]); s.add_argument("--population", type=int)
    s.add_argument("--mult", type=float, help="price multiplier instead of the band's")
    s.add_argument("--rate", type=float, help="tax as a share of upkeep instead of the tier's")
    s.add_argument("--collect", type=float, help="tax owed; collected by --control")
    s.add_argument("--control", type=float); s.add_argument("--kind", choices=list(TAX_CLASS), default="land")
    s.add_argument("--people", type=int, default=1); s.set_defaults(fn=cmd_tax)
    s = sub.add_parser("citychange", help="city change clock deck: check, draw, advance per session")
    s.add_argument("action", nargs="?", choices=["check", "draw", "advance"]); s.add_argument("deck", nargs="?")
    s.add_argument("--festival", action="store_true", help="draw a festival card for the city tick")
    s.add_argument("--yearly", action="store_true", help="draw a yearly regional event")
    s.add_argument("--by", type=int, default=1); s.add_argument("--seed", type=int)
    s.set_defaults(fn=cmd_citychange)
    s = sub.add_parser("haul", help="treasure in against a planned rate per session or level")
    s.add_argument("log"); s.add_argument("--plan", type=float, required=True, help="planned gp per session or level")
    s.add_argument("--per", choices=["session", "level"], default="session")
    s.add_argument("--xp-for-gold", action="store_true", help="print XP earned at 1 per gp of treasure")
    s.add_argument("--magic-shops", action="store_true", help="the table allows buying magic; no warning")
    s.set_defaults(fn=cmd_haul)
    s = sub.add_parser("improvise", help="a GM gut call to a DC (our numbers)")
    s.add_argument("--gut", choices=["no", "maybe", "sure"], required=True, help="no: unlikely, maybe: could go either way, sure: likely")
    s.add_argument("--system", choices=["pf2e", "sf2e", "5e"]); s.add_argument("--level", type=int)
    s.set_defaults(fn=cmd_improvise)
    s = sub.add_parser("endgame", help="check a board or card game endgame JSON")
    s.add_argument("file"); s.set_defaults(fn=cmd_endgame)
    s = sub.add_parser("scout", help="contested scouting roll that can return a false report")
    s.add_argument("--scout-mod", type=int, action="append", help="additive scout modifier, repeat")
    s.add_argument("--hide-mod", type=int, action="append", help="additive hider modifier, repeat")
    s.add_argument("--seed", type=int); s.set_defaults(fn=cmd_scout)
    s = sub.add_parser("exposure", help="failed saves per PC against staged thresholds")
    s.add_argument("--stages", required=True, help="failed-save counts that start each stage, e.g. 1,3,7,11,15")
    s.add_argument("--fails", action="append", help="PC=N failed saves; repeat")
    s.add_argument("--cured", action="append", help="a cured PC: count resets to 0"); s.set_defaults(fn=cmd_exposure)
    s = sub.add_parser("endings", help="every combination of world flags has an ending")
    s.add_argument("file"); s.set_defaults(fn=cmd_endings)
    s = sub.add_parser("legacy", help="check a legacy item's tiers: rising, bonus fits level, deeds plannable")
    s.add_argument("file"); s.set_defaults(fn=cmd_legacy)
    s = sub.add_parser("air", help="sealed-space air pool, breathers by effort, fires, vents, smoke layer")
    s.add_argument("--volume", type=float, required=True, help="cubic feet of the space (10 = one air unit)")
    s.add_argument("--breathers", default="rest:4", help="EFFORT:N,... with rest, work, fight")
    s.add_argument("--fires", type=int, default=0); s.add_argument("--vent", choices=list(AIR_VENT), default="sealed")
    s.add_argument("--ceiling", type=float, default=10); s.add_argument("--head", type=float, default=5.5)
    s.set_defaults(fn=cmd_air)
    s = sub.add_parser("collapse", help="cave-in cascade over adjacent cells, or --daily collapse placement")
    s.add_argument("file", nargs="?", help="JSON {cells: {A: [B, C], ...}}"); s.add_argument("--start")
    s.add_argument("--chance", type=int, default=60, help="d100 chance a neighbour falls at step 1")
    s.add_argument("--step", type=int, default=20, help="chance lost each step out (not with --rotten)")
    s.add_argument("--rotten", action="store_true", help="rotten rock: the chance stays flat")
    s.add_argument("--daily", action="store_true"); s.add_argument("--odds", type=int, default=20, help="--daily: 1 in N")
    s.add_argument("--seed", type=int); s.set_defaults(fn=cmd_collapse)
    s = sub.add_parser("explore", help="exploring turns: pace, tasks per PC, watch, lost DC")
    s.add_argument("file"); s.add_argument("--tasks", action="store_true", help="check the task roster (default)")
    s.add_argument("--lost-dc", type=int, default=15); s.add_argument("--map-cut", type=int, default=5)
    s.set_defaults(fn=cmd_explore)
    s = sub.add_parser("stash", help="where a keeper hides valuables")
    s.add_argument("--count", type=int, default=1); s.add_argument("--magic", type=int, default=10, help="percent warded")
    s.add_argument("--special", type=int, default=6, help="1 in N a special find"); s.add_argument("--seed", type=int)
    s.set_defaults(fn=cmd_stash)
    s = sub.add_parser("shop", help="check shop entries: quarter, keepers, customers, price line, quirk, hook")
    s.add_argument("file"); s.add_argument("--check", action="store_true", help="check (the default)")
    s.set_defaults(fn=cmd_shop)
    s = sub.add_parser("clues", help="clue tiers per fact: known, cheap, costly, never")
    s.add_argument("file"); s.add_argument("--tiers", action="store_true", help="check tiers (the default)")
    s.set_defaults(fn=cmd_clues)
    s = sub.add_parser("repair", help="stacked damage: diagnose, then repair worst first")
    s.add_argument("--stack", required=True, help="minor,major,destroyed")
    s.add_argument("--bonus", type=int, default=0); s.add_argument("--tries", type=int, default=3)
    s.add_argument("--seed", type=int); s.set_defaults(fn=cmd_repair)
    s = sub.add_parser("hire", help="wage for hired help by skill level (ours)")
    s.add_argument("--rate", type=int, required=True, help="skill level 0 or more")
    s.add_argument("--base", type=float, default=2); s.add_argument("--danger", action="store_true")
    s.add_argument("--days", type=int); s.set_defaults(fn=cmd_hire)
    s = sub.add_parser("act", help="gate quests: is min_level reachable from the other quests' XP")
    s.add_argument("file"); s.add_argument("--quests", action="store_true", help="check gates (the default)")
    s.set_defaults(fn=cmd_act)
    s = sub.add_parser("pcs", help="per-PC files (secrets, devices, owed, writeout); --drift levels")
    s.add_argument("file"); s.add_argument("--drift", action="store_true", help="levels against the party median")
    s.set_defaults(fn=cmd_pcs)
    s = sub.add_parser("rulings", help="append-only ruling log: add, list, --revisit, --find")
    s.add_argument("action", nargs="?", choices=["add", "list"], default="list")
    s.add_argument("--question"); s.add_argument("--call"); s.add_argument("--source"); s.add_argument("--date")
    s.add_argument("--revisit", action="store_true", help="add: flag for review; list: only flagged")
    s.add_argument("--find", help="list rulings mentioning this")
    s.add_argument("--file", default=str(Path(os.environ.get("TABLEWRIGHT_HOME") or Path.home() / ".tablewright") / "rulings.json"))
    s.set_defaults(fn=cmd_rulings)
    s = sub.add_parser("habitation", help="expected settlements and strongholds in a blank area")
    s.add_argument("--terrain", choices=list(HABITATION_RATE), required=True)
    s.add_argument("--area", type=float, required=True, help="square leagues")
    s.set_defaults(fn=cmd_habitation)
    s = sub.add_parser("street", help="who is around you on a city street")
    s.add_argument("--district", choices=list(STREET_DISTRICT), required=True)
    s.add_argument("--time", choices=list(STREET_TIME), required=True)
    s.add_argument("--season", choices=list(STREET_SEASON)); s.add_argument("--seed", type=int)
    s.set_defaults(fn=cmd_street)
    s = sub.add_parser("pockets", help="what someone carries, by district wealth")
    s.add_argument("--who", required=True, help="occupation")
    s.add_argument("--district", choices=list(POCKET_COUNT), required=True); s.add_argument("--seed", type=int)
    s.set_defaults(fn=cmd_pockets)
    s = sub.add_parser("building", help="a building: class by district, storeys, use; --promote to a ledger")
    s.add_argument("--district", choices=list(BUILDING_CLASS), required=True); s.add_argument("--seed", type=int)
    s.add_argument("--promote", help="why this building matters; numbers it in the ledger")
    s.add_argument("--ledger", default=str(Path(os.environ.get("TABLEWRIGHT_HOME") or Path.home() / ".tablewright") / "buildings.json"))
    s.set_defaults(fn=cmd_building)
    s = sub.add_parser("trial", help="an opposed court roll: days held, verdict, fine, sentence or debt servitude")
    s.add_argument("--crime", choices=list(TRIAL_CRIME), default="serious")
    s.add_argument("--advocate", type=int, default=0); s.add_argument("--prosecutor", type=int, default=0)
    s.add_argument("--witnesses", type=int, default=0); s.add_argument("--against", type=int, default=1)
    s.add_argument("--evidence", choices=list(TRIAL_EVIDENCE), default="weak")
    s.add_argument("--rank-gap", type=int, default=0, help="accused rank minus accuser rank")
    s.add_argument("--rank", type=int, choices=range(len(TRIAL_RANKS)), default=2, help="accused rank 0-5")
    s.add_argument("--purse", type=float); s.add_argument("--wage", type=float, default=10)
    s.add_argument("--seed", type=int); s.set_defaults(fn=cmd_trial)
    s = sub.add_parser("blaze", help="fire spreading over a building adjacency list")
    s.add_argument("file"); s.add_argument("--start", required=True); s.add_argument("--hours", type=int, default=6)
    s.add_argument("--brigade", type=int, default=0, help="bucket crews"); s.add_argument("--seed", type=int)
    s.set_defaults(fn=cmd_blaze)
    s = sub.add_parser("haggle", help="a hidden vendor price floor; --stalls N shops a district")
    s.add_argument("--base", type=float, required=True); s.add_argument("--stalls", type=int, default=1)
    for k in HAGGLE_MOD:
        s.add_argument("--" + k, action="store_true")
    s.add_argument("--offer", type=float); s.add_argument("--seed", type=int); s.set_defaults(fn=cmd_haggle)
    s = sub.add_parser("populate", help="lairs per hex with pre-play clashes; --migrate for a season")
    s.add_argument("--hexes", type=int, required=True); s.add_argument("--migrate", action="store_true")
    s.add_argument("--season", choices=list(POPULATE_SEASON)); s.add_argument("--cleared", help="cleared hex numbers")
    s.add_argument("--seed", type=int); s.set_defaults(fn=cmd_populate)
    s = sub.add_parser("invest", help="build a road, bridge, canal, inn, farm or tourism in the realm")
    s.add_argument("--kind", choices=list(INVEST), required=True); s.add_argument("--gp", type=float, required=True)
    s.add_argument("--years", type=int, default=5); s.add_argument("--no-upkeep", action="store_true")
    s.set_defaults(fn=cmd_invest)
    s = sub.add_parser("plague", help="plague spread between settlements; --mode fire or abandon")
    s.add_argument("file"); s.add_argument("--mode", choices=["plague", "fire", "abandon"], default="plague")
    s.add_argument("--start"); s.add_argument("--months", type=int, default=6)
    s.add_argument("--quarantine", action="store_true"); s.add_argument("--seed", type=int)
    s.set_defaults(fn=cmd_plague)
    s = sub.add_parser("odds", help="yes/no fact oracle with GM-set odds")
    s.add_argument("question"); g = s.add_mutually_exclusive_group()
    g.add_argument("--likely", action="store_true"); g.add_argument("--even", action="store_true")
    g.add_argument("--unlikely", action="store_true")
    s.add_argument("--shown", choices=list(ODDS_SHOWN), help="how the danger is described, apart from the true odds")
    s.add_argument("--roll", type=int); s.add_argument("--seed", type=int); s.set_defaults(fn=cmd_odds)
    s = sub.add_parser("cuts", help="split-party cut plan: tags, off-stage streaks, cliffhangers, knowledge rule")
    s.add_argument("file"); s.add_argument("--max-off", type=int, default=2, help="cuts a PC may sit out in a row")
    s.set_defaults(fn=cmd_cuts)
    s = sub.add_parser("contest", help="indirect contest between two sides; the loser becomes a hook")
    s.add_argument("--a", type=int, default=0); s.add_argument("--b", type=int, default=0)
    s.add_argument("--preset", choices=list(CONTEST_PRESETS)); s.add_argument("--rounds", type=int, default=3)
    s.add_argument("--seed", type=int); s.set_defaults(fn=cmd_contest)
    s = sub.add_parser("war", help="war plan lint: cause, goals, stop; --peace weekly sue-for-peace check")
    s.add_argument("file"); s.add_argument("--peace", action="store_true"); s.add_argument("--weeks", type=int, default=8)
    s.add_argument("--seed", type=int); s.set_defaults(fn=cmd_war)
    s = sub.add_parser("vp", help="victory points by duration; tally rolls into a named track (sf2e, ORC)")
    s.add_argument("--duration", choices=list(VP_DURATION), required=True)
    s.add_argument("--mode", choices=("accumulate", "diminish"), default="accumulate")
    s.add_argument("--rolls", help="cs,s,f,cf"); s.add_argument("--end", type=int); s.add_argument("--name", default="points")
    s.set_defaults(fn=cmd_vp)
    s = sub.add_parser("influence", help="influence NPC card; --rolls influence:s,discover:cf (sf2e, ORC)")
    s.add_argument("file"); s.add_argument("--rolls"); s.set_defaults(fn=cmd_influence)
    s = sub.add_parser("research", help="research library: caps, entry check, clock; --rolls Loc:s (sf2e, ORC)")
    s.add_argument("file"); s.add_argument("--rolls"); s.set_defaults(fn=cmd_research)
    s = sub.add_parser("infiltration", help="awareness track (--round s,f,cf) or heist --prep ledger (sf2e, ORC)")
    s.add_argument("file"); s.add_argument("--round", action="append"); s.add_argument("--prep", action="store_true")
    s.set_defaults(fn=cmd_infiltration)
    s = sub.add_parser("starship", help="cinematic starship scene card and scene XP (sf2e, ORC)")
    s.add_argument("file"); s.add_argument("--party-level", type=int); s.set_defaults(fn=cmd_starship)
    s = sub.add_parser("subsystem", help="spotlight: every PC has a listed skill; repeated checks")
    s.add_argument("--party", required=True); s.add_argument("--skills", required=True); s.add_argument("--checks")
    s.set_defaults(fn=cmd_subsystem)
    s = sub.add_parser("defeat", help="a losing foe's response by motive and mercy reputation")
    s.add_argument("--motive", choices=list(DEFEAT_W), required=True)
    s.add_argument("--mercy-rep", choices=list(MERCY_SHIFT), default="mid"); s.add_argument("--seed", type=int)
    s.set_defaults(fn=cmd_defeat)
    s = sub.add_parser("foeprep", help="foe card: weaknesses with shields, strengths with uses, reasons")
    s.add_argument("file"); s.set_defaults(fn=cmd_foeprep)
    s = sub.add_parser("threats", help="two independent threat sources and a partial-failure outcome")
    s.add_argument("file"); s.set_defaults(fn=cmd_threats)
    s = sub.add_parser("worldhop", help="visited world rated against home: time, magic, technology, ecology, quirk")
    s.add_argument("file"); s.set_defaults(fn=cmd_worldhop)
    s = sub.add_parser("tactics", help="5e foe tactics card from scores, HP, AC, speeds, skills, flags")
    s.add_argument("file"); s.add_argument("--json", action="store_true"); s.set_defaults(fn=cmd_tactics)
    s = sub.add_parser("licence", help="notices for the bundled tables")
    s.set_defaults(fn=lambda a: print(LICENCE))
    a = p.parse_args(argv)
    if isinstance(getattr(a, "party", None), int) and a.party < 1:
        die("party must be at least 1")
    a.fn(a)


if __name__ == "__main__":
    main()
