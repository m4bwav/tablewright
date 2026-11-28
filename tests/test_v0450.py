import json

from test_tt import run


def jw(tmp_path, name, data):
    f = tmp_path / name
    f.write_bytes(json.dumps(data).encode("utf-8"))
    return f


def test_approach_premise_pantheon(tmp_path):
    r = run("approach", "--start", "site")
    assert "zoom-out" in r.stdout and "1. site" in r.stdout and "world: shape" in r.stdout and "can skip" in r.stdout
    assert "top-down" in run("approach", "--start", "world").stdout
    r = run("premise", "--clash", "3", "--seed", "4")
    assert r.returncode == 0 and r.stdout.count("\n") == 4 and "mix:" in r.stdout
    assert run("premise", "--clash", "5").returncode != 0
    r = run("pantheon", "--seed", "2", "--deities", "4")
    assert "relation:" in r.stdout and "deity 4:" in r.stdout and "creation:" in r.stdout
    assert run("pantheon", "--seed", "2").stdout == run("pantheon", "--seed", "2").stdout


def test_survey_colony_uplift(tmp_path):
    r = run("survey", "--hex", "0304", "--care", "careful", "--seed", "1")
    assert "error 0%" in r.stdout and "correct" in r.stdout and "player report" in r.stdout
    kinds = {run("survey", "--hex", str(h), "--care", "fast", "--seed", "3").stdout.split("-> ")[1].split("\n")[0]
             for h in range(30)}
    assert "correct" in kinds and len(kinds) > 1
    r = run("colony", "--unrest", "3")
    assert "6. coup" in r.stdout and "strike" in r.stdout and "<- now" in r.stdout
    col = {"month": 2, "food": 0, "shelter": 0, "goods": 0, "unrest": 5,
           "sectors": {"farming": 3, "industry": 2, "science": 1, "security": 2}}
    r = run("colony", "--turn", jw(tmp_path, "c.json", col), "--seed", "1")
    assert "politics: d6 + food -1" in r.stdout and "goods wear" in r.stdout and "unrest:" in r.stdout
    assert run("colony").returncode != 0
    r = run("uplift", "--teams", "3", "--tour", "--seed", "5")
    assert r.stdout.count("team ") >= 3 and "base team" in r.stdout and "tour:" in r.stdout


def test_loot_compose_lint_fit_hooks(tmp_path):
    r = run("loot", "--compose", "2730")
    assert "fewest rolls: 2 x 1000 gp, 2 x 250 gp, 4 x 50 gp, 3 x 10 gp" in r.stdout and "tolerance 10%" in r.stdout
    r = run("loot", "--compose", "3000", "--magic-first", "1200,500")
    assert "magic item 2: 500 gp" in r.stdout and "budget left: 1300" in r.stdout and "tolerance 20%" in r.stdout
    assert run("loot", "--compose", "100", "--magic-first", "500").returncode != 0
    hoard = {"items": [{"name": "coins", "read_aloud": "a heap of coins", "value": 120, "hidden": 0},
                       {"name": "ring", "read_aloud": "a ring sewn in the lining", "value": 400, "hidden": 2, "magic": True},
                       {"name": "map", "value": 5, "hidden": 1}]}
    f = jw(tmp_path, "h.json", hoard)
    r = run("loot", f, "--lint")
    assert r.returncode == 1 and "total: 525" in r.stdout and "no identify clue" in r.stdout
    assert "map: no read_aloud" in r.stdout and "order obvious to hidden" in r.stdout
    r = run("loot", f, "--fit", "lair", "--seed", "1")
    assert r.returncode == 0 and r.stdout.count("\n") == 3
    r = run("hooks", "--from-loot", f, "--seed", "1")
    assert "coins: former owner" in r.stdout and "ring:" in r.stdout and "map:" not in r.stdout
    assert run("hooks").returncode != 0


def test_deckcrawl_and_fallback(tmp_path):
    r = run("deckcrawl", "--seed", "7", "--rooms", "6")
    assert r.returncode == 0 and "room 6 door tier 3" in r.stdout and "[marked]" in r.stdout and "flight:" in r.stdout
    assert r.stdout == run("deckcrawl", "--seed", "7", "--rooms", "6").stdout
    plan = {"location": ["gate", "hall"], "occupant": [{"name": "guard"}], "treasure": []}
    r = run("deckcrawl", "--stack", jw(tmp_path, "p.json", plan))
    assert "location: 1. gate, 2. hall" in r.stdout and "treasure: empty" in r.stdout
    r = run("objective", jw(tmp_path, "q.json", {"goals": ["rescue the envoy"]}), "--fallback")
    assert "single goal" in r.stdout
    r = run("objective", jw(tmp_path, "q2.json", {"goals": ["a", "b", "c"], "need": 2}), "--fallback")
    assert r.returncode == 0 and "warn" not in r.stdout
