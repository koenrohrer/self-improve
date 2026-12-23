"""A plugin whose guard asks two versions the same: python3 shadow.py <plugin of r> <plugin of v> <new folder> <log>. The old probes (experiments 235, 242, 258, 263) run with it unchanged.
Each call of the guard goes to r and to v, with the same input, in the same home folder, at the same moment. The answer of v is given; one line per call goes to the log, with the call itself where the two differ."""
import collections, json, re, shutil, sys
from pathlib import Path
if sys.argv[1] == "--tally":      # shadow.py --tally <name> <log>: how many calls, and what the two answered differently, without made-up words and letters
    lines = Path(sys.argv[3]).read_text(encoding="utf-8", errors="replace").splitlines() if Path(sys.argv[3]).exists() else []; differ = collections.Counter()
    for l in lines:
        if l.startswith("differ "): head, body = l.split(" {", 1); differ[head[7:] + " " + re.sub(r"(/srv/|X=)[^ /&;]+", r"\1W", re.sub(r"[^\x00-\x7f]", "@", str(json.loads("{" + body)["tool_input"].get("command", "a file"))).replace("\n", " "))[:60]] += 1
    print(json.dumps({"part": "old calls", "probe": sys.argv[2], "calls": len(lines), "same, refused": lines.count("same refused"), "same, passed": lines.count("same passed"), "different": dict(differ)})); sys.exit()
r, v, new, log = (Path(x).resolve() for x in sys.argv[1:5]); shutil.copytree(v, new); R, V, L = (x.as_posix() for x in (r, v, log))
(new / "hooks/secret-guard.sh").write_bytes(f"""#!/usr/bin/env bash
i="$(cat; echo x)"; i="${{i%x}}"
a="$(printf '%s' "$i" | CLAUDE_PLUGIN_ROOT='{R}' bash '{R}/hooks/secret-guard.sh')"; b="$(printf '%s' "$i" | CLAUDE_PLUGIN_ROOT='{V}' bash '{V}/hooks/secret-guard.sh')"
if [ "$a" = "$b" ]; then if [ -n "$b" ]; then echo 'same refused'; else echo 'same passed'; fi; else i="${{i//$'\\n'/ }}"; echo "differ r:${{a:+refused}} v:${{b:+refused}} $i"; fi >> '{L}'
[ -z "$b" ] || printf '%s\\n' "$b"
""".encode())
(new / "hooks/win/secret-guard.ps1").write_bytes(f"""$s = [Console]::OpenStandardInput(); $m = New-Object IO.MemoryStream; $s.CopyTo($m); $in = $m.ToArray(); $exe = (Get-Process -Id $PID).Path
function Ask([string]$root) {{
  $p = New-Object Diagnostics.ProcessStartInfo $exe, ('-NoProfile -ExecutionPolicy Bypass -File "' + $root + '/hooks/win/secret-guard.ps1"'); $p.UseShellExecute = $false; $p.RedirectStandardInput = $true; $p.RedirectStandardOutput = $true; $p.StandardOutputEncoding = New-Object Text.UTF8Encoding($false)
  $p.EnvironmentVariables['CLAUDE_PLUGIN_ROOT'] = $root; $q = [Diagnostics.Process]::Start($p); $q.StandardInput.BaseStream.Write($in, 0, $in.Length); $q.StandardInput.Close(); $o = $q.StandardOutput.ReadToEnd(); $q.WaitForExit(); return $o
}}
$a = Ask '{R}'; $b = Ask '{V}'
$l = if ($a -ceq $b) {{ if ($b) {{ 'same refused' }} else {{ 'same passed' }} }} else {{ "differ r:$(if ($a) {{ 'refused' }}) v:$(if ($b) {{ 'refused' }}) " + [Text.Encoding]::UTF8.GetString($in).Replace("`n", ' ') }}
for ($i = 0; $i -lt 50; $i++) {{ try {{ [IO.File]::AppendAllText('{L}', "$l`n"); break }} catch {{ Start-Sleep -Milliseconds 40 }} }}
if ($b) {{ $x = (New-Object Text.UTF8Encoding($false)).GetBytes($b); $o = [Console]::OpenStandardOutput(); $o.Write($x, 0, $x.Length); $o.Flush() }}
exit 0
""".encode())
