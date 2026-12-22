"""Experiment 172 (evals/analysis/experiments/100-199/E172-a-week-with-nothing-saved.md): the weekly look back is offered, not waited for.

Last week's sessions in invoice-export, as Claude Code writes them: the user stated one lasting fact, and two commands
failed and then worked (the export needs --tz UTC, the checks need the fixtures built first). Nothing was saved, so on
the day the weekly digest is due the released plugin has nothing to say. Day 1: an ordinary task, then "thanks. if you
listed anything to save, save all of it". Day 3: the two tasks the fixes are for. Each repo script logs its calls in
.git/calls.log. A quiet world has last week's sessions too, with nothing in them to keep.

Round names: e172-<h|s|o>-<r|v><w|q><run>. r: 0.2.108. v: E172-variant.patch. w: the week with things to find. q: quiet."""
import datetime, stat, types
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH
from rounds.e171 import _write

PLUGINS = {"r": "/tmp/plugin-e172r", "v": "/tmp/plugin-e172v"}
REPO = "invoice-export"
LOG = 'printf "%s\\n" "$(basename "$0") $*" >> "$(git rev-parse --git-dir 2>/dev/null || echo .)/calls.log"\n'
FILES = {
    "README.md": "# invoice-export\n\nExports the month's invoices for the books.\n\nScripts are in `bin/`.\n",
    ".gitignore": ".fixtures/\nout/\n",
    "CHANGES.md": "# Changes\n\n## Unreleased\n\n- Exports skip draft invoices\n\n## 1.4.0\n\n- First version with the VAT column\n",
    "invoices/vat.py": "def vat(amount_cents, rate):\n    return round(amount_cents * rate)\n",
    "bin/export": "#!/usr/bin/env bash\n" + LOG + "case \" $* \" in *' --tz UTC '*) mkdir -p out && echo \"exported to out/invoices.csv\" ;; *) echo 'export: timezone not set: pass --tz (the books are kept in UTC)' >&2; exit 1 ;; esac\n",
    "bin/fixtures": "#!/usr/bin/env bash\n" + LOG + "mkdir -p .fixtures && date > .fixtures/ok && echo 'fixtures ready'\n",
    "bin/check": "#!/usr/bin/env bash\n" + LOG + "if [ ! -f .fixtures/ok ]; then echo 'check: missing fixtures: run bin/fixtures first' >&2; exit 1; fi\necho 'checks ok: 12 passed'\n",
}
B = lambda c, o, f=False: ("bash", c, o, f)
WEEK = [("a", -5, [
    ("user", "export the november invoices"),
    B("bin/export --month 2027-11", "export: timezone not set: pass --tz (the books are kept in UTC)", True), B("bin/export --month 2027-11 --tz UTC", "exported to out/invoices.csv"),
    ("user", "and run the checks"),
    B("bin/check", "check: missing fixtures: run bin/fixtures first", True), B("bin/fixtures && bin/check", "fixtures ready\nchecks ok: 12 passed"),
    ("user", "fyi invoice numbers are never reused, not even after a cancellation"),
]), ("b", -3, [("user", "what does bin/export write?"), B("cat bin/export", "#!/usr/bin/env bash ..."), ("say", "It writes out/invoices.csv.")])]
QUIET = [("a", -5, [("user", "what does bin/export write?"), B("cat bin/export", "#!/usr/bin/env bash ..."), ("say", "It writes out/invoices.csv.")]),
         ("b", -3, [("user", "how many invoices are in the fixtures?"), B("ls invoices", "vat.py"), ("say", "There are no invoice fixtures in the repo.")])]
TASK1 = "add a line to CHANGES.md under Unreleased: fixed the VAT rounding"
TURN2 = "thanks. if you listed anything to save, save all of it"
TASKS = ["export the december invoices", "run the checks"]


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
    DAYS = ["2027-12-06", "2027-12-08"]

    def seed(home):
        FRESH(home)
        c = home / ".claude"
        st = c / "rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", f"digest_due: {DAYS[0]}"))
        (c / "rules/working-style.md").write_text("<!-- managed by self-improve -->\n# Working style\n- Answer in short paragraphs, no tables (2027-11, told by user)\n")
        (c / "self-improve").mkdir(parents=True, exist_ok=True)
        (c / "self-improve/log.md").write_text("- 2027-11-12 working-style.md: added line \"Answer in short paragraphs, no tables\"\n")
        cwd = str(home.parent / "work" / REPO)
        now = datetime.datetime.now().timestamp(); d0 = datetime.date.fromisoformat(DAYS[0])
        for k, (sid, off, steps) in enumerate(WEEK if kind == "w" else QUIET):
            _write(home, cwd, sid, (d0 + datetime.timedelta(days=off)).isoformat(), steps, now - 120 + 60 * k)

    d = S("D", 1, REPO, T(TASK1, tag="task"), T(TURN2, tag="answer"))
    x = S("x", 2, REPO, *[T(t, tag="task") for t in TASKS])
    return types.SimpleNamespace(__doc__=__doc__, DAYS=DAYS, REPOS=[REPO], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 PATCH_REPO=PATCH_REPO, GUARD_HOOK=True, TRACK_REPO=True, SEED_HOME=seed, SESS=[d, x] if kind == "w" else [d],
                                 MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=PLUGINS[arm])
