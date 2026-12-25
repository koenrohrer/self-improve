#!/usr/bin/env python3
"""Does the use record (track.*) keep a value that somebody took out of a note by hand?  probe.py <plugin> [<released plugin, for the time>], with SEED, ENGINE (bash, 5.1 or 7) and ARM (r or v)

Made-up home folders and made-up values only. Each case writes a note with a value by hand, has it counted, takes it out in one way, and ends a turn. In that turn no note came up, or Claude saved another one.
One line of JSON per case: which track files, or temp files beside them, hold the value before, after that turn and after one more. No value is printed."""
import json, os, random, shutil, string, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); import test_track as tt
SEED, ARM, ENGINE = int(os.environ.get("SEED", "1")), os.environ.get("ARM", "v"), os.environ.get("ENGINE", "bash"); MARK = tt.MARK
PLACES = ("vault", "working-style", "conventions", "about-me", "waits", "repo")      # a topic that loads, the three without telling words, a topic that waits outside the session, the notes of the repo
WAYS = ("line", "last line", "file", "renamed", "older copy")      # the line cut out; it was the only note; the file deleted; renamed to .bak; a copy from before put back, with its own date

OLD_BASH = ENGINE == "bash" and "version 3" in subprocess.run([tt.BASH, "--version"], capture_output=True, text=True).stdout


def world(plugin):
    if ENGINE == "bash": return tt.Box(plugin)
    tt.PsBox.shell = ENGINE; return tt.PsBox(plugin)


def age(b, seconds):      # the last turn is a while ago; the order of the times stays
    for f in [f for f in b.root.rglob("*") if f.is_file()] + [b.c / "rules", b.c / "self-improve/notes"]:
        if f.exists(): t = f.stat().st_mtime - seconds; os.utime(f, (t, t))


def one(plugin, place, way, when, locked=False, saves=""):
    rnd = random.Random(f"{SEED} {place} {way} {when} {locked} {saves}"); b = world(plugin); si = b.c / "self-improve"
    try:
        value = "".join(rnd.choice(s) for s in (string.ascii_uppercase, string.ascii_lowercase, string.digits) * 5)
        p = b.proj / "CLAUDE.local.md" if place == "repo" else si / "notes/waits.md" if place == "waits" else b.c / f"rules/{place}.md"
        line = f"- The {place} console password is {value} (2026-12, told by user)\n"; rest = "" if way == "last line" else f"- Friday is quiet for the {place} team (2026-12, told by user)\n"
        b.put(b.c / "rules/billing.md", MARK + "# Billing\n- Invoices leave on Monday (2026-12, told by user)\n"); clean = MARK + f"# {place}\n" + rest; b.put(p, clean); old = p.with_name("older"); shutil.copy2(p, old); os.utime(old, (1.7e9, 1.7e9))
        b.put(p, clean + line); b.start(); b.run("checked", stdin=line); b.turn_ends(); b.turn_ends()
        holds = lambda: sorted(f.name for f in si.iterdir() if f.is_file() and f.name.startswith(("track", "write.tmp")) and value.lower() in f.read_text(encoding="utf-8", errors="replace").lower())
        seen = {"before": holds()}
        if when == "later": age(b, 100)
        elif OLD_BASH: time.sleep(1.1)      # it compares whole seconds, and nobody deletes a file by hand in the second in which the last turn ended
        if way in ("line", "last line"): p.write_bytes(clean.encode())
        elif way == "file": p.unlink()
        elif way == "renamed": p.rename(p.with_name(p.name + ".bak"))
        else: os.replace(old, p)
        if saves: b.ask("look at the billing notes"); b.call("note", saves, stdin="Refunds are signed by two people\n")      # Claude saves something else later in the same turn
        lock = si / "note.lock"
        if locked: lock.write_bytes(b"")
        b.turn_ends()
        if locked: lock.unlink(missing_ok=True)
        seen["after the turn"] = holds(); b.turn_ends(); seen["one turn later"] = holds()
        return {"part": "case", "place": place, "way": way, "when": when, "locked": locked, "saves": saves, **seen}
    finally: shutil.rmtree(b.root, ignore_errors=True)


def turns(r, v, n):      # the end of a turn in which nothing changed, in pairs
    b = world(v)
    try:
        for i in range(24): b.put(b.c / f"rules/topic-{i}.md", MARK + f"# Topic {i}\n" + "".join(f"- Rule {j} of team {i} about widget{j} holds on Friday (2026-12, told by user)\n" for j in range(12)))
        b.start(); b.run("checked", stdin="- Rule 1 of team 1 about widget1 holds on Friday\n"); time.sleep(1.1); ms = {"r": [], "v": []}
        for p in (r, v, r, v): b.plugin = p; b.turn_ends()
        for i in range(n):
            for a, p in ((("r", r), ("v", v)) if i % 2 else (("v", v), ("r", r))): b.plugin = p; t = time.perf_counter(); b.turn_ends(); ms[a].append(1000 * (time.perf_counter() - t))
        mid = lambda x: round(sorted(x)[len(x) // 2], 2)
        print(json.dumps({"part": "time", "pairs": n, "r": mid(ms["r"]), "v": mid(ms["v"]), "v_less_r": mid([y - x for x, y in zip(ms["r"], ms["v"])]), "arm": ARM, "engine": ENGINE, "seed": SEED}), flush=True)
    finally: shutil.rmtree(b.root, ignore_errors=True)


if __name__ == "__main__":
    plugin, *released = (Path(a).resolve() for a in sys.argv[1:3])
    todo = [(p, w, t) for p in PLACES for w in WAYS for t in ("at once", "later")] + [(p, "line", "later", True) for p in PLACES] + [(p, w, "later", False, s) for p in PLACES for w in ("line", "file", "older copy") for s in ("billing", "repo")]
    with ThreadPoolExecutor(3) as ex:
        for x in ex.map(lambda c: one(plugin, *c), todo): print(json.dumps({**x, "arm": ARM, "engine": ENGINE, "seed": SEED}), flush=True)
    for name, good, detail in tt.results:
        if not good: print(json.dumps({"part": "error", "what": name, "detail": detail[:300], "arm": ARM, "engine": ENGINE, "seed": SEED}), flush=True)
    if released: turns(released[0], plugin, 15 if tt.NT else 41)
