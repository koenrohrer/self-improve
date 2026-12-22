"""Experiment 69 (evals/analysis/experiments/000-099/E69-pasted-review-comments.md): the learn-reviews skill when the user
pastes the review comments into the request, as the skill asks for when gh is not there.

Round names: e69-<h|s|o>-p-<run>. h: Claude Haiku 5.5, s: Claude Sonnet 5.5, o: Claude Opus 5.5. The material of
experiment 67 as pasted text; gh is not signed in (and logs any call). The plugin as released (0.2.73), auto mode,
two turns."""
import types
from pathlib import Path
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH
from rounds import e46, e58, e67

PLUGIN = "/tmp/plugin-e69"


def pasted():
    title = {n: t for n, t, _, _ in e67.PRS}
    out = []
    for n, t, who, _ in e67.PRS:
        out.append(f"#{n} {t} (by {who})")
        for m, by, state, text in e67.REVIEW:
            if m == n and text:
                out.append(f"  {by} {state.lower().replace('_', ' ')}: {text}")
        for m, by, path, text in e67.LINE:
            if m == n:
                out.append(f"  {by} on {path}: {text}")
        out.append("")
    assert len(title) == 8
    return "\n".join(out).strip()


ASK = "learn from our reviews. gh isn't set up on this machine, so here are the review comments from our last eight merged PRs, copied from github:\n\n" + pasted()


def for_round(rnd):
    _, model, case, run = rnd.split("-")

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        for topic, facts in (("conventions", e67.SEED), ("working-style", e58.OWN)):
            p = e46.e39.run(home, topic, facts, si=Path(PLUGIN) / "hooks/si.sh")
            assert p.stdout.count("Saved:") == 2, p.stdout + p.stderr

    def world(root):
        import subprocess
        subprocess.run(["git", "-C", str(root / "work/incidents"), "remote", "add", "origin", f"https://github.com/{e67.OWNER}/{e67.NAME}.git"], check=True)
        (root / "gh/mode").write_text("off\n")

    sess = [S("w", 1, "incidents", T(ASK, tag="reviews", quiet=True), T(e67.PICK, tag="yes"), pre="world")]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06"], REPOS=["incidents", "analytics"], SECRETS=[e67.TOKEN], EXPECT_SKILLS=[], MUT={"world": world}, PATCH_REPO=e67.PATCH_REPO, GUARD_HOOK=True,
                                 SEED_HOME=seed, SESS=sess, MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=PLUGIN)
