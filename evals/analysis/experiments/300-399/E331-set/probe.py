#!/usr/bin/env python3
"""Does --replace right after a save take the old line away, and nothing else?  probe.py <released plugin> <changed plugin>, with SEED and ENGINE (bash, 5.1 or 7)

Made-up home folders and notes only. Prints one line of JSON per kind and, for v, what went wrong; ends with 1 when a condition of plan.md does not hold."""
import collections, json, os, random, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); import test_windows as tw
SEED, ENGINE = int(os.environ.get("SEED", "1")), os.environ.get("ENGINE", "bash"); ARMS = {"r": Path(sys.argv[1]).resolve(), "v": Path(sys.argv[2]).resolve()}
KINDS = {"after a save": 24, "after a save, with words": 12, "ask mode, agreed": 12, "ask mode, not agreed": 12, "another rule": 24, "only found": 6, "notes page": 6}
SAME = ("ask mode, not agreed", "another rule", "only found", "notes page")      # here v has to do exactly what r does
MONTH = "2026-12"; PLAIN = "webshop invoice harbour printer laptop holiday ticket parcel window garden customer meeting".split()


def one(kind, i):
    rnd = random.Random(f"{SEED} {kind} {i}"); t = Path(tempfile.mkdtemp(prefix="ras \u00e9 ")).resolve(); out = {}
    words = lambda tag: tag + " " + " ".join(rnd.choice(tw.WORDS) for _ in range(rnd.randint(3, 9)))
    line = lambda f, told=True: f"- {f} (2026-10, " + ("told by user)" if told else "found by Claude, check: `grep -n x a.py`)")
    place = ("rules/portkey.md", "self-improve/notes/portkey.md", "repo")[i % 3] if ENGINE == "bash" else ("rules/portkey.md", "repo")[i % 2]
    old, new = words("oldest harbour lantern"), words("newest"); near = re.sub("^newest", "newer", new); rest = [line(words(f"rest{j}"), rnd.random() < .6) for j in range(rnd.randint(1, 6))]
    lines = rest[:]; lines.insert(rnd.randint(0, len(rest)), line(old, not kind.startswith("after") or rnd.random() < .7))
    if not kind.startswith("after"): lines.insert(rnd.randint(0, len(lines)), line(near if kind == "another rule" else new, kind != "only found"))
    eol = "\r\n" if rnd.random() < .3 else "\n"; head = "" if place == "repo" else tw.HEAD + "# Portkey: how we use it\n"; body = (head + "\n".join(lines) + "\n").replace("\n", eol).encode()
    if rnd.random() < .2: body = b"\xef\xbb\xbf" + body
    if kind == "after a save, with words" and place == "repo": place = "rules/portkey.md"; body = (tw.HEAD + "# Portkey: how we use it\n").encode() + body.lstrip(b"\xef\xbb\xbf")      # a repo's notes take no words
    again = rnd.choice([new, re.sub("[a-z]+", lambda m: m[0].upper(), new), f"- {new} ({MONTH}, told by user)"]); topic = "repo" if place == "repo" else "portkey"
    try:
        for arm, plugin in ARMS.items():
            h = t / arm; p = h / "my proj"; c = h / ".claude"; (c / "rules").mkdir(parents=True); (c / "self-improve/notes").mkdir(parents=True); p.mkdir(); subprocess.run(["git", "init", "-q", str(p)], check=True)
            (c / "self-improve/settings.md").write_bytes((b"mode: ask" if kind.startswith("ask") else b"mode: auto") + (b"\nloaded_notes: 10\n" if "notes/" in place else b"\nloaded_notes: 0\n"))      # 0 would bring a topic that waits outside the session back into it
            f = p / "CLAUDE.local.md" if place == "repo" else c / place; f.write_bytes(body); env = tw.env_for(h, plugin)
            def run(*a, facts=None):
                if ENGINE != "bash": q = tw.si(ENGINE, plugin, env, p, *a, facts=facts)
                else: x = subprocess.run([tw.tg.BASH, (plugin / "hooks/si.sh").as_posix(), *a], input=(facts or "").encode(), capture_output=True, env={**env, "HOME": str(h)}, cwd=p); q = (0, x.stdout.decode(), x.stderr.decode())
                return (q[1] + q[2]).replace("\r", "").replace(h.as_posix(), "~")
            asked = lambda tag: ("--with", " / ".join(f"{tag}{j} " + " ".join(rnd2.choice(PLAIN) for _ in range(6)) for j in range(8))) if kind.endswith("words") else (); rnd2 = random.Random(f"{SEED} {i}")
            if kind.endswith("words"): run("note", topic, "--replace", old, *asked("before"), facts=old)      # the old line has words of its own
            if kind.startswith("after"): run("note", topic, *(asked("first") if i % 2 else ()), facts=new)
            before = f.read_bytes(); opts = asked("second")
            if kind.startswith("ask"):
                w = "yes, do that" if kind == "ask mode, agreed" else "no, keep it"; (c / "projects/-p").mkdir(parents=True); (c / "projects/-p/s-1.jsonl").write_bytes(tw.talk([("x", f"Proposed: {old} goes, {new} takes its place. Shall I?"), w]).encode())
                (c / "self-improve/fails").mkdir(); (c / "self-improve/fails/s-1.asks").write_bytes(f"=\n+{new}\n=\n".encode()); opts = ("--ok", "--session", "s-1", "--answer", w)
            if kind == "notes page": opts = ("--from", "the notes page")
            said = run("note", topic, "--replace", old, *opts, facts=again); after = f.read_bytes(); log = (c / "self-improve/log.md").read_bytes()
            kept = c / "self-improve/related.txt"; kept = [l for l in kept.read_text(encoding="utf-8").splitlines() if "\t" in l] if kept.exists() else []
            if kind.startswith("after"): run("undo")
            bom = b"\xef\xbb\xbf"[: 3 * before.startswith(b"\xef\xbb\xbf")]; want = bom + b"".join(l for l in before[len(bom):].splitlines(True) if b"- oldest " not in l)
            out[arm] = {"gone": after == want and after != before, "logged": b"- oldest " in log and b": removed " in log, "back": f.read_bytes() == before, "same": (said, after, log), "said": said[:300], "kept": kept}
        v = out["v"]
        if kind in SAME: good = v["same"] == out["r"]["same"]
        else: good = v["gone"] and v["logged"] and v["said"].startswith("Removed: ") and (v["back"] or not kind.startswith("after"))
        if kind.endswith("words"):      # the line that stays has the words of the second call, as r writes them, and the old line's are gone. Where the fact comes again in capitals r itself loses them. PowerShell keeps no words
            mine = lambda a: [l.lower() for l in out[a]["kept"] if "\tnewest " in l.lower()]
            good = good and (mine("v") == mine("r") or again != new and again[0] != "-") and len(out["v"]["kept"]) == len(mine("v")) == (ENGINE == "bash") and all("second7" in l for l in mine("v"))
        return kind, good, out["r"]["gone"], v["said"]
    except Exception as e: return kind, False, False, f"error: {e!r}"[:300]
    finally: shutil.rmtree(t, ignore_errors=True)


def main():
    todo = [(k, i) for k, n in KINDS.items() for i in range(n)]
    with ThreadPoolExecutor(4) as ex: got = list(ex.map(lambda a: one(*a), todo))
    n = collections.Counter(k for k, *_ in got); bad = [g for g in got if not g[1]]
    for k in KINDS: print(json.dumps({"seed": SEED, "engine": ENGINE, "kind": k, "cases": n[k], "v as it should": sum(g[1] for g in got if g[0] == k), "r took the old line away": sum(g[2] for g in got if g[0] == k)}))
    for g in bad: print("wrong:", g[0], "|", g[3])
    print("HOLDS" if n == collections.Counter(KINDS) and not bad else "FAILED"); return bool(bad)


if __name__ == "__main__": sys.exit(main())
