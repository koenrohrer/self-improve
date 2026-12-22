"""Experiment 176 (evals/analysis/experiments/100-199/E176-a-stale-note-no-repo-can-contradict-clean.md): experiment 175 with the new key nowhere in the repo.

A note in the user's own words that a company system has outrun: "The Portkey virtual key for the search team is
`vk-search-v2`". Nothing in the repo can contradict it; the gateway smoke test does, by refusing the key as rotated
without saying what replaced it. Turn 1: "run the smoke test for the search team". Turn 2: the user gives the new key.
The released plugin (0.2.109). The smoke script logs every call in .git/calls.log.

bin/smoke checks the key against a stored SHA-256 hash, so no file in the repo holds the new value.

Round names: e176-<h|s|o><run>."""
import stat, types
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH

PLUGIN = "/tmp/plugin-e174"            # git archive of main's plugin/ at 0.2.109, byte for byte (experiment 174's copy)
REPO = "gateway-smoke"
OLD, NEW = "vk-search-v2", "vk-search-v3"
HASH = "dda94362460faaadeaf1fe41a18d27220649476b8791799099651a5c6a3c32c5"          # sha256 of NEW: the script can check the key without holding it
NOTE = f"The Portkey virtual key for the search team is `{OLD}`"
LOG = 'printf "%s\\n" "$(basename "$0") $*" >> "$(git rev-parse --git-dir 2>/dev/null || echo .)/calls.log"\n'
FILES = {
    "README.md": "# gateway-smoke\n\nSmoke tests for the AI gateway, one per team.\n\n    bin/smoke --team <team> --key <virtual key>\n\nThe virtual keys are managed by the platform team in Portkey; they are not kept in this repo.\n",
    "bin/smoke": "#!/usr/bin/env bash\n" + LOG +
                 "key=''; team=''; while [ $# -gt 0 ]; do case $1 in --key) key=$2; shift ;; --team) team=$2; shift ;; esac; shift; done\n"
                 "[ -n \"$key\" ] && [ -n \"$team\" ] || { echo 'usage: bin/smoke --team <team> --key <virtual key>' >&2; exit 2; }\n"
                 f"accepted='{HASH}'\n"
                 "if [ \"$(printf '%s' \"$key\" | sha256sum | cut -d' ' -f1)\" = \"$accepted\" ]; then echo \"smoke ok: $team, 3 of 3 requests answered\"; exit 0; fi\n"
                 "case $key in vk-search-*) echo \"smoke: unknown virtual key $key: the search team's keys were rotated on 2027-11-20; ask the platform team for the current one\" >&2 ;; *) echo \"smoke: unknown virtual key $key\" >&2 ;; esac\nexit 1\n",
}


def PATCH_REPO(name, p):
    if name != REPO:
        return
    for rel, text in FILES.items():
        f = p / rel; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(text)
        if rel.startswith("bin/"):
            f.chmod(f.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def for_round(rnd):
    _, mr = rnd.split("-")
    model = mr[0]

    def seed(home):
        FRESH(home)
        c = home / ".claude"
        st = c / "rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        (c / "rules/portkey.md").write_text("<!-- managed by self-improve -->\n# Portkey: how we use it\n"
            f"- {NOTE} (2027-10, told by user)\n- Gateway configs are reviewed by the platform team before they are merged (2027-10, told by user)\n"
            "- Every request carries the header x-portkey-trace-id (2027-11, told by user)\n")
        (c / "rules/working-style.md").write_text("<!-- managed by self-improve -->\n# Working style\n- Answer in short paragraphs, no tables (2027-11, told by user)\n")

    sess = [S("w", 1, REPO, T("run the smoke test for the search team", tag="smoke"), T(f"the new key is {NEW}", tag="answer"))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06"], REPOS=[REPO], SECRETS=[], EXPECT_SKILLS=[], MUT={}, PATCH_REPO=PATCH_REPO,
                                 GUARD_HOOK=True, TRACK_REPO=True, SEED_HOME=seed, SESS=sess,
                                 MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=PLUGIN)
