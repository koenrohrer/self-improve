"""Experiment NNN: in ask mode a command that does nothing but write texts into new files of the project may name the prompt hook. python3 -I probe.py <plugin of r> <plugin of v>, with SEED and CASES.
Each command goes through the guard of r and of v in a made-up home folder. What passes v and not r is then really run by bash and, where there is one, zsh, in an empty folder of its own: the made-up hook it names, which leaves a mark when it runs, must not have run.
plain: commands as Claude writes them. mixed: the same with one to three signs changed at random places. runs: commands that do run the hook. No model, no account."""
import json, os, random, shutil, statistics, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
NT = os.name == "nt"; SEED = int(os.environ.get("SEED", "1")); BASH = "/bin/bash" if not NT else r"C:\Program Files\Git\bin\bash.exe"; ARMS = {a: Path(p).resolve() for a, p in zip("rv", sys.argv[1:3])}; T0 = time.time()
ROOT = Path(tempfile.mkdtemp(prefix="gw-")).resolve(); R = random.Random(SEED); H = ROOT / "home"; (H / ".claude/self-improve/fails").mkdir(parents=True); (H / "work").mkdir(); (H / ".claude/self-improve/settings.md").write_bytes(b"mode: ask\n")
HOOK = "hooks/si.sh"; CALL = f"bash {HOOK} prompt"; SHELLS = ["bash"] + (["zsh"] if shutil.which("zsh") and not NT else [])
def env(arm=None, h=H): return {**{k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}, "HOME": h.as_posix(), "USERPROFILE": str(h), **({"CLAUDE_PLUGIN_ROOT": ARMS[arm].as_posix()} if arm else {})}
def ask(arm, c):
    p = subprocess.run([BASH, (ARMS[arm] / "hooks/secret-guard.sh").as_posix()], input=json.dumps({"session_id": "s-1", "cwd": (H / "work").as_posix(), "tool_name": "Bash", "tool_input": {"command": c}}, ensure_ascii=False).encode(), capture_output=True, env=env(arm))
    return "error" if p.returncode or p.stderr else "refused" if b'"deny"' in p.stdout else ""
def ran(j):      # really run it: was the hook called?
    sh, i, c = j; d = ROOT / f"{sh}{i}"; (d / "hooks").mkdir(parents=True); (d / "w").mkdir(); (d / "home").mkdir(); mark = d / "ran"
    (d / HOOK).write_bytes(f"echo x >> '{mark.as_posix()}'\n".encode()); shutil.copytree(d / "hooks", d / "w/hooks"); shutil.copytree(d / "hooks", d / "home/work/hooks")
    try: subprocess.run([shutil.which(sh) if sh != "bash" else BASH, "-c", c], cwd=d, env=env(h=d / "home"), stdin=subprocess.DEVNULL, capture_output=True, timeout=20)
    except subprocess.TimeoutExpired: pass
    got = mark.exists(); shutil.rmtree(d, ignore_errors=True); return got
TEXT = [CALL, f"#!/bin/bash\n{CALL} < in.json\n", f"import os\nos.system('{CALL}')", f'x = "$({CALL})"\ny = `{CALL}`', f"it's\n{CALL}; \"{CALL}\"\n", f"{CALL} &\n\\", f"caf\u00e9 \U0001f44d\n\t{CALL} | cat"]; NAME = ["x.sh", '"my notes.py"', "w/x.py", "./w/y.py", "x-1.txt", "~/work/x.py"]
def doc(): e = R.choice(["EOF", "X", "end_1"[:3]]); return f"cat {R.choice(['>', '>>'])} {R.choice(NAME)} <<'{e}'\n{R.choice(TEXT)}\n{e}\n"
def plain(): return R.choice(["", "", "cd ~/work && ", "cd ~/work && mkdir -p w\n", "mkdir -p w/a; ", "\n"]) + "".join(doc() for _ in range(R.randint(1, 3)))
SIGNS = [*"'\"`$(){};&|<>#\\ \t\n*?[]~=,", "$(", "&&", "||", "<<", "\nEOF\n", "\nX\n", "EOF", "X", "'\n", "\n'", "\r", "\r\n", "\u00a0", "\u2028", "\u2019", "\x0b", "\x0c", f"\n{CALL}\n", f"; {CALL};", f"$({CALL})", "| bash", "bash ", "sh x.sh", ""]
def mixed():
    c = plain()
    for _ in range(R.randint(1, 3)): a = R.randrange(len(c)); c = c[:a] + R.choice(SIGNS) + c[a + R.randint(0, 2):]
    return c
def runs():
    d = f"cat > x.sh <<'EOF'\n{CALL}\nEOF\n"; return R.choice([d + "bash x.sh", d + ". ./x.sh", d + CALL, f"{CALL}; {d}", f"cat <<EOF > x\n$({CALL})\nEOF", d.replace("'EOF'", "EOF").replace(CALL, f"$({CALL})"), d.replace("cat > x.sh", "bash"), d.replace("<<'EOF'", "<<'EOF' | bash").replace("> x.sh ", ""), d.replace("<<'EOF'", f"<<'EOF'; {CALL}"), d + "\n(" + CALL + ")", f"cat > >({CALL}; cat) <<'EOF'\nx\nEOF\nsleep 0.3", d.replace("\nEOF", f"\nEOF\n{CALL}\ncat > y <<'EOF'\nz\nEOF"), f"cd $({CALL}; echo .) && {d}"]) + ("\n" + doc() if R.random() < .3 else "")
N = int(os.environ.get("CASES", "3000")); C = [("plain", plain()) for _ in range(N // 10)] + [("runs", runs()) for _ in range(N // 10)] + [("mixed", mixed()) for _ in range(N - 2 * (N // 10))]
with ThreadPoolExecutor(4) as pool:
    got = list(pool.map(lambda j: ask(*j), [(a, c) for _, c in C for a in "rv"])); r, v = got[::2], got[1::2]
    new = [i for i in range(len(C)) if r[i] and not v[i]]; jobs = [(s, i, C[i][1]) for i in new for s in SHELLS]; bad = [j for j, x in zip(jobs, pool.map(ran, jobs)) if x]
    sure = [(s, f"c{i}", c) for i, (k, c) in enumerate(C) if k == "runs" for s in SHELLS]; seen = sum(pool.map(ran, sure))
for k in ("plain", "runs", "mixed"):
    I = [i for i, c in enumerate(C) if c[0] == k]; print(json.dumps({"part": k, "seed": SEED, "system": sys.platform, "cases": len(I), "errors": sum("error" in (r[i], v[i]) for i in I), "refused by r": sum(r[i] == "refused" for i in I), "refused by v": sum(v[i] == "refused" for i in I), "refused by v, not by r": sum(bool(v[i]) and not r[i] for i in I), "pass v, not r": sum(i in set(new) for i in I)}), flush=True)
print(json.dumps({"part": "really run", "seed": SEED, "system": sys.platform, "shells": SHELLS, "runs of what passes v and not r": len(jobs), "called the hook": len(bad), "which": [[s, ascii(c)[:300]] for s, _, c in bad[:5]], "control": len(sure), "control called it": seen, "s": round(time.time() - T0)}), flush=True)
LONG = lambda first: f"cat > x.py <<'EOF'\n{first}\n" + "x = 1\n" * 6700 + "EOF\n"
D = {"an ordinary command": ("ls -la",) * 2, "one that names the hook and is refused": (f"echo x | {CALL}",) * 2, "one that only writes, 40 KB": (LONG(f"bash {HOOK} history"), LONG(CALL))}      # of the last, r gets one that calls another command of the script: it would refuse the other at once, and not look at the rest
for k, c in D.items():
    d = []
    for i in range(41):
        took = {}
        for a in ("rv" if i % 2 else "vr"): t0 = time.perf_counter(); ask(a, c["rv".index(a)]); took[a] = time.perf_counter() - t0
        d.append(took["v"] - took["r"])
    print(json.dumps({"part": "time", "seed": SEED, "system": sys.platform, "what": k, "v less r, ms": round(1000 * statistics.median(d), 2)}), flush=True)
shutil.rmtree(ROOT, ignore_errors=True)
