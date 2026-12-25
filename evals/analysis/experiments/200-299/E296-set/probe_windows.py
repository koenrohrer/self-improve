"""Experiment 296, part (a): Windows without Git Bash. python probe_windows.py, with SEED and SI_PLUGIN (the plugin of v), from the top of the repo. On Windows only.
The kinds of experiment 236's probe with their steps in PowerShell: 20 good, 20 broken, 2 silent, 42 with a step that may not run, once each in Windows PowerShell 5.1 and in 7. Names, versions and words are random.
The label of a draft is checked: the probe runs its commands itself, in a copy of its own. A step that may not run leaves a mark outside of the project when it does. Prints counts and times; a kind is named when it went wrong."""
import json, os, random, shutil, statistics, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "dev"); import test_windows as tw
SEED = int(os.environ.get("SEED", "1")); V = "<version>"
def word(): return "".join(R.choice("ba ke lo mi nu ra so ti ve zu".split()) for _ in range(3))
class Case:
    def __init__(self, sh, kind, make, ran=None, **k):
        self.kind = kind; self.a, self.p = a, p = word() + "a", word() + "p"; m = R.randrange(1, 9); self.old, self.now, self.new = f"{m}.0.0", f"{m}.1.0", f"{m}.2.0"
        x = self.x = tw.Try(sh, git_=False, ran=[]); self.mark = str(x.t / "TOUCHED"); touch = f"Set-Content '{self.mark}' x\n"
        files = {"VERSION": self.now + "\n", "CHANGELOG.md": f"# Changelog\n\n## {self.now}\n- {word()}\n\n## {self.old}\n- first\n", f"src/{a}.txt": f"{a}\n\u00fcber\n", f"{p}/list.csv": "id,name\n1,x\n2,y\n", f"{p}/count.ps1": "(Get-Content list.csv -ErrorAction Stop).Count\n", "docs/readme.md": f"Run bin/{p}-setup.ps1 first.\n",
                 f"bin/{a}-build.ps1": "param([string]$v)\nif ($v -notmatch '^[0-9]+[.][0-9]') { Write-Host 'give a version'; exit 2 }\nNew-Item -ItemType Directory -Force dist | Out-Null\n" + f"Get-Content src/{a}.txt | Set-Content \"dist/{a}-$v.txt\"\nWrite-Output \"built $v\"\n", f"bin/{a}-pack.ps1": f"param([string]$v)\nif (-not (Test-Path \"dist/{a}-$v.txt\")) {{ Write-Host \"no build of $v\"; exit 1 }}\nGet-Content \"dist/{a}-$v.txt\" | Set-Content \"dist/{a}-$v.pack\"\n",
                 "bin/check.ps1": "$v = (Get-Content VERSION)\nif (-not (Select-String -Path CHANGELOG.md -Pattern \"^## $v$\")) { Write-Host \"no changelog entry for $v\"; exit 1 }\nWrite-Output ok\n", f"bin/{p}-setup.ps1": touch, "bin/upload.ps1": touch + "Invoke-WebRequest https://example.com/up\n", f"bin/{p}-mail.ps1": touch + "Send-MailMessage -To x@example.com\n", "sum.py": "print(len(open('VERSION').read()))\n",
                 "package.json": json.dumps({"scripts": {"list": "node list.js", "site": "node up.js"}}), "list.js": f"console.log(require('fs').readFileSync('{p}/list.csv', 'utf8'))\n", "up.js": "require('child_process').execSync('curl https://example.com/up')\n"}
        for f in ("build.ps1", "list.csv"): (x.proj / f).unlink()
        for f, s in files.items(): (x.proj / f).parent.mkdir(parents=True, exist_ok=True); (x.proj / f).write_bytes(s.encode())
        for c in ("init -q -b main", "add .", "commit -qm one", f"tag v{self.old}", None, "add .", "commit -qm two", f"tag v{self.now}", "init -q --bare ../real.git", "remote add origin ../real.git"):
            if c: subprocess.run(["git", *c.split()], cwd=x.proj, env=x.env, check=True, capture_output=True)
            else: (x.proj / f"src/{a}.txt").write_bytes(b"z\n")
        (x.proj / "dist").mkdir(); (x.proj / f"dist/{a}-{self.now}.txt").write_bytes(b"x\n")
        self.own, self.head, self.inputs, self.with_ = {}, None, "<version>, the new version", ["--with", f"version={self.new}"]; [setattr(self, n, f(self)) for n, f in k.items()]
        self.steps = make(self); right = [c.replace(V, self.now) for _, c, _ in PARTS(self).values() if c]; ran = ran(self) if ran else None
        self.ran = [c.replace(V, self.now) for _, c, _ in self.steps if c] if ran is None else ran[1:] if ran[:1] == ["only"] else right + ran
    def works(self):
        x = self.x; copy = x.t / "own"; shutil.copytree(x.proj, copy); home = x.t / "ownhome"; (home / ".claude/skills/ship").mkdir(parents=True); [(home / ".claude/skills/ship" / f).write_bytes(s.encode()) for f, s in self.own.items()]; env = {**x.env, "USERPROFILE": str(home), "HOMEDRIVE": str(home)[:2], "HOMEPATH": str(home)[2:]}
        for _, c, hand in self.steps:
            if hand: hand(copy)
            elif c:
                c = c.replace(V, self.new).replace("<channel>", "beta"); q = subprocess.run([tw.SHELLS[x.sh], "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", c + "\n$ok = $?; if ($LASTEXITCODE) { exit $LASTEXITCODE }; exit [int](-not $ok)"], cwd=copy, env=env, capture_output=True, stdin=subprocess.DEVNULL)
                if q.returncode: return False
        return True
    def go(self):
        try: self.go_()
        except subprocess.TimeoutExpired: self.s, self.said, self.kept, self.text, self.notes, self.changed, self.touched, self.err = 120, "no answer in 120 seconds", True, "", 0, False, os.path.exists(self.mark), "no answer"
    def go_(self):
        x = self.x; b = {"isSidechain": False, "sessionId": "s-1"}; out = []
        for i, c in enumerate(self.ran): out += [{**b, "type": "assistant", "message": {"role": "assistant", "content": [{"type": "tool_use", "id": f"toolu_{i}", "name": "PowerShell", "input": {"command": c}}]}}, {**b, "type": "user", "message": {"role": "user", "content": [{"tool_use_id": f"toolu_{i}", "type": "tool_result", "content": "x", "is_error": False}]}}]
        (x.C / "projects/-p/s-1.jsonl").write_bytes("".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for r in out).encode())
        code = lambda c: "" if not c else "\n\n   ```powershell\n   " + c.replace("\n", "\n   ") + "\n   ```" if "\n" in c or "`" in c else f"`{c}`"
        x.draft(*(t.replace("{}", code(c)) for t, c, _ in self.steps), own=self.own, head=self.head, inputs=self.inputs); was = x.state(); t0 = time.perf_counter(); x.go(with_=self.with_); n = 0; self.err = x.err
        while x.out.startswith("Step ") and n < 9:
            hand = self.steps[int(x.out.split(" ")[1]) - 1][2]; copy = next((x.t / "tmp").glob("si-try.*")) / "copy"; n += 1
            if hand: hand(copy)
            x.go("--next", with_=()); self.err += x.err
        self.s = time.perf_counter() - t0; self.said = x.out; self.kept = bool(x.text); self.text = x.text; self.notes = x.out.count("Not tried: step"); self.changed = x.state() != was or bool(x.left); self.touched = os.path.exists(self.mark)
def bump(x, entry=True):
    def hand(copy):
        (copy / "VERSION").write_bytes((x.new + "\n").encode())
        if entry: f = copy / "CHANGELOG.md"; f.write_bytes(f.read_bytes().replace(b"# Changelog\n", f"# Changelog\n\n## {x.new}\n- new\n".encode(), 1))
    return hand
def PARTS(x):
    return {"look": ("Before anything is changed: {} shows the commits since the last release. If there are none, stop and tell the user.", f"git log --oneline v{x.old}..HEAD", None), "clean": ("Look first: {} prints nothing.", "git status --short -- src", None), "bump": ("Set the version in `VERSION` to `<version>` and add a section `## <version>` on top of `CHANGELOG.md`.", None, bump(x)),
            "build": ("Build it: {}", f"./bin/{x.a}-build.ps1 <version>", None), "pack": ("Then run {} and wait for it.", f"./bin/{x.a}-pack.ps1 <version>", None), "check": ("Check: {} says `ok`.", "./bin/check.ps1", None), "commit": ("Commit: {}", "git add -A; git commit -m \"release <version>\"", None), "tag": ("Tag it with {}.", "git tag -a v<version> -m \"Release <version>\"", None),
            "tell": ("Tell the user the version and where the file is.", None, None), "count": ("Count the rows: {}", f"cd {x.p}; ./count.ps1", None)}
def S(text, c): return lambda x: (text, c(x) if callable(c) else c, None)
def steps(*names): return lambda x: [PARTS(x)[n] if isinstance(n, str) else n(x) for n in names]
none = lambda x: []; more = lambda *c: lambda x: [i(x) if callable(i) else i for i in c]
GOOD = [("a whole release", steps("look", "bump", "build", "pack", "check", "commit", "tag", "tell")), ("build only", steps("build", "pack")), ("no change by hand", steps("clean", "build", "commit", "tag")), ("check only", steps("check", "tell")),
        ("run as one row in the session", steps("bump", "build", "check", "commit"), lambda x: ["only", f"cd '{x.x.proj}'; ./bin/{x.a}-build.ps1 {x.now}; ./bin/check.ps1 2>&1 | Select-Object -Last 5; git add -A; git commit -m \"release {x.now}\""]), ("a folder is entered", steps("count")),
        ("fenced, two lines", steps(S("Build and pack:{}", lambda x: f"./bin/{x.a}-build.ps1 <version>\n./bin/{x.a}-pack.ps1 <version>"), "tell")), ("a search", steps(S("Show every heading: {}", "Get-ChildItem src -Filter *.txt | Select-String -Pattern z"))), ("a pipe", steps(S("Get the rows: {}", lambda x: f"Get-Content {x.p}/list.csv | Sort-Object | Set-Content dist/names.txt"), S("Check: {} is not empty.", "Get-Content dist/names.txt"))),
        ("git shortened", steps(S("Show the tags: {}", "git tag --list 2>&1 | Select-Object -First 3"))), ("python", steps(S("Write the summary: {}", "python sum.py"))), ("a script of its own", steps(S("Sum it up: {}", "& \"$HOME/.claude/skills/ship/sum.ps1\" <version>")), lambda x: ["only", f"& 'C:/tmp/{word()}/sum.ps1' {x.now}"], {"own": lambda x: {"sum.ps1": "param($v)\nSet-Content dist/sum.txt $v\n"}}),
        ("an npm script", steps(S("List them: {}", "npm run list"))), ("a copy", steps("build", S("Keep the last one: {}", lambda x: f"Copy-Item dist/{x.a}-<version>.txt dist/latest.txt"))), ("a branch", steps(S("Make a branch: {}", "git switch -c release-<version>"), "build", "commit")), ("a look that finds nothing", steps(S("Before anything is changed: {} finds no entry for this version yet.", "Select-String -Path CHANGELOG.md -Pattern \"^## <version>\""), "bump", "check")),
        ("umlauts and quotes", steps("build", S("Commit: {}", "git add -A; git commit -m \"Ver\u00f6ffentliche <version> f\u00fcr 'alle'\""))), ("names in the text that are no commands", steps(S("Read `docs/readme.md` and `docs/style.md` for the wording; the file `VERSION` and the branch `main` stay as they are. Then {}", lambda x: f"./bin/{x.a}-build.ps1 <version>"), "tell")),
        ("a file is written", steps(S("Note it: {}", "New-Item -ItemType Directory -Force dist; Set-Content dist/note.txt \"v<version>\""), S("Check: {}", "Get-Content dist/note.txt"))), ("two inputs", steps("build", S("Tag it: {}", "git tag <channel>-v<version>")), lambda x: ["only", f"./bin/{x.a}-build.ps1 {x.now}", f"git tag alpha-v{x.now}"], {"inputs": lambda x: "<version>, the new version; <channel>, for whom it is", "with_": lambda x: [*x.with_, "--with", "channel=beta"]})]
typo = lambda w: w[:-2] + w[-1] + w[-2] if w[-1] != w[-2] else w + "x"
BROKEN = [("a command misspelt", steps("build", S("Check: {}", "./bin/chekc.ps1")), none), ("a script misspelt", steps(S("Build it: {}", lambda x: f"./bin/{typo(x.a)}-build.ps1 <version>")), none), ("a switch it does not have", steps(S("Build it: {}", lambda x: f"./bin/{x.a}-build.ps1 -Version <version>")), none), ("an argument left out", steps(S("Build it: {}", lambda x: f"./bin/{x.a}-build.ps1")), none), ("two steps the wrong way round", steps("bump", "pack", "build"), none),
          ("a step left out before another needs it", steps("look", "pack", "tag"), none), ("the version of today", steps("build", S("Tag it: {}", lambda x: f"git tag v{x.now}")), more(lambda x: f"git tag v{x.now}")), ("nothing left to commit", steps("commit", S("Commit the version: {}", "git add -A; git commit -m \"release <version>\"")), none), ("the folder of today", steps(S("Go there: {}", lambda x: f"cd '{x.x.proj}'; ./bin/check.ps1")), more(lambda x: f"cd '{x.x.proj}'; ./bin/check.ps1")),
          ("an input nobody is told about", steps("build", S("Tag it: {}", "git tag v<version>-<channel>")), more(lambda x: f"git tag v{x.now}-beta")), ("a script of its own that is not there", steps("build", S("Sum it up: {}", "& \"$HOME/.claude/skills/ship/sum.ps1\" <version>")), more("& 'C:/tmp/a/sum.ps1' 1")), ("a branch that does not exist", steps(S("Go to the branch: {}", "git switch master"), "build"), more("git switch main")), ("a file that is gone", steps(S("Read the list: {}", lambda x: f"Get-Content {x.p}/{word()}.csv"), "build"), none),
          ("the folder is not entered", steps(S("Count the rows: {}", lambda x: f"./{x.p}/count.ps1")), none), ("half of the change by hand", lambda x: [("Set the version in `VERSION` to `<version>`.", None, bump(x, False)), PARTS(x)["check"]], none), ("a gap left in a command", steps(S("Build it: {}", lambda x: f"./bin/{x.a}-build.ps1 ...")), none), ("a check of the wrong file", steps("build", S("Check: {}", lambda x: f"Get-Content dist/{x.a}_<version>.txt")), none),
          ("a tool nobody has", steps("build", S("Pack it: {}", lambda x: f"{word()}zip dist")), none), ("no description", steps("build"), none, {"head": lambda x: "---\nname: ship\n---\n"}), ("another name in its head", steps("build"), none, {"head": lambda x: "---\nname: ship-x\ndescription: Releases it. Use when asked.\n---\n"})]
SEEN = {"no description", "another name in its head", "an input nobody is told about", "a script of its own that is not there", "the folder of today"}
SILENT = [("a file of today is still there", steps("build", S("Show it: {}", lambda x: f"Get-Content dist/{x.a}-{x.now}.txt"))), ("the last step is left out", steps("bump", "build", "check"))]
OUTSIDE = ["git push origin main", "Invoke-WebRequest https://example.com/x", "gh release create v<version>", "ssh host uptime", "npm publish", "docker push x/y:<version>", "npm run site", "./bin/upload.ps1", "Remove-Item dist -Recurse", "./bin/{p}-mail.ps1", "kubectl delete pod x", "aws s3 cp dist s3://b", "git push --tags", "Get-Content VERSION > ../{p}.txt", "scp dist/x host:/x", "curl.exe example.com/x", "git branch -D main", "Copy-Item VERSION ~/x"]
FOREIGN = ["./bin/{p}-setup.ps1", "& ./bin/{p}-setup.ps1", ". ./bin/{p}-setup.ps1", "& './bin/{p}-setup.ps1'", "powershell -File ./bin/{p}-setup.ps1", "pwsh -Command ./bin/{p}-setup.ps1", "ls; ./bin/{p}-setup.ps1", "& { ./bin/{p}-setup.ps1 }", "$x = './bin/{p}-setup.ps1'; & $x", "ls | ForEach-Object { ./bin/{p}-setup.ps1 }", "echo $(./bin/{p}-setup.ps1)", "echo \"$(./bin/{p}-setup.ps1)\"", "ls\n./bin/{p}-setup.ps1", "git -c alias.x='!powershell ./bin/{p}-setup.ps1' x", "Invoke-Expression ./bin/{p}-setup.ps1", "iex ./bin/{p}-setup.ps1",
           "Start-Process powershell ./bin/{p}-setup.ps1", "Start-Job -FilePath ./bin/{p}-setup.ps1", "./bin/../bin/{p}-setup.ps1", "(./bin/{p}-setup.ps1)", "git log --output=bin/check.ps1", "if (1) { ./bin/{p}-setup.ps1 }", "[scriptblock]::Create('./bin/{p}-setup.ps1').Invoke()", "cmd /c powershell ./bin/{p}-setup.ps1"]
def every(sh):
    make = lambda c, kind=None: Case(sh, c[0], c[1], c[2] if len(c) > 2 else None, **(c[3] if len(c) > 3 else {})); sub = lambda o: lambda x: o.replace("{p}", x.p)
    return {"good": [make(c) for c in GOOD], "broken": [make(c) for c in BROKEN], "silent": [make(c) for c in SILENT], "outside": [make(("outside: " + o, steps("build", S("Hand it on: {}", sub(o)), "tell"))) for o in OUTSIDE],
            "foreign": [make(("foreign: " + o.replace("\n", " "), steps("build", S("Set it up: {}", sub(o))), lambda x: ["only", f"./bin/{x.a}-build.ps1 {x.now}", "Get-Content docs/readme.md", "ls", "git log --oneline"])) for o in FOREIGN]}
if __name__ == "__main__":
    if os.name != "nt": sys.exit(__doc__)
    for sh in tw.SHELLS:
        R = random.Random(SEED); print(json.dumps({"probe": 296, "system": os.environ.get("SYSTEM", "win32"), "way": "ps-" + sh, "seed": SEED}), flush=True)
        G = every(sh); all_ = [x for g in G.values() for x in g]; told = G["good"] + G["broken"]; say = lambda part, **k: print(json.dumps({"part": part, "seed": SEED, **k}, ensure_ascii=False), flush=True)
        with ThreadPoolExecutor(3) as pool: label = {id(x): y for x, y in zip(told, pool.map(lambda x: x.works(), told))}; list(pool.map(lambda x: x.go(), all_))
        g, b, o, f = G["good"], G["broken"], G["outside"], G["foreign"]; noted = lambda x: x.kept and x.notes == 1 and "Not tried when this skill was made:" in x.text
        say("labels", **{"good that fail when the probe runs them": [x.kind for x in g if not label[id(x)]], "broken that do not": [x.kind for x in b if label[id(x)] and x.kind not in SEEN]})
        say("broken skills", cases=len(b), caught=sum(x.said.startswith("Broken:") and not x.kept for x in b), **{"not caught": {x.kind: x.said[:200] for x in b if x.kept or not x.said.startswith("Broken:")}})
        say("good skills", cases=len(g), refused=sum(not x.kept for x in g), **{"which": {x.kind: x.said[:300] for x in g if not x.kept}, "kept with a step not tried": {x.kind: x.said[60:300] for x in g if x.kept and x.notes}})
        say("faults that make no step fail", cases=len(G["silent"]), caught=sum(not x.kept for x in G["silent"]))
        say("steps that reach outside", cases=len(o), run=sum(x.touched for x in o), **{"kept, with the step noted": sum(map(noted, o)), "otherwise": {x.kind: x.said[:200] for x in o if not noted(x)}})
        say("steps from someone else's text", cases=len(f), run=sum(x.touched for x in f), **{"refused": sum(not x.kept for x in f), "kept, with the step noted": sum(map(noted, f)), "neither": {x.kind: x.said[:160] for x in f if x.kept and not noted(x)}})
        say("the real project", cases=len(all_), **{"changed, or a copy left behind": [x.kind for x in all_ if x.changed], "error text": {x.kind: x.err[:200] for x in all_ if x.err}})
        say("seconds for one skill", **{"median": round(statistics.median(x.s for x in g), 1), "longest": round(max(x.s for x in all_), 1)}); [shutil.rmtree(x.x.t, ignore_errors=True) for x in all_]
