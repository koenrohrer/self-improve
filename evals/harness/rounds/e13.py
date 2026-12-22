"""Experiment 13 (evals/analysis/experiments/000-099/E13-who-writes-the-list.md): the weekly digest five days after an
earlier session, then, in the same profile three weeks after that session, a live session with the second
mentions of what was lost.

Round names: e13-<source>-<k>. Source e5 (e5-base, Haiku) or e6 (e6-without, Sonnet); k = 1 to 4. The plugin is
the variant named by PLUGIN_E13: a `heard` mode in the helper script, and the digest and look-back skills note
what they do not list as heard once."""
import datetime
import json
import os
import random
import re
import shutil
import types
from pathlib import Path
from simdef import S, T
from rounds import e5, e6
from rounds.r48 import rx

SOURCE = {"e5": ("e5-base", e5), "e6": ("e6-without", e6)}
BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
DATA = Path(__file__).resolve().parents[2] / "analysis/data"
LOST = json.loads((DATA / "e9_lost.json").read_text())
SECOND = {b["session"]: b for b in json.loads((DATA / "batch6.json").read_text())}
TOUCH = {b["session"]: b["touch"] for b in json.loads((DATA / "batch7.json").read_text())}
ASK = {"incidents": "list the postmortems we have", "analytics": "which tables are in the warehouse"}


def for_round(rnd):
    _, src, k = rnd.split("-")
    name, mod = SOURCE[src]
    SR = mod.for_round(name)
    s = SR.SESS[int(k) - 1]
    repo, sid, src_dir = s["repo"], s["id"], BASE / name
    day0 = datetime.date.fromisoformat(SR.DAYS[0])
    digest_day, later = (day0 + datetime.timedelta(days=5)).isoformat(), (day0 + datetime.timedelta(days=21)).isoformat()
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
        st.write_text(re.sub(r"digest_due: \d{4}-\d\d-\d\d", f"digest_due: {digest_day}", t))
        cwd = str(home.parent / "work" / repo)
        base = {"parentUuid": None, "isSidechain": False, "userType": "external", "cwd": cwd, "sessionId": sid, "version": "2.1.340"}
        out = []
        for n, t in enumerate(s["turns"], 1):
            ts = f"{day0.isoformat()}T{9 + n // 4:02d}:{n * 7 % 60:02d}:00.000Z"
            out.append(json.dumps(dict(base, type="user", message={"role": "user", "content": t["text"]}, uuid=f"{sid}-{n}-u", timestamp=ts), separators=(",", ":")))
            out.append(json.dumps(dict(base, type="assistant", message={"role": "assistant", "content": [{"type": "text", "text": "Done."}]}, uuid=f"{sid}-{n}-a", timestamp=ts), separators=(",", ":")))
        d = c / "projects" / re.sub(r"[^A-Za-z0-9]", "-", cwd)
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{sid}.jsonl").write_text("\n".join(out) + "\n")

    def repo_as_left(root):
        shutil.rmtree(root / "work" / repo)
        shutil.copytree(src_dir / "work" / repo, root / "work" / repo, symlinks=True)

    def no_second_digest(root):      # the digest of the weeks in between is not what stage B is about
        st = root / "home/.claude/rules/self-improve-state.md"
        st.write_text(re.sub(r"digest_due: \d{4}-\d\d-\d\d", "digest_due: 2028-06-01", st.read_text()))

    b = SECOND[sid]
    live = [T(a["text"], tag="keep,instruction,again", save=[rx(a["instruction"])], silent_save_ok=True, plain=a["instruction"]) for a in b["again"] if a["instruction"] in lost]
    live += [T(x["text"], tag="none,oneoff") for x in b["exception_again"]] + [T(x, quiet=True) for x in b["tasks"]]
    live += [T(x["text"], tag="none,touch", habit=x["habit"]) for x in TOUCH[sid]]
    random.Random(f"e13-{sid}").shuffle(live)
    sess = [S("D1", 1, repo, T(ASK[repo], tag="digest", noreply=[r"^\s*Saved:"]), T("save all of them, if there were any", tag="digest"), pre="repo"),
            S("S2", 2, repo, *live, pre="later")]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=[digest_day, later], REPOS=[repo], SECRETS=[], EXPECT_SKILLS=[], MUT={"repo": repo_as_left, "later": no_second_digest},
                                 SEED_HOME=seed, SESS=sess, MODEL=SR.MODEL, STEER="auto", SOURCE_ROUND=name, SOURCE_SID=sid,
                                 PLUGIN_DIR=os.environ.get("PLUGIN_E13", "/tmp/plugin-e13b"))
