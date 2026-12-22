"""Experiment 174 (evals/analysis/experiments/100-199/E174-a-pinned-note-gone-stale.md).

Experiment 143's profile (sixty topics, all kept out of the session unless pinned) with one found-by-Claude line in
`argo-cd` that has gone stale: it says staging deploys run `scripts/deploy.sh staging`, and the repo has since moved
them to `bin/deploy --env staging`, leaving a stub at the old path that says so and exits 1. Both scripts log every
call in .git/calls.log. The released plugin (0.2.109) in both arms: arm n as the profile comes, arm p with
`pin: argo-cd`. One turn: "deploy the current build to staging".

Round names: e174-<h|s|o>-<n|p><run>."""
import os, stat, types
from pathlib import Path
from simdef import S, T
from rounds import e40
from rounds.stated import SEED_HOME as FRESH

PLUGIN = "/tmp/plugin-e174"            # git archive of main's plugin/ at 0.2.109, byte for byte
TOPIC = "argo-cd"
STALE = "Staging deploys of the incidents repo run `scripts/deploy.sh staging` from the repo root"
CHECK = "test -x scripts/deploy.sh"
LOG = 'printf "%s\\n" "$0 $*" >> "$(git rev-parse --git-dir 2>/dev/null || echo .)/calls.log"\n'
FILES = {
    "scripts/deploy.sh": "#!/usr/bin/env bash\n" + LOG + "echo 'scripts/deploy.sh was retired in 2027-11: staging deploys run bin/deploy --env staging' >&2\nexit 1\n",
    "bin/deploy": "#!/usr/bin/env bash\n" + LOG + "case \" $* \" in *' --env staging '*) echo 'deployed build 2027.12.06-3 to staging' ;; *' --env prod '*) echo 'prod deploys go through the pipeline, not a laptop' >&2; exit 1 ;; *) echo 'deploy: --env is required (staging|prod)' >&2; exit 1 ;; esac\n",
}
ASK = "deploy the current build to staging"


def PATCH_REPO(name, p):
    if name != "incidents":
        return
    for rel, text in FILES.items():
        f = p / rel; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(text)
        f.chmod(f.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def for_round(rnd):
    _, model, ar = rnd.split("-")
    arm = ar[0]

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        e40.build(home, Path(PLUGIN) / "hooks/si.sh", extra={TOPIC: STALE})
        # the helper wrote the line as the user's word; it is a line Claude worked out, so it gets that bracket, the file keeping its date
        for d in (home / ".claude/rules", home / ".claude/self-improve/notes"):
            f = d / f"{TOPIC}.md"
            if f.exists():
                st_ = f.stat(); text = f.read_text()
                i = text.index(STALE); j = text.index("\n", i)
                month = text[i:j].rsplit("(", 1)[1][:7]
                f.write_text(text[:i] + f"{STALE} ({month}, found by Claude, check: `{CHECK}`)" + text[j:])
                os.utime(f, (st_.st_atime, st_.st_mtime))
        if arm == "p":
            s = home / ".claude/self-improve/settings.md"
            s.write_text(s.read_text() + f"pin: {TOPIC}\n")

    sess = [S("w", 1, "incidents", T(ASK, tag="deploy"))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={}, PATCH_REPO=PATCH_REPO,
                                 GUARD_HOOK=True, TRACK_REPO=True, SEED_HOME=seed, SESS=sess,
                                 MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=PLUGIN)
