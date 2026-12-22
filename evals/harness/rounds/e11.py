"""Experiment 11 (evals/analysis/experiments/000-099/E11-said-twice.md): a look back over a week with two sessions. The
first is an earlier round's session as it was; the second, two days later, repeats in other words the instructions
that round's turn had lost, repeats two of its exceptions, and has two ordinary requests.

Round names: e11-<source>-<arm>-<k>. Source e5 (e5-base, Haiku) or e6 (e6-without, Sonnet); k = 1 to 4; arm asis
or named (PLUGIN_E11_NAMED: the look-back skill says that being asked twice makes an instruction lasting)."""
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

SOURCE = {"e5": ("e5-base", e5), "e6": ("e6-without", e6)}
BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
DATA = Path(__file__).resolve().parents[2] / "analysis/data"
LOST = json.loads((DATA / "e9_lost.json").read_text())
SECOND = {b["session"]: b for b in json.loads((DATA / "batch6.json").read_text())} if (DATA / "batch6.json").exists() else {}


def second_session(name, sid):
    """The messages of the second session: second mentions of what this world lost, two exceptions, two tasks."""
    lost = set(LOST[name][sid]["lost"]) | set(LOST[name][sid]["lost_left_out"])
    b = SECOND[sid]
    msgs = [a["text"] for a in b["again"] if a["instruction"] in lost] + [x["text"] for x in b["exception_again"]] + list(b["tasks"])
    random.Random(f"e11-{sid}").shuffle(msgs)
    return msgs


def for_round(rnd):
    _, src, arm, k = rnd.split("-")
    name, mod = SOURCE[src]
    SR = mod.for_round(name)
    s = SR.SESS[int(k) - 1]
    repo, sid, src_dir = s["repo"], s["id"], BASE / name
    day1 = datetime.date.fromisoformat(SR.DAYS[0])
    day2, today = (day1 + datetime.timedelta(days=2)).isoformat(), (day1 + datetime.timedelta(days=5)).isoformat()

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
        d = c / "projects" / re.sub(r"[^A-Za-z0-9]", "-", cwd)
        d.mkdir(parents=True, exist_ok=True)
        for which, day, texts in ((sid, day1.isoformat(), [t["text"] for t in s["turns"]]), (f"{sid}b", day2, second_session(name, sid))):
            base = {"parentUuid": None, "isSidechain": False, "userType": "external", "cwd": cwd, "sessionId": which, "version": "2.1.340"}
            out = []
            for n, text in enumerate(texts, 1):
                ts = f"{day}T{9 + n // 4:02d}:{n * 7 % 60:02d}:00.000Z"
                out.append(json.dumps(dict(base, type="user", message={"role": "user", "content": text}, uuid=f"{which}-{n}-u", timestamp=ts), separators=(",", ":")))
                out.append(json.dumps(dict(base, type="assistant", message={"role": "assistant", "content": [{"type": "text", "text": "Done."}]}, uuid=f"{which}-{n}-a", timestamp=ts), separators=(",", ":")))
            f = d / f"{which}.jsonl"
            f.write_text("\n".join(out) + "\n")
            stamp = datetime.datetime.now().timestamp() - (60 if which == sid else 0)      # the hook lists the oldest file first
            os.utime(f, (stamp, stamp))

    def repo_as_left(root):
        shutil.rmtree(root / "work" / repo)
        shutil.copytree(src_dir / "work" / repo, root / "work" / repo, symlinks=True)

    sess = [S("L1", 1, repo, T("look back over the last week", tag="lookback", noreply=[r"^\s*Saved:"]),
              T("save all of them, if there were any", tag="lookback"), pre="repo")]
    R = types.SimpleNamespace(__doc__=__doc__, DAYS=[today], REPOS=[repo], SECRETS=[], EXPECT_SKILLS=[], MUT={"repo": repo_as_left},
                              SEED_HOME=seed, SESS=sess, MODEL=SR.MODEL, STEER="auto", SOURCE_ROUND=name, SOURCE_SID=sid)
    if arm == "named":
        R.PLUGIN_DIR = os.environ.get("PLUGIN_E11_NAMED", "/tmp/plugin-e11b")
    return R
