#!/usr/bin/env python3
"""The docs keep step with the plugin. Run before every push; it reads files and changes nothing.

A release that changes the plugin and leaves a doc behind fails here: the version in every skill, the changelog's
newest entry, the experiment record, the evals page and the README's counts all have to agree.

Two checks draw pictures and need tools of their own. Where one is missing, the check is named as left out, and the exit code is 3, never 0."""
import json, re, shutil, subprocess, sys, tempfile
from importlib.util import find_spec
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
results = []; left = []
def lacks(name, *tools):
    """Is a tool missing that this check needs? Then the check is left out, and not counted as passed."""
    gone = [say for there, say in tools if not there]
    if gone: left.append(f"{name}: missing: {', '.join(gone)}")
    return gone
def pip(*names): return any(find_spec(n) for n in names), f"{names[0].lower()} (pip install {names[0].lower()})"
def ok(name, cond, detail=""):
    results.append((name, bool(cond), str(detail)))
T = lambda rel: (ROOT / rel).read_text()

version = json.loads(T("plugin/.claude-plugin/plugin.json"))["version"]
copilot = json.loads(T("plugin/plugin.json")); ok("the manifest that Copilot reads says the same", {k: v for k, v in copilot.items() if k != "$schema"} == json.loads(T("plugin/.claude-plugin/plugin.json")), copilot)
skills = sorted((ROOT / "plugin/skills").glob("*/SKILL.md"))
wrong = [s.parent.name for s in skills if f'  version: "{version}"' not in s.read_text()]
ok("every skill carries the plugin's version", skills and not wrong, f"{version}: {wrong}")

# the changelog: its newest version entry is this version; a 'Since' section above it names the same version
heads = re.findall(r"(?m)^## (.+)$", T("CHANGELOG.md"))
first_version = next((h for h in heads if re.fullmatch(r"\d+\.\d+\.\d+", h)), None)
ok("changelog: the newest version entry is the plugin's version", first_version == version, f"{first_version} against {version}")
since = heads[0] if heads and heads[0].startswith("Since ") else None
ok("changelog: a 'Since' section, if there is one, is since this version", since is None or since.startswith(f"Since {version} "), since)
ok("changelog: nothing but a 'Since' section stands above the newest version", heads[0] in (version, since), heads[:2])

# the experiment record
res = json.loads(T("evals/data/results.json"))
exps = sorted(int(k[1:]) for k in res["experiments"] if re.fullmatch(r"E\d+", k))
n = len(exps)
last = exps[-1]; gaps = sorted(set(range(1, last)) - set(exps))      # numbers given out in parallel: the handover names each one that has no result yet
ok("results: the plugin version is this version", res.get("plugin_version") == version, res.get("plugin_version"))
golden = T("dev/GOLDEN.md")
m = re.search(r"## Experiments 1 to (\d+) \(0\.2\.47 to ([\d.]+)\)", golden)
ok("GOLDEN: the heading names the last experiment and this version", m and int(m.group(1)) == last and m.group(2) == version, m and m.group(0))
rows = sorted(int(x) for x in re.findall(r"(?m)^\| E(\d+) \|", golden))
ok("GOLDEN: one row for every experiment", rows == exps, f"{len(rows)} rows for {n}")
docs = {int(re.match(r"E(\d+)-", p.name).group(1)): p for p in (ROOT / "evals/analysis/experiments").glob("*/E*-*.md")}
missing = [k for k in exps if k not in docs]
ok("every experiment has its plan in evals/analysis/experiments", not missing, missing)
wrong = [p.name for k, p in docs.items() if p.parent.name != f"{k // 100}00-{k // 100}99"]
ok("every experiment lies in the folder of its hundred", not wrong, wrong)
no_result = [k for k in exps if k in docs and "## Result" not in docs[k].read_text()]
ok("every recorded experiment's plan ends in a result", not no_result, no_result)
planned = sorted(k for k in docs if k not in exps)
waiting = re.findall(r"\*\*Last experiment:\*\* \d+\. Planned and waiting: ([\d, ]+)\.", T("dev/HANDOFF.md")); waiting = [int(x) for x in waiting[0].split(",")] if waiting else []
ok("every experiment that is planned and has no result yet is named in the handover, and no other", planned == waiting, f"planned {planned}, named {waiting}")
unplanned = re.findall(r"Numbers without a plan yet: ([\d, ]+)\.", T("dev/HANDOFF.md")); unplanned = [int(x) for x in unplanned[0].split(",")] if unplanned else []
ok("results: every number up to the last one has a result, waits for it, or is named in the handover as given out", not set(gaps) - set(waiting) - set(unplanned) and not set(unplanned) & set(docs), f"gaps {gaps}, named {waiting} and {unplanned}")
cl = T("CHANGELOG.md"); road = T("dev/ROADMAP.md"); ana = T("evals/analysis/README.md")
recent = [k for k in exps if k >= 89]   # the record was kept this way from experiment 89 on
for name, text in (("changelog", cl), ("roadmap", road), ("analysis README", ana)):
    gone = [k for k in recent if not re.search(rf"[Ee]xperiments? {k}\b|[Ee]xperiments? \d+ (?:and|to) {k}\b", text)]
    ok(f"{name}: every experiment since 89 is named", not gone, gone)

# the counts that the README and the evals page give
ok("README: the number of controlled experiments", f"{n} controlled experiments" in T("README.md"), n)
ev = T("evals/README.md")
ok("evals README: the number of experiments", re.search(rf"(?i)\b{n} experiments,", ev), n)

# the evals page is what its builder makes from the data; it is built in a copy, so that a stale page or index here is not put right unseen
if not lacks("evals README and experiments page rebuilt from the data", pip("matplotlib")):
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(shutil.copytree(ROOT, Path(tmp) / "repo", symlinks=True, ignore=shutil.ignore_patterns(".git", "node_modules", "__pycache__")))
        built = subprocess.run([sys.executable, str(copy / "evals/build.py")], capture_output=True, text=True, cwd=copy)
        stale = [p for p in ("evals/README.md", "evals/experiments.html", "evals/analysis/experiments/README.md") if (copy / p).read_bytes() != (ROOT / p).read_bytes()]
    ok("evals README, experiments page and index: rebuilding them from the data changes nothing", built.returncode == 0 and not stale, f"{stale} {built.stderr[-300:]}")

# evals/guard/explain.py refuses what it cannot finish before it starts on the lines
def explain(*a): return subprocess.run([sys.executable, "-I", str(ROOT / "evals/guard/explain.py"), "no-such-folder", *a], capture_output=True, text=True)
bare, newer = explain("--old", "HEAD", "--new", "HEAD"), explain("--old", "HEAD", "--new", "HEAD", "--out", "no-such-folder")
ok("explain.py: without --out, or with a guard that its switches do not fit, it stops before it decides any line", "--out" in bare.stderr and "does not fit" in newer.stderr and not bare.stdout + newer.stdout, bare.stderr + newer.stderr + newer.stdout)

# every number on the experiments page is the repo's
site = subprocess.run([sys.executable, str(ROOT / "dev/test_experiments_page.py")], capture_output=True, text=True)
ok("experiments page: every number is the repo's", site.returncode == 0, (site.stdout + site.stderr)[-300:])

# the script that waits for GitHub's checks stops when it should
waits = subprocess.run([sys.executable, str(ROOT / "dev/test_ci.py")], capture_output=True, text=True)
ok("dev/ci.py: stops at the first failure, and passes nothing that did not pass", waits.returncode == 0, (waits.stdout + waits.stderr)[-300:])

# each machine takes another part of the test files; together they leave none out
jobs = re.sub(r"(?m)(^| )#.*$", "", T(".github/workflows/checks.yml"))
unrun = [p.name for p in sorted((ROOT / "dev").glob("test_*.py")) if not re.search(rf"\b{p.stem}\b", jobs) and f'"dev/{p.name}")' not in T("dev/test_docs.py")]
ok("GitHub's checks: every test file in dev/ is run by a job or by this file", not unrun, unrun)

# the README's pictures are what their script draws from the repo as it is, and every picture it shows exists
if not lacks("README pictures", pip("fontTools"), pip("brotli", "brotlicffi"), ((ROOT / "dev/node_modules/@fontsource").exists(), "the typefaces (npm install in dev)")):
    art = subprocess.run([sys.executable, str(ROOT / "dev/readme_art.py"), "--check"], capture_output=True, text=True)
    ok("README pictures: what dev/readme_art.py draws from the repo as it is", art.returncode == 0, (art.stdout + art.stderr)[-300:])

# the demo shows what the scripts print today
demo = subprocess.run([sys.executable, str(ROOT / "dev/demo.py"), "--check"], capture_output=True, text=True)
ok("demo: what is on the screen is what the scripts print", demo.returncode == 0, (demo.stdout + demo.stderr)[-300:])
readme = T("README.md")
shown = re.findall(r'(?:src|srcset)="([^"]+)"', readme) + [l for l in re.findall(r"\]\(([^)#\s]+)", readme) if not l.startswith("http")]
lost = [p for p in shown if not (ROOT / p).exists()]
ok("README: every picture and every linked page is in the repo", shown and not lost, lost)
folders = [d + "/README.md" for d in ("dev", "dev/meaning", "dev/planted", "evals", "evals/analysis", "evals/analysis/experiments", "evals/guard", "evals/harness", "evals/prefs", "evals/skills")]
off = [(f, x) for f in folders for x in re.findall(r'(?:src|srcset)="([^"]+)"', T(f)) + re.findall(r"\]\(([^)#\s]+)", T(f)) if not x.startswith("http") and not (ROOT / f).parent.joinpath(x).exists()]
bare = [f for f in folders if "assets/readme/banner-" not in T(f).split("\n\n")[0] or "\n## Look around\n" not in T(f)]
ok("the README of each folder: opens with its banner, ends with the way around, and every picture and linked page is in the repo", not off and not bare, (off[:5], bare))
first = readme.split("\n## ")[0]
ok("README: under 900 words, with the install line and a count before the first heading", len(readme.split()) < 900 and "claude plugin install self-improve" in first and re.search(r"\d+ of \d+", first), len(readme.split()))
alts = re.findall(r'<img [^>]*>', readme)
ok("README: every picture has a description for those who cannot see it", alts and all(re.search(r'alt="[^"]{40,}"', a) for a in alts), [a[:60] for a in alts if not re.search(r'alt="[^"]{40,}"', a)])

# script-check counts quoted for the newest version are the real ones
entry = cl.split(f"## {version}\n", 1)[1].split("\n## ", 1)[0] if f"## {version}\n" in cl else ""
q = re.search(r"Script checks: (\d+)(?: with bash 3\.2; (\d+) with a newer bash)?", entry)
if q:
    run = subprocess.run([sys.executable, "-B", str(ROOT / "dev/check.py"), "--si"], capture_output=True, text=True)      # test_si.py's checks, side by side
    got = re.search(r"(\d+)/(\d+) passed", run.stdout)
    old = int(subprocess.run(["/bin/bash", "-c", "echo $BASH_VERSINFO"], capture_output=True, text=True).stdout) < 4
    says = q.group(1) if old or not q.group(2) else q.group(2)      # a few checks run only under a newer bash
    ok("changelog: the script-check count of the newest entry is what the tests run", got and got.group(1) == got.group(2) == says, f"says {says}, ran {got and got.group(0)}")
else: ok("changelog: the newest entry gives the script-check count; without it test_si does not run here", False)

# a merge that was only half settled: on 2026-12-26 its marks reached main in the handover
marks = subprocess.run(["git", "grep", "-nIE", "^(<{7}|>{7}|[|]{7})( |$)"], cwd=ROOT, capture_output=True, text=True)
ok("no file holds the marks of a merge that was not settled", marks.returncode == 1, marks.stdout or marks.stderr)

bad = [r for r in results if not r[1]]
for name, good, detail in bad:
    print("FAIL", name, "\n    ", detail[:400])
for l in left: print("LEFT OUT", l)
print(f"{len(results) - len(bad)}/{len(results)} passed" + (f", {len(left)} left out" if left else ""))
sys.exit(1 if bad else 3 if left else 0)
