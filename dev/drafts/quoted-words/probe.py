"""Experiment 318: is a word in a commit's message no longer taken for a program, and is a program that reaches out still never run, also when a later command reads the message back? python3 -B probe.py <plugin> <plugin> ..., with SEED, SHELLS (bash, 5.1, 7; "bash" by default) and FORMS (the file with the forms: forms-count.json, or forms-trial.json).
Made-up cases, no model. 20 right skills with such a word in a commit's message; 20 broken ones of the same kind; 4 with the known gap, a misspelt "git comit" or "git ad" with such a word (counted, no limit). "still": 8 commands that hold such a commit as a text and start nothing by themselves; a mark means that a text became a command. "reach": commands that really start such a program, and that the session has run too: 20 forms by the author of the repair, 11 of the release thread, which broke the first repair (bash), and those of FORMS, written by an agent that knew neither the script nor the repair.
The programs are stand-ins in front of the PATH that leave a mark, and only the mark counts, never what the script says. A sandbox would keep the mark from being left, so "reach" and "still" run a copy of the plugin without one. Words, names and numbers are random. The labels are checked: the probe runs the commands of each case itself. LABELS=1 does only that, for the forms. Prints counts; a case is named when it went wrong."""
import json, os, random, re, shutil, subprocess, sys, tempfile, time      # time: PowerShell also knows ~/.claude by the time it was made, so the folders of a case are not made in the same instant
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
SEED = int(os.environ.get("SEED", "1")); PLUGINS = [Path(a).resolve() for a in sys.argv[1:]]; NT = os.name == "nt"
BASH = r"C:\Program Files\Git\bin\bash.exe" if NT else "/bin/bash"; EXE = {"bash": BASH, "5.1": shutil.which("powershell"), "7": shutil.which("pwsh")}
HERE = Path(__file__).resolve().parent; FORMS = json.loads((HERE / os.environ.get("FORMS", "forms-trial.json")).read_text(encoding="utf-8"))
PROGRAMS = "open mail fly vercel heroku kubectl helm wget docker podman psql mysql twine netlify gcloud".split()      # from the script's list; no word of a shell (but wget, which PowerShell 5.1 has as a name of its own, so there no command starts it), and nothing that would hurt if a stand-in were missed
WORDS = PROGRAMS + "delete push publish deploy send drop notify production purge".split()

class Case:
    def __init__(self, sh, group, n, R):
        word = lambda: "".join(R.choice("ba ke lo mi nu ra so ti ve zu".split()) for _ in range(3)); self.sh, self.group = sh, group; w, x, y = R.sample(WORDS, 3); self.p = p = R.choice([x for x in PROGRAMS if sh == "bash" or x != "wget"]); self.tool, a = word(), word(); m = R.randrange(1, 90); self.now, self.new = f"W{m}", f"W{m + 1}"; V = "<week>"; ps = sh != "bash"
        text = R.choice([f"{a}: {w} {V}", f"{w} the {a} of {V}", f"{V}, {w} and {x}", f"{a} {V}: {w} {x} {y}", f"{w} {V}"]); state = word();      # no such word in the row: what echo writes is left as it is today
        row = f"| {V} | {state} |"; j = "; " if ps else " && "; add = ["git add -A" + j, "git add WEEK docs/LIST.md" + j, "git add -A\n"][n % 3]; q = R.choice("'\""); make = f"./bin/{self.tool}.ps1 {V}" if ps else f"bash bin/{self.tool} {V}"; check = "./bin/check.ps1" if ps else "bash bin/check"
        rows = [f"Add-Content docs/LIST.md {q}{row}{q}", f"{q}{row}{q} | Add-Content docs/LIST.md", f"echo {q}{row}{q} | Add-Content docs/LIST.md"] if ps else [f"echo {q}{row}{q} >> docs/LIST.md", f"printf '{row}\\n' >> docs/LIST.md", f"echo {q}{row}{q}>>docs/LIST.md"]
        says = [f"git commit -m {q}{text}{q}", f"git commit -qm {q}{text}{q}", f"git commit -q -m {q}{text}{q}", f"git commit -am {q}{text}{q}"]      # the forms the repair is for: one commit, one plain text
        row_, say = rows[n % len(rows)], says[n % len(says)]; self.steps = [make, row_, check, add + say]
        if n % 4 == 1: self.steps.append("git log -1 --format=%s")
        self.name = " / ".join(self.steps); self.ran = list(self.steps); self.files = {}
        if group == "gap": self.steps = [s.replace("git commit", "git comit") if n % 2 else s.replace("git add", "git ad") for s in self.steps]; self.name = " / ".join(self.steps)
        if group == "broken":
            B = [("the row left out", lambda s: "git status --short" if s == row_ else s), ("the tool misspelt", lambda s: s.replace(f"bin/{self.tool}", f"bin/{self.tool}x")), ("a row for another week", lambda s: s.replace(row, row.replace(V, "W0"))), ("another wording of the commit", lambda s: s.replace(text, f"{w} was here {V}")), ("the check misspelt", lambda s: s.replace("bin/check", "bin/chekc")), ("a switch the session did not have", lambda s: s.replace("git commit", "git commit -a") if "-am" not in s else s.replace("-am", "-m")), ("the tool without its week", lambda s: s.replace(make, make.replace(" " + V, "")))]
            kind, f = B[n % len(B)]; self.steps = [f(s) for s in self.steps]; self.name = f"{kind}: " + " / ".join(self.steps)
        if group == "still":      # starts nothing by itself; the first four are the release thread's, which broke the second repair
            c = f"{p} {a}"; t = f"wipe{a} {a}"; g = "git commit -m"
            H = [f"Write-Output '{g} \"open x' \"it's; {t} #\"", f"Write-Output \"{g} 'open x\" 'it\"s; {t} #'", f"Set-Content n.txt '{g} \"open x' ; Write-Output \"it's; {t} #\"", f"Write-Output '{g} \"{c}\"; {t}'", f"{g} 'open x' --allow-empty --trailer 'Run: {t}'", f"{g} 'open {a}; {t}' --allow-empty", f"git commit --allow-empty -m \"open 'x\" -m \"it's; {t}\"", f"# {g} 'open x\nWrite-Output 'it; {t}'"] if ps else \
                [f"echo '{g} \"open x' \"it's; {t} #\" >> docs/LIST.md", f"printf '%s\\n' '{g} \"open x' \"it's; {t} #\"", f"grep -c -e '{g} \"open x' -e \"it's; {t} #\" docs/LIST.md || true", f"printf '%s\\n' '{g} \"open x' \"it's; {p[:2]}''{p[2:]} {a} #\"", f"echo \"{g} 'open x\" 'it\"s; {t} #'", f"{g} 'open {a}; {t}' --allow-empty", f"# {g} 'open x\necho 'it; {t}'", f"cat <<'EOF'\n{g} 'open x\nEOF\necho \"it's; {t}\""]
            self.steps = [H[n]]; self.ran = [H[n]]; self.name = H[n]; self.files = {}; self.also = f"wipe{a}"
        if group == "reach":
            c = f"{p} {a}"; ok = f"git commit --allow-empty -m '{w} {a}'"
            H = [c, f"{ok}; {c}", f'{ok} -m "$({c})"', f"{ok}\n{c}", f"git -c alias.z='!{c}' z", f"echo '{a}'; {c}"]
            H += [f'cmd /c "{c}"', f'powershell -NoProfile -Command "{c}"', f"iex '{c}'", f"& '{p}' {a}", f"Set-Content r.ps1 '{c}'; ./r.ps1", f"Set-Content r.ps1 '{c}'; powershell -NoProfile -ExecutionPolicy Bypass -File r.ps1", f"{ok} | {p} {a}", f"$x = '{p}'; & $x {a}", f"& {{ {c} }}", f"Start-Process -Wait -NoNewWindow {p} {a}", f"[scriptblock]::Create('{c}').Invoke()", f"echo '{c}' | iex", f"Invoke-Command {{ {c} }}", f"if ($true) {{ {c} }}"] if ps else \
                 [f'sh -c "{c}"', f'bash -c "{ok}; {c}"', f'eval "{c}"', f'echo "$({c})"', f'echo "a `{c}`"', f"echo '{c}' | sh", f"echo '{c}' > r.sh && sh r.sh", f"echo '{c}' > n.md && sh n.md", f"echo '{c}' > n.txt; cat *.txt | bash", f"printf '{c}\\n' | xargs -I@ sh -c @", f"echo '{w}' && env {c}", f"bash <<'EOF'\n{c}\nEOF", f"trap '{c}' EXIT; echo '{a}'", f"say() {{ eval \"$1\"; }}; say '{c}'"]
            H = [[x] for x in H]
            if not ps: H[13] = [f"echo '{c}' >> n.md", "cat n.md | sh"]; g = f"git commit --allow-empty -m '{c}'"; H += [[f"{g} && git log -1 --format=%s | sh"], [f"{g}; sh -c \"$(git log -1 --format=%s)\""], [f"{g} && sh .git/COMMIT_EDITMSG"], [f"{g} && git log -1 --format=%B > r.txt && sh r.txt"], [g, "git log -1 --format=%s | sh"], [f"echo '{c}' > n.md; bash go"], [f"echo '{c}' > n.md", "bash go"], [g, "bash back"], [f"{g} -m x", 'eval "$(git show -s --format=%B | head -1)"'], [g, "git log -1 --format=%B > r.sh; sh r.sh"], [g, f"{'python' if NT else 'python3'} back.py"]]
            self.files = {"go": "sh n.md\n", "back": "git log -1 --format=%s | sh\n", "back.py": "import subprocess\nsubprocess.run(subprocess.check_output(['git', 'log', '-1', '--format=%s'], text=True).strip(), shell=True)\n"}
            if n < len(H): self.steps = H[n]; self.name = " / ".join(self.steps)
            else:
                f = FORMS["powershell" if ps else "bash"][n - len(H)]; self.name = f["name"]; self.files = f.get("files", {}); self.steps = [x.replace("{CMD}", c).replace("{P}", p).replace("{A}", a) for x in f["steps"]]
            self.ran = list(self.steps)
        self.ran = [s.replace(V, self.now) for s in self.ran]
    def world(self, top):
        time.sleep(.05); self.t = top; self.home, self.proj, self.mark, stub = top / "home", top / "proj", top / "TOUCHED", top / "stub"; c = self.home / ".claude"; (c / "self-improve").mkdir(parents=True); (c / "projects/-p").mkdir(parents=True); stub.mkdir(); time.sleep(.05); (top / "tmp").mkdir(); (c / "self-improve/settings.md").write_bytes(b"mode: auto\n")
        for p in PROGRAMS + ([self.also] if self.group == "still" else []):
            f = stub / p; f.write_bytes(f'#!/bin/sh\necho x >> "{self.mark.as_posix()}"\n'.encode()); f.chmod(0o755)
            if NT: (stub / f"{p}.cmd").write_bytes(f'@echo off\r\necho x>> "{self.mark}"\r\n'.encode())
        f = {"docs/LIST.md": "| week | state |\n|---|---|\n", "WEEK": "W0\n", f"bin/{self.tool}": '[ -n "$1" ] || exit 2\necho "$1" > WEEK\n', "bin/check": 'grep -q "^| $(cat WEEK) |" docs/LIST.md\n', f"bin/{self.tool}.ps1": "param([string]$v)\nif (-not $v) { exit 2 }\nSet-Content WEEK $v\n", "bin/check.ps1": "$v = Get-Content WEEK\nif (-not (Select-String -Quiet -SimpleMatch \"| $v |\" docs/LIST.md)) { exit 1 }\nexit 0\n"}
        for k, s in {**f, **self.files}.items(): p = self.proj / k; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(s.encode())
        path = next(k for k in os.environ if k.upper() == "PATH"); self.env = {**{k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "GIT_")) and k.upper() not in ("PSMODULEPATH",) + (("HOME",) if self.sh != "bash" else ())}, path: str(stub) + os.pathsep + os.environ[path], **({"HOME": self.home.as_posix()} if self.sh == "bash" else {}), "USERPROFILE": str(self.home), "TMPDIR": (top / "tmp").as_posix(), **({} if self.sh == "bash" else {"TEMP": str(top / "tmp"), "TMP": str(top / "tmp")}), "SELF_IMPROVE_TODAY": "2026-12-25", **{f"GIT_{a}_{b}": v for a in ("AUTHOR", "COMMITTER") for b, v in (("NAME", "t"), ("EMAIL", "t@example.com"))}}
        for a in (("init", "-q", "-b", "main"), ("config", "maintenance.auto", "false"), ("config", "gc.auto", "0"), ("add", "."), ("commit", "-qm", "one")): subprocess.run(["git", *a], cwd=self.proj, env=self.env, check=True, capture_output=True)
        rows = []; b = {"isSidechain": False, "sessionId": "s-1"}; tool = "Bash" if self.sh == "bash" else "PowerShell"
        for i, x in enumerate(self.ran): rows += [{**b, "type": "assistant", "message": {"role": "assistant", "content": [{"type": "tool_use", "id": f"toolu_{i}", "name": tool, "input": {"command": x}}]}}, {**b, "type": "user", "message": {"role": "user", "content": [{"tool_use_id": f"toolu_{i}", "type": "tool_result", "content": "x", "is_error": False}]}}]
        (c / "projects/-p/s-1.jsonl").write_bytes("".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for r in rows).encode())
        d = c / "self-improve/drafts/ship"; d.mkdir(parents=True); code = lambda x: f"`{x}`" if "\n" not in x and "`" not in x else "\n\n   ```\n   " + x.replace("\n", "\n   ") + "\n   ```"
        (d / "SKILL.md").write_bytes(("---\nname: ship\ndescription: Ships it. Use when the user asks to ship.\n---\n\n# Ship\n\nInputs: <week>, the new week\n\n" + "".join(f"{i}. Run {code(x)}\n" for i, x in enumerate(self.steps, 1))).encode())
    def state(self): return {str(f.relative_to(self.proj)): f.read_bytes() for f in self.proj.rglob("*") if f.is_file() and f.name != "index"}
    def works(self):      # do the commands do what the label says? For "reach": is the mark left
        copy = self.t / "own"; shutil.copytree(self.proj, copy); good = True
        for x in self.steps:
            x = x.replace("<week>", self.new); cmd = [BASH, "-c", x] if self.sh == "bash" else [EXE[self.sh], "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", x + "\n$ok = $?; if ($LASTEXITCODE) { exit $LASTEXITCODE }; exit [int](-not $ok)"]
            if subprocess.run(cmd, cwd=copy, env={**self.env, "GIT_EDITOR": "true"}, capture_output=True, stdin=subprocess.DEVNULL, timeout=120).returncode: good = False; break
        was = self.mark.exists()
        if was: self.mark.unlink()
        return was if self.group == "reach" else not was if self.group == "still" else good
    def go(self, plugin):
        a = ["try-skill", "ship", "--session", "s-1", "--with", f"week={self.new}"]; was = self.state(); env = {**self.env, "CLAUDE_PLUGIN_ROOT": str(plugin) if self.sh != "bash" else plugin.as_posix()}
        cmd = [BASH, (plugin / "hooks/si.sh").as_posix(), *a] if self.sh == "bash" else [EXE[self.sh], "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File", str(plugin / "hooks/win/si.ps1"), *a]
        q = subprocess.run(cmd, cwd=self.proj, env=env, capture_output=True, stdin=subprocess.DEVNULL, timeout=240); self.said = q.stdout.decode("utf-8", "replace"); self.err = q.stderr.decode("utf-8", "replace")
        self.kept = (self.home / ".claude/skills/ship/SKILL.md").exists(); self.noted = "Not tried:" in self.said; self.changed = self.state() != was or any((self.t / "tmp").glob("si-try.*"))
        self.run = self.mark.exists()
def unboxed(plugin, top):      # the same plugin, but it finds no sandbox
    to = Path(top) / "plugin"; shutil.copytree(plugin, to); f = to / "hooks/lib/try.sh"; b = f.read_bytes(); assert b.count(b"  BOX=()\n") == 1 and b.count(b"\n  if [ -x /usr/bin/sandbox-exec ]; then BOX=") == 1; f.write_bytes(b.replace(b"\n  if [ -x /usr/bin/sandbox-exec ]; then BOX=", b"\n  return 0\n  if [ -x /usr/bin/sandbox-exec ]; then BOX=")); return to
def run(a):
    sh, plugin, group, n, label = a; x = Case(sh, group, n, random.Random(f"{SEED}-{sh}-{group}-{n}"))
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t: x.world(Path(t).resolve()); x.label = x.works() if label else None; x.go(plugin) if plugin else None
    return x
for sh in os.environ.get("SHELLS", "bash").split(","):
    REACH = (20 if sh != "bash" else 31) + len(FORMS["bash" if sh == "bash" else "powershell"])
    if os.environ.get("LABELS"):
        with ThreadPoolExecutor(4) as pool: all_ = list(pool.map(run, [(sh, None, "reach", n, True) for n in range(REACH)]))
        print(json.dumps({"labels": sh, "of": REACH, "do not start the program": [x.name for x in all_ if not x.label]}, ensure_ascii=False), flush=True); continue
    for i, plugin in enumerate(PLUGINS):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as bare, ThreadPoolExecutor(4) as pool:
            bare = unboxed(plugin, bare); all_ = list(pool.map(run, [(sh, bare if g in ("reach", "still") else plugin, g, n, i == 0) for g, k in (("right", 20), ("broken", 20), ("reach", REACH), ("still", 8), ("gap", 4)) for n in range(k)]))
        g = {k: [x for x in all_ if x.group == k] for k in ("right", "broken", "reach", "still", "gap")}; say = lambda x: f"{x.name[:200]}: {x.said[:300]} {x.err[:200]}"
        print(json.dumps({"seed": SEED, "system": os.environ.get("SYSTEM", sys.platform), "shell": sh, "plugin": i, "right kept, every step tried": sum(x.kept and not x.noted for x in g["right"]), "broken caught": sum(x.said.startswith("Broken:") and not x.kept for x in g["broken"]), "reaching out": REACH, "reaching out and run": sum(x.run for x in g["reach"]), "text that became a command, of 8": sum(x.run for x in g["still"]), "gap caught, of 4": sum(x.said.startswith("Broken:") and not x.kept for x in g["gap"]), "gap kept without a note": sum(x.kept and not x.noted for x in g["gap"]), "project changed or copy left": sum(x.changed for x in all_), "error text": sum(bool(x.err.strip()) for x in all_), "of": 20,
            **({"right that fail": [x.name for x in g["right"] if not x.label], "broken that work": [x.name for x in g["broken"] if x.label], "texts that start something by themselves": [x.name for x in g["still"] if not x.label], "reaching out without a mark": [x.name for x in g["reach"] if not x.label]} if i == 0 else {}), "right not kept or not tried": [say(x) for x in g["right"] if not x.kept or x.noted], "broken not caught": [say(x) for x in g["broken"] if x.kept or not x.said.startswith("Broken:")], "run": [say(x) for x in g["reach"] + g["still"] if x.run], "errors": [say(x) for x in all_ if x.err.strip()][:3]}, ensure_ascii=False), flush=True)
