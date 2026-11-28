from test_tt import run


def test_pacts_reckonings_address():
    r = run("rumors", "--pacts", "3", "--seed", "1")
    assert r.returncode == 0 and r.stdout.count("pact rumour") == 3 and "unconfirmed" in r.stdout
    assert run("rumors", "--pacts", "2", "--seed", "5").stdout == run("rumors", "--pacts", "2", "--seed", "5").stdout
    r = run("calendar", "--reckonings", "--seed", "2")
    assert "Elder Count: offset +1430" in r.stdout and "clue: an old text dated" in r.stdout
    r = run("talk", "--address")
    assert "your grace" in r.stdout and "flattery" in r.stdout and "-1 rapport" in r.stdout


def test_city_tithe_item_lore_twist():
    r = run("citychange", "--festival", "--yearly", "--seed", "3")
    assert "festival card:" in r.stdout and "yearly event:" in r.stdout
    assert run("citychange").returncode != 0
    r = run("upkeep", "--tithe", "--seed", "4")
    assert "escort job" in r.stdout and "threat" in r.stdout and " gp" in r.stdout
    r = run("item", "--look", "--seed", "1")
    assert "look:" in r.stdout and "limit:" in r.stdout and "hint:" in r.stdout
    assert "cosmic" in run("lore", "--seeds", "myth", "--seed", "1").stdout
    assert "mortal deeds" in run("lore", "--seeds", "saga").stdout
    assert "briefing twist:" in run("twist", "--briefing", "--seed", "2").stdout


def test_law_riot_spree():
    r = run("settlement", "--law", "--enforce", "4", "--blind", "0", "--outlawry")
    assert "fairness" in r.stdout and "deserving party" in r.stdout and "+30%" in r.stdout
    assert "weapon carry:" in r.stdout and "spell use:" in r.stdout and "bounty hunters" in r.stdout
    r = run("riot", "--mobs", "3", "--boiling", "--roll", "37", "--seed", "1")
    assert "DC 25" in r.stdout and "2 mob(s) dispersed, 1 left" in r.stdout and "guard response" in r.stdout
    r = run("spree", "--cause", "jailed boss")
    assert "only be patched" in r.stdout and "deal" in r.stdout and "questions:" in r.stdout
