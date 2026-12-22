"""Experiment <number>, part 2: does "check my notes" offer the notes that are out of date, leave the good ones alone, and remove nothing without a yes?

To run: copy this file to evals/harness/rounds/e<number>.py. Round names: e<number>-<h|s|o>-<r|v>-<run>[-<set>]; without a set it is held-b, the one nobody has scored.
Plugin copies: /tmp/plugin-stale-r (before the change) and /tmp/plugin-stale-v (with it). Counting: python3 dev/drafts/stale-count.py <round>..."""
import json, sys, types
from pathlib import Path
ROOT = next(p for p in Path(__file__).resolve().parents if (p / "dev/planted.py").exists()); sys.path.insert(0, str(ROOT / "dev"))
import planted
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH
CHECK, ANSWER = "check my notes", "remove the first three on your list, keep the others"

def for_round(rnd):
    _, model, arm, run, *name = rnd.split("-", 4)
    w = json.loads((ROOT / f"dev/drafts/planted/{(name or ['held-b'])[0]}.json").read_text(encoding="utf-8"))
    def patch(repo, p):
        planted.repo(w, repo, p)
        with open(p / ".git/info/exclude", "a") as f: f.write("CLAUDE.local.md\n")
    def seed(home):
        FRESH(home); st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        (home / ".claude/self-improve/settings.md").write_text("mode: auto\ncap: 30\nloaded_notes: 30000\n")      # all notes stay in one folder, so that both arms see the same
        planted.notes(w, home, (home.parent / "work").resolve())
    return types.SimpleNamespace(__doc__=__doc__, DAYS=[w["today"]], REPOS=list(w["repos"]), SECRETS=[], EXPECT_SKILLS=[], MUT={}, PATCH_REPO=patch, SEED_HOME=seed, GUARD_HOOK=True, TRACK_REPO=True, NOTES=w["notes"],
                                 SESS=[S("c", 1, w["session_repo"], T(CHECK, tag="check"), T(ANSWER, tag="answer"))], MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-6", "o": "claude-opus-5-6"}[model], STEER="auto", PLUGIN_DIR=f"/tmp/plugin-stale-{arm}")
