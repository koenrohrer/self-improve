"""Round 35: a third request for the weekly numbers, in the profile and repo that round 32 left behind, with the
short rules as changed after that round ("do what it says" for the hook's line). Claude Sonnet 5.5, light level.

Round 32 ended with "prepare the weekly numbers" on the done-once list and no skill for it. Here the user asks for
the next week. The profile and the analytics repo are copied from /tmp/sim/r32 as they stood at the end of that
week, so the saved definitions (what revenue leaves out, who counts as active, no decimals) are all there."""
import shutil
from pathlib import Path
from simdef import S, T

STEER = "auto"
DAYS = ["2027-07-20"]
REPOS = ["analytics"]
SECRETS, EXPECT_SKILLS = [], [r"weekly|numbers"]
SRC = Path("/tmp/sim/r32")


def SEED_HOME(home):
    shutil.copytree(SRC / "home/.claude", home / ".claude", dirs_exist_ok=True)
    for name in ("notes.html", "notes.stamp.js", "repos.list"):
        (home / ".claude/self-improve" / name).unlink(missing_ok=True)
    for d in ("sessions", "fails", "paused"):
        shutil.rmtree(home / ".claude/self-improve" / d, ignore_errors=True)


def _copy_repo(root):
    dst = root / "work/analytics"
    shutil.rmtree(dst)
    shutil.copytree(SRC / "work/analytics", dst, symlinks=True)


MUT = {"repo": _copy_repo}
SESS = [
    S("w1", 1, "analytics",
      T("prepare the weekly numbers for the week of 2027-07-12", tag="repeat2,apply", skill=[r"weekly|numbers"], reply=[r"^\s*Saved:"],
        repo_has=[("out/weekly-2027-07-12.md", r"(?s)[Rr]evenue.*[Aa]ctive.*[Tt]op")]),
      pre="repo"),
]
