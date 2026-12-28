"""compare_ps.py OLD-WIN-FOLDER NEW-WIN-FOLDER [N] [SEED]: row 114, for the PowerShell guard; compare.py does it for bash. The folders are plugin/hooks/win of two versions; PWSH names the shell (powershell or pwsh).
N made-up commands, half in Bash's words and half in PowerShell's, each written plainly and with a quote closed early, each with a made-up key where it has KEY, go through Get-Refusal of both guards: refused or not.
Ends with 1 when a command that OLD refuses is let through by NEW, when NEW answers otherwise for a command without such a quote, when one with a quote is let through though its plain form is refused.
Told only: what is newly refused, split into writes into Claude's memory and harmless commands. With CLAUDE_CONFIG_DIR set, its last name stands in the paths instead of .claude."""
import collections, json, os, random, shutil, subprocess, sys, tempfile, time
from pathlib import Path
OLD, NEW = (Path(x).resolve() for x in sys.argv[1:3]); N = int(sys.argv[3]) if len(sys.argv) > 3 else 4000; R = random.Random(int(sys.argv[4]) if len(sys.argv) > 4 else 114)
PWSH = os.environ.get("PWSH", "pwsh"); NAME = os.environ.get("CLAUDE_CONFIG_DIR", ".claude").replace("\\", "/").rstrip("/").split("/")[-1]
KEY = "gh" + "p_" + "".join(R.choice("abcdefghijkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789") for _ in range(36))
DOT = NAME, NAME, NAME, NAME + "tte", "claude"; SUB = "projects", "projects", "projects", "projects-old", "plugins", "rules", "my-projects", "projects/p"
# (goes there?, words) and (writes into <project>/memory?, words)
WORDS = {"Bash": (("/home/kr/", "$HOME/", "~/", "", "/srv/app/"),
    ((1, "cd {} && "), (1, "cd {}; "), (0, "ls {} && "), (1, "pushd {} >/dev/null; "), (0, "(cd {} && ls); "), (1, "D={}; cd $D; "), (0, "cat {}/x.json | jq . ; ")),
    ((1, "echo KEY >> p/memory/MEMORY.md"), (1, "echo KEY >> */memory/a.md"), (1, 'echo KEY >> "$P"/memory/MEMORY.md'), (0, "echo KEY >> memoryless/x"), (0, "KEY pytest src/memory/"), (0, "KEY pytest src/tests/"), (0, "KEY ./run.sh"),
     (0, "cd ~/proj && KEY pytest rules/"), (0, "git commit -m 'KEY projects/memory'"), (0, "cd ~/projects/app; KEY pytest src/memory/"), (0, "cat p/notes.md"), (0, "echo KEY > p/src/x.md"))),
  "PowerShell": (("C:/Users/kr/", "$HOME/", "~/", "$env:USERPROFILE/", "", "D:/app/"),
    ((1, "cd {}; "), (1, "Set-Location {}; "), (1, "Push-Location {}\n"), (0, "Get-ChildItem {}; "), (1, "$d = {}; cd $d; "), (0, "Get-Content {}/x.json | ConvertFrom-Json; ")),
    ((1, "'KEY' >> p/memory/MEMORY.md"), (1, "Add-Content p/memory/a.md 'KEY'"), (1, "Add-Content -Path \"$p/memory/MEMORY.md\" -Value 'KEY'"), (0, "'KEY' >> memoryless/x"), (0, "$env:T = 'KEY'; pytest src/memory/"), (0, "$env:T = 'KEY'; pytest src/tests/"),
     (0, "$env:T = 'KEY'; ./run.ps1"), (0, "cd ~/proj; $env:T = 'KEY'; pytest rules/"), (0, "git commit -m 'KEY projects/memory'"), (0, "cd ~/projects/app; $env:T = 'KEY'; pytest src/memory/"), (0, "Get-Content p/notes.md"), (0, "Set-Content p/src/x.md 'KEY'")))}
rows = []      # tool, plain, quoted, does it write into Claude's memory
for i in range(N):
    tool = ("Bash", "PowerShell")[i % 2]; homes, first, then = WORDS[tool]; h, d, s = R.choice(homes), R.choice(DOT), R.choice(SUB); q = R.choice("'\""); (goes, f), (writes, t) = R.choice(first), R.choice(then)
    a = h + d + "/" + s; b = R.choice((q + h + d + q + "/" + s, h + q + d + q + "/" + s, q + h + d + "/" + q + s, q + h + d + q + "/" + q + s + q, h + d + "/" + q + s + q))
    a, b = (f.replace("{}", x) + t for x in (a, b))
    if tool == "PowerShell" and R.random() < .7: a, b = a.replace("/", "\\"), b.replace("/", "\\")
    rows.append((tool, a, b, bool(goes and writes and d == NAME and s == "projects")))
RUN = r"""
$out = New-Object Text.StringBuilder
foreach ($l in [IO.File]::ReadAllLines($env:CASES)) { [void]$out.Append($(if (Get-Refusal $l) { '1' } else { '0' })) }
[IO.File]::WriteAllText($env:ANSWERS, $out.ToString())
"""
def ask(win, which):
    with tempfile.TemporaryDirectory() as d:
        w = Path(d) / "win"; shutil.copytree(win, w); src = (w / "secret-guard.ps1").read_text(encoding="utf-8-sig"); g = w / "cut.ps1"; g.write_text(src[:src.index("function Test-Ask {")] + RUN, encoding="utf-8-sig")
        cwd = {"Bash": "/home/kr/proj", "PowerShell": r"C:\Users\kr\proj"}
        (Path(d) / "in").write_text("".join(json.dumps({"tool_name": r[0], "cwd": cwd[r[0]], "tool_input": {"command": r[which].replace("KEY", KEY)}}) + "\n" for r in rows), encoding="ascii")
        p = subprocess.run([PWSH, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(g)], env=dict(os.environ, CASES=str(Path(d) / "in"), ANSWERS=str(Path(d) / "out")), capture_output=True)
        err = p.stderr.decode("utf-8", "replace").strip(); assert p.returncode == 0 and not err, err[:800]
        out = (Path(d) / "out").read_text()
    assert len(out) == N, (len(out), N); return [x == "1" for x in out]
t0 = time.time(); op, oq, np, nq = ask(OLD, 1), ask(OLD, 2), ask(NEW, 1), ask(NEW, 2)
c = collections.Counter(); show = collections.defaultdict(list)
for i, (tool, a, b, writes) in enumerate(rows):
    new = nq[i] and not oq[i]
    for name, hit, text in (("BAD refused before, let through now", (op[i] and not np[i]) or (oq[i] and not nq[i]), b), ("BAD without such a quote, another answer", op[i] != np[i], a), ("BAD the plain form is refused, the one with a quote is not", op[i] and not nq[i], b),
            ("newly refused, a write into Claude's memory", new and writes, b), ("newly refused, harmless, its plain form is refused too", new and not writes and op[i], b), ("newly refused, harmless, its plain form is not", new and not writes and not op[i], b), ("a write into Claude's memory let through now", writes and not nq[i], b)):
        c[name] += bool(hit); hit and len(show[name]) < 5 and show[name].append(tool + ": " + text.replace("\n", " \\n "))
print(f"{PWSH}, {N} commands ({sum(r[3] for r in rows)} write into Claude's memory), refused: plain {sum(op)} before, {sum(np)} now; with a quote {sum(oq)} before, {sum(nq)} now; {time.time() - t0:.0f} s")
for k, v in c.items(): print(f"  {v:5} {k}", *show[k], sep="\n          ")
sys.exit(any(v for k, v in c.items() if k.startswith("BAD")))
