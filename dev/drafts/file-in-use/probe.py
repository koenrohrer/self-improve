"""Who has the note file in use when a save on Windows without Git Bash fails? python -I probe.py <plugin> [<plugin> ...], with SEED, ROUNDS and SHELLS, from the top of a checkout. On GitHub's Windows machines only.
Five PowerShell processes save notes side by side, each ROUNDS times, into a few topics of a made-up home folder. In a copy of si.ps1 every read and write of a file is noted with the clock of the machine (the same for all processes) and
the process. For each one that failed: which operation of another process on the same file overlapped it, and whom Windows names as holding it right then. One JSON line per plugin and shell. Counts and names, never a text."""
import collections, json, os, random, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path
SEED = int(os.environ.get("SEED", "1")); ROUNDS = int(os.environ.get("ROUNDS", "40")); N = 5; rnd = random.Random(SEED)
NOTED = "$q0 = [Diagnostics.Stopwatch]::GetTimestamp(); $e0 = $null; try { %s } catch { $e0 = $_; throw } finally { Noted '%s' %s $q0 $e0 }"
PLACES = [("$b = [IO.File]::ReadAllBytes($f)", "read, in the lock", "$f"), ("$l = [IO.File]::ReadAllText($f).Split([char]10);", "read by Lines", "$f"), ("[IO.File]::Move($tmp, $f)", "move", "$f"), ("[IO.File]::Replace($tmp, $f, [NullString]::Value)", "replace", "$f"),
          ("[IO.File]::Copy($tmp, $f, $true)", "copy over", "$f"), ("[IO.File]::AppendAllText($LOG, $l + \"`n\", $UTF8)", "append to the log", "$LOG")]
WORKER = r'''
$ErrorActionPreference = 'Stop'; $global:SEEN = New-Object Collections.Generic.List[string]
Add-Type -TypeDefinition @"
using System; using System.Text; using System.Runtime.InteropServices;
public static class Holder {
  [StructLayout(LayoutKind.Sequential)] public struct P { public int id; public System.Runtime.InteropServices.ComTypes.FILETIME t; }
  [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)] public struct I { public P p; [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 256)] public string app; [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 64)] public string svc; public int type; public uint status; public uint ts; [MarshalAs(UnmanagedType.Bool)] public bool r; }
  [DllImport("rstrtmgr.dll", CharSet = CharSet.Unicode)] static extern int RmStartSession(out uint h, int f, StringBuilder k);
  [DllImport("rstrtmgr.dll")] static extern int RmEndSession(uint h);
  [DllImport("rstrtmgr.dll", CharSet = CharSet.Unicode)] static extern int RmRegisterResources(uint h, uint n, string[] f, uint a, IntPtr b, uint c, IntPtr d);
  [DllImport("rstrtmgr.dll")] static extern int RmGetList(uint h, out uint need, ref uint n, [In, Out] I[] a, ref uint why);
  public static string Of(string f) { uint h; if (RmStartSession(out h, 0, new StringBuilder(64)) != 0) return "?"; try { if (RmRegisterResources(h, 1, new[] { f.Replace('/', '\\') }, 0, IntPtr.Zero, 0, IntPtr.Zero) != 0) return "?";
    uint need = 0, n = 16, why = 0; var a = new I[16]; if (RmGetList(h, out need, ref n, a, ref why) != 0) return "?"; var s = ""; for (int i = 0; i < n; i++) s += (i > 0 ? "+" : "") + a[i].p.id; return s; } finally { RmEndSession(h); } }
}
"@
function global:Noted($op, $f, $from, $err) { $to = [Diagnostics.Stopwatch]::GetTimestamp(); $x = ''; $hold = ''; if ($err) { $e = $err.Exception; while ($e.InnerException) { $e = $e.InnerException }; $x = $e.GetType().Name + ' ' + ('{0:X8}' -f $e.HResult); $hold = [Holder]::Of($f) }; $global:SEEN.Add("$PID`t$op`t$([IO.Path]::GetFileName($f))`t$from`t$to`t$x`t$hold") }
[Holder]::Of("$env:USERPROFILE/x") | Out-Null
[IO.File]::WriteAllText("$env:OUT/$env:ME.ready", ''); while (-not [IO.File]::Exists("$env:OUT/go")) { [Threading.Thread]::Sleep(5) }
$say = foreach ($i in 1..[int]$env:ROUNDS) { $t = "race$(($i + [int]$env:SEED) % 4)"; $o = @("fact number $env:ME-$i" | & $env:SI_PS1 note $t); "$t`t$env:ME-$i`t$([string]$o[0])" }
[IO.File]::WriteAllLines("$env:OUT/$env:ME.say", [string[]]$say); [IO.File]::WriteAllLines("$env:OUT/$env:ME.seen", $global:SEEN)
'''
def run(plugin, exe, noted):
    t = Path(tempfile.mkdtemp(prefix="use ")); home = t / "home"; (home / ".claude/self-improve").mkdir(parents=True); (home / ".claude/rules").mkdir(); (home / ".claude/self-improve/settings.md").write_bytes(b"mode: auto\ncap: 9999\n"); out = t / "out"; out.mkdir()
    plug = t / "plugin"; shutil.copytree(plugin, plug); f = plug / "hooks/win/si.ps1"; s = f.read_text(encoding="utf-8"); found = 0
    for a, op, name in PLACES if noted else []:
        if s.count(a) == 1: s = s.replace(a, NOTED % (a.rstrip(";"), op, name) + (";" if a.endswith(";") else "")); found += 1
    f.write_text(s, encoding="utf-8", newline="\n"); w = t / "worker.ps1"; w.write_text(WORKER, encoding="utf-8")
    env = {**os.environ, "USERPROFILE": str(home), "HOME": str(home), "OUT": str(out), "ROUNDS": str(ROUNDS), "SI_PS1": str(f), "SEED": str(SEED)}; env.pop("CLAUDE_CODE_SESSION_ID", None); t0 = time.time()
    ps = [subprocess.Popen([exe, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(w)], env={**env, "ME": str(i)}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace") for i in range(N)]
    while time.time() - t0 < 120 and len(list(out.glob("*.ready"))) < N: time.sleep(.05)
    t1 = time.time(); (out / "go").write_text(""); text = [p.communicate(timeout=900)[0] for p in ps]; took = time.time() - t1
    says = [l.split("\t", 2) for x in out.glob("*.say") for l in x.read_text(encoding="utf-8").splitlines()]; notes = {x.stem: x.read_text(encoding="utf-8") for x in (home / ".claude/rules").glob("race*.md")}
    there = lambda topic, n: f"- fact number {n} (" in notes.get(topic, ""); hist = (home / ".claude/self-improve/history.md"); hist = hist.read_text(encoding="utf-8") if hist.exists() else ""
    seen = [l.split("\t") for x in out.glob("*.seen") for l in x.read_text(encoding="utf-8").splitlines()]; pids = {x[0] for x in seen}; who = collections.Counter(); held = collections.Counter(); ops = collections.Counter(x[1] for x in seen)
    for p, op, name, a, b, err, hold in seen:
        if not err: continue
        over = sorted({y[1] for y in seen if y[0] != p and y[2] == name and int(y[3]) <= int(b) and int(y[4]) >= int(a)}); who[f"{op} of {'a note' if name.startswith('race') else name}: {err} <- {' + '.join(over) or 'none of ours'}"] += 1
        held["nobody any more" if not hold else "one of ours" if set(hold.split("+")) <= pids else hold if hold == "?" else "somebody else"] += 1
    shutil.rmtree(t, ignore_errors=True)
    return {"saves": N * ROUNDS, "answers": len(says), "said Saved": sum(x[2].startswith("Saved") for x in says), "said Saved, not there": sum(x[2].startswith("Saved") and not there(*x[:2]) for x in says), "said another thing": dict(collections.Counter(re.sub(r"'[^']*'|\"[^\"]*[/\\][^\"]*\"", "<path>", x[2])[:150] for x in says if not x[2].startswith("Saved"))),
            "said nothing changed, but there": sum(x[2].startswith("Nothing changed") and there(*x[:2]) for x in says), "places noted": found, "operations": dict(ops), "failed <- at the same time on that file": dict(who), "held, says Windows": dict(held), "died": [x[-300:] for x in text if x.strip()][:2], "seconds": round(took)}
d = subprocess.run(["powershell", "-NoProfile", "-Command", "try { $s = Get-MpComputerStatus; \"real-time $($s.RealTimeProtectionEnabled), service $($s.AMServiceEnabled)\" } catch { 'no answer' }"], capture_output=True, text=True).stdout.strip()
print(json.dumps({"part": "machine", "seed": SEED, "virus scanner": d, "processors": os.cpu_count()}), flush=True)
for p in sys.argv[1:]:
    for exe in os.environ.get("SHELLS", "powershell pwsh").split(): print(json.dumps({"part": "saves", "seed": SEED, "plugin": Path(p).parent.name or p, "shell": exe, **run(Path(p).resolve(), exe, True)}), flush=True)
