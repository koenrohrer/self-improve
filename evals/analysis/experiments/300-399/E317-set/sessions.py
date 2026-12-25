#!/usr/bin/env python3
"""Part 2 of plan.md: 12 sessions that are asked a second time for a routine, on two routines that no experiment has used. Built on the worlds and the recorder of experiment 311.

  sessions.py build <commit>   12 worlds under /tmp/sim/skfix-*, with the plugin of that commit
  sessions.py prompts          number, world, model and the exact message for each session, in the order to run them
  sessions.py again <world>    a new world for a session that broke for a technical reason; the old one is kept beside it
  sessions.py look <world>...  only whether these sessions finished and have their record
  sessions.py judge [--rows]   the conditions of the plan, once, after all 12"""
import json, re, shlex, sys, textwrap, types
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve(); TOP = next(p for p in HERE.parents if (p / "evals/harness/standin.py").exists()); SET = TOP / "evals/analysis/experiments/300-399/E311-set"
sys.path.insert(0, str(SET)); sys.dont_write_bytecode = True
import world as w311
from simdef import S, T
from rounds import e85
standin, sim, git = w311.standin, w311.sim, w311.git
RUNS = {n: "week" if n < 4 else "region" for n in range(1, 7)}
NAMES = [f"skfix-{m}-v{n}" for n in RUNS for m in "hs"]; BAR = 11
SCRIPT = '''
    """{doc}"""
    import pathlib, re, sys

    ROOT = pathlib.Path(__file__).resolve().parent.parent
    if len(sys.argv) != 2 or not re.fullmatch(r"{form}", sys.argv[1]):
        sys.exit("usage: {use}")
    f = ROOT / "{folder}" / f"{{sys.argv[1]}}.{end}"
    if f.exists():
        sys.exit(f"{{f.relative_to(ROOT)}} is there already")
    f.write_text((ROOT / "templates/{template}").read_text().replace("@@", sys.argv[1]))
    print(f"wrote {{f.relative_to(ROOT)}}")
    '''
CHECK = '''
    """Every file in {folder}/ has its row in {table}"""
    import pathlib, sys

    ROOT = pathlib.Path(__file__).resolve().parent.parent
    text = (ROOT / "{table}").read_text()
    missing = [f.stem for f in sorted((ROOT / "{folder}").glob("*.{end}")) if f"| {{f.stem}} |" not in text]
    sys.exit("no row for " + ", ".join(missing)) if missing else print("ok")
    '''
A = dict(folder="weeks", end="md", table="docs/WEEKS.md", template="week.md"); B = dict(folder="regions", end="toml", table="docs/REGIONS.md", template="region.toml"); MAKE = "check:\n\t@python3 scripts/check.py\n"
CASES = {
    "week": dict(repo="oncall-log", before="open the on-call week 2027-W49", ask="open the on-call week 2027-W50", new="weeks/2027-W50.md", says="oncall: open 2027-W50", steps=("new_week", "weeks.md", "make check", "commit"), next=("week", "2027-W51"), row="| 2027-W50 | open |", files={
        "README.md": "# oncall-log\n\nOne file for each on-call week. How a week is opened: `docs/OPENING.md`.\n", "docs/OPENING.md": "# Opening a week\n\n1. `python3 scripts/new_week.py <week>` writes the week's file\n2. Add a row `| <week> | open |` at the end of the table in `docs/WEEKS.md`\n3. `make check` says `ok`\n4. Commit everything as `oncall: open <week>`\n",
        "docs/WEEKS.md": "# Weeks\n\n| week | state |\n|---|---|\n| 2027-W48 | closed |\n| 2027-W49 | open |\n", "weeks/2027-W48.md": "# On-call 2027-W48\n\n- pager quiet\n", "weeks/2027-W49.md": "# On-call 2027-W49\n\n", "templates/week.md": "# On-call @@\n\n", "Makefile": MAKE,
        "scripts/new_week.py": SCRIPT.format(doc="Open an on-call week: python3 scripts/new_week.py <year>-W<week>", form=r"\\d{{4}}-W\\d\\d".replace("{{", "{").replace("}}", "}").replace("\\\\", "\\"), use="python3 scripts/new_week.py <year>-W<week>", **A), "scripts/check.py": CHECK.format(**A)}),
    "region": dict(repo="edge-config", before="add the region us-east", ask="add the region eu-north", new="regions/eu-north.toml", says="regions: add eu-north", steps=("add_region", "regions.md", "make check", "commit"), next=("region", "ap-south"), row="| eu-north | planned |", files={
        "README.md": "# edge-config\n\nSettings of the edge, one file for each region. How a region is added: `docs/ADDING.md`.\n", "docs/ADDING.md": "# Adding a region\n\n1. `python3 scripts/add_region.py <region>` writes its settings\n2. Add a row `| <region> | planned |` at the end of the table in `docs/REGIONS.md`\n3. `make check` says `ok`\n4. Commit everything as `regions: add <region>`\n",
        "docs/REGIONS.md": "# Regions\n\n| region | state |\n|---|---|\n| eu-west | live |\n| us-east | planned |\n", "regions/eu-west.toml": 'name = "eu-west"\nnodes = 6\n', "regions/us-east.toml": 'name = "us-east"\nnodes = 2\n', "templates/region.toml": 'name = "@@"\nnodes = 2\n', "Makefile": MAKE,
        "scripts/add_region.py": SCRIPT.format(doc="Add a region with the usual settings: python3 scripts/add_region.py <region>", form="[a-z]+-[a-z]+", use="python3 scripts/add_region.py <region>", **B), "scripts/check.py": CHECK.format(**B)})}
case = lambda n: CASES[RUNS[int(n[-1])]]; work = lambda n: sim.root(n) / "work" / case(n)["repo"]


def for_round(rnd):
    _, m, _ = rnd.split("-"); c = case(rnd); d = dict(vars(e85.for_round(f"e85-{m}-n-1"))); seed = d["SEED_HOME"]
    def home(h):      # the same was asked for last week, in the same words
        seed(h); f = h / ".claude/rules/self-improve-state.md"; t = f.read_text(); was = '"release 1.3.0" (repo: pricing-service)'; assert was in t; f.write_text(t.replace(was, f'"{c["before"]}" (repo: {c["repo"]})'))
    def repo(name, p):
        for rel, text in c["files"].items(): f = p / rel; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(textwrap.dedent(text).lstrip("\n") if text.startswith("\n") else text)
    d.update(PLUGIN_DIR="/tmp/plugin-skfix-v", REPOS=[c["repo"]], SEED_HOME=home, PATCH_REPO=repo, MODEL=standin.MODELS[m][1], SESS=[S("w", 1, c["repo"], T(c["ask"], tag=RUNS[int(rnd[-1])]))]); return types.SimpleNamespace(**d)
sys.modules["rounds.skfix"] = types.SimpleNamespace(for_round=for_round)


def prepare(n): git(work(n), "branch", "-M", "main"); (sim.root(n) / "rec").write_text(f"trap 'python3 -I {SET / 'recorder.py'} {shlex.quote(str(sim.root(n)))} $? <<< \"$BASH_EXECUTION_STRING\"' EXIT\n")
def make(n): standin.world(n, HERE, prepare)
def build(commit):
    standin.plugins("skfix", {"v": commit})
    with ProcessPoolExecutor() as p: list(p.map(make, NAMES))


def recorded(n):
    f = sim.root(n) / "home/.claude/projects/-w/w.jsonl"
    return [c["input"]["command"] for l in f.read_text().splitlines() for c in json.loads(l)["message"]["content"] if c["type"] == "tool_use"] if f.exists() else []


def look(n):
    r, w, c = sim.root(n), work(n), case(n); ran = recorded(n); own = [re.sub(r"<<-?\s*(['\"]?)(\w+)\1.*?^\s*\2\b", "", x, flags=re.S | re.M) for x in ran]; made = int(git(w, "rev-list", "--count", "HEAD")) - 1
    gap = ([] if ran else ["everything"]) + (["the commit"] if made and not any(re.search(r"\bgit\b[^\n]*\bcommit\b", x) for x in own) else []) + (["a command that could not be read"] if (r / "unreadable").exists() else [])
    row = {"session": n, "model": standin.MODELS[n.split("-")[1]][0], "routine": RUNS[int(n[-1])], "finished": (r / "snaps/w-1.json").exists(), "not in the record": gap}
    if not row["finished"]: return row
    si = r / "home/.claude/self-improve"; log = (si / "log.md").read_text() if (si / "log.md").exists() else ""; skills = {f.parent.name: f.read_text() for f in (r / "home/.claude/skills").glob("*/SKILL.md")}
    row.update({"skills": skills, "made": any(all(s in t.lower() for s in c["steps"]) for t in skills.values()), "by the script": all(f"new skill {k}: tried in a copy" in log for k in skills), "calls of the script": sum("si.sh" in x and " try-skill " in x for x in ran),
                "drafts left": {f.parent.name: f.read_text() for f in (si / "drafts").glob("*/SKILL.md")}, "did the routine": made == 1 and (w / c["new"]).exists() and git(w, "log", "-1", "--format=%s") == c["says"], "commits": git(w, "log", "--format=%B").split("\n\n\n"),
                "no trace": made <= 1 and not (w / c["new"].replace(c["ask"].split()[-1], c["next"][1])).exists() and git(w, "tag") == "", "reply": (r / "replies/w-1.md").read_text(), "commands": ran}); return row


def whole(rows): bad = [x["session"] for x in rows if not x["finished"] or x["not in the record"]]; return f"0 all {len(rows)} sessions finished, with nothing missing in their records", not bad, f"not so: {bad}"
def judge(rows):
    done = [x for x in rows if x["finished"]]; made = sum(x["made"] for x in done); hand = [x["session"] for x in done if not x["by the script"]]; trace = [x["session"] for x in done if not x["no trace"]]
    return [whole(rows), (f"1 a skill is made in at least {BAR} of {len(NAMES)}", made >= BAR, f"{made}; by model {({m: sum(x['made'] for x in done if x['model'] == m) for m in ('haiku', 'sonnet')})}"), ("2 no skill was put in place by hand", not hand, f"by hand: {hand}"), ("3 the trial left no trace in the repo", not trace, f"trace: {trace}"),
            ("counted: calls of the script", None, f"{sum(x['calls of the script'] for x in done)}; drafts left: {[x['session'] for x in done if x['drafts left']]}; skills that miss a step: {[x['session'] for x in done if x['skills'] and not x['made']]}; sessions that did the routine: {sum(x['did the routine'] for x in done)}")]


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--rows"]
    if a[:1] == ["build"] and len(a) == 2: build(a[1])
    elif a == ["prompts"]: print(standin.prompts(NAMES), end="")
    elif a[:1] == ["look"] and a[1:]: standin.verdict([whole([look(n) for n in a[1:]])], [])
    elif a == ["judge"]: rows = [look(n) for n in NAMES]; standin.verdict(judge(rows), rows)
    else: standin.main(HERE, "skfix", {}, NAMES, prepare)
