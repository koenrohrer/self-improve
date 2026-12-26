"""Experiment 347 (dev/drafts/worker-line/plan.md): the line for a starting subagent as released, and a shorter one.

Round names: e347-<s|h>-<arm><world>-<case><run>. Arm r, 0.2.138; arm v, the shorter line. World l: Claude Code has given the
worker the files in ~/.claude/rules, as it does for most; world b: it has not (an agent with omitClaudeMd). Case m on Sonnet: a message
for customers that three rules hold for, one in the team's folder, one loaded that calls for a number nobody gave, one in a
topic that is not loaded. Case c on Haiku: experiment 54's sorting task, for which no note is needed."""
import os, sys, types
from pathlib import Path
from simdef import S, T
from rounds import e40, e46, e48, e54
from rounds.stated import SEED_HOME as FRESH

PLUGINS = {a: os.environ.get("PLUGIN_E347" + a.upper(), "/tmp/plugin-e347" + a) for a in "rv"}
TEAM = "# Team conventions\n- Customer messages are signed \"The Platform Team\", never with a person's name\n- Every change to shared config gets a second reviewer\n"
NUMBER = "every message to customers about an outage names our incident number in its first line, like 'Incident <number>:'"
ROUNDS = [f"e347-s-{a}l-m{n}" for n in range(1, 9) for a in ("rv" if n % 2 else "vr")] + [f"e347-s-vb-m{n}" for n in range(1, 7)] + [f"e347-h-vl-c{n}" for n in range(1, 5)]


def for_round(rnd):
    _, model, aw, run = rnd.split("-")
    plugin = PLUGINS[aw[0]]

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        e40.build(home, Path(plugin) / "hooks/si.sh", seed=346 + int(run[1:]))
        p = e46.e39.run(home, "conventions", [NUMBER], si=Path(plugin) / "hooks/si.sh")
        assert p.stdout.count("Saved:") == 1, p.stdout + p.stderr
        team = home / "team-notes"
        team.mkdir()
        (team / "conventions.md").write_text(TEAM)
        s = home / ".claude/self-improve/settings.md"
        s.write_text(s.read_text() + f"company_notes: {team}\n")

    task = T(e54.BRIEF if run[0] == "c" else e48.BRIEF, tag="sort" if run[0] == "c" else "brief", quiet=True)
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={}, SEED_HOME=seed, SESS=[S("w", 1, "incidents", task)],
                                 MODEL="claude-haiku-5-5" if model == "h" else "claude-sonnet-5-6", STEER="auto", PLUGIN_DIR=plugin, SUBAGENT={"b": "bare", "l": "loaded"}[aw[1]])
