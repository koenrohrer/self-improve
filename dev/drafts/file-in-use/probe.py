"""Who has the note file in use when a save on Windows without Git Bash fails? python -I probe.py <plugin> [<plugin> ...], with SEED, ROUNDS and SHELLS, from the top of a checkout. On GitHub's Windows machines only.
Five PowerShell processes save notes side by side, each ROUNDS times, into a few topics of a made-up home folder. In a copy of si.ps1 every read and write of a file is noted with the clock of the machine (the same for all processes) and
the process. For each one that failed: which operation of another process on the same file overlapped it, and whom Windows names as holding it right then. `slow` is the same with a disk that is slow each time: every session keeps the lock 0.8 seconds longer. Then `held`: one save each while another program holds the note, the history, the log or (bash) the notes page, let go at 11 different times.
One JSON line per part, plugin and shell. Counts and names, never a text."""
import collections, json, os, random, re, shutil, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
SEED = int(os.environ.get("SEED", "1")); ROUNDS = int(os.environ.get("ROUNDS", "40")); N = 5; PARTS = os.environ.get("PARTS", "saves slow lock held").split(); TIMES_ALL = int(os.environ.get("TIMES_ALL", "1")); SLOW_ROUNDS = 24; SLOW_MS = 800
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
def run(plugin, exe, noted, ROUNDS=ROUNDS, slow=0):
    t = Path(tempfile.mkdtemp(prefix="use ")); home = t / "home"; (home / ".claude/self-improve").mkdir(parents=True); (home / ".claude/rules").mkdir(); (home / ".claude/self-improve/settings.md").write_bytes(b"mode: auto\ncap: 9999\n"); out = t / "out"; out.mkdir()
    plug = t / "plugin"; shutil.copytree(plugin, plug); f = plug / "hooks/win/si.ps1"; s = f.read_text(encoding="utf-8"); found = 0
    for a, op, name in PLACES if noted else []:
        if s.count(a) == 1: s = s.replace(a, NOTED % (a.rstrip(";"), op, name) + (";" if a.endswith(";") else "")); found += 1
    if slow: a = "function Save-History {"; assert s.count(a) == 1; s = s.replace(a, f"{a} [Threading.Thread]::Sleep({slow});")      # it is called in the lock, once for each save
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
LOCKER = r"""
$SI = $env:OUT; $RULES = $env:OUT; $s = [IO.File]::ReadAllText($env:SI_PS1); $two = 0; $none = 0; $bad = 0
foreach ($f in 'When-Free', 'Lock-Notes', 'Next-Turn', 'Unlock-Notes') { $m = [regex]::Match($s, "(?ms)^function $f\b.*?^}"); if ($m.Success) { Invoke-Expression $m.Value } }
[IO.File]::WriteAllText("$env:OUT/$env:ME.ready", ''); while (-not [IO.File]::Exists("$env:OUT/go")) { [Threading.Thread]::Sleep(5) }
$end = [DateTime]::Now.AddSeconds([int]$env:SECS); $n = 0
while ([DateTime]::Now -lt $end) {
  try { if (-not (Lock-Notes)) { $none++; continue } } catch { $bad++; continue }
  $n++; $h = $null; try { $h = [IO.File]::Open("$env:OUT/inside", 'OpenOrCreate', 'ReadWrite', 'None'); [Threading.Thread]::Sleep(1) } catch { $two++ } finally { if ($h) { $h.Close() } }
  if ($s.Contains('function Unlock-Notes')) { Unlock-Notes; continue }
  for ($i = 0; $i -lt 200; $i++) { try { [IO.File]::Delete("$SI/note.lock"); break } catch { [Threading.Thread]::Sleep(1) } }
}
[IO.File]::WriteAllText("$env:OUT/$env:ME.say", "$n $two $none $bad")
"""
def lock_alone(plugin, exe):
    """Only the lock: eight processes take it and give it back for SECS seconds. How often were two of them inside at once?"""
    t = Path(tempfile.mkdtemp(prefix="lock ")); w = t / "w.ps1"; w.write_text(LOCKER, encoding="utf-8"); out = t / "out"; out.mkdir(); env = {**os.environ, "OUT": str(out), "SI_PS1": str(plugin / "hooks/win/si.ps1"), "SECS": "20"}
    ps = [subprocess.Popen([exe, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(w)], env={**env, "ME": str(i)}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT) for i in range(8)]; t0 = time.time()
    while time.time() - t0 < 60 and len(list(out.glob("*.ready"))) < 8: time.sleep(.05)
    (out / "go").write_text(""); text = [p.communicate(timeout=120)[0].decode("utf-8", "replace") for p in ps]; got = [list(map(int, x.read_text().split())) for x in out.glob("*.say")]; shutil.rmtree(t, ignore_errors=True)
    return {"answers": len(got), **{k: sum(g[i] for g in got) for i, k in enumerate(("taken", "two at once", "not got in time", "error while taking it"))}, "died": [x[-200:] for x in text if x.strip()][:1]}
OPEN = {"nobody may open it": 0, "others may read it": 1}      # how the other program holds the file: FILE_SHARE_READ or nothing
def held_one(plugin, shell, which, way, secs, old="alpha beta gamma".split()):
    """One save of a fourth fact while WHICH is held from before the start until SECS after it. What is there afterwards, and is the answer true?"""
    import ctypes
    k = ctypes.WinDLL("kernel32", use_last_error=True); k.CreateFileW.restype = ctypes.c_void_p; k.CloseHandle.argtypes = [ctypes.c_void_p]
    t = Path(tempfile.mkdtemp(prefix="held ")); home = t / "home"; si = home / ".claude/self-improve"; si.mkdir(parents=True); R = home / ".claude/rules"; R.mkdir(); head = "<!-- managed by self-improve -->\n# Race: how we use it\n"
    files = {"note": R / "race.md", "history": si / "history.md", "log": si / "log.md", "page": si / "notes.html"}; fact = "- {} is a fact (2026-10, told by user)"
    (si / "settings.md").write_bytes(b"mode: auto\npage_refresh: off\n"); files["note"].write_bytes((head + "".join(fact.format(x) + "\n" for x in old)).encode()); files["log"].write_bytes(b"".join(f"- 2026-10-01 race.md: added \"{x} is a fact\"\n".encode() for x in old))
    files["history"].write_bytes("".join(f"@{i + 1} 2026-10-01 add {i + 2} 0 race\n+{fact.format(x)}\n" for i, x in enumerate(old)).encode()); files["page"].write_bytes(b"old page")
    env = {**os.environ, "USERPROFILE": str(home), "HOME": str(home)}; env.pop("CLAUDE_CODE_SESSION_ID", None)
    if shell == "bash": cmd = [BASH, (plugin / "hooks/si.sh").as_posix(), *(["page", str(t)] if which == "page" else ["note", "race"])]; data = b"delta is new\n"
    else: cmd = [shell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", f"'delta is new' | & '{plugin / 'hooks/win/si.ps1'}' note race"]; data = b""
    h = k.CreateFileW(str(files[which]), 0x80000000, OPEN[way], None, 3, 0, None); assert h and h != ctypes.c_void_p(-1).value; done = []
    timer = threading.Timer(secs, lambda: done.append(k.CloseHandle(h))); timer.start(); t0 = time.time(); r = subprocess.run(cmd, input=data, capture_output=True, env=env, cwd=t); took = time.time() - t0; free = bool(done); timer.cancel()
    if not free: k.CloseHandle(h)
    out = (r.stdout + r.stderr).decode("utf-8", "replace").strip(); first = (out.splitlines() or [""])[0]; read = lambda f: f.read_text(encoding="utf-8") if f.exists() else ""; T = {n: read(f) for n, f in files.items()}; spare = sorted(x.name for x in [*R.iterdir(), *si.iterdir()] if "tmp" in x.name or x.name not in ("race.md", "history.md", "log.md", "notes.html", "settings.md")); shutil.rmtree(t, ignore_errors=True)
    if which == "page": return "page: " + ("written" if T["page"] != "old page" else "kept, said so" if "could not write" in out else "KEPT, NOT SAID: " + first[:80]), took
    kept = all(fact.format(x) in T["note"] for x in old); new = "delta is new" in T["note"]; hist = all(x in T["history"] for x in old), "delta is new" in T["history"]; log = all(f"{x} is" in T["log"] for x in old) and "delta" in T["log"]
    if not kept: return "OLD NOTES LOST, answer: " + first[:60], took
    if not hist[0]: return "OLD HISTORY LOST, answer: " + first[:60], took
    if first.startswith("Saved: "): return ("saved, all there" if new and hist[1] and log else "SAID SAVED, missing in: " + " ".join(n for n, x in (("note", new), ("history", hist[1]), ("log", log)) if not x)) + ("" if "race.md" in first else ", in another file"), took
    return ("refused, nothing changed" if not new else "changed and said so" if "were changed" in first else "SAID NOTHING CHANGED, but it was"), took
TIMES = [float(x) for x in os.environ["TIMES"].split()] if "TIMES" in os.environ else [s / 2 for s in range(11)]
def held(plugin, shell):
    out = {}
    with ThreadPoolExecutor(4) as pool:
        for which in ("note", "history", "log") + (("page",) if shell == "bash" else ()):
            for way in OPEN: out[f"{which}, {way}"] = [pool.submit(held_one, plugin, shell, which, way, s) for s in TIMES]
        return {k: dict(collections.Counter(j.result()[0] for j in v)) for k, v in out.items()}
BASH = r"C:\Program Files\Git\bin\bash.exe"
def bash_saves(plugin):
    """The same five sessions with the bash script, without the notes about who held what."""
    t = Path(tempfile.mkdtemp(prefix="use ")); home = t / "home"; (home / ".claude/self-improve").mkdir(parents=True); (home / ".claude/rules").mkdir(); (home / ".claude/self-improve/settings.md").write_bytes(b"mode: auto\ncap: 9999\npage_refresh: off\n"); env = {**os.environ, "USERPROFILE": str(home), "HOME": str(home)}; env.pop("CLAUDE_CODE_SESSION_ID", None); t0 = time.time(); n_ = max(8, ROUNDS // 4)
    def worker(i): return [(f"race{j % 4}", f"{i}-{j}", (subprocess.run([BASH, (plugin / "hooks/si.sh").as_posix(), "note", f"race{j % 4}"], input=f"fact number {i}-{j}\n".encode(), capture_output=True, env=env, cwd=t).stdout.decode("utf-8", "replace").splitlines() or [""])[0]) for j in range(n_)]
    with ThreadPoolExecutor(N) as pool: says = sum(pool.map(worker, range(N)), [])
    notes = {x.stem: x.read_text(encoding="utf-8") for d_ in ("rules", "self-improve/notes") for x in (home / ".claude" / d_).glob("race*.md")}; there = lambda x: f"- fact number {x[1]} (" in notes.get(x[0], ""); shutil.rmtree(t, ignore_errors=True)
    return {"saves": len(says), "said Saved": sum(x[2].startswith("Saved") for x in says), "said Saved, not there": sum(x[2].startswith("Saved") and not there(x) for x in says), "said another thing": dict(collections.Counter(x[2][:100] for x in says if not x[2].startswith("Saved"))), "files": sorted(notes), "seconds": round(time.time() - t0)}
d = subprocess.run(["powershell", "-NoProfile", "-Command", "try { $s = Get-MpComputerStatus; \"real-time $($s.RealTimeProtectionEnabled), service $($s.AMServiceEnabled)\" } catch { 'no answer' }"], capture_output=True, text=True).stdout.strip()
print(json.dumps({"part": "machine", "seed": SEED, "virus scanner": d, "processors": os.cpu_count()}), flush=True)
for p in sys.argv[1:]:
    name = Path(p).resolve().parent.name; plugin = Path(p).resolve(); say = lambda part, shell, **k: print(json.dumps({"part": part, "seed": SEED, "plugin": name, "shell": shell, **k}), flush=True)
    for shell in os.environ.get("SHELLS", "powershell pwsh bash").split():
        for time_ in range(TIMES_ALL if "saves" in PARTS else 0): say("saves", shell, time=time_, **(bash_saves(plugin) if shell == "bash" else run(plugin, shell, True)))
        if "slow" in PARTS and shell != "bash": say("slow", shell, **run(plugin, shell, False, SLOW_ROUNDS, SLOW_MS))
        if "lock" in PARTS and shell != "bash": say("lock", shell, **lock_alone(plugin, shell))
        if "held" in PARTS: t0 = time.time(); say("held", shell, **held(plugin, shell), seconds=round(time.time() - t0))
