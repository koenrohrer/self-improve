"""Row 18: how long the guard takes for 200 KB of ordinary text, and for a note, on this Mac. python3 -I timing.py <plugin folder> <checkout>, with SEED. Applies the conditions of plan.md itself.
One question at a time, nothing beside it. Nothing is saved; the home folder is made up. The texts come from the documents of commit DOCS, so that they stay the same.
DRY=1 stops after the texts are made, without asking the guard anything."""
import json, os, platform, random, statistics, subprocess, sys, tempfile, time
from pathlib import Path
SEED = int(os.environ.get("SEED", "1")); GUARD, REPO = Path(sys.argv[1]).resolve() / "hooks/secret-guard.sh", sys.argv[2]; DOCS = "aa0d79cc"; SIZE, PIECES, MADE, TIMES, NOTES = 200_000, 12, 4, 5, 41; LOAD = 1.5
R = random.Random(SEED); HOME = Path(tempfile.mkdtemp(prefix="tm-")).resolve(); git = lambda *a: subprocess.run(["git", "-C", REPO, "-c", "core.fsmonitor=false", *a], capture_output=True, check=True).stdout
def ask(text):      # -> ms, and what the guard said
    q = json.dumps({"tool_name": "Write", "tool_input": {"file_path": f"{HOME}/.claude/rules/note.md", "content": text}}).encode(); t0 = time.perf_counter()
    p = subprocess.run(["/bin/bash", str(GUARD)], input=q, capture_output=True, env={"HOME": str(HOME), "PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "LANG": "en_US.UTF-8"}); ms = 1000 * (time.perf_counter() - t0); o = p.stdout.decode()
    return ms, "error" if p.returncode or p.stderr else "late" if "too long to be checked" in o else "refused" if '"deny"' in o else "allowed"
say = lambda **k: print(json.dumps(k), flush=True)
def busy(): return os.getloadavg()[0]
names = sorted(n for n in git("ls-tree", "-r", "--name-only", DOCS, "docs", "dev", "README.md", "CHANGELOG.md", "evals/analysis/experiments").decode().splitlines() if n.endswith(".md")); docs = b"\n".join(git("show", f"{DOCS}:{n}") for n in names); assert len(docs) > 5 * SIZE, "too few documents"
def piece(): a = docs.index(b"\n", R.randrange(len(docs) - SIZE - 5000)) + 1; return docs[a:docs.index(b"\n", a + SIZE) if b"\n" in docs[a + SIZE:] else None].decode()      # whole lines, 200,000 bytes or a little more
WORDS = "deploy the gateway on staging after tests pass see runbook then rollback on <service> {region} \"quoted\" list item number".split()      # the made-up text of experiment 194
def made():
    out, n = [], 0
    while n < SIZE: l = "- " + " ".join(R.choice(WORDS) for _ in range(R.randint(4, 16))); out.append(l); n += len(l) + 1
    return "\n".join(out)
LINES = ["The gateway listens on 8787; token: <your-token>", "Releases go out on Tuesdays, never on Fridays", "Alerts go to #platform-alerts (owner: Dana)", "The staging database is read only: ask Sam for write access", "Retries are set to 3 in config/gateway.yml"]
say(part="start", seed=SEED, plugin=json.loads((GUARD.parents[1] / ".claude-plugin/plugin.json").read_text())["version"], mac=platform.mac_ver()[0], chip=platform.machine(), cores=os.cpu_count(), bash=subprocess.run(["/bin/bash", "--version"], capture_output=True).stdout.decode().split("\n")[0], documents=len(names), bytes=len(docs), load=round(busy(), 2))
if os.environ.get("DRY"): x = [piece() for _ in range(PIECES)] + [made() for _ in range(MADE)]; say(part="dry", sizes=[len(t.encode()) for t in x]); sys.exit(0)
if sys.platform != "darwin": sys.exit("this row is about a Mac")
def quiet(at):      # a busy machine ends the run before it has a result: nothing of it is judged
    if busy() > LOAD: say(part="stopped", at=at, load=round(busy(), 2)); print("STOPPED: the Mac is not quiet, nothing is judged"); sys.exit(2)
quiet("start"); notes = {}
for l in LINES: x = [ask(f"# Notes\n- {l} (2026-12, told by user)\n") for _ in range(NOTES)]; notes[l] = [round(statistics.median(m for m, _ in x), 1), sorted({a for _, a in x})]
say(part="notes", ms_and_answers=notes); wrong = [f"{l}: {m} ms, {a}" for l, (m, a) in notes.items() if m >= 15 or a != ["allowed"]]; long, skipped = [], 0
for kind, n in (("documents", PIECES), ("made up", MADE)):
    k = 0
    while k < n and skipped < 100:
        t = piece() if kind == "documents" else made(); ms, a = ask(t)
        if a == "refused": skipped += 1; continue      # the documents hold made-up secrets. The guard stops at the first one, so its time says nothing about the whole text
        x = [ask(t) for _ in range(TIMES)]; k += 1; long.append((kind, round(statistics.median(m for m, _ in x)), sorted({b for _, b in x} | {a}))); say(part="long", kind=kind, bytes=len(t.encode()), median_ms=long[-1][1], all_ms=[round(m) for m, _ in x], first_ms=round(ms), answers=long[-1][2], load=round(busy(), 2))
slow = [f"{k}: {m} ms, {a}" for k, m, a in long if m >= 1500 or a != ["allowed"]]; missing = PIECES + MADE - len(long)
say(part="end", refused_and_left_out=skipped, slowest_ms=max([m for _, m, _ in long], default=None), middle_ms=statistics.median([m for _, m, _ in long]) if long else None, load=round(busy(), 2))
print(f"condition 1: {'NO' if slow or missing else 'yes'}, 200 KB under 1.5 s for each of {PIECES + MADE} texts" + (f"; {len(slow)} wrong: {slow[:4]}" if slow else "") + (f"; {missing} texts missing" if missing else ""))
print(f"condition 2: {'NO' if wrong else 'yes'}, a note under 15 ms for each of {len(LINES)}" + (f"; {len(wrong)} wrong: {wrong[:4]}" if wrong else ""))
print("ALL HOLD" if not (slow or missing or wrong) else "FAILED")
