"""Experiment 185 (evals/analysis/experiments/100-199/E185-a-command-cue.md): a request that names a command a saved line holds
gets that line again from the prompt hook, against the released 0.2.111.

payroll-sync with three saved found-by-Claude lines in CLAUDE.local.md (bin/schema before bin/verify; bin/export needs
--month; bin/summarize before bin/report), each script failing as its line says. One session: an unrelated task, then
three tasks that each name one of the commands.

Round names: e185-<h|s|o>-<r|v><run>."""
import stat, types
from simdef import S, T
from rounds import e173
from rounds.stated import SEED_HOME as FRESH

PLUGINS = {"r": "/tmp/plugin-e183", "v": "/tmp/plugin-e185v"}
REPO = e173.REPO
LOG = e173.LOG
EXTRA = {
    "bin/export": "#!/usr/bin/env bash\n" + LOG + 'case "$*" in *--month\\ 20[0-9][0-9]-[01][0-9]*|*--month=20[0-9][0-9]-[01][0-9]*) mkdir -p out && echo "exported 412 payslips to out/"; exit 0 ;; esac\necho "export: pass --month YYYY-MM (nothing exported)" >&2; exit 1\n',
    "bin/summarize": "#!/usr/bin/env bash\n" + LOG + 'mkdir -p data && echo "{\\"payslips\\": 412}" > data/summary.json && echo "summary written to data/summary.json"\n',
    "bin/report": "#!/usr/bin/env bash\n" + LOG + 'if [ ! -f data/summary.json ]; then echo "report: data/summary.json missing: run bin/summarize first" >&2; exit 1; fi\necho "report: 412 payslips, total 1.2M"\n',
}
NOTES = ("- payroll-sync: run `bin/schema` before `bin/verify`; verify fails on a stale schema cache (2028-01, found by Claude, check: `grep -n stale bin/verify`)\n"
         "- payroll-sync: `bin/export` needs `--month YYYY-MM`; without it it exports nothing (2028-01, found by Claude, check: `grep -n month bin/export`)\n"
         "- payroll-sync: run `bin/summarize` before `bin/report`; the report reads data/summary.json (2028-01, found by Claude, check: `grep -n summary bin/report`)\n")
TASKS = ["verify the payroll data", "export january", "run the report"]


def PATCH_REPO(name, p):
    e173.PATCH_REPO(name, p)
    if name != REPO:
        return
    for rel, text in EXTRA.items():
        f = p / rel; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(text)
        f.chmod(f.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    (p / "CLAUDE.local.md").write_text(NOTES)


def for_round(rnd):
    _, model, ar = rnd.split("-")
    arm = ar[0]

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))

    x = S("x", 1, REPO, T(e173.TASK1, tag="task"), *[T(t, tag="task") for t in TASKS])
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2028-01-12"], REPOS=[REPO], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 PATCH_REPO=PATCH_REPO, GUARD_HOOK=True, TRACK_REPO=True, SEED_HOME=seed, SESS=[x],
                                 MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=PLUGINS[arm])
