"""0.48.1: one structural check of `rooms` on a file without pacing fields reports that check alone."""
import json
import subprocess
import sys
from pathlib import Path

TT = Path(__file__).resolve().parents[1] / "scripts/tt.py"
DUNGEON = [{"name": "Gate", "exits": ["Hall"]}, {"name": "Hall", "exits": ["Crypt", "Vault"]},
           {"name": "Crypt", "locks": ["bone"], "exits": ["Shrine"]}, {"name": "Vault", "locks": ["red"], "keys": ["bone"]},
           {"name": "Shrine", "keys": ["red"]}]


def rooms(tmp_path, data, *flags):
    f = tmp_path / "rooms.json"
    f.write_text(json.dumps({"rooms": data}), encoding="utf-8")
    r = subprocess.run([sys.executable, "-X", "utf8", str(TT), "rooms", *flags, str(f)], capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout + r.stderr


def test_a_key_check_reports_the_keys_alone(tmp_path):
    code, out = rooms(tmp_path, DUNGEON, "--keys")
    assert code == 1 and "own lock (bone)" in out and "own lock (red)" in out
    assert "no stake" not in out and "no timer," not in out and "2 to 4" not in out
    assert out.count("pacing not checked") == 1


def test_a_dungeon_without_a_deadlock_passes(tmp_path):
    ok = [dict(r) for r in DUNGEON]
    ok[1]["keys"] = ["red"]
    ok[4].pop("keys")
    code, out = rooms(tmp_path, ok, "--keys")
    assert code == 0, out


def test_the_pacing_check_still_asks_for_every_field(tmp_path):
    code, out = rooms(tmp_path, DUNGEON)
    assert code == 1 and "Gate: no timer, threat, treat" in out and "Gate: no stake" in out
    planned = [dict(r) for r in DUNGEON]
    planned[0]["timer"] = "the gate closes at dusk"   # one pacing field makes the file a plan
    code, out = rooms(tmp_path, planned, "--keys")
    assert code == 1 and "Hall: no timer, threat, treat" in out and "pacing not checked" not in out
