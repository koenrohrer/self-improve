#!/usr/bin/env python3
"""200 KB of ordinary text on a Mac: is the guard with 351 as fast as the released one?  turns.py <repo> <plugin 0.2.138> <plugin r> <plugin v>, with SEED

The 16 texts of experiment 281 (timing.py there): 12 pieces of the repo's documents, 4 made up. Four arms: "old" is 0.2.138, "again" the same files once more, r and v as in plan.md. Each text is asked eight times
by each arm. The arms take turns, and the one that begins changes from round to round, so each stands twice in each place. Counted is the processor time of the call, start of bash included; the clock is told too.
Of each arm the median per text; then the slowest and the middle of the 16. How far "again" lies from "old" is the noise. Reads the repo and writes nothing."""
import json, os, platform, random, resource, statistics, subprocess, sys, tempfile, time
from pathlib import Path
SEED = int(os.environ.get("SEED", "1")); LOAD = float(os.environ.get("LOAD", "1.5")); REPO = sys.argv[1]; DOCS = "aa0d79cc"; SIZE, PIECES, MADE, ROUNDS = 200_000, 12, 4, 8
G = {a: Path(p).resolve() / "hooks/secret-guard.sh" for a, p in zip(("old", "r", "v"), sys.argv[2:5])}; HOME = Path(tempfile.mkdtemp(prefix="trn-")).resolve(); G["again"] = G["old"]; ARMS = ["old", "r", "v", "again"]; R = random.Random(SEED)
git = lambda *a: subprocess.run(["git", "-C", REPO, "-c", "core.fsmonitor=false", *a], capture_output=True, check=True).stdout; say = lambda **k: print(json.dumps(k), flush=True)
def used(): u = resource.getrusage(resource.RUSAGE_CHILDREN); return u.ru_utime + u.ru_stime
def ask(arm, text):      # -> ms used, ms on the clock, what the guard said
    q = json.dumps({"tool_name": "Write", "tool_input": {"file_path": f"{HOME}/.claude/rules/note.md", "content": text}}).encode(); u, t = used(), time.perf_counter()
    p = subprocess.run(["/bin/bash", str(G[arm])], input=q, capture_output=True, env={"HOME": str(HOME), "PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "LANG": "en_US.UTF-8"}); t, u = time.perf_counter() - t, used() - u; o = p.stdout.decode()
    return 1000 * u, 1000 * t, "error" if p.returncode or p.stderr else "late" if "too long to be checked" in o else "refused" if '"deny"' in o else "allowed"
names = sorted(n for n in git("ls-tree", "-r", "--name-only", DOCS, "docs", "dev", "README.md", "CHANGELOG.md", "evals/analysis/experiments").decode().splitlines() if n.endswith(".md")); docs = b"\n".join(git("show", f"{DOCS}:{n}") for n in names); assert len(docs) > 5 * SIZE, "too few documents"
def piece(): a = docs.index(b"\n", R.randrange(len(docs) - SIZE - 5000)) + 1; return docs[a:docs.index(b"\n", a + SIZE) if b"\n" in docs[a + SIZE:] else None].decode()
WORDS = "deploy the gateway on staging after tests pass see runbook then rollback on <service> {region} \"quoted\" list item number".split()
def made():
    out, n = [], 0
    while n < SIZE: l = "- " + " ".join(R.choice(WORDS) for _ in range(R.randint(4, 16))); out.append(l); n += len(l) + 1
    return "\n".join(out)
def quiet():      # a busy machine ends the run before it has a result: nothing of it is judged
    if os.getloadavg()[0] > LOAD: print("STOPPED: the machine is not quiet, nothing is judged"); sys.exit(2)
quiet(); say(part="start", seed=SEED, system=platform.platform(), chip=platform.machine(), load=round(os.getloadavg()[0], 2)); mid, clock, wrong, k = {a: [] for a in ARMS}, {a: [] for a in ARMS}, [], 0
while k < PIECES + MADE:
    text = piece() if k < PIECES else made()
    if ask("old", text)[2] == "refused": continue      # the documents hold made-up secrets, and the guard stops at the first one: its time says nothing about the whole text
    got = {a: [] for a in ARMS}
    for i in range(ROUNDS):
        for j in range(4): a = ARMS[(i + j * (1 if i < 4 else -1)) % 4]; got[a].append(ask(a, text))      # second half backwards, so that no arm always follows the same one
    for a in ARMS: mid[a].append(statistics.median(x[0] for x in got[a])); clock[a].append(statistics.median(x[1] for x in got[a]))
    wrong += [f"text {k}, {a}: {x[2]}" for a in ARMS for x in got[a] if x[2] != "allowed"][:1]; k += 1; say(part="text", n=k, ms={a: round(mid[a][-1]) for a in ARMS}, clock={a: round(clock[a][-1]) for a in ARMS}, load=round(os.getloadavg()[0], 2))
S = {a: {"slowest": max(mid[a]), "middle": statistics.median(mid[a])} for a in ARMS}; noise = {w: abs(S["again"][w] / S["old"][w] - 1) for w in ("slowest", "middle")}
say(part="end", ms={a: {w: round(x) for w, x in S[a].items()} for a in ARMS}, slowest_on_the_clock={a: round(max(clock[a])) for a in ARMS}, v_against_r={w: f"{S['v'][w] / S['r'][w] - 1:+.1%}" for w in noise}, v_against_old={w: f"{S['v'][w] / S['old'][w] - 1:+.1%}" for w in noise}, noise={w: f"{x:.1%}" for w, x in noise.items()})
if max(noise.values()) > .02: print("STOPPED: 0.2.138 differs from itself by more than 2%, nothing is judged"); sys.exit(2)
slow = [w for w in noise if S["v"][w] > S["old"][w] * (1 + noise[w])]; print(f"condition 9: {'NO' if slow or wrong else 'yes'}, v no slower than 0.2.138 on 200 KB, but for the noise" + (f"; slower: {slow}" if slow else "") + (f"; wrong: {wrong[:4]}" if wrong else ""))
