#!/usr/bin/env python3
"""Windows only: what does the stop's PowerShell do when the hook was given few variables? One line per environment: exit code, seconds, processes seen, first error."""
import os, subprocess, time
few = {k: os.environ[k] for k in ("PATH", "TEMP", "TMP", "SYSTEMROOT") if k in os.environ}; few["USERPROFILE"] = few["HOME"] = os.environ["RUNNER_TEMP"]
cases = {"all": dict(os.environ), "few": few}
for k in ("PSModulePath", "SystemDrive", "windir", "ProgramFiles", "ProgramData", "PATHEXT", "COMSPEC", "LOCALAPPDATA", "APPDATA"):
    cases["few and " + k] = {**few, **{k: v for x, v in os.environ.items() if x.lower() == k.lower()}}
    cases["all but " + k] = {x: v for x, v in os.environ.items() if x.lower() != k.lower()}
for name, env in cases.items():
    t = time.time()
    try: r = subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", "$all = @(Get-CimInstance Win32_Process); $all.Count; exit 0"], env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60); got = (r.returncode, r.stdout.strip(), " ".join(r.stderr.split())[:200])
    except subprocess.TimeoutExpired: got = "no end after 60 s"
    print(f"{name}: {time.time() - t:.1f} s {got}", flush=True)
