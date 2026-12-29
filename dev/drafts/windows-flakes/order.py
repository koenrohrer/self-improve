#!/usr/bin/env python3
"""The check of row 132 as dev/test_windows.py has it, alone, ROUNDS times in PowerShell 5.1 and 7, idle and busy: with the plugin's lock it has to pass each time. With a lock that has no queue it has to fail."""
import collections, os, re, subprocess, sys, tempfile
from pathlib import Path
REPO = Path(__file__).resolve().parents[3]; q = lambda s: "'" + s.replace("'", "''") + "'"; N = int(os.environ.get("ROUNDS", "20")); bad = 0
src = (REPO / "dev/test_windows.py").read_text(encoding="utf-8").split("\n"); i = next(k for k, l in enumerate(src) if l.startswith("        lock_ = ")); j = next(k for k, l in enumerate(src) if "whoever waits for the lock is next" in l and "ok(" in l); a = max(k for k in range(j) if src[k].lstrip().startswith("rc, out, err = "))
code = "\n".join(l[8:] for l in [src[i]] + src[a:j + 1])
def tool(sh, c, env, proj): r = subprocess.run([sh, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", c], capture_output=True, text=True, errors="replace"); return r.returncode, r.stdout, r.stderr
for sh in ("powershell", "pwsh"):
    for fault in ("", "no queue"):
        for load in (0, (os.cpu_count() or 4) * 2):
            C = collections.Counter(); seen = collections.Counter(); L = [subprocess.Popen([sys.executable, "-c", "while True: pass"]) for _ in range(load)]
            for _ in range(N if not fault else max(3, N // 5)):
                t = Path(tempfile.mkdtemp()); plug = t / "plug"; (plug / "hooks/win").mkdir(parents=True); s = (REPO / "plugin/hooks/win/si.ps1").read_text(encoding="utf-8"); w = "$script:TURN = if ($mine) { $m }"; assert s.count(w) == 1
                if fault == "no queue": s = s.replace(w, "if ($mine) { $m.ReleaseMutex() }; $script:TURN = $null")
                (plug / "hooks/win/si.ps1").write_text(s, encoding="utf-8")
                def ok(name, good, d): C[bool(good)] += 1; seen[" ".join(d[0].split()) + d[1][-200:]] += 1
                def run(sh_, c, env, proj): f = t / "c.ps1"; f.write_text(c, encoding="utf-8-sig"); return tool(sh_, str(f), env, proj)
                exec(code, {"q": q, "t": t, "plug": plug, "tool": run, "sh": sh, "env": None, "proj": None, "P": "", "ok": ok})
            [(p.kill(), p.wait()) for p in L]; print(sh, "|", fault or "as it is", "|", "busy" if load else "idle", "| passed", C[True], "failed", C[False], dict(seen.most_common(3)), flush=True)
            bad += bool(C[False]) if not fault else bool(C[True])
sys.exit(bool(bad))
