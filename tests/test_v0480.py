import re

import pytest
from test_tt import TT, run

ROOT = TT.parents[1]
SKILL = ROOT / "skills" / "tablewright"


@pytest.fixture(scope="module")
def commands():
    """name -> help line, as `tt.py --help` prints them"""
    part = run("--help").stdout.split("positional arguments:", 1)[1].split("\noptions:", 1)[0]
    return dict(re.findall(r"(?m)^    ([a-z][\w-]*)(?:  +|\n {10,})(\S.*)$", part))


def sections():
    text = (SKILL / "references" / "commands.md").read_text(encoding="utf-8")
    parts = re.split(r"(?m)^### (.*)$", text)
    return dict(zip(parts[1::2], (re.split(r"(?m)^## ", p)[0].strip() for p in parts[2::2])))


def test_help_has_a_line_for_every_command(commands):
    import ast
    names = {n.args[0].value for n in ast.walk(ast.parse(TT.read_text(encoding="utf-8")))
             if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "add_parser" and n.args and isinstance(n.args[0], ast.Constant)}
    assert len(names) > 170
    assert not names - set(commands)
    assert "option_strings" not in run("--help").stdout  # a bare % in a help text prints argparse's own dict
    assert "20% slack" in commands["cadence"]


def test_every_command_has_notes(commands):
    notes = sections()
    assert not set(commands) - set(notes)
    assert set(notes) - set(commands) == {"advice"}
    assert not [n for n, t in notes.items() if len(t) < 20]


def test_skill_names_every_command_once_and_stays_short(commands):
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    table = re.findall(r"(?m)^\| [^|]+ \| ([a-z][^|]+) \|$", text)
    named = [n for row in table for n in row.split(", ")]
    assert sorted(named) == sorted(commands)
    assert len(text.encode("utf-8")) < 12000


def test_about_prints_only_what_was_asked():
    r = run("about", "riot", "vp")
    assert r.returncode == 0
    assert "riot: a riot as component mobs" in r.stdout and "--duration quick|long" in r.stdout
    assert "tt.py spree" not in r.stdout and len(r.stdout) < 2000
    assert "Fights: encounter, budget" in run("about").stdout
    bad = run("about", "rums")
    assert bad.returncode == 2 and "rumors" in bad.stderr


def test_links_in_the_notes_exist():
    for f in [SKILL / "SKILL.md", *(SKILL / "references").glob("*.md")]:
        for target in re.findall(r"\]\(([^)#:]+)\)", f.read_text(encoding="utf-8")):
            assert (f.parent / target).resolve().exists(), (f.name, target)
