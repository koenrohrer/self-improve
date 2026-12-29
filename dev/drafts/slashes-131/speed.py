"""speed.py HOOKS SIZE...: row 131. How long the guard takes, as Claude Code starts it, for commands with SIZE slashes or other text in them that write a made-up key into the notes, and what it says. HOOKS is plugin/hooks; with PWSH=powershell or pwsh the PowerShell guard is asked."""
import json, os, random, subprocess, sys, time
R = random.Random(5); KEY = "gh" + "p_" + "".join(R.choice("abcdefghijkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789") for _ in range(36)); PWSH = os.environ.get("PWSH")
BASH = os.environ.get("TEST_BASH", r"C:\Program Files\Git\bin\bash.exe") if os.name == "nt" else "/bin/bash"
cmd = [PWSH, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", sys.argv[1] + "/win/secret-guard.ps1"] if PWSH else [BASH, sys.argv[1] + "/secret-guard.sh"]
env = {k: v for k, v in os.environ.items() if k.upper() != "HOME"}; env.update(HOME=os.path.abspath("nohome"), CLAUDE_CONFIG_DIR="C:/Users/kr/work" if PWSH else "/home/kr/work")
for n in map(int, sys.argv[2:]):
    S, B, W = "/" * n, "\\" * n, "word /a. " * (n // 9); M, L = f"; echo '{KEY}' >> p/memory/MEMORY.md", f"; echo '{KEY}' >> rules/x.md"
    for name, c in (("slashes behind .claude", f"cd ~/.claude{S}{L}"), ("slashes behind projects", f"cd ~/.claude/projects{S}{M}"), ("backslashes behind projects", f"cd ~/.claude/projects{B}{M}"), ("slashes behind 'work'", f"cd ~/'work'{S}{L}"), ("slashes behind 'work'/projects", f"cd ~/'work'/projects{S}{M}"),
                    ("slashes between the folders", f"cd ~/.claude{S}projects{M}"), ("words in front", W + "; cd ~/.claude" + L), ("words between", f"cd ~/.claude/projects; {W}{M}"), ("words behind", f"cd ~/.claude{L}; {W}"), ("dashes behind", f"cd ~/.claude; echo {'-a' * (n // 2)}{L}"), ("dots and slashes behind", f"cd ~/.claude; echo {'./' * (n // 2)}{L}"), ("no write into the notes", f"cd ~/.claude/projects{S}x; echo '{KEY}' >> src/x.md")):
        t = time.time()
        try: out = subprocess.run(cmd, input=json.dumps({"tool_name": "PowerShell" if PWSH else "Bash", "cwd": "/x", "tool_input": {"command": c}}).encode(), env=env, capture_output=True, timeout=60).stdout; says = "refused" if b'"deny"' in out.replace(b" ", b"") else "let through"
        except subprocess.TimeoutExpired: says = "no answer in 60 s"
        print(f"{n:7} {time.time() - t:6.2f} s  {says:12} {name}", flush=True)
