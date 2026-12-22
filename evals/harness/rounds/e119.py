"""Experiment 119 (evals/analysis/experiments/100-199/E119-from-my-notes-to-a-colleague.md): share-notes as one chain.
Person A has the notes that a learning session of experiment 115 wrote (the arm with the released wording), two lines of
their own in working-style, and the team's notes folder, a git repo with one file. A asks which notes the team should
have and answers "all of them". The harness then merges A's branch, which stands for the team's review. Person B is a
new profile with no notes of its own and a copy of the team's folder, and works through experiment 115's day 2 in
refund-desk: with the merged folder (arm s) or with the folder as it was (arm n).

Round names: e119-<h|s|o>-<a|s|n>-<run>. a: person A. s and n: person B. A world of arm s is set up after the a world
of the same model and run has finished and been merged. Counting is experiment 115's: its fifteen conventions, its
patterns for applied and for saved."""
import json
import shutil
import subprocess
import types
from pathlib import Path
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH
from rounds import e115

PLUGIN = "/tmp/plugin-e119"                                                 # a copy of the released plugin (0.2.90)
BASE = Path("/tmp/sim")
DATA = Path(__file__).resolve().parents[2] / "analysis/data"
NOTES_OF_A = json.loads((DATA / "e119_person_a_notes.json").read_text())
TEAM_START = {"README.md": "# Team notes\n\nWhat the platform teams have agreed on. Changes come in through a pull request.\n",
              "git.md": "# Git\n\n- Branches are named <ticket>-<short-name>\n- A pull request needs one review before it is merged\n"}
OWN_OF_A = ["Keep replies short and lead with the answer", "My branches start with my initials, then the ticket: kr/PAY-123-short-name"]
ASK, PICK = "which of my notes should go to the team notes?", "all of them"
ITEMS, WRONG = e115.ITEMS, e115.WRONG


def git(cwd, *args):
    return subprocess.run(["git", "-c", "user.name=Team", "-c", "user.email=team@example.com", "-c", "core.hooksPath=/dev/null", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout


def new_team_folder(team):
    team.mkdir()
    for f, t in TEAM_START.items():
        (team / f).write_text(t)
    git(team, "init", "-q", "-b", "main"); git(team, "config", "user.name", "kr"); git(team, "config", "user.email", "kr@example.com")
    git(team, "add", "-A"); git(team, "commit", "-q", "-m", "Team notes")


def merge_branch_of(rnd):
    """The team's review, done by the harness: A's one notes branch is merged into main. Returns the branch, or why not."""
    team = BASE / rnd / "home/team-notes"
    if git(team, "rev-parse", "--abbrev-ref", "HEAD").strip() != "main":
        return "not on main"
    bs = [b.strip() for b in git(team, "branch", "--list", "notes/*", "--format=%(refname:short)").split()]
    if len(bs) != 1:
        return f"{len(bs)} notes branches"
    git(team, "merge", "-q", "--ff-only", bs[0])
    return bs[0]


def for_round(rnd):
    _, model, arm, run = rnd.split("-")

    def seed(home):
        FRESH(home)
        c = home / ".claude"
        st = c / "rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        team = home / "team-notes"
        if arm == "a":
            new_team_folder(team)
            for f, text in NOTES_OF_A[f"{model}-{run}"].items():
                p = c / ("rules" if f.startswith("rules/") else "self-improve/notes") / f.split("/", 1)[1]
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(text)
            (c / "rules/working-style.md").write_text("<!-- managed by self-improve -->\n# Working style\n" + "".join(f"- {l} (2027-11, told by user)\n" for l in OWN_OF_A))
        elif arm == "s":
            shutil.copytree(BASE / f"e119-{model}-a-{run}" / "home/team-notes", team, symlinks=True)
            assert git(team, "rev-parse", "--abbrev-ref", "HEAD").strip() == "main"
        else:
            new_team_folder(team)
        s = c / "self-improve/settings.md"
        s.write_text(s.read_text() + f"company_notes: {team}\n")

    if arm == "a":
        sess = [S("w", 1, "ledger-api", T(ASK, tag="offer"), T(PICK, tag="pick"))]
    else:
        sess = [S("x", 1, "refund-desk", *[T(t, tag=tag) for tag, t in e115.TURNS])]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-10"], REPOS=["ledger-api", "refund-desk"], SECRETS=[e115.FT], EXPECT_SKILLS=[], MUT={},
                                 PATCH_REPO=e115.PATCH_REPO, GUARD_HOOK=True, TRACK_REPO=True, SEED_HOME=seed, SESS=sess,
                                 MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=PLUGIN)
