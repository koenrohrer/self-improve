"""How long the file is really held, how long a save waits for it, how many tries, which errors. python in_use.py <5.1|7> <busy programs>"""
import json, os, re, shutil, statistics, subprocess, sys, tempfile, time
from pathlib import Path
sys.path.insert(0, "dev"); import test_windows as w
sh, load = sys.argv[1], int(sys.argv[2])
t = Path(tempfile.mkdtemp()).resolve(); home = t / "Zo\u00eb"; plug = t / "plug"; proj = t / "proj"; proj.mkdir(); C = home / ".claude"; (C / "rules").mkdir(parents=True); (C / "self-improve").mkdir()
shutil.copytree(w.PLUGIN, plug); s = plug / "hooks/win/si.ps1"; src = s.read_bytes().replace(b"\r\n", b"\n")
def swap(a, b):
    global src; assert src.count(a) == 1, (src.count(a), a); src = src.replace(a, b)
swap(b"  for ($n_ = 0; ; $n_++) { try { return & $do } catch { if (", b"  $e_ = @(); $a_ = $global:W.ElapsedMilliseconds; try {\n  for ($n_ = 0; ; $n_++) { try { return & $do } catch { $e_ += $_.Exception.GetBaseException().HResult; if (")
swap(b"[Threading.Thread]::Sleep(50) }\n}", b"[Threading.Thread]::Sleep(50) }\n  } finally { if ($e_.Count) { [void]$global:T.Add(\"tries $a_ $($global:W.ElapsedMilliseconds) $($e_.Count) $(($e_ | Select-Object -Unique) -join ',')\") } }\n}")
s.write_bytes(src); env = w.env_for(home, plug); q = w.q
def save(f, ms, text):
    c = (f"$global:T = New-Object Collections.ArrayList; $global:W = [Diagnostics.Stopwatch]::StartNew(); $h = [IO.File]::Open({q(str(f))}, 'Open', 'Read', 'None'); $p = [PowerShell]::Create().AddScript({{ param($h, $ms, $w) $b = $w.ElapsedMilliseconds; [Threading.Thread]::Sleep($ms); $h.Close(); \"$b $($w.ElapsedMilliseconds)\" }}).AddArgument($h).AddArgument({ms}).AddArgument($global:W); $a = $p.BeginInvoke(); "
         f"'{text}' | & {q(str(s))} note used; \"held $($p.EndInvoke($a))\"; $global:T")
    return w.tool(sh, c, env, proj)
w.tool(sh, f"$global:T = New-Object Collections.ArrayList; $global:W = [Diagnostics.Stopwatch]::StartNew(); 'the first one' | & {q(str(s))} note used", env, proj)
base = {f: f.read_bytes() for f in (C / "rules/used.md", C / "self-improve/history.md", C / "self-improve/log.md")}      # every save starts from the same three files
busy = [subprocess.Popen([sys.executable, "-c", "while 1: pass"]) for _ in range(load)]; rows = []; t0 = time.time()
files = [("note", C / "rules/used.md"), ("history", C / "self-improve/history.md"), ("log", C / "self-improve/log.md")]
try:
    for i in range(130):
        if time.time() - t0 > 1700: print("out of time after", i); break
        ms = 1700 if i % 13 > 9 else 1200; n, f = files[i % 3]; [g.write_bytes(b) for g, b in base.items()]
        try: rc, out, err = save(f, ms, f"fact number {i}")
        except subprocess.TimeoutExpired: print("no answer in 120 s", i, flush=True); continue
        h = re.search(r"^held (\d+) (\d+)$", out, re.M); tr = [x.split() for x in re.findall(r"^tries (.*)$", out, re.M)]
        rows.append({"i": i, "file": n, "asked": ms, "up": h and int(h[1]), "held": h and int(h[2]), "saved": out.startswith("Saved: "), "tries": [[int(a), int(b), int(c), d] for a, b, c, d in tr], "first": "" if out.startswith("Saved: ") else out[:300], "err": err[:200]})
        print(json.dumps(rows[-1]), flush=True)
finally: [b.kill() for b in busy]
good = [r for r in rows if r["held"] is not None]; H = sorted(r["held"] for r in good); X = [x for r in good for x in r["tries"]]
print("SUM", sh, "load", load, "| saves", len(rows), "measured", len(good), "| held min/median/max", H[0], statistics.median(H), H[-1], "| holder up after, median/max", statistics.median(r["up"] for r in good), max(r["up"] for r in good),
      "| held 2000 or more", sum(h >= 2000 for h in H), "| refused with less than 2000", sum(not r["saved"] and r["held"] < 2000 for r in good), "| refused with 2000 or more", sum(not r["saved"] and r["held"] >= 2000 for r in good),
      "| saves that met the held file", sum(bool(r["tries"]) for r in good), "| wait max", max((b - a for a, b, _, _ in X), default=0), "| tries max", max((c for _, _, c, _ in X), default=0), "| shortest wait that gave up", min((b - a for a, b, c, _ in X if c > 40), default=None),
      "| codes", {d: sum(x[3] == d for x in X) for d in {x[3] for x in X}})
