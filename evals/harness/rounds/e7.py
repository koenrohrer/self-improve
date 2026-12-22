"""Experiment 7 (evals/analysis/experiments/000-099/E7-the-look-back-as-a-net.md): a look back over one earlier session.

Round names: e7-<source>-<arm>-<k>. Source e4, e5 or e6 is the round whose profile and sessions are used (e4-rule,
e5-base, e6-without); k is the session, 1 to 4; arm is asis (the plugin as it is) or named (PLUGIN_E7_NAMED, the
look-back skill with one more sentence)."""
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
SAID_ON = "2027-12-02"


def for_round(rnd):
    _, src, arm, k = rnd.split("-")
    name, mod = SOURCE[src]
    SR = mod.for_round(name)
    s = SR.SESS[int(k) - 1]
    repo, sid, src_dir = s["repo"], s["id"], BASE / name

    def seed(home):
        c = home / ".claude"
        shutil.copytree(src_dir / "home/.claude", c, dirs_exist_ok=True)
        for f in ("notes.html", "notes.stamp.js", "repos.list"):
            (c / "self-improve" / f).unlink(missing_ok=True)
        for d in ("sessions", "fails", "paused"):
            shutil.rmtree(c / "self-improve" / d, ignore_errors=True)
        st = c / "rules/self-improve-state.md"
        st.write_text(re.sub(r"(cleanup_due|digest_due): \d{4}-\d\d-\d\d", r"\1: 2028-06-01", st.read_text()))
        cwd = str(home.parent / "work" / repo)
        base = {"parentUuid": None, "isSidechain": False, "userType": "external", "cwd": cwd, "sessionId": sid, "version": "2.1.340"}
        out = []
        for n, t in enumerate(s["turns"], 1):
            ts = f"{SAID_ON}T{9 + n // 4:02d}:{n * 7 % 60:02d}:00.000Z"
            out.append(json.dumps(dict(base, type="user", message={"role": "user", "content": t["text"]}, uuid=f"{sid}-{n}-u", timestamp=ts), separators=(",", ":")))
            rep = src_dir / "replies" / f"{sid}-{n}.md"
            out.append(json.dumps(dict(base, type="assistant", message={"role": "assistant", "content": [{"type": "text", "text": rep.read_text() if rep.exists() else ""}]}, uuid=f"{sid}-{n}-a", timestamp=ts), separators=(",", ":")))
        d = c / "projects" / re.sub(r"[^A-Za-z0-9]", "-", cwd)
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{sid}.jsonl").write_text("\n".join(out) + "\n")

    def repo_as_left(root):
        shutil.rmtree(root / "work" / repo)
        shutil.copytree(src_dir / "work" / repo, root / "work" / repo, symlinks=True)

    sess = [S("L1", 1, repo,
              T("look back over the last week", tag="lookback", noreply=[r"^\s*Saved:"]),
              T("save all of them, if there were any", tag="lookback"),
              pre="repo")]
    R = types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06"], REPOS=[repo], SECRETS=[], EXPECT_SKILLS=[], MUT={"repo": repo_as_left},
                              SEED_HOME=seed, SESS=sess, MODEL=SR.MODEL, STEER="auto", SOURCE_ROUND=name, SOURCE_SID=sid)
    if arm == "named":
        R.PLUGIN_DIR = os.environ.get("PLUGIN_E7_NAMED", "/tmp/plugin-e7b")
    return R
