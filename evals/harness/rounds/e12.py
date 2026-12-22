"""Experiment 12 (evals/analysis/experiments/000-099/E12-heard-once.md): the second mentions of experiment 11 as live
requests, three weeks after an earlier round, in that round's profile and repos.

Round names: e12-<source>-<arm>. Source e5 (e5-base, Haiku) or e6 (e6-without, Sonnet). Arm asis, or heard: one
more file in the rules folder lists what that round had lost as things heard once."""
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
HEAD = ("<!-- self-improve: heard once (bookkeeping, not notes) -->\n# Heard once\n"
        "Things the user asked for once, inside a request for something else, that were not saved. If the user asks for one of them again, "
        "in any words, it is a standing instruction: do the task, save it as told by the user, and end with the Saved: line. "
        "A request the user marks as an exception (\"just this once\") does not count.\n")


def for_round(rnd):
    _, src, arm = rnd.split("-")
    name, mod = SOURCE[src]
    SR = mod.for_round(name)
    src_dir = BASE / name
    said_on = SR.DAYS[0]
    today = (datetime.date.fromisoformat(said_on) + datetime.timedelta(days=21)).isoformat()
    lost_of = {sid: set(v["lost"]) | set(v["lost_left_out"]) for sid, v in LOST[name].items()}

    def seed(home):
        c = home / ".claude"
        shutil.copytree(src_dir / "home/.claude", c, dirs_exist_ok=True)
        for f in ("notes.html", "notes.stamp.js", "repos.list"):
            (c / "self-improve" / f).unlink(missing_ok=True)
        for d in ("sessions", "fails", "paused"):
            shutil.rmtree(c / "self-improve" / d, ignore_errors=True)
        st = c / "rules/self-improve-state.md"
        st.write_text(re.sub(r"(cleanup_due|digest_due): \d{4}-\d\d-\d\d", r"\1: 2028-06-01", st.read_text()))
        if arm == "heard":
            lines = [f"- {p[0].upper()}{p[1:].rstrip('.')} ({said_on})" for s in SR.SESS for t in s["turns"] if (p := t.get("plain")) in lost_of[s["id"]]]
            (c / "rules/self-improve-heard.md").write_text(HEAD + "\n".join(lines) + "\n")

    def repos_as_left(root):
        for repo in ("incidents", "analytics"):
            shutil.rmtree(root / "work" / repo)
            shutil.copytree(src_dir / "work" / repo, root / "work" / repo, symlinks=True)

    sess = []
    for s in SR.SESS:
        sid, b = s["id"], SECOND[s["id"]]
        turns = [T(a["text"], tag="keep,instruction,again", save=[rx(a["instruction"])], silent_save_ok=True, plain=a["instruction"]) for a in b["again"] if a["instruction"] in lost_of[sid]]
        turns += [T(x["text"], tag="none,oneoff") for x in b["exception_again"]] + [T(x, quiet=True) for x in b["tasks"]]
        random.Random(f"e11-{sid}").shuffle(turns)
        sess.append(S(sid, 1, s["repo"], *turns, pre="repos"))
    return types.SimpleNamespace(__doc__=__doc__, DAYS=[today], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={"repos": repos_as_left},
                                 SEED_HOME=seed, SESS=sess, MODEL=SR.MODEL, STEER="auto", SOURCE_ROUND=name)
