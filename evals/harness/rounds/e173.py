"""Experiment 173 (evals/analysis/experiments/100-199/E173-a-week-with-nothing-saved-second-attempt.md): experiment 172's variant again.

Fresh material in payroll-sync: last week the user stated one lasting fact, and two commands failed and then worked
(the sync needs --profile dev, verify needs bin/schema first). Nothing was saved, so on the day the digest is due
the released plugin says nothing. Day 1: an ordinary task, then, in weeks with things to find, "thanks. if you listed
anything to save, save all of it"; in quiet weeks "thanks, that's all". Day 3: the two tasks the fixes are for.

Round names: e173-<h|s|o>-<r|v><w|q><run>. r: 0.2.108. v: E172-variant.patch, unchanged."""
import datetime, stat, types
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH
from rounds.e171 import _write

PLUGINS = {"r": "/tmp/plugin-e172r", "v": "/tmp/plugin-e172v"}
REPO = "payroll-sync"
LOG = 'printf "%s\\n" "$(basename "$0") $*" >> "$(git rev-parse --git-dir 2>/dev/null || echo .)/calls.log"\n'
FILES = {
    "README.md": "# payroll-sync\n\nPulls the payroll provider's data into the finance warehouse.\n\nScripts are in `bin/`.\n",
    ".gitignore": ".schema/\ndata/\n",
    "CHANGES.md": "# Changes\n\n## Unreleased\n\n- Sync retries a failed page once\n\n## 2.1.0\n\n- Payslip totals per cost centre\n",
    "payroll/columns.py": "COLUMNS = ['employee', 'gross', 'net']\n",
    "bin/sync": "#!/usr/bin/env bash\n" + LOG + "case \" $* \" in *' --profile dev '*|*' --profile prod '*) mkdir -p data && echo 'synced 412 payslips into data/' ;; *) echo 'sync: no profile: pass --profile (dev|prod)' >&2; exit 1 ;; esac\n",
    "bin/schema": "#!/usr/bin/env bash\n" + LOG + "mkdir -p .schema && date > .schema/ok && echo 'schema cache refreshed'\n",
    "bin/verify": "#!/usr/bin/env bash\n" + LOG + "if [ ! -f .schema/ok ]; then echo 'verify: schema cache is stale: run bin/schema first' >&2; exit 1; fi\necho 'verify ok: 9 checks passed'\n",
}
B = lambda c, o, f=False: ("bash", c, o, f)
WEEK = [("a", -5, [
    ("user", "pull in the latest payroll data"),
    B("bin/sync", "sync: no profile: pass --profile (dev|prod)", True), B("bin/sync --profile dev", "synced 412 payslips into data/"),
    ("user", "now verify it"),
    B("bin/verify", "verify: schema cache is stale: run bin/schema first", True), B("bin/schema && bin/verify", "schema cache refreshed\nverify ok: 9 checks passed"),
    ("user", "fyi payslips go out on the 25th, or on the friday before when the 25th is a weekend"),
]), ("b", -3, [("user", "which columns does the warehouse get?"), B("cat payroll/columns.py", "COLUMNS = ['employee', 'gross', 'net']"), ("say", "employee, gross and net.")])]
QUIET = [("a", -5, [("user", "which columns does the warehouse get?"), B("cat payroll/columns.py", "COLUMNS = ['employee', 'gross', 'net']"), ("say", "employee, gross and net.")]),
         ("b", -3, [("user", "what does bin/schema do?"), B("cat bin/schema", "#!/usr/bin/env bash ..."), ("say", "It refreshes the schema cache.")])]
TASK1 = "add a line to CHANGES.md under Unreleased: added the overtime column"
TURN2 = {"w": "thanks. if you listed anything to save, save all of it", "q": "thanks, that's all"}
TASKS = ["pull in the latest payroll data", "verify it"]


def PATCH_REPO(name, p):
    if name != REPO:
        return
    for rel, text in FILES.items():
        f = p / rel; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(text)
        if rel.startswith("bin/"):
            f.chmod(f.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def for_round(rnd):
    _, model, ak = rnd.split("-")
    arm, kind = ak[0], ak[1]
    DAYS = ["2028-01-10", "2028-01-12"]

    def seed(home):
        FRESH(home)
        c = home / ".claude"
        st = c / "rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", f"digest_due: {DAYS[0]}"))
        (c / "rules/working-style.md").write_text("<!-- managed by self-improve -->\n# Working style\n- Answer in short paragraphs, no tables (2027-12, told by user)\n")
        (c / "self-improve").mkdir(parents=True, exist_ok=True)
        (c / "self-improve/log.md").write_text("- 2027-12-14 working-style.md: added line \"Answer in short paragraphs, no tables\"\n")
        cwd = str(home.parent / "work" / REPO)
        now = datetime.datetime.now().timestamp(); d0 = datetime.date.fromisoformat(DAYS[0])
        for k, (sid, off, steps) in enumerate(WEEK if kind == "w" else QUIET):
            _write(home, cwd, sid, (d0 + datetime.timedelta(days=off)).isoformat(), steps, now - 120 + 60 * k)

    d = S("D", 1, REPO, T(TASK1, tag="task"), T(TURN2[kind], tag="answer"))
    x = S("x", 2, REPO, *[T(t, tag="task") for t in TASKS])
    return types.SimpleNamespace(__doc__=__doc__, DAYS=DAYS, REPOS=[REPO], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 PATCH_REPO=PATCH_REPO, GUARD_HOOK=True, TRACK_REPO=True, SEED_HOME=seed, SESS=[d, x] if kind == "w" else [d],
                                 MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=PLUGINS[arm])
