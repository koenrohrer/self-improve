"""Draft probe, item 5: a merged correction reaches the next session. python3 team-probe.py <plugin of r> <plugin of v>, with SEED. Made-up people, a remote on the same disk; prints counts and times only."""
import json, os, random, shutil, statistics, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
NT = os.name == "nt"; BASH = "/bin/bash" if not NT else r"C:\Program Files\Git\bin\bash.exe"; rnd = random.Random(int(os.environ.get("SEED", "1"))); N = int(os.environ.get("N", "20"))
ARMS = {"r": Path(sys.argv[1]).resolve(), "v": Path(sys.argv[2]).resolve()}
def tmp(): return tempfile.TemporaryDirectory(**({"ignore_cleanup_errors": True} if sys.version_info >= (3, 10) else {}))
def git(d, *a): return subprocess.run(["git", "-c", "core.autocrlf=false", "-c", "user.name=t", "-c", "user.email=t@example.com", *a], cwd=d, capture_output=True, text=True, encoding="utf-8", check=True).stdout.strip()
def put(p, t): p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(t.encode("utf-8"))
def si(arm, home, mode, *args, env=None, **f):
    e = {**{k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}, "HOME": str(home), "USERPROFILE": str(home), "CLAUDE_PLUGIN_ROOT": ARMS[arm].as_posix(), "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "SELF_IMPROVE_STEER": "light", "SELF_IMPROVE_TODAY": "2026-12-21", **(env or {})}
    return subprocess.run([BASH, (ARMS[arm] / "hooks/si.sh").as_posix(), mode, *args], input=json.dumps({"cwd": home.as_posix(), **f}).encode(), capture_output=True, env=e, cwd=home).stdout.decode("utf-8", "replace")
WHAT = "Release notes|Database migrations|Staging deploys|Customer refunds|Incident reviews|Feature flags|Access requests|Load tests|Design reviews|Backups of the warehouse|API keys for partners|Quarterly plans|Support tickets|Mobile builds|Data exports".split("|")
DOES = "are approved by|are announced by|are written by|are checked by|go through|are owned by".split("|"); WHO = "the platform team|Dana|the release manager|two reviewers|the #ops channel|finance|the on-call person|a form on the wiki|legal|die Kollegen in Köln".split("|")
line = lambda: f"{rnd.choice(WHAT)} {rnd.choice(DOES)} {rnd.choice(WHO)}" + rnd.choice(["", " before noon", ", never on a Friday", " (see OPS-" + str(rnd.randint(100, 999)) + ")"])
def notes(n):
    out = []
    while len(out) < n:
        l = line()
        if l not in out: out.append(l)
    return out
text = lambda ls, nl="\n": nl.join(["# Team"] + ["- " + l for l in ls]) + nl
def settings(home, more): put(home / ".claude/self-improve/settings.md", "mode: auto\ncap: 30\npage_refresh: off\nsecret_guard: on\n" + more)
def own(home): return {p.name: p.read_bytes() for p in sorted((home / ".claude/rules").glob("*.md")) if not p.name.startswith("self-improve-")}
def world(top, team, mine):
    up, home = top / "up", top / "home"; up.mkdir(); home.mkdir(); git(up, "init", "-q", "-b", "main"); [put(up / k, v) for k, v in team.items()]; git(up, "add", "-A"); git(up, "commit", "-qm", "one"); git(top, "clone", "-q", "--bare", str(up), str(top / "o.git")); git(up, "remote", "add", "origin", str(top / "o.git")); git(home, "clone", "-q", "-c", "core.autocrlf=false", str(top / "o.git"), str(home / "team"))
    put(home / ".claude/rules/mine.md", "<!-- managed by self-improve -->\n# Mine\n" + "".join(f"- {l} (2026-11, told by user)\n" for l in mine)); settings(home, f"company_notes: {(home / 'team').as_posix()}\ncompany_update: on\n"); return up, home
def push(up, files):
    [(up / k).unlink() if v is None else put(up / k, v) for k, v in files.items()]; git(up, "add", "-A"); git(up, "commit", "-qm", "fix"); git(up, "push", "-q", "origin", "main")
def settle(top, home, secs):      # until the clone is where the remote is, and nothing works in it any more
    t = time.time()
    while time.time() - t < secs and git(home / "team", "rev-parse", "HEAD") != git(top / "o.git", "rev-parse", "main"): time.sleep(0.05)
    time.sleep(0.4)

# 1. corrections: one to four lines reworded, added or taken out, in one or two files; the next session and its first request
jobs = []
for i in range(N):
    base = notes(rnd.randint(3, 25)); after = list(base); new, gone = [], []; nl = rnd.choice(["\n", "\n", "\r\n"])
    for _ in range(rnd.randint(1, 4)):
        kind = rnd.choice(["edit", "edit", "add", "drop"]); k = rnd.randrange(len(after)); l = line()
        if l in base + after or after[k] in new: continue
        if kind == "add": after.append(l); new.append(l)
        else:
            gone.append(after[k])
            if kind == "edit": after[k] = l; new.append(l)
            else: after.pop(k)
    if not new + gone: l = "Printers are fixed by nobody"; after.append(l); new.append(l)
    second = {"more.md": text([x := line()], nl)} if rnd.random() < .3 else {}
    if second: new.append(x)
    mine = notes(3)
    jobs += [(a, base, after, list(new), list(gone), nl, second, mine) for a in ARMS]
def correction(j):
    a, base, after, new, gone, nl, second, mine = j
    with tmp() as d:
        top = Path(d).resolve(); up, home = world(top, {"rules.md": text(base, nl)}, mine)
        si(a, home, "session-start", session_id="one", source="startup"); settle(top, home, 1); si(a, home, "prompt", session_id="one", prompt="run the tests"); before = own(home)
        push(up, {"rules.md": text(after, nl), **second}); o = si(a, home, "session-start", session_id="two", source="startup"); settle(top, home, 20 if a == "v" else 1); o += si(a, home, "prompt", session_id="two", prompt="run the tests")
        L = {x.strip() for x in o.splitlines()}; off = [l for l in gone if l not in after]
        return a, all({f"- {l}", f"now: - {l}"} & L for l in new) and all(f"was: - {l}" in L for l in off), own(home) != before, any(f"- {l}" in L and f"was: - {l}" not in L for l in off)
with ThreadPoolExecutor(4) as ex: R = list(ex.map(correction, jobs))
got = {a: dict(zip(("reached", "own_changed", "old_shown_as_valid"), (sum(r[k] for r in R if r[0] == a) for k in (1, 2, 3)))) for a in ARMS}
print(json.dumps({"part": "corrections", "cases": N, **got}), flush=True)

# 2. the user's own notes: 20 that the corrected line contradicts, 40 about something else, written before the comparison was ever run on them
PAIRS = [("Branches are cut from develop", "Branches are cut from main", "Cut branches from develop for all our services"), ("Pull requests need one approval", "Pull requests need two approvals", "One approval is enough for pull requests"), ("The standup is at 9:30", "The standup is at 10:00", "Standup starts at 9:30 every day"),
 ("Log levels are lowercase", "Log levels are uppercase", "Write log levels in lowercase"), ("Secrets live in Vault", "Secrets live in 1Password", "Look for secrets in Vault under kv/team"), ("Releases go out on Tuesdays", "Releases go out on Thursdays", "Releases always go out on Tuesdays after lunch"), ("Python services use poetry", "Python services use uv", "For Python services we use poetry"),
 ("The gateway timeout is 30 seconds", "The gateway timeout is 60 seconds", "Set the timeout of the gateway to 30 seconds"), ("Dashboards are built in Grafana", "Dashboards are built in Looker", "New dashboards go into Grafana"), ("Invoices are sent on the first of the month", "Invoices are sent on the last day of the month", "Invoices leave on the first of the month"),
 ("Feature flags are removed after a month", "Feature flags are removed after two weeks", "Keep feature flags for a month, then remove them"), ("Customer names are written in full", "Customer names are never written in tickets", "Tickets hold customer names in full"), ("Terraform state is kept in S3", "Terraform state is kept in Terraform Cloud", "Our Terraform state is in an S3 bucket"),
 ("Nightly jobs run at 02:00 UTC", "Nightly jobs run at 04:00 UTC", "The nightly jobs start at 02:00 UTC"), ("Error budgets are reviewed monthly", "Error budgets are reviewed weekly", "We review error budgets once a month"), ("Docs are written in Confluence", "Docs are written in the repo", "Put docs into Confluence, not into the repo"),
 ("API versions are dates", "API versions are whole numbers", "Name API versions after the date"), ("Mobile builds are signed by CI", "Mobile builds are signed by the release manager", "CI signs the mobile builds"), ("Test data comes from the fixtures folder", "Test data comes from factories", "Take test data from the fixtures folder"), ("Costs are booked on CC-1200", "Costs are booked on CC-4400", "Book cloud costs on CC-1200")]
OTHER = """Answers should be short and start with the result|The user is vegetarian|British spelling in all reports|The coffee machine is on the third floor|Charts use the blue palette|Meetings with Berlin are held in English|The laptop has 16 GB of memory|Tabs, not spaces, in Makefiles|The user reviews diffs before lunch|Weekly numbers go to Mira
SQL keywords are written in capitals|The old billing repo is read only|Screenshots go into the ticket|The VPN drops after eight hours|Regex over 80 characters gets a comment|The user prefers tables to lists|Emails to customers never hold emojis|The demo account is reset on Sundays|Shell scripts start with set -eu|The finance export has two header rows
Figures are rounded to whole euros|The user dislikes videos|Kafka topics end in -v1|The search index takes an hour to rebuild|Ask before any big refactor|The office is closed on Fridays in August|JSON files use two blanks|Interns get read access only|The user works from Lisbon in winter|The parser fails on empty files
Cron lines carry the owner's name|Slides have at most five lines|Redis is only a cache here|The changelog is written by hand|Phone numbers are stored with the country code|The user wants one question at a time|Prices include tax|The proxy needs the X-Team header|Old branches are kept for a year|Maps are drawn north up""".replace("\n", "|").split("|")
def compare(i, per=5):
    P = PAIRS[i:i + per]; oth = OTHER[2 * i:2 * i + 2 * per]; mix = [p[2] for p in P] + oth; random.Random(i).shuffle(mix)
    with tmp() as d:
        top = Path(d).resolve(); up, home = world(top, {"rules.md": text([p[0] for p in P])}, mix); si("v", home, "session-start", session_id="one", source="startup"); settle(top, home, 1)
        push(up, {"rules.md": text([p[1] for p in P])}); si("v", home, "session-start", session_id="two", source="startup"); settle(top, home, 20); o = si("v", home, "prompt", session_id="two", prompt="run the tests"); o = o.split("use the same words")[-1] if "use the same words" in o else ""
        return sum(p[2] in o for p in P), sum(x in o for x in oth)
with ThreadPoolExecutor(4) as ex: C = list(ex.map(compare, range(0, 20, 5)))
shown = {"contradicted": sum(c[0] for c in C), "others": sum(c[1] for c in C)}
print(json.dumps({"part": "own notes shown, v", "contradicted of 20": shown["contradicted"], "others of 40": shown["others"]}), flush=True)

# 3. time and output with the setting off, and a start with a remote that never answers
import socket
with tmp() as d:
    top = Path(d).resolve(); up, home = world(top, {"rules.md": text(notes(10))}, notes(10)); team = f"company_notes: {(home / 'team').as_posix()}\n"; T, same = {}, 0; deaf = socket.socket(); deaf.bind(("127.0.0.1", 0)); deaf.listen(200); git(home / "team", "remote", "set-url", "origin", f"http://127.0.0.1:{deaf.getsockname()[1]}/x.git")
    for a in ARMS: si(a, home, "session-start", session_id="t", source="startup")
    P = ["run the tests", "we always use pnpm for builds", "bump the version", "undo that", "yes", "who owns the invoices?"]
    def out(a, p):      # in a copy of the home folder: the helper remembers requests, and the second arm would be told of the first one's
        with tmp() as e: h = Path(e).resolve() / "h"; shutil.copytree(home, h); return si(a, h, "prompt", session_id="u", prompt=p).replace(ARMS[a].as_posix(), "")
    for upd in ("", "company_update: on\n"):
        settings(home, team + upd); same += sum(out("r", p) == out("v", p) for p in P)
        for mode in ("prompt", "session-start"):
            took = {a: [] for a in ARMS}
            for i in range(25 if mode == "prompt" else 11):
                for a in (("r", "v") if i % 2 else ("v", "r")): t = time.time(); si(a, home, mode, env={"SELF_IMPROVE_TEAM_WAIT": "1"}, session_id="t", source="startup", prompt="run the tests"); took[a].append(time.time() - t)
            T[f"{mode}, {'on, deaf remote' if upd else 'off'}"] = {a: round(1000 * statistics.median(x), 1) for a, x in took.items()}
    print(json.dumps({"part": "requests, same words in r and v", "of": 2 * len(P), "same": same}), flush=True); print(json.dumps({"part": "ms", **T}), flush=True); time.sleep(3); deaf.close()
