"""Six sessions write ten notes each to one file, again and again: is a note that was called saved ever missing? python3 sixprobe.py ROUNDS LOAD"""
import collections, json, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path
SI = Path("plugin/hooks/si.sh").resolve(); BASH = r"C:\Program Files\Git\bin\bash.exe" if os.name == "nt" else "/bin/bash"
load = [subprocess.Popen([sys.executable, "-c", "while True: pass"]) for _ in range(int(sys.argv[2]))]
try:
    for r in range(int(sys.argv[1])):
        h = Path(tempfile.mkdtemp()); (h / ".claude/self-improve").mkdir(parents=True); p = h / "proj"; p.mkdir(); (h / ".claude/self-improve/settings.md").write_text("cap: 500\n")
        env = dict(os.environ, HOME=str(h), CLAUDE_PLUGIN_ROOT=str(SI.parents[1])); env.pop("CLAUDE_CONFIG_DIR", None); t = time.time()
        ps = [subprocess.Popen([BASH, "-c", f'for i in 1 2 3 4 5 6 7 8 9 10; do echo "writer {w} fact $i holds for the gateway" | bash "{SI.as_posix()}" note gateway 2>&1 | head -1 | sed "s/^/{w}.$i /"; done'], env=env, cwd=p, stdout=subprocess.PIPE, text=True) for w in range(6)]
        out = [l for x in ps for l in x.communicate()[0].splitlines()]
        body = "".join(f.read_text() for d in ("rules", "self-improve/notes") for f in (h / ".claude" / d).glob("gateway.md")) if h.exists() else ""
        saved = {m.group(1): m.group(2) for l in out if (m := re.match(r"(\d\.\d+) Saved: (writer \d fact \d+) ", l))}
        print(json.dumps({"round": r, "seconds": round(time.time() - t, 1), "lines": body.count("\n- writer"), "saved": len(saved), "saved and missing": sorted(k for k, v in saved.items() if f"- {v} holds" not in body), "other answers": collections.Counter(re.sub(r"^\S+ ", "", l)[:110] for l in out if " Saved: " not in l), "silent": 60 - len(out)}), flush=True); shutil.rmtree(h, ignore_errors=True)
finally:
    for x in load: x.kill()
