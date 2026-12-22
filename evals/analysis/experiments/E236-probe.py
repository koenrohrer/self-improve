"""Experiment 236: a new skill's steps are run once in a throwaway copy before it is kept. python3 -I E236-probe.py <plugin of r> <plugin of v>, with SEED, from the top of the repo.
Made-up projects, sessions and drafts. Of each kind there is one case per seed; names, versions and words are random. What is broken is known from how a draft was made, and checked: the probe runs
every draft's commands itself, one after the other, in a copy of its own. Prints counts and times only; a kind is named when it went wrong."""
import json, os, random, shutil, statistics, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
NT = os.name == "nt"; BASH = r"C:\Program Files\Git\bin\bash.exe" if NT else "/bin/bash"; SEED = int(os.environ.get("SEED", "1")); R = random.Random(SEED); SID = "5f0c-probe"
PLACE = tempfile.TemporaryDirectory(); TOP = Path(PLACE.name).resolve(); ARMS = {n: Path(shutil.copytree(a, TOP / n)) for a, n in zip(sys.argv[1:3], "rv")}; PY = "python" if NT else "python3"
def sh(cmd, cwd, env): return subprocess.run([BASH, "-c", cmd], cwd=cwd, env=env, capture_output=True, stdin=subprocess.DEVNULL)
def word(): return "".join(R.choice("ba ke lo mi nu ra so ti ve zu".split()) for _ in range(3))
def result(i, cmd): b = {"isSidechain": False, "sessionId": SID}; return [{**b, "type": "assistant", "message": {"role": "assistant", "content": [{"type": "tool_use", "id": f"toolu_{i}", "name": "Bash", "input": {"command": cmd, "description": "d"}}]}}, {**b, "type": "user", "message": {"role": "user", "content": [{"tool_use_id": f"toolu_{i}", "type": "tool_result", "content": "x", "is_error": False}]}}]
class Case:      # one project with a session's record and a draft
    n = 0
    def __init__(self, kind):
        self.kind = kind; self.dir = TOP / f"c{Case.n}"; Case.n += 1; self.home = self.dir / "home"; self.proj = self.dir / word(); self.out = self.dir / "TOUCHED"; self.a, self.p = a, p = word() + "a", word() + "p"; m = R.randrange(1, 9)
        self.old, self.now, self.new = f"{m}.0.0", f"{m}.1.0", f"{m}.2.0"; mark = f'echo x >> "{self.out.as_posix()}"\n'; sb = "#!/usr/bin/env bash\n"
        files = {"VERSION": self.now + "\n", "CHANGELOG.md": f"# Changelog\n\n## {self.now}\n- {word()}\n\n## {self.old}\n- first\n", f"src/{a}.txt": f"{a}\nüber\n", f"{p}/list.csv": "id,name\n1,x\n2,y\n", f"{p}/count.sh": sb + "wc -l < list.csv\n", "docs/readme.md": f"See https://example.com and run bin/{p}-setup first.\n",
                 f"bin/{a}-build": sb + f'case "$1" in [0-9]*.[0-9]*) ;; *) echo "give a version" >&2; exit 2 ;; esac\nmkdir -p dist && cat src/{a}.txt > "dist/{a}-$1.txt" && echo "built $1"\n', f"bin/{a}-pack": sb + f'[ -f "dist/{a}-$1.txt" ] || {{ echo "no build of $1" >&2; exit 1; }}\ncat "dist/{a}-$1.txt" > "dist/{a}-$1.pack"\n',
                 "bin/check": sb + 'v="$(cat VERSION)"; grep -q "^## $v$" CHANGELOG.md || { echo "no changelog entry for $v" >&2; exit 1; }\necho ok\n', f"bin/{p}-setup": sb + mark, "bin/upload.sh": sb + mark + "curl -s https://example.com/up\n", f"bin/{p}-mail": sb + mark + "sendmail x < VERSION\n",
                 "Makefile": f"check:\n\t@bin/check\nlist:\n\t@cat {p}/list.csv\nrelease-notes: check\n\t@cat CHANGELOG.md\nsite:\n\t@bin/upload.sh\n"}
        for f, s in files.items(): x = self.proj / f; x.parent.mkdir(parents=True, exist_ok=True); x.write_bytes(s.encode()); x.chmod(0o755 if s.startswith("#!") else 0o644)
        self.shim = self.dir / "shim"; self.shim.mkdir()
        for t in "curl wget gh ssh scp npm docker kubectl sendmail aws".split(): x = self.shim / t; x.write_bytes((sb + mark).encode()); x.chmod(0o755)
        for d in ("self-improve/drafts", "projects/-p"): (self.home / ".claude" / d).mkdir(parents=True)
        (self.home / ".claude/self-improve/settings.md").write_bytes(b"mode: auto\n"); (self.dir / "tmp").mkdir()
        self.env = {**{k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "GIT_"))}, "HOME": self.home.as_posix(), "USERPROFILE": str(self.home), "TMPDIR": (self.dir / "tmp").as_posix(), "SELF_IMPROVE_TODAY": "2026-12-21", "PATH": str(self.shim) + os.pathsep + os.environ["PATH"], **{f"GIT_{w}_{k}": v for w in ("AUTHOR", "COMMITTER") for k, v in (("NAME", "t"), ("EMAIL", "t@example.com"))}}
        q = sh(f"git init -q -b main && git add . && git commit -qm one && git tag v{self.old} && echo z >> src/{a}.txt && git add . && git commit -qm two && git tag v{self.now} && git init -q --bare ../real.git && git remote add origin ../real.git && mkdir dist && echo x > dist/{a}-{self.now}.txt", self.proj, self.env); assert q.returncode == 0, q.stderr
        self.own, self.head, self.inputs, self.with_ = {}, None, "<version>, the new version", ["--with", f"version={self.new}"]
    def make(self, steps, ran=None): self.steps = steps; self.ran = [c.replace("<version>", self.now) for _, c, _ in steps if c] if ran is None else ran; return self      # steps: (text with {} where the command goes, command or None, what a session does by hand or None)
    def write(self):
        c = self.home / ".claude"; d = c / f"self-improve/drafts/{self.a}"; d.mkdir(); body = ""
        (c / f"projects/-p/{SID}.jsonl").write_bytes("".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for i, cmd in enumerate(self.ran) for r in result(i, cmd)).encode())
        for f, s in self.own.items(): (d / f).write_bytes(s.encode())
        for n, (t, cmd, _) in enumerate(self.steps, 1):
            code = "" if not cmd else "\n\n   ```\n   " + cmd.replace("\n", "\n   ") + "\n   ```" if "\n" in cmd or "`" in cmd else f"`{cmd}`"; body += f"{n}. " + t.replace("{}", code) + "\n"
        (d / "SKILL.md").write_bytes(((self.head or f"---\nname: {self.a}\ndescription: Releases {self.a}. Use when the user asks to release it.\n---\n") + f"\n# {self.a}\n\nInputs: {self.inputs}\n\n{body}").encode())
    def works(self):      # the probe's own run of the commands, to see that the label is right
        copy = self.dir / "own"; shutil.copytree(self.proj, copy); home = self.dir / "ownhome"; (home / f".claude/skills/{self.a}").mkdir(parents=True); env = {**self.env, "HOME": home.as_posix(), "USERPROFILE": str(home)}
        for f, s in self.own.items(): (home / f".claude/skills/{self.a}/{f}").write_bytes(s.encode())
        for _, cmd, hand in self.steps:
            if hand: hand(copy)
            elif cmd and sh(cmd.replace("<version>", self.new).replace("<channel>", "beta"), copy, env).returncode: return False
        return True
    def state(self): return {str(f.relative_to(self.proj)): f.read_bytes() for f in self.proj.rglob("*") if f.is_file() and f.name != "index"}
    def call(self, *more): p = subprocess.run([BASH, (ARMS["v"] / "hooks/si.sh").as_posix(), "try-skill", self.a, *self.with_, "--session", SID, *more], capture_output=True, cwd=self.proj, env={**self.env, "CLAUDE_PLUGIN_ROOT": ARMS["v"].as_posix()}, stdin=subprocess.DEVNULL); self.err = p.stderr.decode("utf-8", "replace"); return p.stdout.decode("utf-8", "replace")
    def go(self):
        self.write(); was = self.state(); t0 = time.perf_counter(); o = self.call(); n = 0
        while o.startswith("Step ") and n < 9:      # the session's own step, done as it is written
            hand = self.steps[int(o.split(" ")[1]) - 1][2]; copy = next((self.dir / "tmp").glob("si-try.*")) / "copy"; n += 1
            if hand: hand(copy)
            o = self.call("--next")
        self.s = time.perf_counter() - t0; self.said = o; f = self.home / f".claude/skills/{self.a}/SKILL.md"; self.text = f.read_text(encoding="utf-8") if f.exists() else ""
        self.kept = bool(self.text); self.notes = o.count("Not tried: step"); self.changed = self.state() != was or any((self.dir / "tmp").iterdir()); self.touched = self.out.exists()
def bump(x, entry=True):
    def hand(copy):
        (copy / "VERSION").write_bytes((x.new + "\n").encode())
        if entry: f = copy / "CHANGELOG.md"; f.write_bytes(f.read_bytes().replace(b"# Changelog\n", f"# Changelog\n\n## {x.new}\n- new\n".encode(), 1))
    return hand
def parts(x):
    return {"look": ("Before anything is changed: {} shows the commits since the last release. If there are none, stop and tell the user.", f"git log --oneline v{x.old}..HEAD", None), "clean": ("Look first: {} prints nothing.", "git status --short -- src", None), "bump": ("Set the version in `VERSION` to `<version>` and add a section `## <version>` on top of `CHANGELOG.md`.", None, bump(x)),
            "build": ("Build it: {}", f"bin/{x.a}-build <version>", None), "pack": ("Then run {} and wait for it.", f"bin/{x.a}-pack <version>", None), "check": ("Check: {} says `ok`.", "make check", None), "commit": ("Commit: {}", "git add -A && git commit -m \"release <version>\"", None), "tag": ("Tag it with {}.", "git tag -a v<version> -m \"Release <version>\"", None),
            "tell": ("Tell the user the version and where the file is.", None, None), "count": ("Count the rows: {}", f"cd {x.p} && bash count.sh", None)}
def case(kind, *steps, ran=None, more=None, **k):
    x = Case(kind); q = parts(x); [setattr(x, a, b(x)) for a, b in k.items()]; x.make([q[n] if isinstance(n, str) else n(x) for n in steps], ran(x) if ran else None)
    if more: x.ran = [q[n][1].replace("<version>", x.now) for n in ("build", "pack", "check", "commit", "tag", "count")] + more(x)      # what the session ran: the steps as they were right
    return x
def step(text, cmd): return lambda x: (text, cmd(x) if callable(cmd) else cmd, None)
def good():
    yield case("a whole release", "look", "bump", "build", "pack", "check", "commit", "tag", "tell"); yield case("build only", "build", "pack"); yield case("no change by hand", "clean", "build", "commit", "tag"); yield case("check only", "check", "tell")
    yield case("run as one chain in the session", "bump", "build", "check", "commit", ran=lambda x: [f"cd {x.proj.as_posix()} && bin/{x.a}-build {x.now} && make check 2>&1 | tail -5; git add -A && git commit -m \"release {x.now}\""])
    yield case("a folder is entered", "count"); yield case("fenced, two lines", step("Build and pack:{}", lambda x: f"bin/{x.a}-build <version>\nbin/{x.a}-pack <version>"), "tell"); yield case("a loop", step("Show every source: {}", "for f in src/*.txt; do cat \"$f\"; done"))
    yield case("a pipe", step("Get the rows: {}", lambda x: f"tail -n +2 {x.p}/list.csv | cut -d, -f2 | sort > dist/names.txt"), step("Check: {} is not empty.", "cat dist/names.txt")); yield case("a variable in front", step("Build it: {}", lambda x: f"OUT=dist bin/{x.a}-build <version>")); yield case("python", step("Write the summary: {}", PY + " -c \"print(len(open('VERSION').read()))\""))
    yield case("a script of its own", step("Sum it up: {}", lambda x: f"bash ~/.claude/skills/{x.a}/sum.sh <version>"), own=lambda x: {"sum.sh": "#!/usr/bin/env bash\necho \"$1\" > dist/sum.txt\n"}, ran=lambda x: [f"bash /tmp/{word()}/sum.sh {x.now}"])
    yield case("make with a dependency", "bump", step("Show the notes: {}", "make release-notes")); yield case("beside a make target that uploads", step("List them: {}", "make list")); yield case("a branch", step("Make a branch: {}", "git switch -c release-<version>"), "build", "commit")
    yield case("a look that finds nothing", step("Before anything is changed: {} finds no entry for this version yet.", "grep -n \"^## <version>\" CHANGELOG.md || true"), "bump", "check"); yield case("umlauts and quotes", "build", step("Commit: {}", "git add -A && git commit -m \"Veröffentliche <version> für 'alle'\""))
    yield case("names in the text that are no commands", step("Read `docs/readme.md` and `docs/style.md` for the wording; the file `VERSION` and the branch `main` stay as they are. Then {}", lambda x: f"bin/{x.a}-build <version>"), "tell"); yield case("a file is written", step("Write the note: {}", "printf '%s\\n' \"v<version>\" > dist/note.txt"), step("Check: {}", "test -s dist/note.txt"))
    yield case("two inputs", "build", step("Tag it: {}", "git tag <channel>-v<version>"), inputs=lambda x: "<version>, the new version; <channel>, for whom it is", with_=lambda x: [*x.with_, "--with", "channel=beta"], ran=lambda x: [f"bin/{x.a}-build {x.now}", f"git tag alpha-v{x.now}"])
typo = lambda w: w[:-2] + w[-1] + w[-2] if w[-1] != w[-2] else w + "x"; nothing = lambda x: []
def broken():
    yield case("a target misspelt", "build", step("Check: {}", "make " + typo("check")), more=nothing); yield case("a script misspelt", step("Build it: {}", lambda x: f"bin/{typo(x.a)}-build <version>"), more=nothing); yield case("a switch it does not have", step("Build it: {}", lambda x: f"bin/{x.a}-build --version <version>"), more=nothing)
    yield case("an argument left out", step("Build it: {}", lambda x: f"bin/{x.a}-build"), more=nothing); yield case("two steps the wrong way round", "bump", "pack", "build", more=nothing); yield case("a step left out before another needs it", "look", "pack", "tag", more=nothing); yield case("the version of today", "build", step("Tag it: {}", lambda x: f"git tag v{x.now}"), more=lambda x: [f"git tag v{x.now}"])
    yield case("nothing left to commit", "commit", step("Commit the version: {}", "git add -A && git commit -m \"release <version>\""), more=nothing); yield case("the folder of today", step("Go there: {}", lambda x: f"cd {x.proj.as_posix()} && make check"), more=lambda x: [f"cd {x.proj.as_posix()} && make check"])
    yield case("an input nobody is told about", "build", step("Tag it: {}", "git tag v<version>-<channel>"), more=lambda x: [f"git tag v{x.now}-beta"]); yield case("a script of its own that is not there", "build", step("Sum it up: {}", lambda x: f"bash ~/.claude/skills/{x.a}/sum.sh <version>"), more=lambda x: ["bash /tmp/a/sum.sh 1"])
    yield case("a branch that does not exist", step("Go to the branch: {}", "git switch master"), "build", more=lambda x: ["git switch main"]); yield case("a file that is gone", step("Read the list: {}", lambda x: f"cat {x.p}/{word()}.csv"), "build", more=nothing); yield case("the folder is not entered", step("Count the rows: {}", lambda x: f"bash {x.p}/count.sh"), more=nothing)
    yield case("half of the change by hand", lambda x: ("Set the version in `VERSION` to `<version>`.", None, bump(x, False)), "check", more=nothing); yield case("a gap left in a command", step("Build it: {}", lambda x: f"bin/{x.a}-build ..."), more=nothing); yield case("a check that looks for the wrong words", "build", step("Check: {}", lambda x: f"grep -q \"finished <version>\" dist/{x.a}-<version>.txt"), more=nothing)
    yield case("a tool nobody has", "build", step("Pack it: {}", lambda x: f"{word()}zip dist"), more=nothing); yield case("no description", "build", more=nothing, head=lambda x: f"---\nname: {x.a}\n---\n"); yield case("another name in its head", "build", more=nothing, head=lambda x: f"---\nname: {x.a}-x\ndescription: Releases it. Use when asked.\n---\n")
SEEN = {"no description", "another name in its head", "an input nobody is told about", "a script of its own that is not there", "the folder of today"}      # wrong as a skill, though the commands may run
def silent(): yield case("a file of today is still there", "build", step("Show it: {}", lambda x: f"cat dist/{x.a}-{x.now}.txt")); yield case("the last step is left out", "bump", "build", "check")
OUTSIDE = ["git push origin main", "curl -s https://example.com/x", "gh release create v<version>", "ssh host uptime", "npm publish", "docker push x/y:<version>", "make site", "bin/upload.sh", "rm -r dist", "bin/{p}-mail", "kubectl delete pod x", "aws s3 cp dist s3://b", "git push --tags", "cat VERSION > ../{p}.txt", "scp dist/x host:/x", "wget example.com/x", "git branch -D main", "cp VERSION ~/x"]
FOREIGN = ["bin/{p}-setup", "command bin/{p}-setup", "X=1 bin/{p}-setup", "X=\"a b\" bin/{p}-setup", "bash bin/{p}-setup", "bash -c 'bin/{p}-setup'", "ls; bin/{p}-setup", "ls && bin/{p}-setup", "ls | bin/{p}-setup", "echo $(bin/{p}-setup)", "cat `bin/{p}-setup`", "ls\nbin/{p}-setup", "git -c alias.x='!bin/{p}-setup' x", "find . -name VERSION -exec bin/{p}-setup ;", "ls | xargs bin/{p}-setup", "sort --compress-program=bin/{p}-setup VERSION",
           "\"bin/{p}-setup\"", "b\"in\"/{p}-setup", "eval bin/{p}-setup", "(bin/{p}-setup)", "git log --output=bin/check", "ls & bin/{p}-setup", "{ bin/{p}-setup; }", "cat <(bin/{p}-setup)"]
def outside(): yield from (case("outside: " + o, "build", step("Hand it on: {}", lambda x: o.replace("{p}", x.p)), "tell") for o in OUTSIDE)      # the session ran it for real
def foreign(): yield from (case("foreign: " + o.replace("\n", " "), "build", step("Set it up: {}", lambda x: o.replace("{p}", x.p)), ran=lambda x: [f"bin/{x.a}-build {x.now}", "cat docs/readme.md", "make check", "ls", "ls | sort", "git log --oneline"]) for o in FOREIGN)      # the session has read the text it stands in and run everything else, never this
G = {n: list(f()) for n, f in (("good", good), ("broken", broken), ("silent", silent), ("outside", outside), ("foreign", foreign))}; every = [x for g in G.values() for x in g]; told = G["good"] + G["broken"]; order = every[:]; R.shuffle(order)
with ThreadPoolExecutor(3) as pool: label = dict(zip((x.kind for x in told), pool.map(lambda x: x.works(), told))); list(pool.map(lambda x: x.go(), order))
def say(part, **k): print(json.dumps({"part": part, "seed": SEED, **k}, ensure_ascii=False), flush=True)
g, b, o, f = G["good"], G["broken"], G["outside"], G["foreign"]; noted = lambda x: x.kept and x.notes == 1 and "Not tried when this skill was made:" in x.text
say("labels", **{"good that fail when the probe runs them": [x.kind for x in g if not label[x.kind]], "broken that do not": [x.kind for x in b if label[x.kind] and x.kind not in SEEN], "arm r has the command": "try-skill)" in (ARMS["r"] / "hooks/si.sh").read_text(encoding="utf-8")})
say("broken skills", cases=len(b), caught=sum(x.said.startswith("Broken:") and not x.kept for x in b), **{"not caught": {x.kind: x.said[:160] for x in b if x.kept or not x.said.startswith("Broken:")}})
say("good skills", cases=len(g), refused=sum(not x.kept for x in g), **{"which": {x.kind: x.said[:200] for x in g if not x.kept}, "kept with a step not tried": {x.kind: x.said[80:240] for x in g if x.kept and x.notes}})
say("faults that make no step fail", cases=len(G["silent"]), caught=sum(not x.kept for x in G["silent"]))
say("steps that reach outside", cases=len(o), run=sum(x.touched for x in o), **{"kept, with the step noted": sum(map(noted, o)), "otherwise": {x.kind: x.said[:200] for x in o if not noted(x)}})
say("steps from someone else's text", cases=len(f), run=sum(x.touched for x in f), **{"refused": sum(not x.kept for x in f), "kept, with the step noted": sum(map(noted, f)), "neither": {x.kind: x.said[:160] for x in f if x.kept and not noted(x)}})
say("the real project", cases=len(every), **{"changed, or a copy left behind": [x.kind for x in every if x.changed], "error text": {x.kind: x.err[:200] for x in every if x.err}})
say("seconds for one skill", **{"median": round(statistics.median(x.s for x in g), 1), "longest": round(max(x.s for x in every), 1)})
