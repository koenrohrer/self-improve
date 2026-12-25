"""What makes a step slow in PowerShell 5.1? Each line: seconds of a fresh powershell.exe with the clean environment of Try-Run, and one thing changed."""
import os, shutil, statistics, subprocess, tempfile, time
from pathlib import Path
def run(exe, text, over, drop=()):
    d = Path(tempfile.mkdtemp(prefix="sl")); hm, tm = d / "home", d / "tmp"; (hm / "AppData/Roaming").mkdir(parents=True); (hm / "AppData/Local").mkdir(); tm.mkdir()
    keep = "PATH PATHEXT SystemRoot windir ComSpec SystemDrive ProgramData ProgramFiles ProgramFiles(x86) ProgramW6432 CommonProgramFiles NUMBER_OF_PROCESSORS PROCESSOR_ARCHITECTURE OS".upper().split()
    e = {k: v for k, v in os.environ.items() if k.upper() in keep}; ps = "C:\\Windows\\System32\\WindowsPowerShell\\v1.0" if exe == "powershell" else "C:\\Program Files\\PowerShell\\7"
    e.update(HOME=str(hm), USERPROFILE=str(hm), APPDATA=str(hm / "AppData/Roaming"), LOCALAPPDATA=str(hm / "AppData/Local"), TEMP=str(tm), TMP=str(tm), PSModuleAnalysisCachePath=str(tm / "modules"), PSModulePath=ps + "\\Modules"); e.update(over)
    for k in drop: e.pop(k, None)
    f = d / "step.ps1"; f.write_text(text, encoding="utf-8-sig"); t = time.perf_counter(); p = subprocess.run([exe, "-NoLogo", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File", str(f)], capture_output=True, env=e, stdin=subprocess.DEVNULL, cwd=d); t = time.perf_counter() - t
    shutil.rmtree(d, ignore_errors=True); return t, p.returncode, (p.stderr or b"")[:80]
IMPORT = "Import-Module Microsoft.PowerShell.Management, Microsoft.PowerShell.Utility\n"
for exe in ("powershell", "pwsh"):
    for what, over, drop, pre in (("as it is", {}, (), ""), ("no cache path", {}, ("PSModuleAnalysisCachePath",), ""), ("own modules first", {}, (), IMPORT), ("own modules, no path after", {}, (), IMPORT + "$env:PSModulePath = ''\n"), ("cache off", {"PSDisableModuleAnalysisCacheCleanup": "1"}, (), "")):
        for name, text in (("nothing", "exit 0"), ("git", "git --version"), ("Get-Content", "Set-Content a 1; Get-Content a"), ("Get-FileHash", "Set-Content a 1; Get-FileHash a"), ("Expand-Archive", "Set-Content a 1; Compress-Archive a b.zip"), ("unknown", "no-such-thing"), ("its frame", "$ProgressPreference = 'SilentlyContinue'\ngit --version\n[IO.File]::WriteAllText((Join-Path $env:TEMP 'x'), $PWD.ProviderPath)")):
            g = [run(exe, pre + text, over, drop) for _ in range(3)]; print(exe, "|", what, "|", name, "|", " ".join(f"{x[0]:.2f}" for x in g), "|", g[0][1], g[0][2], flush=True)
