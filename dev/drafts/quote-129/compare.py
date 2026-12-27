"""compare.py OLD-HOOKS NEW-HOOKS [N] [SEED]: row 129, with CLAUDE_CONFIG_DIR set. The folders are plugin/hooks of two versions. Without PWSH the bash guard is asked (in_scope), with PWSH=powershell or pwsh the PowerShell one (Get-Refusal).
N made-up commands for folders called work, config, code and .claude-work, all with a made-up key. "way": one goes to the folder, or names it, by a path written plainly and with a quote that ends or begins somewhere in it. "word": the name stands in quotes and is no folder.
Ends with 1 when a command that OLD refuses is let through by NEW, when NEW answers otherwise for a path without a quote, when a write into the folder is let through though its plain form is refused, when a "word" command is newly refused.
Told only: other commands that are newly refused, split by whether their plain form is refused too."""
import collections, json, os, random, shutil, subprocess, sys, tempfile, time
from pathlib import Path
OLD, NEW = (Path(x).resolve() for x in sys.argv[1:3]); N = int(sys.argv[3]) if len(sys.argv) > 3 else 4000; SEED = int(sys.argv[4]) if len(sys.argv) > 4 else 129; R = random.Random(SEED)
PWSH = os.environ.get("PWSH"); BASH = os.environ.get("TEST_BASH", r"C:\Program Files\Git\bin\bash.exe") if os.name == "nt" else "/bin/bash"
KEY = "gh" + "p_" + "".join(R.choice("abcdefghijkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789") for _ in range(36)); NAMES = "work", "config", "code", ".claude-work"
GO = {"Bash": ((1, "cd {} && "), (1, "cd {}; "), (1, "pushd {} >/dev/null; "), (1, "D={}; cd $D; "), (0, "ls {}; "), (0, "cat {}/x.json | jq . ; ")), "PowerShell": ((1, "cd {}; "), (1, "Set-Location {}; "), (1, "$d = {}; cd $d; "), (0, "Get-ChildItem {}; "), (0, "Get-Content {}/x.json | ConvertFrom-Json; "))}
HOMES = {"Bash": ("/home/kr/", "$HOME/", "~/", "", "/srv/app/"), "PowerShell": ("C:/Users/kr/", "$HOME/", "~/", "$env:USERPROFILE/", "", "D:/app/")}
THEN = {"Bash": (("projects", "echo KEY >> p/memory/MEMORY.md"), ("projects", 'echo KEY >> "$P"/memory/a.md'), ("", "echo KEY >> rules/x.md"), ("", "echo KEY >> skills/a/SKILL.md"), (None, "KEY ./lint rules/a.yml"), (None, "KEY pytest src/memory/"), (None, "KEY pytest src/tests/"), (None, "echo KEY > src/x.md")),
        "PowerShell": (("projects", "'KEY' >> p/memory/MEMORY.md"), ("projects", "Add-Content p/memory/a.md 'KEY'"), ("", "'KEY' >> rules/x.md"), ("", "Add-Content skills/a/SKILL.md 'KEY'"), (None, "$env:T = 'KEY'; ./lint rules/a.yml"), (None, "$env:T = 'KEY'; pytest src/memory/"), (None, "$env:T = 'KEY'; pytest src/tests/"), (None, "Set-Content src/x.md 'KEY'"))}
WORD = ("git checkout Q; ", "echo Q; ", "grep -r Q src; ", "./run --env=Q; ", "./run -e Q src/a; ", """echo '{"env":"NAME"}'; """, """echo '{"env": "NAME", "x": ["NAME"]}'; """, r'''echo "{\"env\": \"NAME\"}"; ''', r'''echo "{\"env\":\"NAME\"}"; ''', r'''echo "[\"a\",\"NAME\"]"; ''', "git commit -m 'the \"NAME\" part'; ", "echo it\\'s Q; ", "cp Q.txt x; ", "ls src Q-old; ", "ls src/Q-old; ")
rows = []      # kind, tool, name, plain, quoted, is it a write into the folder
for i in range(N):
    tool = ("Bash", "PowerShell")[i % 2]; name = R.choice(NAMES); q = R.choice("'\""); need, then = R.choice(THEN[tool])
    if R.random() < .4: f = R.choice(WORD); a = f.replace("Q", name).replace("NAME", name) + then; b = f.replace("Q", q + name + q).replace("NAME", name) + then; rows.append(("word", tool, name, a, b, False)); continue
    h = R.choice(HOMES[tool]); s = R.choice(("", "projects", "projects", "rules", "src")); goes, f = R.choice(GO[tool]); p = "/" + s if s else ""
    a = h + name + p; b = R.choice([h + q + name + q + p, h + q + name + p + q, q + h + name + q + p] + ([q + h + q + name + p, q + h[:-1] + q + "/" + q + name + q + p] if h else []))
    a, b = (f.replace("{}", x) + then for x in (a, b))
    if tool == "PowerShell" and R.random() < .7: a, b = a.replace("/", "\\"), b.replace("/", "\\")
    rows.append(("way", tool, name, a, b, bool(goes and need == s)))
CUT = r"""
$out = New-Object Text.StringBuilder
foreach ($l in [IO.File]::ReadAllLines($env:CASES)) { [void]$out.Append($(if (Get-Refusal $l) { '1' } else { '0' })) }
[IO.File]::WriteAllText($env:ANSWERS, $out.ToString())
"""
def ask(hooks, which):
    res = [None] * N
    for name in NAMES:
        idx = [i for i in range(N) if rows[i][2] == name]
        text = "".join(json.dumps({"tool_name": rows[i][1], "cwd": "/home/kr/proj" if rows[i][1] == "Bash" else r"C:\Users\kr\proj", "tool_input": {"command": rows[i][which].replace("KEY", KEY)}}) + "\n" for i in idx)
        with tempfile.TemporaryDirectory() as d:
            env = dict(os.environ, CLAUDE_CONFIG_DIR=("C:/Users/kr/" if PWSH else "/home/kr/") + name, CASES=str(Path(d) / "in"), ANSWERS=str(Path(d) / "out")); (Path(d) / "in").write_bytes(text.encode())
            if PWSH:
                w = Path(d) / "win"; shutil.copytree(hooks / "win", w); src = (w / "secret-guard.ps1").read_text(encoding="utf-8-sig"); g = w / "cut.ps1"; g.write_text(src[:src.index("function Test-Ask {")] + CUT, encoding="utf-8-sig"); cmd = [PWSH, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(g)]
            else:
                src = (hooks / "secret-guard.sh").read_text(encoding="utf-8"); g = Path(d) / "g.sh"; g.write_bytes((src[:src.index('if [ "${1:-}" = "--parse" ]')] + '\nwhile IFS= read -r l; do if in_scope "$l" any; then printf 1; else printf 0; fi; done\n').encode()); cmd = [BASH, g.as_posix()]
            p = subprocess.run(cmd, input=None if PWSH else text.encode(), env=env, capture_output=True); assert p.returncode == 0 and not p.stderr.strip(), p.stderr[:600]
            out = (Path(d) / "out").read_text() if PWSH else p.stdout.decode()
        assert len(out) == len(idx), (len(out), len(idx))
        for i, x in zip(idx, out): res[i] = x == "1"
    return res
t0 = time.time(); op, oq, np, nq = ask(OLD, 3), ask(OLD, 4), ask(NEW, 3), ask(NEW, 4); c = collections.Counter(); show = collections.defaultdict(list)
for i, (kind, tool, name, a, b, writes) in enumerate(rows):
    new = nq[i] and not oq[i]
    for what, hit, text in (("BAD refused before, let through now", (op[i] and not np[i]) or (oq[i] and not nq[i]), b), ("BAD without a quote, another answer", kind == "way" and op[i] != np[i], a), ("BAD the name is only a word, newly refused", kind == "word" and (new or np[i] and not op[i]), b),
            ("BAD a write into the folder let through, its plain form is refused", writes and op[i] and not nq[i], b), ("a write into the folder let through, its plain form too", writes and not nq[i] and not op[i], b), ("a write into the folder, newly refused", new and writes, b),
            ("harmless, newly refused, its plain form is refused too", new and not writes and kind == "way" and op[i], b), ("harmless, newly refused, its plain form is not", new and not writes and kind == "way" and not op[i], b)):
        c[what] += bool(hit); hit and len(show[what]) < 5 and show[what].append(f"{tool}, {name}: {text}")
print(f"{PWSH or 'bash'}, seed {SEED}, {N} commands ({sum(r[0] == 'word' for r in rows)} with the name as a word only, {sum(r[5] for r in rows)} write into the folder), refused: plain {sum(op)} before, {sum(np)} now; with a quote {sum(oq)} before, {sum(nq)} now; {time.time() - t0:.0f} s")
for k, v in c.items(): print(f"  {v:5} {k}", *show[k], sep="\n          ")
sys.exit(any(v for k, v in c.items() if k.startswith("BAD")))
