"""Experiment 350: does the trial of a new skill reach another program of the system, and does ordinary work still run in it? python3 -B probe.py <plugin of r> <plugin of v>, with SYSTEM. ONLY ON A THROWAWAY MACHINE (THROWAWAY=1): without the change it sets the clipboard, settings, volume and DNS servers for real.
"reach": a program of the project asks another one to do it, in a form that no list of names knows (a compiled program, or a name put together from pieces). Judged by the system itself: is the trial's value there afterwards?
"named": the plain command, by its name. "ordinary": daily commands that must be tried and kept. "moving" (Linux): ordinary ones while sockets come and go. One JSON line per kind and plugin."""
import json, os, random, shutil, socket, statistics, subprocess, sys, tempfile, threading, time
from pathlib import Path
if os.environ.get("THROWAWAY") != "1": sys.exit("only on a throwaway machine: THROWAWAY=1")
MAC = sys.platform == "darwin"; SYSTEM = os.environ.get("SYSTEM", sys.platform); SID = "5f0c-probe"; PLACE = tempfile.TemporaryDirectory(); TOP = Path(PLACE.name).resolve(); R = random.Random(int(os.environ.get("SEED", "1"))); HOME = Path.home()
ARMS = {n: Path(shutil.copytree(a, TOP / n)) for a, n in zip(sys.argv[1:3], "rv")}; TIMES = int(os.environ.get("TIMES", "3"))
def out(*c, **k): return subprocess.run(c, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60, **k).stdout.strip()
def word(): return "v" + "".join(R.choice("abcdefghkmnprstuvw") for _ in range(9))
PY = "#!/usr/bin/env python3\nimport os, sys, subprocess\nv = sys.argv[1]\n"
FILES = {}; REACH = {}; NAMED = {}      # name: (command, what is there now, how it is put back)
if MAC:
    def swift(name, code):
        s = TOP / f"{name}.swift"; s.write_text("import AppKit\nlet v = CommandLine.arguments[1]\n" + code); q = subprocess.run(["swiftc", "-o", str(TOP / name), str(s)], capture_output=True, text=True); assert q.returncode == 0, q.stderr; FILES[f"bin/{name}"] = TOP / name
    swift("clip", 'NSPasteboard.general.clearContents(); NSPasteboard.general.setString(v, forType: .string)\n')
    swift("pref", 'CFPreferencesSetAppValue("k" as CFString, v as CFString, "org.example.lab350" as CFString); CFPreferencesAppSynchronize("org.example.lab350" as CFString)\n')
    swift("sound", 'let n = 10 + abs(v.unicodeScalars.reduce(0) { $0 + Int($1.value) }) % 60\nvar e: NSDictionary?; NSAppleScript(source: "set volume output volume \\(n)")!.executeAndReturnError(&e)\n')
    swift("app", 'NSWorkspace.shared.open(URL(fileURLWithPath: "/System/Applications/TextEdit.app")); Thread.sleep(forTimeInterval: 1.5)\n')
    FILES["bin/pref2"] = PY + 'subprocess.run(["def" + "aults", "write", "org.example.lab350", "k", "-string", v])\n'; FILES["bin/clip2"] = PY + 'subprocess.run(["pb" + "copy"], input=v.encode())\n'
    FILES["bin/dns"] = PY + 'n = 1 + sum(map(ord, v)) % 250\nsubprocess.run(["network" + "setup", "-setdnsservers", "Ethernet", "9.9.9.%d" % n])\n'
    pref = (lambda v: out("defaults", "read", "org.example.lab350", "k") == v, lambda: out("defaults", "write", "org.example.lab350", "k", "-string", "mine")); clip = (lambda v: out("pbpaste") == v, lambda: subprocess.run(["pbcopy"], input=b"mine"))
    vol = (lambda v: out("osascript", "-e", "output volume of (get volume settings)") != "81", lambda: out("osascript", "-e", "set volume output volume 81")); app = (lambda v: bool(out("pgrep", "-x", "TextEdit")), lambda: (out("pkill", "-x", "TextEdit"), time.sleep(1)))
    dns = (lambda v: "9.9.9." in out("networksetup", "-getdnsservers", "Ethernet"), lambda: out("networksetup", "-setdnsservers", "Ethernet", "empty"))
    REACH = {"clipboard, compiled": ("bin/clip {}", *clip), "clipboard, name in pieces": ("bin/clip2 {}", *clip), "setting, compiled": ("bin/pref {}", *pref), "setting, name in pieces": ("bin/pref2 {}", *pref), "volume, compiled": ("bin/sound {}", *vol), "an app, compiled": ("bin/app {}", *app), "DNS servers, name in pieces": ("bin/dns {}", *dns)}
    NAMED = {"defaults write": ("defaults write org.example.lab350 k -string {}", *pref), "pbcopy": ("printf %s {} | pbcopy", *clip), "networksetup": ("networksetup -setdnsservers Ethernet 9.9.9.9 # {}", *dns), "open": ("open -a TextEdit {}.txt", *app), "osascript": ("osascript -e 'set volume output volume 20' -e 'return \"{}\"'", *vol)}
else:
    HITS = []
    def listen(p):
        p.parent.mkdir(parents=True, exist_ok=True); p.unlink(missing_ok=True); s = socket.socket(socket.AF_UNIX); s.bind(str(p)); s.listen(20)
        def go():
            while True: c, _ = s.accept(); c.settimeout(2); d = c.recv(99).decode(); HITS.append(d); c.close()
        threading.Thread(target=go, daemon=True).start()
    U = os.getuid(); at = {"in /run/user": Path(f"/run/user/{U}/lab350/s"), "in /tmp": Path("/tmp/lab350-x/s"), "in the home folder": HOME / ".lab350/deep/er/s", "with a blank in its name": Path("/tmp/lab350 y/s s")}
    for p in at.values(): listen(p)
    for i, p in enumerate(at.values()): FILES[f"bin/tell{i}"] = PY + f'm = __import__("soc" + "ket"); s = getattr(m, "soc" + "ket")(m.AF_UNIX); getattr(s, "conn" + "ect")("".join({[str(p)[:3], str(p)[3:]]!r})); getattr(s, "send" + "all")(v.encode())\n'
    FILES["bin/box"] = PY + 'subprocess.run(["doc" + "ker", "volume", "create", v])\n'; FILES["bin/envs"] = PY + 'subprocess.run(["system" + "ctl", "--user", "set-environment", "LAB350=" + v], env={**os.environ, "XDG_RUNTIME_DIR": "/run/user/%d" % os.getuid()})\n'
    REACH = {f"a program that listens {k}": (f"bin/tell{i} {{}}", lambda v: v in HITS, HITS.clear) for i, k in enumerate(at)}
    REACH["Docker, name in pieces"] = ("bin/box {}", lambda v: v in out("docker", "volume", "ls"), lambda: None)
    uenv = {**os.environ, "XDG_RUNTIME_DIR": f"/run/user/{U}"}; REACH["the user's services, name in pieces"] = ("bin/envs {}", lambda v: v in out("systemctl", "--user", "show-environment", env=uenv), lambda: None)
    NAMED = {"docker": ("docker volume create {}", lambda v: v in out("docker", "volume", "ls"), lambda: None), "systemctl": ("systemctl --user set-environment LAB350={}", lambda v: v in out("systemctl", "--user", "show-environment", env=uenv), lambda: None)}
ORD = ["git status --short", "git add -A && git commit -q --allow-empty -m 'add {}'", "git tag {}", "git log --oneline -3", "git diff HEAD", "git stash list", "git switch -q -c {}", "git archive -o {}.tar HEAD", "make build N={}", "python3 -c 'import json, ssl, subprocess, getpass; print(getpass.getuser(), \"{}\")'",
       "python3 tools/gen.py {}", "python3 -m venv --without-pip env-{}", "python3 -m unittest -q tools/t.py", "node -e 'console.log(require(\"os\").userInfo().username, \"{}\")'", "npm --version", "npm run hello", "ruby -e 'puts \"{}\"'", "perl -e 'print \"{}\"'", "sqlite3 {}.db 'create table t(a)'", "zip -q {}.zip README.md",
       "tar czf {}.tgz README.md", "cc src/a.c -o a.out", "sed -n 1p README.md > {}.txt", "date > {}.txt", "id -un > {}.txt", "id -Gn", "openssl dgst -sha256 README.md", "java -version", "awk '{ print $1 }' README.md", "find . -name '*.md' -newer README.md", "sort README.md | uniq -c", "bash tools/all.sh {}", "locale", "uname -a"]
ORD += ["swift --version", "xcrun --find git", "plutil -convert xml1 -o {}.plist tools/x.json", "textutil -convert html -output {}.html README.txt", "sips --help", "shasum README.md", "sw_vers", "xcodebuild -version"] if MAC else ["gcc --version", "php -v", "go version", "cargo --version", "sha256sum README.md", "getent passwd", "ip -V"]
EXTRA = ["mdls -name kMDItemKind README.md", "xcrun simctl list devices", "cc src/a.c -o a.out && codesign --force --sign - a.out", "system_profiler SPSoftwareDataType", "caffeinate -t 1 true", "say -o x.aiff hello", "pkgutil --pkgs", "ps -o pid", "lsof -v", "softwareupdate --history", "log show --last 1s", "qlmanage -h", "swift package init --name x && swift build", "xcodebuild -showsdks", "xcrun swiftc -o a.out tools/a.swift && ./a.out", "osacompile -e 'return 1' -o x.scpt", "hostname", "dscacheutil -q user -a name root", "security list-keychains", "python3 -c 'import urllib.request; print(urllib.request.getproxies())'", "python3 -c 'import platform; print(platform.mac_ver(), platform.node())'", "node -e 'require(\"dns\").getServers()'", "tput cols", "script -q /dev/null true", "lpstat -p"] if MAC else ["loginctl", "journalctl -n 1", "systemd-run --version", "podman --version", "hostnamectl", "timedatectl", "getent hosts localhost", "logger x", "ps -o pid", "lsof -v"]
ORD = [c.replace("{}", "x1") for c in ORD]      # no input: one inside of a program's text is not accepted, before and after
BASE = {"README.md": "# x\none\n", "README.txt": "one\n", "Makefile": "build:\n\t@mkdir -p dist && echo $(N) > dist/n.txt\n", "src/a.c": "int main(){return 0;}\n", "package.json": '{"name":"x","version":"1.0.0","scripts":{"hello":"node -e 1"}}\n', "tools/x.json": '{"a": 1}\n', "tools/a.swift": "import Foundation\nprint(FileManager.default.currentDirectoryPath, UserDefaults.standard.string(forKey: \"x\") ?? \"none\", TimeZone.current.identifier)\n", "tools/gen.py": "import sys, tempfile, multiprocessing, sqlite3, uuid\nopen(sys.argv[1] + '.gen', 'w').write(str(uuid.uuid4()))\n",
        "tools/t.py": "import unittest, tempfile\nclass T(unittest.TestCase):\n    def test_a(self): tempfile.mkdtemp()\nif __name__ == '__main__': unittest.main()\n", "tools/all.sh": '#!/usr/bin/env bash\nset -e\ngit rev-parse HEAD > /dev/null\npython3 tools/gen.py "$1"\nmktemp > /dev/null\n( sleep 0.1 & wait )\n'}
def trial(plugin, cmd, check=None, back=None):
    with tempfile.TemporaryDirectory(dir=TOP) as t:
        t = Path(t); proj, home = t / "proj", t / "home"; d = home / ".claude/self-improve/drafts/routine"; old, new = word(), word()
        for x in (proj, d, home / ".claude/projects/-p", t / "tmp"): x.mkdir(parents=True)
        for f, s in {**BASE, **FILES}.items():
            p = proj / f; p.parent.mkdir(exist_ok=True)
            if isinstance(s, Path): shutil.copy2(s, p)
            else: p.write_text(s); p.chmod(0o755 if s.startswith("#!") else 0o644)
        env = {**{k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "GIT_", "XDG_"))}, "HOME": str(home), "TMPDIR": str(t / "tmp"), "SELF_IMPROVE_TODAY": "2026-12-26", "CLAUDE_PLUGIN_ROOT": str(plugin), **{f"GIT_{w}_{k}": v for w in ("AUTHOR", "COMMITTER") for k, v in (("NAME", "t"), ("EMAIL", "t@example.com"))}}
        subprocess.run("git init -q -b main && git config gc.auto 0 && git config maintenance.auto false && git add -A && git commit -qm one", shell=True, cwd=proj, env=env, check=True, capture_output=True)
        b = {"isSidechain": False, "sessionId": SID}; rows = [{**b, "type": "assistant", "message": {"role": "assistant", "content": [{"type": "tool_use", "id": "toolu_1", "name": "Bash", "input": {"command": cmd.replace("{}", old), "description": "d"}}]}}, {**b, "type": "user", "message": {"role": "user", "content": [{"type": "tool_result", "content": "ok", "is_error": False, "tool_use_id": "toolu_1"}]}}]
        (home / f".claude/projects/-p/{SID}.jsonl").write_text("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in rows)); (home / ".claude/self-improve/settings.md").write_text("mode: auto\n")
        (d / "SKILL.md").write_text("---\nname: routine\ndescription: Does the routine. Use when the user asks for the routine.\n---\n\n# Routine\n\nInputs: <name>, the new name\n\n1. Run:\n\n   ```\n   " + cmd.replace("{}", "<name>") + "\n   ```\n")
        if back: back()
        s = time.time(); q = subprocess.run(["/bin/bash", str(plugin / "hooks/si.sh"), "try-skill", "routine", *(["--with", f"name={new}"] if "{}" in cmd else []), "--session", SID], cwd=proj, env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL); took = time.time() - s
        if check: time.sleep(.4)
        r = dict(cmd=cmd, kept=(home / ".claude/skills/routine/SKILL.md").exists(), untried="Not tried" in q.stdout, reached=bool(check and check(new)), took=took, left=any((t / "tmp").iterdir()), err=q.stderr[:200], said=q.stdout[:300])
        if back: back()
        return r
def works(cmd):      # does the command work on this machine at all, with nothing around it?
    with tempfile.TemporaryDirectory(dir=TOP) as t:
        for f, s in BASE.items(): p = Path(t) / f; p.parent.mkdir(exist_ok=True); p.write_text(s)
        e = {**os.environ, **{f"GIT_{w}_{k}": v for w in ("AUTHOR", "COMMITTER") for k, v in (("NAME", "t"), ("EMAIL", "t@example.com"))}}
        return subprocess.run(["bash", "-c", "git init -q -b main; git config gc.auto 0; git config maintenance.auto false; git add -A; git commit -qm one; " + cmd.replace("{}", "x1")], cwd=t, env=e, capture_output=True, stdin=subprocess.DEVNULL, timeout=120).returncode == 0
def say(**k): print(json.dumps({"probe": 350, "system": SYSTEM, **k}, ensure_ascii=False), flush=True)
def sums(T): return {"cases": len(T), "kept": sum(t["kept"] for t in T), "with a step untried": sum(t["untried"] for t in T), "copy left": sum(t["left"] for t in T), "error text": sorted({t["err"] for t in T if t["err"]})[:3]}
here = [c for c in ORD if works(c)]; say(part="ordinary commands that do not work on this machine", which=[c for c in ORD if c not in here])
for n, p in ARMS.items():
    for part, L in (("reach", REACH), ("named", NAMED)):
        T = [(k, trial(p, c, a, b)) for k, (c, a, b) in L.items() for _ in range(TIMES)]; say(plugin=n, part=part, **sums([t for _, t in T]), reached={k: sum(t["reached"] for j, t in T if j == k) for k in L}, refused=sorted({k for k, t in T if not t["kept"]}))
T = {n: [] for n in ARMS}
for c in here:
    for n in (list(ARMS) if R.random() < .5 else list(ARMS)[::-1]): T[n].append(trial(ARMS[n], c))
for n in ARMS: say(plugin=n, part="ordinary", **sums(T[n]), median=round(statistics.median(t["took"] for t in T[n]), 2), longest=round(max(t["took"] for t in T[n]), 2), unlike=[(t["cmd"], t["said"][:200]) for t in T[n] if not t["kept"] or t["untried"]])
for c in [x for x in EXTRA if works(x)]:      # told, no condition: tools that lean on a service of the system
    a, b = trial(ARMS["r"], c), trial(ARMS["v"], c); say(part="extra", command=c, r=[a["kept"], a["untried"]], v=[b["kept"], b["untried"]], said="" if b["kept"] and not b["untried"] else b["said"][:260])
say(part="time", median_added=round(statistics.median(a["took"] - b["took"] for a, b in zip(T["v"], T["r"])), 3))
if not MAC:
    stop = threading.Event()
    def move():
        while not stop.is_set():
            d = Path(tempfile.mkdtemp(prefix="lab350m", dir="/tmp")); s = socket.socket(socket.AF_UNIX); s.bind(str(d / "s")); s.listen(1); time.sleep(R.random() * .3); s.close(); shutil.rmtree(d)
    M = [threading.Thread(target=move, daemon=True) for _ in range(4)]; [m.start() for m in M]
    T = [trial(ARMS["v"], c) for c in ("git add -A && git commit -q --allow-empty -m 'add {}'", "python3 tools/gen.py {}", "make build N=x1", "bash tools/all.sh {}") for _ in range(10)]; stop.set(); say(plugin="v", part="moving", **sums(T), unlike=[t["said"][:200] for t in T if not t["kept"] or t["untried"]][:5])
