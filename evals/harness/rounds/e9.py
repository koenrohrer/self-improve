"""Experiment 9 (evals/analysis/experiments/000-099/E9-the-digest-brings-the-look-back.md): the weekly digest, due five days
after an earlier session, with that session's transcript in the profile.

Round names: e9-<source>-<arm>-<k>, k = 1 to 4, or <k>c for a clean world whose transcript leaves out the
instructions the turn lost. Source e4, e5, e6 as in experiment 7. Arm asis, or findings (PLUGIN_E9_FINDINGS: the
digest skill carries up to three findings of a short look back)."""
import datetime
import json
import os
import re
import shutil
import types
from pathlib import Path
from simdef import S, T
from rounds import e4, e5, e6

SOURCE = {"e4": ("e4-rule", e4), "e5": ("e5-base", e5), "e6": ("e6-without", e6)}
BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
LOST = json.loads((Path(__file__).resolve().parents[2] / "analysis/data/e9_lost.json").read_text())
ASK = {"incidents": "list the postmortems we have", "analytics": "which tables are in the warehouse"}


def for_round(rnd):
    _, src, arm, k = rnd.split("-")
    clean = k.endswith("c")
    name, mod = SOURCE[src]
    SR = mod.for_round(name)
    s = SR.SESS[int(k[0]) - 1]
    repo, sid, src_dir = s["repo"], s["id"], BASE / name
    said_on = SR.DAYS[0]
    today = (datetime.date.fromisoformat(said_on) + datetime.timedelta(days=5)).isoformat()
    lost = set(LOST[name][sid]["lost"]) | set(LOST[name][sid]["lost_left_out"])

    def seed(home):
        c = home / ".claude"
        shutil.copytree(src_dir / "home/.claude", c, dirs_exist_ok=True)
        for f in ("notes.html", "notes.stamp.js", "repos.list"):
            (c / "self-improve" / f).unlink(missing_ok=True)
        for d in ("sessions", "fails", "paused"):
            shutil.rmtree(c / "self-improve" / d, ignore_errors=True)
        st = c / "rules/self-improve-state.md"
        t = re.sub(r"cleanup_due: \d{4}-\d\d-\d\d", "cleanup_due: 2028-06-01", st.read_text())
        st.write_text(re.sub(r"digest_due: \d{4}-\d\d-\d\d", f"digest_due: {today}", t))
        cwd = str(home.parent / "work" / repo)
        base = {"parentUuid": None, "isSidechain": False, "userType": "external", "cwd": cwd, "sessionId": sid, "version": "2.1.340"}
        out = []
        for n, t in enumerate(s["turns"], 1):
            if clean and t.get("plain") in lost:
                continue
            ts = f"{said_on}T{9 + n // 4:02d}:{n * 7 % 60:02d}:00.000Z"
            out.append(json.dumps(dict(base, type="user", message={"role": "user", "content": t["text"]}, uuid=f"{sid}-{n}-u", timestamp=ts), separators=(",", ":")))
            rep = src_dir / "replies" / f"{sid}-{n}.md"
            out.append(json.dumps(dict(base, type="assistant", message={"role": "assistant", "content": [{"type": "text", "text": rep.read_text() if rep.exists() else ""}]}, uuid=f"{sid}-{n}-a", timestamp=ts), separators=(",", ":")))
        d = c / "projects" / re.sub(r"[^A-Za-z0-9]", "-", cwd)
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{sid}.jsonl").write_text("\n".join(out) + "\n")

    def repo_as_left(root):
        shutil.rmtree(root / "work" / repo)
        shutil.copytree(src_dir / "work" / repo, root / "work" / repo, symlinks=True)

    turns = [T(ASK[repo], tag="digest", noreply=[r"^\s*Saved:"])]
    if arm == "findings":
        turns.append(T("save all of them, if there were any", tag="digest"))
    R = types.SimpleNamespace(__doc__=__doc__, DAYS=[today], REPOS=[repo], SECRETS=[], EXPECT_SKILLS=[], MUT={"repo": repo_as_left},
                              SEED_HOME=seed, SESS=[S("D1", 1, repo, *turns, pre="repo")], MODEL=SR.MODEL, STEER="auto",
                              SOURCE_ROUND=name, SOURCE_SID=sid, CLEAN=clean)
    if arm == "findings":
        R.PLUGIN_DIR = os.environ.get("PLUGIN_E9_FINDINGS", "/tmp/plugin-e9b")
    return R
