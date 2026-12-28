#!/usr/bin/env python3
"""After a trial of 376, not part of its count: look.py <plugin v>, with SHELL_ONLY and MINUTES. In the trial the notes file was seen missing 2 times in PowerShell 7 while Write-Note of v wrote all the time. Did the last resort (Replace) run, and why,
or does a look that falls into a move find no file? Three writers side by side, each watched all the time: Write-Note with a line of record in its last resort, the bare move in PowerShell, and Python's os.replace, which is the same call of Windows."""
import collections, os, shutil, subprocess, sys, tempfile, threading, time
from pathlib import Path
PS = os.environ["SHELL_ONLY"]; END = time.time() + 60 * float(os.environ.get("MINUTES", "8")); top = Path(tempfile.mkdtemp(prefix="look ")).resolve(); RUN = [{"5.1": "powershell", "7": "pwsh"}[PS], "-NoProfile", "-ExecutionPolicy", "Bypass", "-File"]
d = top / "plugin"; shutil.copytree(sys.argv[1], d); h = top / "home"; (h / ".claude/self-improve").mkdir(parents=True); (h / ".claude/rules").mkdir(); s = (d / "hooks/win/si.ps1").read_text(encoding="utf-8").split("\ntry {\n  if ($cmd"); assert len(s) == 2
a = "    catch { try { [IO.File]::Replace("; assert s[0].count(a) == 1; log = top / "last.txt"
src = s[0].replace(a, f"    catch {{ [IO.File]::AppendAllText('{log.as_posix()}', ('{{0:X}} {{1}} | {{2}}' -f $_.Exception.GetBaseException().HResult, $_.Exception.Message, $_.ScriptStackTrace.Split([char]10)[0]) + [char]10); try {{ [IO.File]::Replace(")
F = {n: top / f"{n}.md" for n in ("note", "bare", "python")}; [f.write_bytes(b"first\n") for f in F.values()]
(d / "hooks/win/w.ps1").write_text(src + f"\nfor ($i = 0; ; $i++) {{ Write-Note '{F['note'].as_posix()}' @(\"start $i\", ('x' * 700), \"end $i\") }}\n", encoding="utf-8")
move = "[IO.File]::Move($t, $f, $true)" if PS == "7" else "[Microsoft.VisualBasic.FileIO.FileSystem]::MoveFile($t, $f, $true)"
(top / "b.ps1").write_text(f"Add-Type -AssemblyName Microsoft.VisualBasic; $f = '{F['bare']}'; $t = \"$f.tmp\"; for ($i = 0; ; $i++) {{ [IO.File]::WriteAllText($t, \"start $i`n\" + ('x' * 700)); while ($true) {{ try {{ {move}; break }} catch {{ }} }} }}\n", encoding="utf-8")
env = {**{k: v for k, v in os.environ.items() if not k.startswith("CLAUDE") and k != "HOME"}, "HOME": h.as_posix(), "USERPROFILE": str(h), "CLAUDE_PLUGIN_ROOT": d.as_posix()}; P = [subprocess.Popen([*RUN, str(x)], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env) for x in (d / "hooks/win/w.ps1", top / "b.ps1")]
C = collections.Counter(); told = []
def writer():
    t = top / "p.tmp"
    while time.time() < END:
        t.write_bytes(b"y" * 700 + str(C["python", "written"]).encode())
        while True:
            try: os.replace(t, F["python"]); C["python", "written"] += 1; break
            except OSError: pass
def watch(n):
    f = str(F[n])
    while time.time() < END:
        C[n, "looks"] += 1
        try: os.stat(f)
        except OSError as e:
            C[n, type(e).__name__, getattr(e, "winerror", 0)] += 1; m = log.read_text(errors="replace").count("\n") if log.exists() else 0; len(told) < 20 and told.append((n, e.winerror, "back at once" if os.path.exists(f) else "still gone", "lines of the last resort by then", m))
T = [threading.Thread(target=watch, args=(n,)) for n in F] + [threading.Thread(target=writer)]; [t.start() for t in T]; [t.join() for t in T]
print("both still wrote:", [p.poll() is None for p in P]); [(p.kill(), p.wait()) for p in P]; print({str(k): v for k, v in sorted(C.items(), key=str)}); print("last lines:", F["note"].read_bytes()[:12], F["bare"].read_bytes()[:12]); [print("  ", x) for x in told]
l = log.read_text(errors="replace").splitlines() if log.exists() else []; print("last resort:", len(l)); [print("  ", n, x[:300]) for x, n in collections.Counter(l).most_common(6)]
