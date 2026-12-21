import json

from test_tt import run


def card(tmp_path, foe):
    f = tmp_path / "f.json"
    f.write_text(json.dumps({"foes": [foe]}), encoding="utf-8")
    r = run("tactics", f, "--json")
    return r, json.loads(r.stdout)["foes"][0]


def S(st, dx, cn, it=10, ws=10, ch=10, **kw):
    return dict(str=st, dex=dx, con=cn, int=it, wis=ws, cha=ch, hp=50, ac=13, **kw)


def test_roles(tmp_path):
    cases = [
        (S(16, 12, 16), "brute"),
        (S(16, 14, 12), "shock attacker"),
        (S(10, 16, 12, ranged=True), "sniper"),
        (S(10, 16, 12), "shock attacker"),
        (S(12, 16, 14), "skirmisher"),
        (S(8, 14, 12, it=17), "artillery caster"),
        (S(8, 10, 14, ws=17), "support caster"),
        (S(8, 12, 10, ch=17, skills={"Persuasion": 5}), "parley-first"),
        (S(6, 10, 8), "avoider"),
    ]
    for foe, role in cases:
        assert card(tmp_path, foe)[1]["role"] == role, (foe, role)


def test_bands(tmp_path):
    c = card(tmp_path, S(16, 12, 16, it=6, ws=14))[1]
    assert c["tactics"].startswith("instinct") and "sure" in c["targets"]
    c = card(tmp_path, S(16, 12, 16, it=14, ws=9))[1]
    assert "weak spots" in c["tactics"] and c["targets"] == "nearest or first seen"


def test_retreat_flags(tmp_path):
    assert card(tmp_path, S(16, 12, 16))[1]["retreat_hp"] == 20
    assert card(tmp_path, S(10, 16, 12, ranged=True))[1]["retreat_hp"] == 35
    assert card(tmp_path, S(16, 12, 16, flags=["cautious"]))[1]["retreat_hp"] == 35
    for fl in ("fanatic", "mindless"):
        c = card(tmp_path, S(16, 12, 16, flags=[fl]))[1]
        assert c["retreat"] == "never" and c["retreat_hp"] is None
    assert "3 rounds" in card(tmp_path, S(16, 14, 12))[1]["retreat"]


def test_retreat_style_and_opening(tmp_path):
    assert card(tmp_path, S(16, 12, 16, speed={"walk": 40}))[1]["retreat_style"] == "Dash"
    f = S(16, 12, 16)
    f["ac"] = 17
    assert card(tmp_path, f)[1]["retreat_style"].startswith("Dodge")
    assert "fly" in card(tmp_path, S(16, 12, 16, speed={"walk": 30, "fly": 60}))[1]["retreat_style"]
    assert card(tmp_path, S(16, 12, 16))[1]["retreat_style"] == "Disengage"
    assert "ambush" in card(tmp_path, S(16, 12, 16, skills={"perception": 3, "stealth": 4}))[1]["opening"]
    assert "Hide" in card(tmp_path, S(10, 16, 12, flags=["bonus_hide"]))[1]["opening"]


def test_typed_role_mismatch_and_text(tmp_path):
    r, c = card(tmp_path, S(16, 12, 16, role="sniper"))
    assert r.returncode == 1 and "scores read as brute" in c["warnings"][0]
    f = tmp_path / "g.json"
    f.write_text(json.dumps([S(16, 12, 16, role="brute")]), encoding="utf-8")
    r = run("tactics", f)
    assert r.returncode == 0 and "5e stat blocks only" in r.stdout and "book rule, unverified" in r.stdout
    f.write_text("[]", encoding="utf-8")
    assert run("tactics", f).returncode == 2
