"""Who held the lock while a save on Windows without Git Bash waited for it? python -I holders.py <plugin>, with SEED, ROUNDS, TIMES (how often) and SHELL_EXE. On GitHub's Windows machines only.
Five PowerShell processes save notes side by side, each ROUNDS times, as in probe.py. In a copy of si.ps1 each look at the lock, each time it is taken and given back, each step in between and each wait for a file in use is noted with
the clock of the machine. A sixth process does nothing but look at the clock (does the machine stand still?) and replace a small file on the same disk (does the disk?). For each wait of SLOW ms or more, and each save that was refused: who held the lock, for how long, and what was slow.
One JSON line per round and per such wait. Numbers and names of steps, never a text."""
import bisect, collections, ctypes, json, os, shutil, subprocess, sys, tempfile, threading, time
from pathlib import Path
SEED = int(os.environ.get("SEED", "1")); ROUNDS = int(os.environ.get("ROUNDS", "120")); EXE = os.environ.get("SHELL_EXE", "powershell"); N = 5; SLOW = int(os.environ.get("SLOW", "3000"))
T = "[Diagnostics.Stopwatch]::GetTimestamp()"
def put(s, a, b, n=1): assert s.count(a) == n, (s.count(a), a); return s.replace(a, b)
def noted(s):
    look = "'CreateNew').Close(); return $true } catch { }"; seen = f"'CreateNew').Close(); Ev T $q_ ($looks_ -join ' '); return $true }} catch {{ $looks_.Add(\"$l_`:$($_.Exception.GetBaseException().HResult -band 0xFFFF)\") }}"; start = f"  $q_ = {T}; $looks_ = New-Object Collections.Generic.List[string]\n"
    if "Next-Turn" in s:      # with the queue
        s = put(s, "  $w = [Diagnostics.Stopwatch]::StartNew(); $m = ", start + "  $w = [Diagnostics.Stopwatch]::StartNew(); $m = "); s = put(s, "  do {\n    try { [IO.File]::Open(", f"  do {{\n    $l_ = {T}\n    try {{ [IO.File]::Open("); s = put(s, "  Next-Turn; return $false", "  Ev F $q_ ($looks_ -join ' '); Next-Turn; return $false")
        s = put(s, "try { When-Free { [IO.File]::Delete(\"$SI/note.lock\") } } finally {", f"$d_ = {T}; try {{ When-Free {{ [IO.File]::Delete(\"$SI/note.lock\") }}; Ev R $d_ '' }} finally {{")
    else:
        s = put(s, "  for ($i = 0; $i -lt 240; $i++) {\n    try { [IO.File]::Open(", start + f"  for ($i = 0; $i -lt 240; $i++) {{\n    $l_ = {T}\n    try {{ [IO.File]::Open("); i = s.index("  return $false\n", s.index("function Lock-Notes")); s = s[:i] + "  Ev F $q_ ($looks_ -join ' ')\n" + s[i:]
        s = put(s, "When-Free { [IO.File]::Delete(\"$SI/note.lock\") }", f"$d_ = {T}; When-Free {{ [IO.File]::Delete(\"$SI/note.lock\") }}; Ev R $d_ ''", 3)
    s = put(s, look, seen)
    s = put(s, "try { return & $do } catch { ", f"$w_ = {T}; try {{ return & $do }} catch {{ Ev W $w_ \"$($_.Exception.GetBaseException().HResult -band 0xFFFF) $(($do.ToString().Trim() -split '\\r?\\n')[0])\"; ")
    for f in ("Read-Note([string]$f)", "Write-Note([string]$f, $lines, $form = @{})", "Add-Log([string]$l)", "Read-History", "Save-History"): s = put(s, f"function {f} {{", f"function {f} {{ Ev S 0 {f.split('(')[0]};")
    return put(s, "# ---------- files ----------\n", f"# ---------- files ----------\nfunction Ev($k, $from, $x) {{ $global:SEEN.Add(\"$PID`t$k`t$from`t$({T})`t$x\") }}\n")
WORKER = r'''
$ErrorActionPreference = 'Stop'; $global:SEEN = New-Object Collections.Generic.List[string]
[IO.File]::WriteAllText("$env:OUT/$env:ME.ready", ''); while (-not [IO.File]::Exists("$env:OUT/go")) { [Threading.Thread]::Sleep(5) }
$say = foreach ($i in 1..[int]$env:ROUNDS) { $t = "race$(($i + [int]$env:SEED) % 4)"; $g0 = [GC]::CollectionCount(2); $o = @("fact number $env:ME-$i" | & $env:SI_PS1 note $t); [string]$o[0] }
[IO.File]::WriteAllLines("$env:OUT/$env:ME.say", [string[]]$say); [IO.File]::WriteAllLines("$env:OUT/$env:ME.seen", $global:SEEN)
'''
k = ctypes.WinDLL("kernel32")
def tick(): x = ctypes.c_int64(); k.QueryPerformanceCounter(ctypes.byref(x)); return x.value
x_ = ctypes.c_int64(); k.QueryPerformanceFrequency(ctypes.byref(x_)); PER_MS = x_.value / 1000
def idle(): a, b, c = (ctypes.c_uint64() for _ in "abc"); k.GetSystemTimes(ctypes.byref(a), ctypes.byref(b), ctypes.byref(c)); return a.value, b.value + c.value
def one(plugin, no):
    t = Path(tempfile.mkdtemp(prefix="use ")); home = t / "home"; si = home / ".claude/self-improve"; si.mkdir(parents=True); (home / ".claude/rules").mkdir(); (si / "settings.md").write_bytes(b"mode: auto\ncap: 9999\n"); out = t / "out"; out.mkdir()
    plug = t / "plugin"; shutil.copytree(plugin, plug); f = plug / "hooks/win/si.ps1"; f.write_text(noted(f.read_text(encoding="utf-8")), encoding="utf-8", newline="\n"); w = t / "worker.ps1"; w.write_text(WORKER, encoding="utf-8")
    env = {**os.environ, "USERPROFILE": str(home), "HOME": str(home), "OUT": str(out), "ROUNDS": str(ROUNDS), "SI_PS1": str(f), "SEED": str(SEED + no)}; env.pop("CLAUDE_CODE_SESSION_ID", None); t0 = time.time()
    ps = [subprocess.Popen([EXE, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(w)], env={**env, "ME": str(i)}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace") for i in range(N)]
    while time.time() - t0 < 120 and len(list(out.glob("*.ready"))) < N: time.sleep(.05)
    stop = []; still = []; disk = []
    def clock():
        a = tick()
        while not stop:
            time.sleep(.02); b = tick()
            if (b - a) / PER_MS > 150: still.append((a, b))
            a = b
    def small():
        while not stop:
            a = tick(); (t / "s.tmp").write_bytes(b"x" * 9000); os.replace(t / "s.tmp", t / "s"); b = tick()
            if (b - a) / PER_MS > 150: disk.append((a, b))
            time.sleep(.05)
    th = [threading.Thread(target=clock), threading.Thread(target=small)]; [x.start() for x in th]; i0 = idle(); t1 = time.time(); (out / "go").write_text(""); text = [p.communicate(timeout=900)[0] for p in ps]; took = time.time() - t1; i1 = idle(); stop.append(1); [x.join() for x in th]
    says = [l for x in out.glob("*.say") for l in x.read_text(encoding="utf-8").splitlines()]; seen = [l.split("\t") for x in out.glob("*.seen") for l in x.read_text(encoding="utf-8").splitlines()]; shutil.rmtree(t, ignore_errors=True)
    ms = lambda a: round(a / PER_MS); by = collections.defaultdict(list); holds = []; waits = []
    for p, kind, a, b, x in seen: by[p].append((kind, int(a), int(b), x))
    for p, ev in by.items():
        got = None; steps = []
        for kind, a, b, x in ev:
            if kind in "TF": waits.append((p, kind, a, b, [tuple(map(int, y.split(":"))) for y in x.split()]))
            if kind == "T": got = b; steps = []
            elif kind == "R" and got: holds.append((got, b, p, steps + [("Release", a)])); got = None
            elif got and kind == "S": steps.append((x, b))
            elif got and kind == "W": steps.append((f"in use: {x}", a))
    holds.sort(); H = sorted(h[1] - h[0] for h in holds); L = sorted(w[3] - w[2] for w in waits); q = lambda v, p: ms(v[min(len(v) - 1, int(len(v) * p))]) if v else 0
    free = sorted(b[0] - a[1] for a, b in zip(holds, holds[1:])); per = collections.Counter(kind for ev in by.values() for kind, *_ in ev); used = collections.Counter(x for ev in by.values() for kind, a, b, x in ev if kind == "W")
    print(json.dumps({"part": "round", "seed": SEED + no, "shell": EXE, "saves": len(says), "Saved": sum(x.startswith("Saved") for x in says), "refused": sum(x.startswith("Not saved") for x in says), "seconds": round(took), "idle": round((i1[0] - i0[0]) / max(1, i1[1] - i0[1]), 2),
        "held ms: middle, 99, 99.9, longest": [q(H, .5), q(H, .99), q(H, .999), q(H, 1)], "waited ms": [q(L, .5), q(L, .99), q(L, .999), q(L, 1)], "free between ms": [q(free, .5), q(free, .99), q(free, 1)], "lock held of the time": round(sum(H) / PER_MS / 1000 / took, 2),
        "in use": dict(used), "clock stood still ms": [ms(b - a) for a, b in still], "disk slow ms": [ms(b - a) for a, b in disk], "died": [x[-300:] for x in text if x.strip()][:2]}), flush=True)
    for a, b, p, steps in holds:
        if ms(b - a) >= 700: print(json.dumps({"part": "long hold", "seed": SEED + no, "ms": ms(b - a), "steps": [[n, ms(y - a)] for n, y in steps], "clock": [ms(d - c) for c, d in still if c < b and d > a], "disk": [ms(d - c) for c, d in disk if c < b and d > a]}), flush=True)
    for p, kind, a, b, looks in waits:
        if kind == "T" and ms(b - a) < SLOW: continue
        mine = [(max(x, a), min(y, b), o) for x, y, o, s in holds if y > a and x < b and o != p]; times = [x for x, _ in looks]; step = sorted(ms(y - x) for x, y in zip(times, times[1:])); n = {o: i for i, o in enumerate(sorted(by))}
        hit = sum(1 for x in times if not any(c <= x <= d for c, d, _ in mine))
        print(json.dumps({"part": "wait", "seed": SEED + no, "shell": EXE, "end": "taken" if kind == "T" else "REFUSED", "ms": ms(b - a), "looks": len(looks), "ms between looks: least, middle, most": [step[0], step[len(step) // 2], step[-1]] if step else [], "errors": dict(collections.Counter(e for _, e in looks)),
            "looks while nobody held it": hit, "taken by others meanwhile": dict(collections.Counter(n[o] for *_, o in mine)), "held by others, ms together": ms(sum(y - x for x, y, _ in mine)), "longest hold": max([ms(y - x) for x, y, _ in mine] or [0]), "who and how long": [[n[o], ms(y - x)] for x, y, o in mine][:150],
            "clock": [ms(d - c) for c, d in still if c < b and d > a], "disk": [ms(d - c) for c, d in disk if c < b and d > a]}), flush=True)
print(json.dumps({"part": "machine", "processors": os.cpu_count()}), flush=True)
for no in range(int(os.environ.get("TIMES", "1"))): one(Path(sys.argv[1]).resolve(), no)
