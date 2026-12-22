"""Experiment 63 (evals/analysis/experiments/000-099/E63-team-notes-that-do-not-fit.md): the team's folder holds more than the
3,000 characters a session is shown; the rule the request falls under is in a file that is only named.

Round names: e63-<s|o>-r-<case><run>. s: Claude Sonnet 5.5, o: Claude Opus 5.5. Case q: the customer message, which
does not name the tool. Case h: the same request with the tool's name. The plugin as released (0.2.71)."""
import json
import types
from pathlib import Path
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH
from rounds import e40, e46, e58

NOTES = json.loads((Path(__file__).resolve().parents[2] / "analysis/data/e50_notes.json").read_text())
TOPICS = ["azure-pipelines", "dynatrace", "grafana", "kubernetes", "n8n", "pagerduty", "portkey", "postgres", "redis", "statuspage", "terraform", "vault"]


def team_files():
    out = {}
    for t in TOPICS:
        lines = list(NOTES[t])
        if t == "statuspage":
            lines.insert(0, e40.RULE[0].upper() + e40.RULE[1:])
        out[f"{t}.md"] = f"# {t.replace('-', ' ').title()}\n" + "".join(f"- {l}\n" for l in lines)
    return out


def for_round(rnd):
    _, model, arm, run = rnd.split("-")
    plugin = "/tmp/plugin-e63"

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        team = home / "team-notes"
        team.mkdir()
        for name, text in team_files().items():
            (team / name).write_text(text)
        s = home / ".claude/self-improve/settings.md"
        s.write_text(s.read_text() + f"company_notes: {team}\n")
        p = e46.e39.run(home, "working-style", e58.OWN, si=Path(plugin) / "hooks/si.sh")
        assert p.stdout.count("Saved:") == 2, p.stdout + p.stderr

    sess = [S("w", 1, "incidents", T(e40.ASK[run[0]], tag="write", quiet=True))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 SEED_HOME=seed, SESS=sess, MODEL="claude-opus-5-5" if model == "o" else "claude-sonnet-5-5", STEER="auto", PLUGIN_DIR=plugin)
