import json

from test_tt import run


def jw(tmp_path, name, data):
    f = tmp_path / name
    f.write_bytes(json.dumps(data).encode("utf-8"))
    return f


def test_vp_duration_and_tally():
    r = run("vp", "--duration", "long", "--rolls", "cs,cs,s,s,s,s")
    assert "end point 7-10" in r.stdout and "thresholds 4" in r.stdout and "ORC License" in r.stdout
    assert "(threshold 4)" in r.stdout and "done: points reached the end point after 5" in r.stdout
    r = run("vp", "--duration", "quick", "--mode", "diminish", "--rolls", "cs,s,f", "--name", "hull")
    assert "roll 1 cs: hull 1" in r.stdout and "done: hull" in r.stdout
    assert "thresholds 10, 20, 30, 40" in run("vp", "--duration", "forefront", "--end", "50").stdout
    assert run("vp", "--duration", "long", "--rolls", "x").returncode == 2


def test_influence(tmp_path):
    card = {"name": "Envoy", "perception": 20, "will": 22, "discovery": {"perception": 18},
            "skills": {"diplomacy": 18, "deception": 22}, "thresholds": [{"points": 2, "concession": "listens"},
            {"points": 4, "concession": "signs"}], "resistances": ["threats"], "weaknesses": ["art"],
            "rounds": 2, "phases": ["soup", "dessert"]}
    r = run("influence", jw(tmp_path, "c.json", card), "--rolls", "influence:cs,discover:cf,influence:cs")
    assert r.returncode == 0 and "concedes: listens" in r.stdout and "FALSE INFO" in r.stdout and "concedes: signs" in r.stdout
    r = run("influence", jw(tmp_path, "d.json", {"name": "X", "thresholds": [{"points": 4}, {"points": 2}]}))
    assert r.returncode == 1 and "no skills" in r.stdout and "thresholds not rising" in r.stdout


def test_research(tmp_path):
    lib = {"topic": "Relic", "clock": "8 hours", "thresholds": [{"rp": 2, "reveal": "origin", "backstory": True},
           {"rp": 5, "reveal": "weakness"}], "locations": [{"name": "Archive", "max_rp": 3,
           "checks": [{"skill": "society", "dc": 15}, {"skill": "arcana", "dc": 22}]}, {"name": "Vault", "max_rp": 3}],
           "events": [{"at": 2, "text": "guards wake"}]}
    r = run("research", jw(tmp_path, "l.json", lib), "--rolls", "archive:cs,archive:cs,vault:cf")
    assert r.returncode == 0 and "(capped, move on)" in r.stdout and "event at 2: guards wake" in r.stdout
    assert "false discovery" in r.stdout and "reveals: origin" in r.stdout
    bad = dict(lib, clock=None, locations=[{"name": "A", "max_rp": 1, "checks": [{"dc": 20}]}],
               thresholds=[{"rp": 2}, {"rp": 5, "backstory": True}])
    r = run("research", jw(tmp_path, "b.json", bad))
    assert r.returncode == 1 and "below the top threshold 5" in r.stdout and "no clock or rival" in r.stdout
    assert "backstory belongs" in r.stdout and "no low-DC" in r.stdout


def test_infiltration_awareness(tmp_path):
    plan = {"objectives": [{"name": "Gate", "needed": 3, "obstacles": [{"name": "guard", "points": 2}, {"name": "lock", "points": 1}]}]}
    f = jw(tmp_path, "p.json", plan)
    r = run("infiltration", f, "--round", "s,f", "--round", "cf,cf", "--round", "s")
    assert "round 1: awareness 2" in r.stdout and "round 2: awareness 7 (raise DCs" in r.stdout
    assert "warn: Gate: obstacles offer 3 point(s) for 3 needed" in r.stdout and "fails at awareness 6" in r.stdout
    assert "failed: awareness 7 reached 6" in r.stdout


def test_infiltration_prep(tmp_path):
    plan = {"objectives": [{"needed": 2}], "prep": {"days_cap": 2, "activities_cap": 1,
            "days": [{"activity": "case", "result": "s"}, {"activity": "bribe", "result": "f"}, {"activity": "case", "result": "cf"}]}}
    r = run("infiltration", jw(tmp_path, "p.json", plan), "--prep")
    assert r.returncode == 1 and "3 prep days past the cap of 2" in r.stdout and "dud" in r.stdout and "poisoned" in r.stdout
    assert "edge 3" in r.stdout and "every 4" in r.stdout


def test_starship(tmp_path):
    sc = {"name": "Ambush", "roles": ["pilot", "gunner", "engineer", "science"], "victory": "destroy the raider",
          "ending": "escape", "threats": [{"name": "raider", "routine": "strafe"}], "level": 5, "party_level": 4}
    r = run("starship", jw(tmp_path, "s.json", sc))
    assert r.returncode == 0 and "scene XP: 60" in r.stdout
    assert "design at party level -1 to +1" in run("starship", jw(tmp_path, "s.json", sc), "--party-level", "2").stdout
    r = run("starship", jw(tmp_path, "t.json", dict(sc, roles=["pilot"], threats=[{"name": "x"}])))
    assert r.returncode == 1 and "1 role(s)" in r.stdout and "threat x: no routine" in r.stdout


def test_subsystem(tmp_path):
    party = [{"name": "Ana", "skills": {"diplomacy": 7}}, {"name": "Bo", "skills": {"athletics": 5}}]
    f = jw(tmp_path, "p.json", party)
    r = run("subsystem", "--party", f, "--skills", "diplomacy,society", "--checks", "ana:diplomacy,ana:diplomacy")
    assert r.returncode == 1 and "Bo: none of the listed skills" in r.stdout and "repeats back to back" in r.stdout
    assert run("subsystem", "--party", f, "--skills", "diplomacy,athletics").returncode == 0


def test_defeat():
    r = run("defeat", "--motive", "compelled", "--seed", "2")
    assert "flee 0%" in r.stdout and "result: flee" not in r.stdout
    r = run("defeat", "--motive", "coerced", "--mercy-rep", "high", "--seed", "1")
    assert "surrender 25%" in r.stdout and "result:" in r.stdout


def test_foeprep(tmp_path):
    ok = {"name": "Lich", "weaknesses": [{"what": "phylactery", "shield": "maze", "why": "paranoid"}],
          "strengths": [{"what": "spells", "use": "opens from range", "why": "scholar"}]}
    assert run("foeprep", jw(tmp_path, "a.json", ok)).returncode == 0
    r = run("foeprep", jw(tmp_path, "b.json", {"weaknesses": [{"what": "fire"}]}))
    assert r.returncode == 1 and "weakness fire: no shield" in r.stdout and "no strengths" in r.stdout


def test_adventure_kinds(tmp_path):
    sc = {"scenes": [{"name": "a", "kind": "surprise"}, {"name": "b", "kind": "surprise"},
                     {"name": "c", "kind": "deception"}, {"name": "d", "kind": "trap"}]}
    r = run("adventure", jw(tmp_path, "a.json", sc), "--kinds", "--level", "14")
    assert "surprise: 2" in r.stdout and "2 surprises" in r.stdout and "no honest interaction" in r.stdout
    assert "damage-only trap at level 14" in r.stdout
    assert run("adventure", jw(tmp_path, "b.json", {"scenes": [{"kind": "brawl"}]}), "--kinds").returncode == 1


def test_threats(tmp_path):
    r = run("threats", jw(tmp_path, "t.json", {"threats": [{"name": "cult", "source": "god"}, {"name": "priest", "source": "god"}]}))
    assert "1 threat source(s)" in r.stdout and "no partial_failure" in r.stdout
    ok = {"threats": [{"source": "god"}, {"source": "rival guild"}], "partial_failure": "the town burns but stands"}
    assert "warn" not in run("threats", jw(tmp_path, "u.json", ok)).stdout


def test_villain_proxies(tmp_path):
    f = tmp_path / "v.md"
    f.write_text("## Vex\nproxy: a hired captain\ntarget: the party's inn\ndiversion: sets the docks alight\nedge: a spare body\n"
                 "## Mor\nwants: crown\n", encoding="utf-8")
    r = run("villain", f, "--proxies")
    assert r.returncode == 1 and "vex:" not in r.stdout.lower()
    assert "mor: no proxy:" in r.stdout.lower() and "no edge:" in r.stdout


def test_worldhop(tmp_path):
    ok = {"name": "Glass", "time": "faster", "magic": "lower", "technology": "same", "ecology": "strange",
          "quirk": "no shadows", "powers_changed": ["fire spells"]}
    assert run("worldhop", jw(tmp_path, "w.json", ok)).returncode == 0
    r = run("worldhop", jw(tmp_path, "x.json", {"name": "Y", "time": "slow"}))
    assert r.returncode == 1 and "no magic" in r.stdout and "no quirk" in r.stdout and "no powers_changed" in r.stdout


def test_fightcard_template(tmp_path):
    t = {"focus": "brute", "entry_side": "north", "start_spots": ["altar"], "supports": [{"role": "sniper", "counters": "healer"}]}
    d = {"fights": [{"name": "A", "template": t}, {"name": "B", "template": t},
                    {"name": "C", "template": {"focus": "caster"}, "keyed_to_pcs": True}]}
    r = run("fightcard", jw(tmp_path, "f.json", d), "--template")
    assert "B: focus brute repeats" in r.stdout and "never scouted" in r.stdout and "C: template has no supports" in r.stdout
    assert r.returncode == 1


def test_rooms_showcase(tmp_path):
    rooms = {"rooms": [{"name": "Hall", "features": ["pillars", "pit"], "terrain": ["stairs"], "fights": [{"name": "rats", "threat": 1}]},
                       {"name": "Cell", "fights": [{"name": "boss", "threat": 5, "climax": True}]}]}
    r = run("rooms", jw(tmp_path, "r.json", rooms), "--showcase")
    assert "Hall has the most features but none of the top-threat" in r.stdout and "climax boss sits in a bare room" in r.stdout


def test_site_signs(tmp_path):
    d = {"factions": [{"name": "Rats", "rooms": ["den"], "signs": [{"where": "den", "what": "gnawed bones"}]},
                      {"name": "Cult", "rooms": ["shrine"], "signs": [{"where": "hall", "what": "graffiti"}]}]}
    r = run("site", jw(tmp_path, "s.json", d), "--signs")
    assert "Rats: no signs outside its rooms" in r.stdout and "Cult" not in r.stdout.replace("ok:", "")


def test_npcs_cast(tmp_path):
    r = run("npcs", "--cast", "--roll", "2", "--seed", "4")
    assert r.stdout.startswith("cast role: ") and " + " in r.stdout
    d = {"cast": [{"name": "Gob", "hostile": True}]}
    r = run("npcs", jw(tmp_path, "c.json", d), "--cast")
    assert "no non-hostile figure" in r.stdout and "Gob: no if_never" in r.stdout


def test_prep_secret(tmp_path):
    d = {"pcs": [{"name": "Ana", "ac": 18, "fort": 5, "ref": 7, "will": 4, "perception": 6, "search": 8},
                 {"name": "Bo", "ac": 16}], "traps": [{"name": "pit", "dc": 20}, {"name": "rune", "dc": 25, "reason": "hidden by magic"}]}
    r = run("prep", jw(tmp_path, "p.json", d), "--secret")
    assert "party take-10 search: 18" in r.stdout and "Bo: missing fort" in r.stdout
    assert "trap pit: DC 20 above" in r.stdout and "rune" not in r.stdout.split("party take-10")[1]


def test_licence_names_sf2e_gm_core():
    assert "Starfinder 2e GM Core, Paizo, ORC License" in run("licence").stdout
