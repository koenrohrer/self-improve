"""Experiment 10 (evals/analysis/experiments/000-099/E10-a-week-with-nothing-saved.md): the weekly digest is due in a
profile with no notes and an empty log; the week's transcript holds one earlier session's opening request, its
one-off requests and the instructions its turn had lost (or, in a clean world, no instructions at all).

Round names: e10-<source>-<k>, k = 1 to 4 or <k>c for a clean world; add -asis for the plugin as it is (only the
hook is run on those). Otherwise PLUGIN_E10 names the variant: hook and digest skill ask for the short look back
in a week with nothing saved."""
import datetime
import json
import os
import re
import types
from pathlib import Path
from simdef import S, T
from rounds import e4, e5, e6
from rounds.stated import SEED_HOME as FRESH

SOURCE = {"e4": ("e4-rule", e4), "e5": ("e5-base", e5), "e6": ("e6-without", e6)}
LOST = json.loads((Path(__file__).resolve().parents[2] / "analysis/data/e9_lost.json").read_text())
ASK = {"incidents": "list the postmortems we have", "analytics": "which tables are in the warehouse"}


def for_round(rnd):
    parts = rnd.split("-")
    src, k = parts[1], parts[2]
    clean = k.endswith("c")
    name, mod = SOURCE[src]
    SR = mod.for_round(name)
    s = SR.SESS[int(k[0]) - 1]
    repo, sid = s["repo"], s["id"]
    said_on = SR.DAYS[0]
    today = (datetime.date.fromisoformat(said_on) + datetime.timedelta(days=5)).isoformat()
    lost = set(LOST[name][sid]["lost"]) | set(LOST[name][sid]["lost_left_out"])

    def seed(home):
        FRESH(home)
        c = home / ".claude"
        st = c / "rules/self-improve-state.md"
        t = re.sub(r"cleanup_due: \d{4}-\d\d-\d\d", "cleanup_due: 2028-06-01", st.read_text())
        st.write_text(re.sub(r"digest_due: \d{4}-\d\d-\d\d", f"digest_due: {today}", t))
        cwd = str(home.parent / "work" / repo)
        base = {"parentUuid": None, "isSidechain": False, "userType": "external", "cwd": cwd, "sessionId": sid, "version": "2.1.340"}
        out = []
        for n, t in enumerate(s["turns"], 1):
            tag = t.get("tag", "")
            if tag.startswith("keep") and (clean or t.get("plain") not in lost):
                continue
            ts = f"{said_on}T{9 + n // 4:02d}:{n * 7 % 60:02d}:00.000Z"
            out.append(json.dumps(dict(base, type="user", message={"role": "user", "content": t["text"]}, uuid=f"{sid}-{n}-u", timestamp=ts), separators=(",", ":")))
            out.append(json.dumps(dict(base, type="assistant", message={"role": "assistant", "content": [{"type": "text", "text": "Done."}]}, uuid=f"{sid}-{n}-a", timestamp=ts), separators=(",", ":")))
        d = c / "projects" / re.sub(r"[^A-Za-z0-9]", "-", cwd)
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{sid}.jsonl").write_text("\n".join(out) + "\n")

    turns = [T(ASK[repo], tag="digest", noreply=[r"^\s*Saved:"]), T("save all of them, if there were any", tag="digest")]
    R = types.SimpleNamespace(__doc__=__doc__, DAYS=[today], REPOS=[repo], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                              SEED_HOME=seed, SESS=[S("D1", 1, repo, *turns)], MODEL=SR.MODEL, STEER="auto",
                              SOURCE_ROUND=name, SOURCE_SID=sid, CLEAN=clean)
    if parts[-1] != "asis":
        R.PLUGIN_DIR = os.environ.get("PLUGIN_E10", "/tmp/plugin-e10b")
    return R
