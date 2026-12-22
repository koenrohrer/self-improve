"""Experiment NNN: rules already written down, brought into the notes. python3 -I ENNN-probe.py <plugin of r> <plugin of v>, with SEED, from the top of the repo. Made-up repos in random forms; prints counts only.
Every line of text carries a word of its own (k17), so that a line can be followed from the file into the list and into the notes, without asking the script."""
import json, os, random, re, shutil, statistics, subprocess, sys, tempfile, time
from pathlib import Path
NT = os.name == "nt"; BASH = r"C:\Program Files\Git\bin\bash.exe" if NT else "/bin/bash"
PLACE = tempfile.TemporaryDirectory(); R, V = (Path(shutil.copytree(a, Path(PLACE.name).resolve() / n)) for a, n in zip(sys.argv[1:3], "rv")); DATE = int(time.time()) - 5000
for f in [*R.rglob("*"), *V.rglob("*")]: os.utime(f, (DATE, DATE))        # both arms get the same file dates (experiment 208)
SEED = int(os.environ.get("SEED", "1")); N = int(os.environ.get("N", "20"))
W = "use never always tests queue deploy branch `make build` tabs, spaces release cache the a in for before after prüfen テスト \"quoted\" $HOME C:\\temp & | <T> *not* 100% it's".split(" ")
SEC = ["the admin password is %s", "password: %s", "token = %s", "DB_PASSWORD=%s", "The gateway API key is %s"]
OUT = {"part": "import", "seed": SEED, "repos": N, "files": 0, "lines that are not empty": 0, "lost": 0, "doubled": 0, "words changed on the way into the list": 0, "words from a line that is not named": 0,
       "offered": 0, "chosen": 0, "saved word for word, once": 0, "saved without being chosen": 0, "secrets": 0, "secrets printed or saved": 0, "clean texts called a secret": 0, "files changed": 0, "count line wrong": 0, "error text or another exit status": 0, "slowest list, s": 0}
FILES = ["CLAUDE.md", ".claude/CLAUDE.md", "AGENTS.md", ".github/copilot-instructions.md", ".github/instructions/a.instructions.md", ".github/instructions/b/c.instructions.md", ".cursor/rules/d.mdc", ".cursor/rules/e f/g.mdc", ".cursorrules"]
class Text:
    def __init__(self, rnd, start): self.r, self.k, self.out, self.vals = rnd, start, [], []
    def words(self, a=2, b=12, end=""): self.k += 1; return f"k{self.k} " + " ".join(self.r.choice(W[:14] if i == 0 else W) for i in range(self.r.randint(a, b))) + " done" + end
    def secret(self): v = "".join(self.r.choice("abcdefghkmnpqrstuvwxyzABCDEFGHKMNPQRSTUVWXYZ23456789") for _ in range(21)) + "7Qz"; self.vals.append(v); self.k += 1; return f"k{self.k} " + self.r.choice(SEC) % v
    def block(self):
        r, o = self.r, self.out; kind = r.choice(["head", "head", "list", "list", "list", "para", "para", "code", "table", "comment", "quote", "rule", "open", "long", "secret"]); gap = lambda: o.append("") if r.random() < .7 else None
        if kind == "head": o.append("#" * r.randint(1, 4) + " " + self.words(1, 3)); gap()
        elif kind in ("list", "open"):
            if kind == "open": o.append(self.words(1, 4, ":")); gap()
            mark = r.choice(["- ", "* ", "+ ", "1. "]); step = r.choice([2, 4])
            for _ in range(r.randint(1, 6)):
                o.append(mark + self.words(end=":" if r.random() < .15 else ""))
                for _ in range(r.choice([0, 0, 0, 1, 2])): o.append(" " * step + "- " + self.words())
                if r.random() < .15: o.append("   " + self.words())
            o.append("")
        elif kind == "para": o += [self.words() for _ in range(r.randint(1, 4))] + [""]
        elif kind == "code": f = r.choice(["```", "~~~", "````"]); o += [f + r.choice(["", "bash"])] + [r.choice(["# ", "- ", "", "  "]) + self.words() for _ in range(r.randint(1, 4))] + [f]; gap()
        elif kind == "table": o += ["| " + self.words(1, 2) + " | b |", "|---|---|"] + [f"| {self.words(1, 2)} | x |" for _ in range(r.randint(1, 3))] + [""]
        elif kind == "comment": o += r.choice([["<!-- " + self.words() + " -->"], ["<!--", "- " + self.words(), "-->"]]); o.append("")
        elif kind == "quote": o += ["> " + self.words() for _ in range(r.randint(1, 2))] + [""]
        elif kind == "rule": o += ["", r.choice(["---", "***", "___"]), ""]
        elif kind == "long": o += ["- " + self.words(200, 260), ""]
        elif kind == "secret": o += ["- " + self.secret(), ""]
nums = lambda t: [n for p in t.replace(" ", "").split(",") for a, _, z in [p.partition("-")] for n in range(int(a), int(z or a) + 1)]
for s in range(N):
    rnd = random.Random(SEED * 1000 + s)
    with tempfile.TemporaryDirectory() as d:
        root = Path(d).resolve(); home = root / "home"; proj = root / rnd.choice(["proj", "a proj", "it's"]); home.mkdir(); proj.mkdir(); src, vals, k = {}, [], 0
        for f in rnd.sample(FILES, rnd.randint(1, 5)):
            t = Text(rnd, k)
            if f.endswith((".mdc", ".instructions.md")) and rnd.random() < .7: t.out += ["---", rnd.choice(["applyTo", "globs"]) + ": " + rnd.choice(['"**"', "src/**/*.ts", '"a/**,b/**"']), "---", ""]
            for _ in range(rnd.choice([0, 1, 4, 10, 25])): t.block()
            k = t.k; vals += t.vals; raw = rnd.choice(["\n", "\n", "\r\n"]).join(t.out) + rnd.choice(["", "\n"]); src[f] = (t.out, (rnd.choice(["", "", "\ufeff"]) + raw).encode())
            p = proj / f; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(src[f][1])
        env = {**os.environ, "HOME": str(home), "USERPROFILE": str(home), "CLAUDE_PLUGIN_ROOT": V.as_posix(), "SELF_IMPROVE_TODAY": "2026-12-21", "CODEX_HOME": str(home / "none"), "COPILOT_HOME": str(home / "none")}
        def run(*a):
            q = subprocess.run([BASH, (V / "hooks/si.sh").as_posix(), "import", *a], capture_output=True, cwd=proj, env=env); OUT["error text or another exit status"] += bool(q.stderr or q.returncode)
            return q.stdout.decode("utf-8", "replace").replace("\r\n", "\n")
        t0 = time.time(); out = run(); OUT["slowest list, s"] = max(OUT["slowest list, s"], round(time.time() - t0, 1)); OUT["files"] += len(src); OUT["secrets"] += len(vals)
        named, items, f = {x: {} for x in src}, {}, None                          # named: file -> line -> how often
        for l in out.split("\n"):
            if m := re.match(r"(\S.*), lines: \d+", l): f = m[1]; continue
            if m := re.match(r"  (\d+)\. (.*)  \[lines? ([\d, -]+)[^\]]*\]$", l): at = nums(m[3]); items[int(m[1])] = (m[2], f, at)
            elif m := re.match(r"  - lines? ([\d, -]+): (.*)", l):
                at = nums(m[1])
                if "looks like it contains" in m[2]: OUT["clean texts called a secret"] += not any(v in "\n".join(src[f][0][n - 1] for n in at) for v in vals)
            else: continue
            for n in at: named[f][n] = named[f].get(n, 0) + 1
        full = {(f, n) for f in src for n, l in enumerate(src[f][0], 1) if l.strip()}; OUT["lines that are not empty"] += len(full)
        OUT["lost"] += sum(n not in named[f] for f, n in full); OUT["doubled"] += sum(c > 1 for f in named for c in named[f].values())
        word = {w: (f, n) for f in src for n, l in enumerate(src[f][0], 1) for w in re.findall(r"\bk\d+\b", l)}
        for text, f, at in items.values():
            for n in at:
                l = src[f][0][n - 1].strip(); l = re.sub(r"^(> ?|[-*+] )", "", l); OUT["words changed on the way into the list"] += l not in text
            OUT["words from a line that is not named"] += any(word[w][0] != f or word[w][1] not in named[f] for w in re.findall(r"\bk\d+\b", text))
        total = sum(len(src[f][0]) - (1 if src[f][0] and not src[f][0][-1] and not src[f][1].endswith(b"\n") else 0) for f in src); m = re.search(r"^Lines read: (\d+) = (\d+) in the numbers \+ (\d+) named with a reason \+ (\d+) empty", out, re.M)
        OUT["count line wrong"] += not m or int(m[1]) != sum(map(int, m.groups()[1:])) or int(m[2]) != sum(len(x[2]) for x in items.values()) or int(m[2]) + int(m[3]) < len(full)
        OUT["offered"] += len(items); pick = sorted(rnd.sample(sorted(items), rnd.randint(0, min(12, len(items))))); said = ""
        if pick: said = run("save", "picked", ",".join(map(str, pick)), "--list", re.search(r"--list (\d+)", out)[1], "--ok")
        notes = [l for p in (home / ".claude").rglob("picked.md") for l in p.read_text(encoding="utf-8").split("\n") if l.startswith("- ")]; notes = [re.sub(r" \(2026-12, found by Claude, check: `[^`]*`\)$", "", l[2:]) for l in notes]
        OUT["chosen"] += len(pick); OUT["saved word for word, once"] += sum(notes.count(items[n][0]) == 1 for n in pick); OUT["saved without being chosen"] += sum(l not in [items[n][0] for n in pick] for l in notes)
        every = out + said + "".join(p.read_text(encoding="utf-8", errors="replace") for p in home.rglob("*") if p.is_file()); OUT["secrets printed or saved"] += sum(v in every for v in vals); OUT["files changed"] += sum((proj / f).read_bytes() != b for f, (_, b) in src.items())
print(json.dumps(OUT, ensure_ascii=False), flush=True)
with tempfile.TemporaryDirectory() as d:                  # an ordinary prompt, both arms in turn, each with a home of its own
    took = {"r": [], "v": []}
    for i in range(41):
        for a, p in ((("r", R), ("v", V)) if i % 2 else (("v", V), ("r", R))):
            h = Path(d) / a; h.mkdir(exist_ok=True); e = {**os.environ, "HOME": str(h), "USERPROFILE": str(h), "CLAUDE_PLUGIN_ROOT": p.as_posix()}; t0 = time.time()
            subprocess.run([BASH, (p / "hooks/si.sh").as_posix(), "prompt"], input=json.dumps({"session_id": "s", "cwd": d, "prompt": "run the tests"}).encode(), capture_output=True, env=e); took[a].append(time.time() - t0)
print(json.dumps({"part": "prompt, ms, median of 41", **{a: round(1000 * statistics.median(x), 1) for a, x in took.items()}}), flush=True)
