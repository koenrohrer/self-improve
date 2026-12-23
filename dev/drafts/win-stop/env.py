#!/usr/bin/env python3
"""Windows only: where does the time of a stop go when the hook was given few variables, as in dev/test_team.py? Each step with its seconds, and what PowerShell says."""
import os, socket, subprocess, sys, tempfile, time
from pathlib import Path
BASH = r"C:\Program Files\Git\bin\bash.exe"; PLUGIN = Path(__file__).resolve().parents[3] / "plugin"; tmp = Path(tempfile.mkdtemp())
s = socket.socket(); s.bind(("127.0.0.1", 0)); s.listen(50); url = f"http://127.0.0.1:{s.getsockname()[1]}/x.git"; subprocess.run(["git", "init", "-q", str(tmp / "r")], check=True)
few = {**{k: os.environ[k] for k in ("PATH", "TEMP", "TMP", "SYSTEMROOT") if k in os.environ}, "HOME": str(tmp), "USERPROFILE": str(tmp)}
script = r'''. "$1"; now() { local t="${EPOCHREALTIME/[.,]/}"; echo "$(( (t - t0) / 1000 )) ms $*"; }
powershell.exe() { now "numbers read: $SI_STOP; PSModulePath $PSModulePath"; command powershell.exe "$@" 2>&1; local rc=$?; now "PowerShell ended with $rc" >&3; return $rc; }
eval "$(declare -f win_stop | sed 's#> /dev/null 2>&1 ||#>\&3 2>\&3 ||#')"; exec 3>&1
set -m; git -C "$2" fetch -q "$3" > /dev/null 2>&1 & pid=$!; set +m; sleep 2; t0="${EPOCHREALTIME/[.,]/}"; win_stop "$pid"; now "win_stop is back"; wait "$pid"; now "the job has ended with $?"'''
def go(name, env, text=script):
    t = time.time()
    try: r = subprocess.run([BASH, "-c", text, "x", (PLUGIN / "hooks/lib/stop.sh").as_posix(), (tmp / "r").as_posix(), url], env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=90); out = r.stdout + r.stderr
    except subprocess.TimeoutExpired as e: out = f"no end after 90 s: {(e.stdout or b'')[-1500:]}"
    print(f"== {name}: {time.time() - t:.1f} s\n{out[-1800:]}", flush=True)
for n in (1, 2):
    go(f"all variables {n}", dict(os.environ)); go(f"few variables {n}", few)
def ps(name, env, cmd):
    t = time.time()
    try: r = subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", cmd], env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=90); got = (r.returncode, r.stdout.strip()[-300:], " ".join(r.stderr.split())[:300])
    except subprocess.TimeoutExpired: got = "no end after 90 s"
    print(f"{name}: {time.time() - t:.1f} s {got}", flush=True)
own = {"PSModulePath": os.environ["SYSTEMROOT"] + r"\System32\WindowsPowerShell\v1.0\Modules"}
CIM = "$a = @(Get-CimInstance Win32_Process); $a.Count"; WMI = "$a = @(([wmisearcher]'SELECT ProcessId, ParentProcessId, CreationDate FROM Win32_Process').Get()); $a.Count; $a[9].CreationDate; [Management.ManagementDateTimeConverter]::ToDateTime($a[9].CreationDate).ToString('o')"
for n in (1, 2):
    ps("nothing at all, few", few, "1"); ps("Get-CimInstance, few", few, CIM); ps("Get-CimInstance, few and its own modules", {**few, **own}, CIM); ps("Get-CimInstance, all", dict(os.environ), CIM); ps("Get-CimInstance, all and its own modules", {**os.environ, **own}, CIM)
    ps("without modules, few", few, WMI); ps("without modules, all", dict(os.environ), WMI); ps("Get-Process and Where-Object, few", few, "@(Get-Process -Id $PID | Where-Object { $_.StartTime -le (Get-Date) }).Count"); ps(".NET only, few", few, "[Diagnostics.Process]::GetProcessById($PID).StartTime.ToString('o')")
