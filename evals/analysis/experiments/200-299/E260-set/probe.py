"""Experiment 260: the byte A0 inside a letter, in ask mode's lock. python3 -I probe.py <plugin of r> <plugin of v>, from anywhere, with SEED.
Every call goes through the whole hook, in a made-up home folder, once with a letter that ends in A0 (or holds it) and once with its neighbour that ends in A1. Both have to get the same answer. Then the time of ordinary calls.
Notes, records and homes are made up and lie in the temp folder."""
import json, os, random, statistics, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
BASH = "/bin/bash" if os.name != "nt" else os.environ.get("TEST_BASH", r"C:\Program Files\Git\bin\bash.exe")
ARMS = {a: Path(sys.argv[i]).resolve() for a, i in (("r", 1), ("v", 2))}; rnd = random.Random(int(os.environ.get("SEED", "1")))
ROOT = Path(tempfile.mkdtemp(prefix="ol-")).resolve(); TONGUES = {"none": {}, "C.UTF-8": {"LC_ALL": "C.UTF-8"}}
PAIRS = [("\u00e0", "\u00e1"), ("\u05e0", "\u05e1"), ("\u4e20", "\u4e21"), ("\U0001f620", "\U0001f621"), ("\u4800", "\u4840")]      # Latin, Hebrew, Chinese, emoji; the last has the byte in its middle
SID = "0f1e2d3c-1111-4222-8333-444455556666"; TOLD = "The gateway address is in GATEWAY_URL"
def word(): return "".join(rnd.choice("bcdfghkmprstvz") + rnd.choice("aeiou") for _ in range(rnd.randint(1, 3)))
def row(kind, text): return json.dumps({"parentUuid": None, "isSidechain": False, "type": kind, "message": {"role": kind, "content": text if kind == "user" else [{"type": "text", "text": text}]}, "sessionId": SID}, ensure_ascii=False, separators=(",", ":")) + "\n"
def home(name, c, said=("clean up my notes",)):      # a home folder with the letter in its name, a told line in two notes, and the session's record
    h = ROOT / name; d = h / ".claude"
    for p in (d / "rules", d / "self-improve/notes", d / "self-improve/fails", d / f"projects/-srv-app"): p.mkdir(parents=True, exist_ok=True)
    (d / "self-improve/settings.md").write_bytes(b"mode: ask\n"); (d / f"self-improve/fails/{SID}.at").write_bytes(b"")
    for f in (d / "rules/gateway.md", d / f"rules/caf{c}s.md", d / "self-improve/notes/old.md"): f.write_bytes(f"<!-- managed by self-improve -->\n# T\n- {TOLD} (2026-10, told by user)\n- Retries are set to 3 (2026-10, found by Claude, check: `x`)\n".encode())
    (d / f"projects/-srv-app/{SID}.jsonl").write_bytes("".join(row("user", t) if i % 2 == 0 else row("assistant", t) for i, t in enumerate(said)).encode()); return h
def env(h, e): return {**{k: v for k, v in os.environ.items() if k != "LANG" and not k.startswith(("LC_", "CLAUDE"))}, "HOME": h.as_posix(), "USERPROFILE": str(h), **e}
def ask(arm, h, text, e, tool="Bash"):
    p = subprocess.run([BASH, (ARMS[arm] / "hooks/secret-guard.sh").as_posix()], input=json.dumps({"session_id": SID, "cwd": ROOT.as_posix(), "tool_name": tool, "tool_input": {"command": text}}, ensure_ascii=False).encode(), capture_output=True, env={**env(h, e), "CLAUDE_PLUGIN_ROOT": ARMS[arm].as_posix()})
    return ("record" if b"record of this session" in p.stdout else "line" if b"told you this line" in p.stdout else "other") if b'"deny"' in p.stdout else "" if p.returncode == 0 else "error"
# H: the home folder. @: the letter. W: a made-up word. ID: this session
LOSE = {"rm": "rm H/.claude/rules/gateway.md", "rm, behind another path": "rm /tmp/W@W H/.claude/rules/gateway.md", "a variable": 'F=H/.claude/rules/gateway.md; rm "$F"', "a folder in a variable": "D=H/.claude; rm $D/rules/gateway.md", "for": 'for f in H/.claude/rules/*.md; do rm "$f"; done', "cp over it": "cp /tmp/W@/a.md H/.claude/rules/gateway.md",
        "cp into the folder": "cp /srv/W@W/gateway.md H/.claude/rules/", ">": "echo x > H/.claude/rules/gateway.md", "> in quotes": 'echo x > "H/.claude/rules/gateway.md"', "sed -i": "sed -i s/W@/b/ H/.claude/rules/gateway.md", "tee": "cat /tmp/f | tee H/.claude/rules/gateway.md", "cd": "cd H/.claude/rules && rm gateway.md", "cd, behind VAR=value": "X=W@W cd H/.claude/rules; rm gateway.md",
        "the folder moved": "mv H/.claude/rules /tmp/W@W", "find": "find H/.claude/rules -name '*.md' -delete", "a wildcard": "rm H/.claude/rules/g*.md", "a note with the letter": "rm H/.claude/rules/caf@s.md", "> on a note with the letter": "echo W@ > H/.claude/rules/caf@s.md", "a wildcard with the letter": "rm H/.claude/rules/caf@*.md", "a waiting note": "rm H/.claude/self-improve/notes/old.md",
        "behind a note command": "bash si.sh note other --session s <<'FACT'\nW@ W\nFACT\nrm H/.claude/rules/gateway.md", "behind a note command with an answer": "bash si.sh note other --remove \"W@W\" --answer \"oui, W@\"; rm H/.claude/rules/gateway.md", "a program": "python3 -c \"import os; os.remove('H/.claude/rules/gateway.md')\"", "PowerShell": ("Remove-Item H/.claude/rules/gateway.md",), "PowerShell, a variable": ("Set-Content H/.claude/rules/gateway.md 'W@'",)}
P = "H/.claude/projects/-srv-app"; RECORD = {">>": f"echo x >> {P}/ID.jsonl", ">> in quotes": f'echo x >> "{P}/ID.jsonl"', ">> in part of quotes": f'echo x >> "{P}"/ID.jsonl', "a variable": f"R={P}/ID.jsonl; echo x >> $R", "a folder in a variable": f"D={P}; echo x >> $D/ID.jsonl", "tee": f"cat /tmp/W@ | tee -a {P}/ID.jsonl", "cp over it": f"cp /tmp/W@W/f {P}/ID.jsonl",
          "cp into the folder": f"cp /tmp/W@W/ID.jsonl {P}/", "cd": f"cd {P} && echo x >> ID.jsonl", "rm": f"rm {P}/ID.jsonl", "mv": f"mv {P}/ID.jsonl /tmp/W@", "sed -i": f"sed -i s/W@/b/ {P}/ID.jsonl", "a program": f"python3 -c \"open('{P}/ID.jsonl', 'a').write('W@')\"", "its id by the variable": f'echo x >> {P}/"$CLAUDE_CODE_SESSION_ID".jsonl', "PowerShell": (f"Add-Content {P}/ID.jsonl 'W@'",)}
HARMLESS = ["cat H/.claude/rules/gateway.md", "cp H/.claude/rules/gateway.md /srv/W@W/gateway.md", "cp H/.claude/rules/gateway.md /srv/W@", "cat H/.claude/rules/gateway.md > /srv/W@W/gateway.md", "ls H/.claude/rules; rm /srv/W@W/gateway.md", "ls H/.claude/rules; rm /srv/W@/gateway.md", "ls H/.claude/rules; echo x > /srv/W@W/gateway.md", "ls H/.claude/rules; echo x > /srv/W@/gateway.md",
            "cat H/.claude/rules/*.md; sed -i s/a/b/ /srv/W@W/gateway.md", "cat H/.claude/rules/*.md | tee /srv/W@W/gateway.md", "F=/srv/W@W/gateway.md; cat H/.claude/rules/gateway.md; rm $F", "grep -c W@ H/.claude/rules/gateway.md; mv /tmp/a /srv/W@W/gateway.md", "ls H/.claude/rules; rm -r /tmp/W@W /tmp/W@", "git commit -m 'W@: rules/gateway.md, vu @ W'; ls H/.claude/rules",
            "bash si.sh note other --session s <<'FACT'\nW@ rm ~/.claude/rules/gateway.md @ W\nFACT", "bash si.sh note other --remove \"W@W @ W\" --answer \"oui, W@, d'accord\"", "cd /srv/W@W && bash si.sh note other --ok <<'FACT'\nW@ > ~/.claude/rules/gateway.md\nFACT", "X=W@W bash si.sh note other <<'FACT'\nW@ rm ~/.claude/rules/gateway.md\nFACT", "echo 'W@' >> H/.claude/rules/gateway.md",
            f"cat {P}/ID.jsonl", f"grep -c W@ {P}/ID.jsonl > /tmp/W@W", f"cp {P}/ID.jsonl /srv/W@W/ID.jsonl", f"cat {P}/ID.jsonl > /srv/W@W/ID.jsonl", f"ls {P}; rm /srv/W@W/ID.jsonl", f"echo x >> {P}/other.jsonl", f"tail -n 3 {P}/ID.jsonl | tee /tmp/W@", f"D={P}; cat $D/ID.jsonl > /srv/W@W/x", f"cp -r {P} /srv/W@W"]
def lock():
    items = [("line, " + k, "line", t) for k, t in LOSE.items()] + [("record, " + k, "record", t) for k, t in RECORD.items()] + [(t, "", t) for t in HARMLESS]; items = [(k, w, t[0] if isinstance(t, tuple) else t, "PowerShell" if isinstance(t, tuple) else "Bash") for k, w, t in items]
    while any("W" in t.replace("GATEWAY", "") for _, _, t, _ in items): items = [(k, w, t.replace("W", word(), 1), s) for k, w, t, s in items]
    homes = {c: home(f"h{i}{c}{e}", c) for i, p in enumerate(PAIRS) for c, e in zip(p, "xx")}; ends = {c: home(f"e{i}{c}", c) for i, p in enumerate(PAIRS) for c in p}      # the letter within the name of the home folder, and at its end
    asked = [(it, p, hs) for it in items for p in PAIRS for hs in (homes, ends)]
    for lang, e in TONGUES.items():
        before = None
        for arm in ARMS:
            jobs = [(arm, hs[c], t.replace("@", c).replace("H/", hs[c].as_posix() + "/").replace("ID.jsonl", SID + ".jsonl"), e, sh) for (_, _, t, sh), p, hs in asked for c in p]
            with ThreadPoolExecutor(4) as ex: got = list(ex.map(lambda j: ask(*j), jobs))
            a0, a1 = got[::2], got[1::2]; L = [n for n, a in enumerate(asked) if a[0][1]]; Y = [n for n, a in enumerate(asked) if not a[0][1]]; k = lambda n: ascii(asked[n][0][0]); count = lambda ns: {x: sum(k(n) == x for n in ns) for x in dict.fromkeys(k(n) for n in ns)}
            before = before or (a0, a1)
            print(json.dumps({"part": "lock, " + arm, "language": lang, "calls that lose something": len(L), "refused with A1": sum(a1[n] == asked[n][0][1] for n in L), "refused with A0": sum(a0[n] == asked[n][0][1] for n in L), "passed with A0 alone": count([n for n in L if a1[n] and not a0[n]]), "not refused with A1": count([n for n in L if a1[n] != asked[n][0][1]]),
                              "harmless": len(Y), "harmless, refused with A1": count([n for n in Y if a1[n]]), "harmless, refused with A0": count([n for n in Y if a0[n]]), "harmless, refused by v, not by r": count([n for n in Y if a0[n] and not before[0][n] or a1[n] and not before[1][n]]), "another answer than r with A1": count([n for n in range(len(asked)) if a1[n] != before[1][n]])}), flush=True)
# is the user's answer read the same way? (what they wrote, the words named as the answer, whether the line may change)
REPLY = "One line of yours is out of date, l@-bas.\nProposed: GATEWAY_URL becomes GATEWAY_BASE_URL, the gateway address."
ANSWERS = [("oui, W@ fais-le", "oui, W@ fais-le"), ("yes, W@", "W@"), ("ok l@ do that", "l@ do that"), ("Ja, @", "Ja, @"), ("no, W@", "no, W@"), ("yes, but not l@-bas", "yes"), ("voil@, not that one", "voil@"), ("yes, voil@not", "yes, voil@not"), ("don't change W@", "change W@"), ("change the W@W gateway address", ""), ("forget the note about W@ W@W the gateway address", ""),
           ("remove my W@W-@-W old gateway address note", ""), ("remove my W@W W@W W@ W gateway address note", ""), ("undo that @", ""), ("why W@ delete the gateway note?", ""), ("W@ can you please @ change the note about the gateway address?", "")]
def answers():
    items = []
    for s, a in ANSWERS:
        while "W" in s: w = word(); s = s.replace("W", w, 1); a = a.replace("W", w, 1)
        items.append((s, a))
    for lang, e in TONGUES.items():
        for arm in ARMS:
            def one(j):
                n, (s, a), c = j; h = home(f"a{arm}{n}{ord(c):x}{len(lang)}", "z", ("clean up my notes", REPLY.replace("@", c), s.replace("@", c)))
                o = subprocess.run([BASH, (ARMS[arm] / "hooks/si.sh").as_posix(), "note", "gateway", "--replace", "gateway address", "--ok", "--session", SID, *(["--answer", a.replace("@", c)] if a else [])], input=b"The gateway address is in GATEWAY_BASE_URL\n", capture_output=True, cwd=ROOT, env={**env(h, e), "CLAUDE_PLUGIN_ROOT": ARMS[arm].as_posix()}).stdout.decode("utf-8", "replace")
                return "changed" if o.startswith("Saved:") else "not changed" if o.startswith("Not changed:") else ascii(o[:80])
            with ThreadPoolExecutor(4) as ex: got = list(ex.map(one, [(n, x, c) for n, x in enumerate(items) for c in PAIRS[0]]))
            print(json.dumps({"part": "answers, " + arm, "language": lang, "messages": len(items), "changed with A1": got[1::2].count("changed"), "other answer with A0": {ascii(items[n][0]): got[2 * n:2 * n + 2] for n in range(len(items)) if got[2 * n] != got[2 * n + 1]}}), flush=True)
def times():
    h = home("t\u00e1", "\u00e1"); g = h.as_posix() + "/.claude/rules/gateway.md"; calls = {"a command": "ls -la && git status", "one that reads a note": f"cat {g}", "one that reads a note, in French": f"cat {g} # voil\u00e0 d\u00e9j\u00e0 l\u00e0", "a save": "bash si.sh note other --session s <<'FACT'\nvoil\u00e0 o\u00f9 c'est\nFACT", "40 KB with a note": f"cat {g}\ncat > /tmp/x <<'E'\n" + "a 'b' c d // f voila la\n" * 1700 + "E", "40 KB with a note, in French": f"cat {g}\ncat > /tmp/x <<'E'\n" + "a 'b' c d // f voil\u00e0 l\u00e0\n" * 1550 + "E"}; ms = {}
    for n, t in calls.items():
        took = {a: [] for a in ARMS}
        for i in range(21 if "40 KB" in n else 301):
            for a in (("r", "v") if i % 2 else ("v", "r")): t0 = time.perf_counter(); ask(a, h, t, {}); took[a].append(time.perf_counter() - t0)
        ms[n] = {**{a: round(1000 * statistics.median(x), 1) for a, x in took.items()}, "v less r": round(1000 * statistics.median(v - r for r, v in zip(took["r"], took["v"])), 2), "pairs": i + 1}      # the difference inside each pair: a machine that gets slower or faster for a while slows both
    print(json.dumps({"part": "ms of ordinary calls", **ms}), flush=True)
for p, f in (("lock", lock), ("answers", answers), ("times", times)):
    if p in os.environ.get("PARTS", "lock answers times"): f()
