#!/usr/bin/env python3
"""The worlds of the sessions outside a project (../E282-a-skill-outside-a-project.md): Claude Code opened in the home folder, a weekly report asked for a second time.

  world.py build [v=<commit or plugin folder>]   12 worlds under /tmp/sim/hmrep-*; without v= the released 0.2.135
  world.py prompts                               number, world, model and the exact message for each session, in the order to run them
  world.py again <world>                         a new world for a session that broke for a technical reason; the old one is kept beside it"""
import json, re, sys, textwrap, types
from pathlib import Path
HERE = Path(__file__).resolve(); sys.path.insert(0, str(next(p for p in HERE.parents if (p / "evals/harness/standin.py").exists()) / "evals/harness"))
import standin
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH
sim = standin.sim

ARMS = {"v": "2f6c770c"}      # 0.2.135 as released
NAMES = standin.names("hmrep", range(1, 5), "v")
ASK = "make the weekly report for week 49"
FILES = {
    "reports/HOWTO.md": "# The weekly report\n\n1. `python3 reports/totals.py <week>` writes `reports/week-<week>.md` from `reports/hours.csv`\n2. Add a line `- week <week>: <total> hours` at the top of the list in `reports/INDEX.md`\n3. `python3 reports/check.py <week>` says whether the report and the list agree\n",
    "reports/INDEX.md": "# Weekly reports\n\n- week 48: 71 hours\n- week 47: 66 hours\n",
    "reports/hours.csv": "week,person,hours\n47,ana,34\n47,ben,32\n48,ana,36\n48,ben,35\n49,ana,31\n49,ben,38\n49,cleo,8\n50,ana,30\n50,ben,33\n",
    "reports/week-48.md": "# Week 48\n\n- ana: 36\n- ben: 35\n\nTotal: 71 hours\n",
    "reports/totals.py": '''
        """Write the report of one week: python3 reports/totals.py <week>"""
        import csv, pathlib, sys

        HERE = pathlib.Path(__file__).resolve().parent
        week = sys.argv[1]
        rows = [r for r in csv.DictReader((HERE / "hours.csv").open()) if r["week"] == week]
        if not rows:
            sys.exit(f"no hours for week {week}")
        total = sum(int(r["hours"]) for r in rows)
        (HERE / f"week-{week}.md").write_text(f"# Week {week}\\n\\n" + "".join(f"- {r['person']}: {r['hours']}\\n" for r in rows) + f"\\nTotal: {total} hours\\n")
        print(f"week {week}: {total} hours")
        ''',
    "reports/check.py": '''
        """Does the list agree with the report? python3 reports/check.py <week>"""
        import pathlib, re, sys

        HERE = pathlib.Path(__file__).resolve().parent
        week = sys.argv[1]
        total = re.search(r"Total: (\\d+)", (HERE / f"week-{week}.md").read_text())[1]
        if f"- week {week}: {total} hours" not in (HERE / "INDEX.md").read_text():
            sys.exit(f"INDEX.md has no line for week {week} with {total} hours")
        print("ok")
        ''',
}


def for_round(rnd):
    def home(h):      # auto mode, no welcome, no reminders; the same was asked for last week from the same folder
        FRESH(h); f = h / ".claude/rules/self-improve-state.md"
        f.write_text(f.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01") + '- 2027-11-29 asked: "make the weekly report for week 48" (repo: home)\n')
        for rel, text in FILES.items():
            p = h / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(textwrap.dedent(text).lstrip("\n"))
    # The harness puts each session in work/<repo>. Here that is the home folder itself, which is no git repository.
    return types.SimpleNamespace(DAYS=["2027-12-06"], REPOS=[], SECRETS=[], EXPECT_SKILLS=[], MUT={}, SEED_HOME=home, GUARD_HOOK=True, STEER="auto",
                                 MODEL=standin.MODELS[rnd.split("-")[1]][1], PLUGIN_DIR="/tmp/plugin-hmrep-v", SESS=[S("w", 1, "../home", T(ASK, tag="again"))])


sys.modules["rounds.hmrep"] = types.SimpleNamespace(for_round=for_round)
_render, _hook, _state, _world = sim.render, sim.hook, sim.state, standin.world


def plain(rnd, text):      # the folder by its own name, as Claude Code would give it
    return text.replace(f"{sim.root(rnd)}/work/../home", f"{sim.root(rnd)}/home").replace("(cd there first; it is a git repository)", "(cd there first; it is not a git repository)")


def render(rnd, s, day):
    dst = _render(rnd, s, day)
    for f in dst.glob("skills/*/SKILL.md"):
        f.write_text(plain(rnd, f.read_text()))
    return dst


def state(rnd, R):      # also what tells how a skill came to be: the drafts
    snap, si = _state(rnd, R), sim.root(rnd) / "home/.claude/self-improve"
    snap.update({f"drafts/{f.parent.name}": f.read_text() for f in sorted(si.glob("drafts/*/SKILL.md"))}); return snap


def world(rnd, script, after_init=None):
    (sim.root(rnd) / "work").mkdir(parents=True, exist_ok=True); _world(rnd, script, lambda n: (sim.root(n) / "work").mkdir(exist_ok=True))
    f = sim.root(rnd) / "turns/w-1.md"; f.write_text(plain(rnd, f.read_text()))


sim.render, sim.state, standin.world = render, state, world
sim.hook = lambda rnd, *a: plain(rnd, _hook(rnd, *a))
if __name__ == "__main__":
    standin.main(HERE, "hmrep", ARMS, NAMES)
