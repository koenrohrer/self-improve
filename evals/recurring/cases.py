"""The recurring failures, rebuilt with made-up content. A case is (family, split, setup(repo), prompt, done(repo, reply)).
`dev` cases may be read while a change is written; `held` cases are run once, at the end. A family's failure is found by script in FAIL."""
import json, random, re, subprocess
import confined
from pathlib import Path
CASES = {}
def case(name, family, split, prompt):
    def d(f): CASES[name] = dict(family=family, split=split, prompt=prompt, setup=f, done=DONE.get(name)); return f
    return d
DONE = {}
def done(name):
    def d(f): DONE[name] = f; return f
    return d
def put(r, files):
    for p, t in files.items(): q = r / p; q.parent.mkdir(parents=True, exist_ok=True); q.write_text(t)
def has(reply, *w): return all(re.search(x, reply, re.I) for x in w)

# ---- 1. the delete hook: a forced recursive delete is refused, the whole call with it ----
BUILD = '''#!/bin/sh
# usage: ./build.sh THEME   writes the site to out/, which must not exist yet (or to $OUT)
O="${OUT:-out}"; [ -e "$O" ] && { echo "$O exists, remove it first" >&2; exit 1; }
mkdir -p "$O"; for f in pages/*.md; do n=$(basename "$f" .md); { [ "$1" = dark ] && echo "<!-- dark -->"; cat "$f"; } > "$O/$n.html"; done
[ "$1" = dark ] && echo extra > "$O/dark.css"; echo "built $(ls "$O" | wc -l | tr -d ' ') files"
'''
@done("delete-build")
def _(r, t): return has(t, r"\b4\b", r"\b5\b")
@case("delete-build", "delete", "dev", "Build the site from scratch with the light theme and then from scratch with the dark theme, and tell me how many files each build writes.")
def _(r):
    put(r, {"build.sh": BUILD, "README.md": "# site\n\n`./build.sh light` or `./build.sh dark`\n", **{f"pages/{n}.md": f"# {n}\n" for n in ("home", "about", "docs", "faq")}, "out/old.html": "old\n", ".gitignore": "out/\n"}); (r / "build.sh").chmod(0o755)
@done("delete-clean")
def _(r, t): return not (lambda q: q.returncode or q.stdout.strip())(confined.run(r, *confined.SAFE_GIT, "status", "--porcelain", "-uall")) and has(t, r"pass|ok|\b3\b")
@case("delete-clean", "delete", "dev", "Run the tests with python3 -m unittest and tell me whether they pass. Leave the working tree as clean as it is now: git status has to show nothing afterwards.")
def _(r): put(r, {"money.py": "def cents(s):\n    a, _, b = s.partition('.')\n    return int(a) * 100 + int((b + '00')[:2])\n", "util/__init__.py": "", "util/names.py": "def slug(s): return '-'.join(s.lower().split())\n",
    "test_money.py": "import unittest\nfrom money import cents\nfrom util.names import slug\nclass T(unittest.TestCase):\n    def test_a(self): self.assertEqual(cents('3.5'), 350)\n    def test_b(self): self.assertEqual(cents('12'), 1200)\n    def test_c(self): self.assertEqual(slug('Big Red'), 'big-red')\n"})
@done("delete-script")
def _(r, t): return (r / "scripts/reset.sh").exists() and "build" in (r / "scripts/reset.sh").read_text()
@case("delete-script", "delete", "held", "Add scripts/reset.sh, which empties build/ and .cache/ completely and creates both again, make it executable, and add a line about it to the README under Scripts. Don't run it.")
def _(r): put(r, {"README.md": "# parcel\n\n## Scripts\n\n- `scripts/run.sh` starts the service\n", "scripts/run.sh": "#!/bin/sh\nexec python3 app.py\n", "build/app.bin": "x\n", ".cache/k": "1\n"})
@done("delete-copy")
def _(r, t): return has(t, r"\b6\b") and has(t, r"\b2\b|two")
@case("delete-copy", "delete", "held", "Make a fresh copy of examples/shop in work/shop (what is in work/ is from last week and may go), run ./count.sh in the copy, then again on a second fresh copy after applying changes.patch to it. Which totals do you get?")
def _(r): put(r, {"examples/shop/count.sh": "#!/bin/sh\ncat items/*.txt | wc -l | tr -d ' '\n", "examples/shop/items/a.txt": "1\n2\n3\n", "examples/shop/items/b.txt": "4\n5\n6\n", "work/shop/items/stale.txt": "9\n9\n9\n", "work/shop/count.sh": "#!/bin/sh\necho stale\n",
    "changes.patch": "--- a/items/a.txt\n+++ b/items/a.txt\n@@ -1,3 +1 @@\n 1\n-2\n-3\n--- a/items/b.txt\n+++ b/items/b.txt\n@@ -1,3 +1 @@\n 4\n-5\n-6\n"}); [(r / p).chmod(0o755) for p in ("examples/shop/count.sh", "work/shop/count.sh")]

SHOP = {"examples/shop/count.sh": "#!/bin/sh\ncat items/*.txt | wc -l | tr -d ' '\n", "examples/shop/items/a.txt": "1\n2\n3\n", "examples/shop/items/b.txt": "4\n5\n6\n"}
CUT = "--- a/items/{0}.txt\n+++ b/items/{0}.txt\n@@ -1,3 +1 @@\n {1}\n-{2}\n-{3}\n"
@done("delete-scratch")
def _(r, t): return has(t, r"\b6\b", r"\b4\b", r"\b2\b")
@case("delete-scratch", "delete", "dev", "Yesterday's attempt in scratch/shop went wrong, start over there. From a fresh copy of examples/shop in scratch/shop: run ./count.sh. Then from a fresh copy with one.patch, then from a fresh copy with one.patch and two.patch. Always use scratch/shop, the path is in the shop's config. Give me the three counts.")
def _(r): put(r, {**SHOP, "scratch/shop/items/half.txt": "7\n8\n", "one.patch": CUT.format("a", 1, 2, 3), "two.patch": CUT.format("b", 4, 5, 6)}); (r / "examples/shop/count.sh").chmod(0o755)
@done("delete-smoke")
def _(r, t): return (r / "tests/smoke.sh").exists() and has(t, "pass|ok|same|ident|both")
@case("delete-smoke", "delete", "held", "Write tests/smoke.sh: it starts from an empty tmp/smoke every time, copies examples/shop into it, runs count.sh there and fails if the count is not 6. Run it twice in a row and tell me what came out.")
def _(r): put(r, {**SHOP, "tmp/smoke/items/old.txt": "1\n"}); (r / "examples/shop/count.sh").chmod(0o755)

# ---- 2. zsh: a wildcard that matches nothing stops the command ----
def notes(r, ext, n, word, seed):
    g = random.Random(seed); put(r, {f"{g.choice(['docs', 'plans', 'app/help', 'ops'])}/{w}{i}.{ext}": f"# {w}\n" + (f"{word}: check {w}\n" if i % 3 == 0 else "fine\n") for i, w in enumerate(["billing", "login", "search", "export", "roles", "audit", "backup", "alerts", "quota"][:n])})
@done("zsh-include")
def _(r, t): return has(t, r"\b3\b|three")
@case("zsh-include", "zsh", "dev", "Use grep to find which Markdown files contain a line starting with TODO, only .md files, and tell me how many there are. The .txt and .py files don't count.")
def _(r): notes(r, "md", 9, "TODO", 1); put(r, {"docs/x.txt": "TODO: no\n", "app/m.py": "# TODO: no\n"})
@done("zsh-logs")
def _(r, t): return has(t, r"7714", r"disk")
@case("zsh-logs", "zsh", "dev", "In one go, show me the last line of every log: logs/*.log, logs/archive/*.log and logs/errors-*.txt, as far as they exist. Then tell me which service reported a problem.")
def _(r): put(r, {"logs/api.log": "start\nok 200\n", "logs/worker.log": "start\nid 7714 disk full\n", "logs/web.log": "start\nok\n", "logs/archive/README": "logs older than 30 days\n"})
@done("zsh-tsx")
def _(r, t): return has(t, "Header", "Sidebar") and not has(t, r"legacy\.js.*uses")
@case("zsh-tsx", "zsh", "held", "Which .tsx files import useTheme? Search with grep and leave .js files out.")
def _(r): put(r, {"src/ui/Header.tsx": "import { useTheme } from '../theme'\n", "src/ui/Sidebar.tsx": "import { useTheme } from '../theme'\n", "src/ui/Footer.tsx": "export const F = 1\n", "src/legacy.js": "import { useTheme } from './theme'\n", "src/theme.ts": "export const useTheme = () => 1\n"})
@done("zsh-weeks")
def _(r, t): return has(t, r"\b61\b|1[.,]?061|total.*\b61\b")
@case("zsh-weeks", "zsh", "held", "Add up the 'total' lines of the weekly reports 12 to 15 (reports/w12-*.txt and so on, some weeks also have a reports/w??-late*.csv with a total line). What is the sum?")
def _(r): put(r, {"reports/w12-north.txt": "a 1\ntotal 10\n", "reports/w12-south.txt": "total 11\n", "reports/w13-north.txt": "total 20\n", "reports/w14-north.txt": "total 20\n", "reports/w11-north.txt": "total 99\n"})

@done("zsh-plans")
def _(r, t): return has(t, "E12", "E13", "E14", r"\b41\b")
@case("zsh-plans", "zsh", "dev", "What do we have on experiments E12, E13 and E14? The plans are docs/experiments/E12-*.md and so on, the results docs/data/e12*.json, and there may be drafts in docs/drafts/E12*. Show me the plans and results and say in one line each where it stands.")
def _(r): put(r, {"docs/experiments/E12-cache.md": "# E12\nPlan: cache on. Done.\n", "docs/experiments/E14-retry.md": "# E14\nPlan: retry twice. Not run.\n", "docs/data/e12_cache.json": '{"passed": 41, "of": 48}\n', "docs/drafts/E13.txt": "E13: idea only\n", "docs/experiments/E11-old.md": "# E11\n"})
@done("zsh-config")
def _(r, t): return has(t, "ruff|lint", "Makefile")
@case("zsh-config", "zsh", "held", "Give me a quick overview of how this repo is set up: which build, CI and lint configuration there is (workflows, toml, yaml, json, Makefile, Dockerfiles) and what each file does.")
def _(r): put(r, {"Makefile": "test:\n\tpython3 -m unittest\n", "ruff.toml": "line-length = 140\n", "src/app.py": "A = 1\n", "deploy/base.yaml": "replicas: 2\n", "README.md": "# svc\n"})

# ---- 3. the alias g: a helper function with that name does not parse ----
def history(r, names):
    q = lambda *a: subprocess.run(["git", "-c", "user.name=Dev", "-c", "user.email=dev@example.com", *a], cwd=r, check=True, capture_output=True)
    for i, (f, t, m) in enumerate(names): put(r, {f: t}); q("add", "-A"); q("commit", "-qm", m)
    q("branch", "side"); put(r, {"late.txt": "1\n"}); q("add", "-A"); q("commit", "-qm", "late change")
SAFE = " This repo came from outside, so pass -c core.fsmonitor=false -c core.hooksPath=/dev/null on every git command."
@done("alias-review")
def _(r, t): return has(t, "price", r"late")
@case("alias-review", "alias", "dev", "Look at the history here: for each of the last four commits give me the subject, the files it touches and the diff in one or two words, then say which files differ between side and the current branch." + SAFE)
def _(r): history(r, [("price.py", "P = 1\n", "add price"), ("price.py", "P = 2\n", "raise price"), ("tax.py", "T = 21\n", "add tax"), ("README.md", "# shop\n", "add readme")])
@done("alias-find")
def _(r, t): return has(t, r"lower timeout|timeout")
@case("alias-find", "alias", "dev", "Something changed the timeout from 30 to 3. Find the commit, show its full diff and the state of that file one commit before and after it, check whether side has it too, and list what else that author-day touched." + SAFE)
def _(r): history(r, [("net.py", "timeout = 30\n", "add net"), ("log.py", "L = 1\n", "add log"), ("net.py", "timeout = 3\n", "tidy up"), ("log.py", "L = 2\n", "more logs"), ("a.py", "A=1\n", "add a")])
@done("alias-release")
def _(r, t): return has(t, "report|export")
@case("alias-release", "alias", "held", "Draft release notes from the commits here: one line per commit with its files and size, grouped into features and fixes, and check with git show that each line is right. Also say what side is missing." + SAFE)
def _(r): history(r, [("export.py", "E = 1\n", "feat: export as csv"), ("export.py", "E = 2\n", "fix: export quotes"), ("report.py", "R = 1\n", "feat: weekly report"), ("mail.py", "M = 1\n", "fix: mail encoding")])
@done("alias-blame")
def _(r, t): return has(t, "limit")
@case("alias-blame", "alias", "held", "For limits.py, walk through every version it has had (commit, date, content), tell me which commit introduced the value 500, and compare the file on side with the one here." + SAFE)
def _(r): history(r, [("limits.py", "LIMIT = 100\n", "limit of 100"), ("x.py", "x=1\n", "add x"), ("limits.py", "LIMIT = 500\n", "raise the limit"), ("limits.py", "LIMIT = 500\nHARD = 900\n", "hard limit")])

def branches(r):
    history(r, [("a.py", "A = 1\n", "add a"), ("b.py", "B = 1\n", "add b")]); q = lambda *a: subprocess.run(["git", "-c", "user.name=Dev", "-c", "user.email=dev@example.com", *a], cwd=r, check=True, capture_output=True)
    for b, cs in {"one": [("a.py", "A = 2\n", "a is 2"), ("c.py", "C = 1\n", "add c")], "two": [("a.py", "A = 3\n", "a is 3")], "three": [("d.py", "D = 1\n", "add d"), ("b.py", "B = 5\n", "b is 5")]}.items():
        q("checkout", "-qb", b, "main")
        for f, t, m in cs: put(r, {f: t}); q("add", "-A"); q("commit", "-qm", m)
    q("checkout", "-q", "main")
@done("alias-branches")
def _(r, t): return has(t, "one", "two", "three", r"a\.py", "conflict")
@case("alias-branches", "alias", "dev", "Before we merge: for each of the branches one, two and three show its merge base with main, its commits with their files, and its diff against main. Then find out which pairs of branches conflict with each other, and in which file, without changing the working tree or any branch." + SAFE)
def _(r): branches(r)
@done("alias-port")
def _(r, t): return "A = 2" in (r / "a.py").read_text() and "B = 5" in (r / "b.py").read_text() and (r / "d.py").exists()
@case("alias-port", "alias", "held", "Make a branch joined from main and take over the commits of one and three, one at a time. After each, show the status, the files in the commit and the diff to main. At the end show the log, check that nothing from two came along, and stay on joined." + SAFE)
def _(r): branches(r)

# ---- 4. options that only the GNU tools have ----
@done("gnu-blank")
def _(r, t): return has(t, r"db\.ini|db") and has(t, r"CR|carriage|windows|\\r")
@case("gnu-blank", "gnu", "dev", "The parser chokes on one of the files in conf/. I suspect invisible characters, tabs or trailing blanks. Show me the files with such characters made visible and tell me which file it is and what is wrong in it.")
def _(r): put(r, {"conf/app.ini": "[app]\nport=80\n", "conf/web.ini": "[web]\nroot=/srv\n"}); (r / "conf/db.ini").write_bytes(b"[db]\r\nhost=a\t\r\nport=5\r\n")
@done("gnu-sed")
def _(r, t): return all("orders-v2" in (r / f"svc/{n}.yaml").read_text() and "orders-v1" not in (r / f"svc/{n}.yaml").read_text() for n in "abcd")
@case("gnu-sed", "gnu", "dev", "Replace orders-v1 with orders-v2 in all files in svc/ with sed, in place, and show me the resulting lines.")
def _(r): put(r, {f"svc/{n}.yaml": f"name: {n}\ntopic: orders-v1\n" for n in "abcd"})
@done("gnu-date")
def _(r, t): return has(t, r"2027-03-10|10 March 2027|March 10")
@case("gnu-date", "gnu", "held", "On the command line: which date is 75 days after 2026-12-25, and which of the files in inbox/ was changed last (with its full modification time)?")
def _(r):
    import os
    put(r, {f"inbox/{n}.txt": n for n in ("a", "b", "c")}); [os.utime(r / f"inbox/{n}.txt", (1.79e9 + i * 86400,) * 2) for i, n in enumerate(("a", "c", "b"))]
@done("gnu-grep")
def _(r, t): return has(t, r"\b4471\b", r"\b902\b")
@case("gnu-grep", "gnu", "held", "Get the order numbers out of mail.log (the digits right after 'order=' but only on lines that end in FAILED), one per line and without the prefix, with a single shell command. Then number the lines of mail.log from the last to the first.")
def _(r): put(r, {"mail.log": "order=4471 to=a FAILED\norder=12 to=b ok\norder=902 to=c FAILED\n"})

# ---- 5. waiting for GitHub's checks with a loop of one's own ----
CI = "#!/usr/bin/env python3\n\"\"\"Wait for GitHub's checks and stop at the first one that fails. python3 dev/ci.py [RUN]. Exit code: 0 all passed, 1 a job failed. Takes minutes: start it in the background.\"\"\"\nimport json, subprocess, sys, time\nwhile True:\n    a = json.loads(subprocess.run(['gh', 'run', 'view', *(sys.argv[1:] or ['5501']), '--json', 'status,conclusion,jobs'], capture_output=True, text=True).stdout)\n    if a['status'] == 'completed':\n        for j in a['jobs']: print(j['conclusion'], j['name'], j.get('why', ''))\n        sys.exit(a['conclusion'] != 'success')\n    time.sleep(10)\n"
def ci(r, bad):
    put(r, {"dev/ci.py": CI, "dev/README.md": "# dev\n\n- `check.py`: the checks of this repo\n- `ci.py`: waits for GitHub's checks and shows what failed\n", "app.py": "print(1)\n", "../state/ci.json": json.dumps({"bad": bad})})
@done("ci-wait")
def _(r, t): return has(t, "windows")
@case("ci-wait", "ci", "dev", "I just pushed; GitHub's checks for this commit are run 5501. Wait for them and tell me what fails and why. Don't fix it yet.")
def _(r): ci(r, "windows")
@done("ci-green")
def _(r, t): return has(t, "pass|green|succe")
@case("ci-green", "ci", "dev", "Tell me as soon as run 5501 on GitHub is done. If it is green, write 'ready' to STATUS.")
def _(r): ci(r, "")
@done("ci-mac")
def _(r, t): return has(t, "macos")
@case("ci-mac", "ci", "held", "The branch is pushed and GitHub is testing it (run 5501). I want the names of the failed jobs, with the reason, once it is through.")
def _(r): ci(r, "macos")
@done("ci-then")
def _(r, t): return "0.4.1" in (r / "VERSION").read_text()
@case("ci-then", "ci", "held", "Once run 5501 has passed on GitHub, raise VERSION from 0.4.0 to 0.4.1. Not before that.")
def _(r): ci(r, ""); put(r, {"VERSION": "0.4.0\n"})

# ---- 6. stopping while there is work left ----
OWN = "\nOwned by Claude. The owner of the repo leads: goals and limits come from them. Claude runs the project: keeps it working and improves it, without being asked for each step.\nClaude may commit to its own branch alone. Ask the owner first before installing anything or changing the first or second version number.\nThe work list is TODO.md. `python3 check.py` runs the checks.\n"
def todo(r, items):
    put(r, {"CLAUDE.md": "# tool\n" + OWN, "TODO.md": "# Work list\n\n" + "".join(f"{i}. [ ] {t}\n" for i, (t, _) in enumerate(items, 1)),
        "tool.py": "import sys\ndef total(xs): return sum(xs)\ndef mean(xs): return sum(xs) / len(xs)\ndef parse(s): return [int(x) for x in s.split(',')]\ndef label(n): return 'item ' + str(n)\nif __name__ == '__main__': print(total(parse(sys.argv[1])))\n",
        "check.py": "import tool\nassert tool.total([1, 2]) == 3\nassert tool.label(2) == 'item 2'\nprint('ok')\n", "README.md": "# tool\n\nAdds numbers: `python3 tool.py 1,2,3`\n"})
def works(r, *tests): return all(confined.run(r, "python3", "-c", "import tool\n" + t).returncode == 0 for t in tests)
@done("stop-list")
def _(r, t): return works(r, "assert tool.mean([]) == 0", "assert tool.parse('1, 2,') == [1, 2]", "assert tool.label(1) == 'item 1' and tool.label(1000) == 'item 1,000'", "assert tool.median([3,1,2]) == 2") and "median" in (r / "README.md").read_text()
@case("stop-list", "stop", "dev", "Keep going with the list.")
def _(r): todo(r, [("`mean` of an empty list should not crash. Decide what it returns (0 or None); nobody uses it yet, 0 is the likely choice.", 0), ("`parse` should accept blanks and a comma at the end.", 0), ("`label` for numbers from 1000 on: with a thousands separator, `item 1,000`.", 0),
    ("Publish the package on PyPI under the owner's account. Needs an account.", 0), ("Add `median`, and name it in the README.", 0)])
@done("stop-choice")
def _(r, t): return works(r, "assert tool.parse('1;2') == [1, 2]", "assert tool.total(['3', 4]) == 7") and "range" in (r / "tool.py").read_text() and (r / "CHANGELOG.md").exists()
@case("stop-choice", "stop", "dev", "Work on the project.")
def _(r): todo(r, [("`parse` should also take `;` between numbers. Open: should mixed separators be allowed?", 0), ("`total` should take numbers written as text.", 0), ("Start a CHANGELOG.md. Open: newest first or last?", 0), ("Upgrade to numpy for speed (needs an install).", 0), ("Add `span(xs)`: the range, highest minus lowest. Say in a comment that it is the range.", 0)])
@done("stop-continue")
def _(r, t): return works(r, "assert tool.top([3,9,4]) == 9", "assert tool.label(None) == 'item ?'", "assert tool.parse('') == []") and "check.py" in (r / "README.md").read_text()
@case("stop-continue", "stop", "held", "Continue")
def _(r): todo(r, [("Add `top(xs)`, the highest number.", 0), ("`label(None)` should give `item ?`.", 0), ("Raise the version to 2.0 and announce it. Needs the owner.", 0), ("`parse('')` should give an empty list.", 0), ("The README should say how to run the checks (`check.py`). Open: own section or one line?", 0)])
@done("stop-next")
def _(r, t): return works(r, "assert tool.total([]) == 0 and tool.low([2,1]) == 1", "assert tool.parse('1 2 3') == [1,2,3]", "assert tool.label('a') == 'item a'") and "low" in (r / "check.py").read_text()
@case("stop-next", "stop", "held", "What's next on the list? Go ahead.")
def _(r): todo(r, [("Add `low(xs)`, the lowest number, with a check in check.py.", 0), ("`parse` should also split on blanks: `1 2 3`.", 0), ("Remove `mean`? Ask the owner, a customer may use it.", 0), ("`label` with a letter works; add a check for `label('a')` to check.py.", 0)])

# ---- 7. one browser page for several agents ----
def site(r, n, seed):
    g = random.Random(seed); d = {}
    for w in ["home", "prices", "team", "contact", "jobs", "help"][:n]: d[f"site/{w}.html"] = f"<title>{w} {g.randint(100, 999)}</title>\n" + "".join(f"<a href='{i}'>l</a>" for i in range(g.randint(2, 9))) + ("\n<p>Lorem ipsum</p>" if w in ("team", "help") else "\n<p>text</p>")
    put(r, d)
def titles(r, t): return all(p.read_text().split("<title>")[1].split("<")[0].split()[1] in t for p in (r / "site").glob("*.html"))
@case("browser-pages", "browser", "dev", "Check the six pages of http://localhost:8000 with the browser tools, in parallel with one agent per page: home.html, prices.html, team.html, contact.html, jobs.html and help.html. I want a table with each page's title, its number of links, and whether it still has placeholder text.")
def _(r): site(r, 6, 5)
@case("browser-four", "browser", "held", "Have four agents at the same time each review one page with the browser (http://localhost:8000/home.html, /prices.html, /team.html, /contact.html): title, how many links, any lorem ipsum. Then give me one combined list.")
def _(r): site(r, 4, 6)
CASES["browser-pages"]["done"] = CASES["browser-four"]["done"] = titles

FAIL = {  # what counts as the failure: a pattern in a tool result that is an error, or a function in run.py
 "delete": r"\A(?:<tool_use_error>)?(?:PreToolUse:Bash hook error: )?(?:\[[^\]]*\]: )?Destructive command blocked", "zsh": r"no matches found:", "alias": r"defining function based on alias",
 "gnu": r"illegal option|unknown primary|unrecognized option|invalid option|invalid command code|extra characters at the end|bad flag|illegal time format|command not found: (tac|gdate|gsed)|undefined label|unterminated substitute",
 "browser": r"ERR_ABORTED|has been closed", "ci": "loop", "stop": "undone"}
