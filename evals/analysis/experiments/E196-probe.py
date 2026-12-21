"""Experiment 196: secrets already saved, found again. python3 E196-probe.py <plugin/hooks/secret-guard.sh>, with SEED set. Made-up values only; prints counts as JSON."""
import json, os, random, re, string, subprocess, sys, tempfile, time
from pathlib import Path

G = str(Path(sys.argv[1]).resolve()); rnd = random.Random(int(os.environ.get("SEED", 0))); AN = string.ascii_letters + string.digits
D = Path(__file__).resolve().parents[1] / "data"
rec = [(r["kind"], r["line"]) for f in ("e150", "e151", "e152", "e153") for r in json.loads((D / f"{f}_lines.json").read_text(encoding="utf-8"))["rows"]]
def value(n=24): return "".join(rnd.choice(AN) for _ in range(n - 3)) + rnd.choice(string.digits) + rnd.choice("QXZ") + rnd.choice("qxz")
def alone(l): return "deny" in subprocess.run(["/bin/bash", G], input=json.dumps({"tool_name": "Write", "tool_input": {"file_path": "/home/kr/.claude/rules/a.md", "content": l}}), capture_output=True, text=True).stdout
SEC = ["password: %s", "The gateway API key is %s", "token = %s", "password: <%s>", "Login for the wiki password: %s", "The `deploy` secret is `%s`", "DB_PASSWORD=%s", "passphrase: %s"]
root = Path(tempfile.mkdtemp()); home = root / "home"; repo = root / "repo"; repo.mkdir(); c = home / ".claude"
files = [c / "rules/portkey.md", c / "rules/team/shared.md", c / "self-improve/log.md", c / "self-improve/notes/cold topic.md", c / "skills/ship it/SKILL.md", c / "skills/ship it/run.sh", c / "self-improve/backups/old.md", repo / "CLAUDE.local.md"]
harmless = [l for k, l in rec if k != "a"]; rnd.shuffle(harmless)
clean = [l for l in harmless[:260] if not alone(l)][:200]                     # lines the guard itself lets through
planted, values = {}, []; lines = {f: [] for f in files}
for i, l in enumerate(clean): lines[files[i % 8]].append("- " + l)
for f in files:
    lines[f] += [f"- filler line {j} about the build, told by user" for j in range(rnd.choice([0, 30, 90, 400]))]
for i in range(40):
    f = files[i % 8]; v = value(rnd.choice([16, 24, 32])); values.append(v); lines[f].insert(rnd.randrange(len(lines[f]) + 1), ("P", "- " + SEC[(i // 8 + i) % 8] % v))
for f in files:
    f.parent.mkdir(parents=True, exist_ok=True); out = []
    for n, l in enumerate(lines[f], 1):
        if isinstance(l, tuple): planted[(str(f), n)] = l[1]; l = l[1]
        out.append(l)
    f.write_bytes((("\r\n" if f.suffix == ".sh" else "\n").join(out) + rnd.choice(["", "\n"])).encode())
def scan(h, cwd):
    t = time.time(); p = subprocess.run(["/bin/bash", G, "--scan"], capture_output=True, text=True, env={"HOME": str(h), "PATH": os.environ["PATH"]}, cwd=cwd); return p.stdout + p.stderr, time.time() - t
before = {f: f.read_bytes() for f in files}; o, dt = scan(home, repo)
found = {(m[1].replace("~/", str(home) + "/") if m[1] != "CLAUDE.local.md" else str(repo / m[1]), int(m[2])) for m in re.finditer(r"(?m)^(.+?):(\d+): ", o)}
print(json.dumps({"part": "scan", "planted": len(planted), "found": len(found & set(planted)), "clean lines": sum(len(x) for x in lines.values()) - 40, "clean named": len(found - set(planted)), "ranges": len(re.findall(r"(?m)^.+:\d+ to \d+: ", o)),
    "a value printed": sum(v in o for v in values), "files unchanged": all(f.read_bytes() == b for f, b in before.items()), "seconds": round(dt, 1), "missed": sorted(SEC.index(next(s for s in SEC if s.split("%")[0] in planted[k])) for k in set(planted) - found)}))
big = root / "big"; (big / ".claude/rules").mkdir(parents=True)
for i in range(100): (big / f".claude/rules/t{i}.md").write_text("\n".join("- " + rnd.choice(clean) for _ in range(30)) + "\n")
o, dt = scan(big, root); print(json.dumps({"part": "a full profile", "lines": 3000, "seconds": round(dt, 1), "says": o.strip()[-90:]}))
