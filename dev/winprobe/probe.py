"""What Claude Code does with hooks on this machine. Run on GitHub's Windows machine only. Prints what it saw."""
import json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
R = Path(tempfile.mkdtemp(prefix="wp ")); out = R / "out"; out.mkdir(); O = str(out).replace("\\", "/")
os.environ["PROBE_OUT"] = str(out)
plug = R / "plug in é"; (plug / ".claude-plugin").mkdir(parents=True); (plug / "hooks").mkdir()
(plug / ".claude-plugin/plugin.json").write_text(json.dumps({"name": "probe", "version": "0.0.1", "description": "probe"}))
WHO = r"""$p = Get-CimInstance Win32_Process -Filter "ProcessId=$PID"; $pp = Get-CimInstance Win32_Process -Filter "ProcessId=$($p.ParentProcessId)"
$o = @{ps = "$($PSVersionTable.PSVersion)"; cmd = $p.CommandLine; parent = $pp.Name; policy = (Get-ExecutionPolicy -List | Out-String); mode = "$($ExecutionContext.SessionState.LanguageMode)"; inenc = [Console]::InputEncoding.WebName; outenc = [Console]::OutputEncoding.WebName; root = $env:CLAUDE_PLUGIN_ROOT; proj = $env:CLAUDE_PROJECT_DIR; cwd = "$PWD"; userprofile = $env:USERPROFILE; home = $env:HOME; tag = $tag; how = $how; got = $got}
[IO.File]::WriteAllText("$env:PROBE_OUT\$tag.json", ($o | ConvertTo-Json -Depth 3))
"""
(plug / "hooks/raw.ps1").write_text("param($tag)\n$how='raw stream'\n$s=[Console]::OpenStandardInput(); $r=New-Object IO.StreamReader($s, (New-Object Text.UTF8Encoding($false))); $got=$r.ReadToEnd()\n" + WHO + "[Console]::Out.Write('OUT-' + $tag + ' é')\n", encoding="utf-8-sig")
(plug / "hooks/inp.ps1").write_text("param($tag)\n$how='$input'\n$got = @($input) -join \"`n\"\n" + WHO, encoding="utf-8-sig")
(plug / "hooks/con.ps1").write_text("param($tag)\n$how='Console.In'\n$got = [Console]::In.ReadToEnd()\n" + WHO, encoding="utf-8-sig")
c = lambda cmd, **k: dict({"type": "command", "command": cmd, "timeout": 20}, **k)
F = "f=\"${CLAUDE_PLUGIN_ROOT}/hooks/none.sh\"; case \"${SELF_IMPROVE_OS:-$OSTYPE}\" in msys*|cygwin*) ( . \"$f\" rules ) ;; *) bash \"$f\" rules ;; esac || echo old-form-fell-back"
def ps(name, tag): return "& \"${CLAUDE_PLUGIN_ROOT}/hooks/%s.ps1\" %s" % (name, tag)
up = [c(F), c("echo default-shell $0 $PSVersionTable.PSVersion $BASH_VERSION %OS%"), c(ps("raw", "up-raw"), shell="powershell"), c(ps("inp", "up-inp"), shell="powershell"), c(ps("con", "up-con"), shell="powershell"), c(ps("raw", "up-default")),
      c("exit 0 # " + "x", shell="bash"),
      c("powershell", args=["-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "${CLAUDE_PLUGIN_ROOT}/hooks/raw.ps1", "up-args"]),
      c("powershell.exe", args=["-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "${CLAUDE_PLUGIN_ROOT}/hooks/inp.ps1", "up-argsinp"])]
hooks = {"SessionStart": [{"hooks": [c(ps("raw", "ss-raw"), shell="powershell"), c(F), c("echo ss-default $0 $PSVersionTable.PSVersion")]}], "UserPromptSubmit": [{"hooks": up}],
         "PreToolUse": [{"matcher": m, "hooks": [c(ps("raw", f"pre-{m}-{i}"), shell="powershell", **({"if": w} if w else {})) for i, w in enumerate(ws)]} for m, ws in {
             "Write": ["", "Write(//**/.claude/rules/**)", "Write(//**/CLAUDE.local.md)"], "PowerShell": ["", "PowerShell(*.claude*)"], "Bash": ["", "Bash(*.claude*)"]}.items()]}
(plug / "hooks/hooks.json").write_text(json.dumps({"description": "p", "hooks": hooks}, ensure_ascii=False, indent=1), encoding="utf-8")
home = R / "home"; proj = R / "proj ü"; (home / ".claude/rules").mkdir(parents=True); proj.mkdir()
(home / ".claude/rules/portkey.md").write_text("<!-- managed by self-improve -->\n# Portkey\n- RULE-IS-LOADED\n")
H = str(home)
plan = [["Write", {"file_path": H + r"\.claude\rules\x.md", "content": "a note é → x"}], ["Write", {"file_path": H.lower() + r"\.Claude\Rules\y.md", "content": "other case"}], ["Write", {"file_path": str(proj) + r"\CLAUDE.local.md", "content": "local"}],
        ["PowerShell", {"command": "$PSVersionTable.PSVersion.ToString(); (Get-CimInstance Win32_Process -Filter \"ProcessId=$PID\").CommandLine; Get-ExecutionPolicy -List | Out-String; \"root: $env:CLAUDE_PLUGIN_ROOT\"; [Console]::OutputEncoding.WebName; $OutputEncoding.WebName; $ExecutionContext.SessionState.LanguageMode; 'é → ü'; ls \"$env:USERPROFILE\\.claude\""}],
        ["PowerShell", {"command": "@'\nblanks é → ü\nsecond line\n'@ | powershell -NoProfile -Command '$input | % { [string]::Join(\" \", [int[]][char[]]$_) }'"}]]
(R / "plan.json").write_text(json.dumps(plan)); port = "8765"
srv = subprocess.Popen([sys.executable, str(Path(__file__).with_name("fake_api.py")), port, str(R / "plan.json"), str(R / "api.log")]); time.sleep(2)
env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC", "GITHUB_", "RUNNER_", "ACTIONS_"))}
env.update(USERPROFILE=H, ANTHROPIC_BASE_URL=f"http://127.0.0.1:{port}", ANTHROPIC_API_KEY="not-a-key", CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", DISABLE_AUTOUPDATER="1", **json.loads(os.environ.get("PROBE_ENV", "{}")))
exe = shutil.which("claude"); print("claude:", exe)
print(subprocess.run([exe, "--version"], capture_output=True, text=True, env=env))
p = subprocess.run([exe, "-p", "hello é there", "--plugin-dir", str(plug), "--output-format", "stream-json", "--verbose", "--include-hook-events", "--permission-mode", "bypassPermissions", "--debug-file", str(R / "debug.log")],
                   capture_output=True, text=True, encoding="utf-8", errors="replace", env=env, cwd=proj, timeout=240, stdin=subprocess.DEVNULL)
print("EXIT", p.returncode); print("STDERR", p.stderr[-3000:])
for l in p.stdout.splitlines(): print("EVENT", l[:1500])
for f in sorted(out.iterdir()): print("====", f.name); print(f.read_text(encoding="utf-8")[:3500])
srv.kill()
print("==== last request's messages"); reqs = [json.loads(l) for l in (R / "api.log").read_text(encoding="utf-8").splitlines()]
for q in reqs[-1:]: print(json.dumps(q["messages"], ensure_ascii=False)[:9000]); print("TOOLS", q["tools"]); print("RULE", "RULE-IS-LOADED" in json.dumps(q))
print("==== debug, hooks and shell")
for l in (R / "debug.log").read_text(encoding="utf-8", errors="replace").splitlines():
    if any(w in l.lower() for w in ("hook", "shell", "bash", "powershell")): print(l[:600])
