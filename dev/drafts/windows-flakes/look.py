#!/usr/bin/env python3
"""Rows 132 and 137, and a bash that was found after all were put away: what happens when these checks fail on Windows? Looks, no experiment. look.py bash|lock|left, with MINUTES.
bash: every second, each folder of the PATH that has a bash.exe, for as long as the job lives, and what kind of file it is.
lock: the check of test_windows.py on whose turn it is, with waits of 0 to 700 ms before the lock is given back, the machine idle and busy. The second session says when it is about to wait, and whether its thread waits is read right before the lock is given back.
left: a copy of a skill's trial that is stopped, again and again, the machine idle and busy. When its folder cannot be deleted at once: what rm says, who still runs, and how long it takes until it can be."""
import collections, os, random, re, shutil, subprocess, sys, tempfile, threading, time
from pathlib import Path
REPO = Path(__file__).resolve().parents[3]; END = time.time() + 60 * float(os.environ.get("MINUTES", "6")); SH = {"5.1": "powershell", "7": "pwsh"}
def busy(on, n=(os.cpu_count() or 4) * 2): return [subprocess.Popen([sys.executable, "-c", "while True: pass"]) for _ in range(n if on else 0)]

def bash():
    was = None; t = time.time()
    while time.time() < END:
        now = [p for d in os.environ["PATH"].split(os.pathsep) if d for p in [os.path.join(d, "bash.exe")] if os.path.lexists(p)]; w = shutil.which("bash")
        if (now, w) != was:
            was = now, w; print(f"{time.time() - t:6.1f} s: which {w}; in the PATH {now}", flush=True)
            for p in now:
                try: s = os.lstat(p); print("       ", p, s.st_size, "attributes", hex(s.st_file_attributes), "made", time.ctime(s.st_ctime), "written", time.ctime(s.st_mtime))
                except OSError as e: print("       ", p, e)
        time.sleep(1)
    print(subprocess.run(["powershell", "-NoProfile", "-Command", r"""'up since ' + (Get-CimInstance Win32_OperatingSystem).LastBootUpTime; Get-ChildItem C:\Windows\System32\bash* , C:\Windows\System32\wsl.exe, "$env:LOCALAPPDATA\Microsoft\WindowsApps\*.exe" -Force -ErrorAction SilentlyContinue | Select-Object FullName, Length, CreationTime | Format-Table -AutoSize | Out-String -Width 200; Get-Process | Where-Object { $_.Name -match 'wsl|msi|Tiworker|TrustedInstaller|dism|appx' } | Select-Object Name, StartTime | Out-String"""], capture_output=True, text=True, errors="replace").stdout)

def lock():
    src = (REPO / "plugin/hooks/win/si.ps1").read_text(encoding="utf-8"); part = "\n".join(re.search(rf"(?ms)^function {f}\b.*?^}}", src)[0] for f in ("When-Free", "Lock-Notes", "Next-Turn", "Unlock-Notes")); a = "$mine = $m.WaitOne(15000)"; assert part.count(a) == 1
    for sh in SH:
        for load in (False, True):
            t = Path(tempfile.mkdtemp()); (t / "f.ps1").write_text(part, encoding="utf-8"); (t / "o.ps1").write_text("param($said, $SI, $at)\n$RULES = $SI\n" + part.replace(a, "$at.thread = [Threading.Thread]::CurrentThread; $at.here = $true; " + a) + "\nif (Lock-Notes) { [void]$said.Add('waited'); Unlock-Notes }\n", encoding="utf-8")
            (t / "m.ps1").write_text(f"""$SI = '{t.as_posix()}/si'; $RULES = $SI; . '{t}\\f.ps1'; $o = [IO.File]::ReadAllText('{t}\\o.ps1'); $r = New-Object Random 7
$end = [DateTime]::UtcNow.AddSeconds({60 * float(os.environ.get('MINUTES', '6')) / 4:.0f})
while ([DateTime]::UtcNow -lt $end) {{
  $said = [Collections.ArrayList]::Synchronized((New-Object Collections.ArrayList)); $at = [hashtable]::Synchronized(@{{ here = $false }}); [void](Lock-Notes)
  $p = [PowerShell]::Create().AddScript($o).AddArgument($said).AddArgument($SI).AddArgument($at); $a = $p.BeginInvoke(); $ms = 0, 20, 60, 150, 400, 700 | Get-Random; [Threading.Thread]::Sleep($ms)
  $w = $at.here -and ($at.thread.ThreadState -band [Threading.ThreadState]::WaitSleepJoin); Unlock-Notes; if (Lock-Notes) {{ [void]$said.Add('again') }}; Unlock-Notes; [void]$p.EndInvoke($a); $p.Dispose()
  "$ms $(if ($w) {{ 'waiting' }} elseif ($at.here) {{ 'about to' }} else {{ 'not there yet' }}) | $($said -join ' ')"
}}""", encoding="utf-8")
            L = busy(load); o = subprocess.run([SH[sh], "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(t / "m.ps1")], capture_output=True, text=True, errors="replace"); [(p.kill(), p.wait()) for p in L]
            C = collections.Counter(o.stdout.split("\n")); D = collections.Counter()
            for k, n in C.items():
                if " | " in k: D[re.sub(r"^\d+ ", "", k).strip()] += n
            print(f"PowerShell {sh}, {'busy' if load else 'idle'}:", dict(D), "| with 700 ms:", {k.strip(): n for k, n in C.items() if k.startswith("700 ")}, o.stderr[-300:], flush=True)

def left():
    s = (REPO / "dev/test_try.py").read_text(encoding="utf-8"); g = {"__file__": str(REPO / "dev/test_try.py"), "__name__": "x"}; os.environ["CHECK_TEST"] = "x"; i = s.index("def large("); j = s.index("\nb = large(", i); k = s.index("# -- a bwrap that does not start")
    exec(compile(s[:k] + "\n" + s[i:j], "test_try.py", "exec"), g)
    f = REPO / "plugin/hooks/lib/try.sh"; t = f.read_text(encoding="utf-8"); a = '[ -d "$1" ] && rm -r "$1" < /dev/null 2>/dev/null ;; esac; return 0; }'; assert t.count(a) == 1; log = Path(tempfile.mkdtemp()) / "log"; os.environ["LOOK_LOG"] = log.as_posix()
    f.write_bytes(t.replace(a, r'''[ -d "$1" ] && look_clean "$1" ;; esac; return 0; }
look_clean() { local n=0 e; e="$(rm -r "$1" < /dev/null 2>&1)" && { echo "at once" >> "$LOOK_LOG"; return; }
  echo "NOT at once: $(printf '%s' "$e" | head -n 3 | tr '\n' ';') || runs: $(ps -W 2>/dev/null | grep -i 'tar\|cp.exe\|find\|git\|bash' | awk '{print $1, $2, $4, $NF}' | tr '\n' ';')" >> "$LOOK_LOG"
  while [ -d "$1" ] && [ $n -lt 100 ]; do sleep 0.1; n=$((n + 1)); rm -r "$1" < /dev/null 2>/dev/null; done; echo "gone after $n more tries: $([ -d "$1" ] && echo no || echo yes)" >> "$LOOK_LOG"; }''').encode())
    C = collections.Counter(); half = time.time() + (END - time.time()) / 2
    for load in (False, True):
        L = busy(load)
        while time.time() < (END if load else half):
            b = g["large"](*g["GOOD"], slow=True); C["busy" if load else "idle", "late" if "its copy took over 0 seconds" in b.out else "other"] += 1; C["left behind"] += bool(b.left())
            if "its copy took over 0 seconds" not in b.out and C["told"] < 3: C["told"] += 1; print(b.out[:300], b.err[:300])
        [(p.kill(), p.wait()) for p in L]
    print({str(k): v for k, v in C.items()}); l = log.read_text(errors="replace").splitlines() if log.exists() else []; print(collections.Counter(re.sub(r"\d+", "N", x)[:60] for x in l).most_common(8)); [print("  ", x[:900]) for x in l if x != "at once"][:0]; [print("  ", x[:900]) for x in [y for y in l if y != "at once"][:12]]
{"bash": bash, "lock": lock, "left": left}[sys.argv[1]]()
