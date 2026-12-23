#!/usr/bin/env python3
"""Windows only: who ends when the plugin stops a git fetch that never answers? Prints lines "E261 {...}" for judge.py.
probe.py run <rounds per worker> <plugin> <seed>   under watch.py, five workers side by side start the update as a session does, against a remote that never answers, again and again.
     The copy of the plugin writes down each stop; nothing else is changed in it. Beside them stand 150 bystanders that have nothing to do with it: programs whose own parent has ended, as Windows has many.
     The seed draws the pauses between the rounds; which numbers Windows gives out again is its own affair.
probe.py read <r|v> <seed>             which bystanders ended, which other programs were ended (exit code 128 + a signal, that of Ctrl+C, or that of a kill), how the plugin's own PowerShells ended, what is left of git
probe.py few <plugin r> <plugin v> <seed>          how long the command takes with all variables set and with few, ten times each, in an order drawn with the seed
probe.py test <r|v> <folder> <test> [section]      one of the plugin's own tests, and which of its lines failed"""
import json, os, random, re, shutil, socket, statistics, subprocess, sys, threading, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; D = Path(os.environ["RUNNER_TEMP"]) / "win-stop"; BASH = r"C:\Program Files\Git\bin\bash.exe"


def say(**k): print("E261 " + json.dumps(k), flush=True)
def git(d, *a): subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *a], cwd=d, check=True, capture_output=True)


def world(d, port):
    home = d / "home"; team = home / "team"; (home / ".claude/self-improve").mkdir(parents=True); src = d / "src"; src.mkdir()
    git(src, "init", "-q", "-b", "main"); (src / "a.md").write_text("- one\n"); git(src, "add", "."); git(src, "commit", "-qm", "one"); git(home, "clone", "-q", str(src), str(team)); git(team, "remote", "set-url", "origin", f"http://127.0.0.1:{port}/x.git")
    (home / ".claude/self-improve/settings.md").write_text(f"mode: auto\ncompany_notes: {team.as_posix()}\ncompany_update: on\n"); return home


def deaf():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); s.listen(50); held = []; threading.Thread(target=lambda: [held.append(s.accept()[0]) for _ in iter(int, 1)], daemon=True).start(); return s.getsockname()[1]


def worker(n, rounds, port, seed):
    d = D / f"w{n}"; home = world(d, port); failed = home / ".claude/self-improve/team-notes.failed"; rnd = random.Random(seed * 10 + n)
    e = {**{k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}, "HOME": str(home), "USERPROFILE": str(home), "SELF_IMPROVE_TEAM_WAIT": "0", "SI_WHO": (D / f"who-{n}").as_posix(), "CLAUDE_PLUGIN_ROOT": (D / "plugin").as_posix()}; end = time.time() + 2000
    for i in range(rounds):
        if time.time() > end: break
        time.sleep(rnd.random() / 5); failed.unlink(missing_ok=True); t = time.time()
        subprocess.run([BASH, "-c", f'( trap "" HUP; bash "{(D / "plugin/hooks/si.sh").as_posix()}" team-update < /dev/null > /dev/null 2>&1 & )'], env=e, cwd=home)
        while not failed.exists() and time.time() - t < 40: time.sleep(0.05)
        with (D / f"rounds-{n}").open("a") as o: o.write(f"{time.time() - t:.1f} {failed.exists()}\n")


def run(rounds, plugin, seed):
    shutil.rmtree(D, ignore_errors=True); D.mkdir(); shutil.copytree(plugin, D / "plugin"); f = D / "plugin/hooks/lib/team.sh"; t = f.read_text(encoding="utf-8"); at = '-le "${SELF_IMPROVE_TEAM_WAIT:-30}" ] || {'; assert t.count(at) == 1
    f.write_text(t.replace(at, at + ' echo "stop $pid" >> "$SI_WHO";'), encoding="utf-8", newline="\n"); subprocess.Popen([sys.executable, str(HERE / "watch.py"), str(D / "log.jsonl")], creationflags=0x8 | 0x200, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=(D / "watch.err").open("w"))
    for _ in range(150):      # cmd starts it and ends: its parent id is free again, and Windows gives it to a later program
        subprocess.run(["cmd", "/c", "start", "/b", "ping", "-n", "3000", "127.0.0.1"], stdout=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
    port = deaf(); ps = [subprocess.Popen([sys.executable, __file__, "worker", str(n), str(rounds), str(port), str(seed)]) for n in range(5)]
    print("workers ended with", [p.wait() for p in ps], flush=True); time.sleep(5)


def read(plugin, seed):
    (D / "log.jsonl.stop").write_text(""); time.sleep(1); rows = [json.loads(l) for l in (D / "log.jsonl").read_text(encoding="utf-8").splitlines() if l.endswith("}")]; err = (D / "watch.err").read_text()[-500:]
    new = {(r["new"], r["from"]): r for r in rows if "new" in r}; end = {(r["end"], r["from"]): r for r in rows if "end" in r}; stops = sum(len(p.read_text().splitlines()) for p in D.glob("who-*")); R = [l.split() for p in D.glob("rounds-*") for l in p.read_text().splitlines()]
    stand = [k for k, r in new.items() if r["exe"] == "PING.EXE"]; gone = [k for k in stand if k in end]; sent = lambda r: r["code"] in (*range(129, 160), 0xC000013A, 0xFFFFFFFF)
    own = [k for k, r in new.items() if r["exe"].lower() == "powershell.exe" and ("SI_STOP" in r["line"] or not r["line"])]
    other = [r for r in end.values() if sent(r) and r["exe"] != "wsl.exe" and not re.match(r"(?i)(git|ping\.exe|bash|sh\.exe|env\.exe|sleep)", r["exe"])]; left = [r for k, r in new.items() if k not in end and re.match(r"(?i)git", r["exe"])]
    say(part="loop", plugin=plugin, seed=int(seed), rounds=len(R), in_time=sum(x[1] == "True" for x in R), seconds_per_round=round(sum(float(x[0]) for x in R) / max(1, len(R)), 1), stops=stops, bystanders=len(stand), bystanders_ended=len(gone), others_ended=len(other), git_left=len(left),
        own_powershells=len(own), own_ended_well=sum(k in end and end[k]["code"] == 0 for k in own), own_ended_wrongly=sum(k in end and end[k]["code"] != 0 for k in own), own_left=sum(k not in end for k in own), taskkills=sum(r["exe"].lower() == "taskkill.exe" for r in new.values()), github_wsl=sum(sent(r) and r["exe"] == "wsl.exe" for r in end.values()), seen=len(new), watcher=err)
    for r in [end[k] for k in gone][:6] + other[:30] + [end[k] for k in own if k in end and end[k]["code"]][:9]:
        same = sorted((x for (p, _), x in new.items() if p == r["ppid"]), key=lambda x: x["from"]); print(f"\n{r['exe']} {r['end']} ended with {r['code']}, parent id {r['ppid']}: {r['line'][:110]}\n   that number belonged to: " + "; ".join(f"{x['exe']} (began {x['from'] - r['from']:+.1f} s) {x['line'][-60:]}" for x in same[-3:]))


def few(r, v, seed):
    shutil.rmtree(D, ignore_errors=True); D.mkdir(); home = world(D / "w", deaf()); own = {"HOME": str(home), "USERPROFILE": str(home), "SELF_IMPROVE_TEAM_WAIT": "0"}; got = {}
    every = {**{k: x for k, x in os.environ.items() if not k.startswith("CLAUDE")}, **own}; short = {**{k: os.environ[k] for k in ("PATH", "TEMP", "TMP", "SYSTEMROOT") if k in os.environ}, **own}
    turns = [(p, e) for p in ("r", "v") for e in ("all", "few")] * 10; random.Random(int(seed)).shuffle(turns)
    for p, e in turns:
        folder = Path({"r": r, "v": v}[p]).resolve(); t = time.time()
        try: o = subprocess.run([BASH, (folder / "hooks/si.sh").as_posix(), "team-update"], env={**(every if e == "all" else short), "CLAUDE_PLUGIN_ROOT": folder.as_posix()}, cwd=home, capture_output=True, text=True, encoding="utf-8", stdin=subprocess.DEVNULL, timeout=90).stdout
        except subprocess.TimeoutExpired: o = ""
        got.setdefault((p, e), []).append((round(time.time() - t, 1), "did not answer" in o))
    for (p, e), x in sorted(got.items()): say(part="time", plugin=p, seed=int(seed), variables=e, times=len(x), stopped=sum(y for _, y in x), median=round(statistics.median(s for s, _ in x), 1), longest=max(s for s, _ in x))


def test(plugin, folder, name, *section):
    p = subprocess.run([sys.executable, f"dev/{name}.py", *section], cwd=folder, capture_output=True, text=True, encoding="utf-8", errors="replace"); print(p.stdout[-6000:], p.stderr[-3000:], flush=True); n = re.findall(r"(?m)^(\d+)/(\d+) passed", p.stdout)
    say(part="test", plugin=plugin, test=name, code=p.returncode, passed=int(n[-1][0]) if n else 0, of=int(n[-1][1]) if n else 0, fails=[x.strip()[:200] for x in re.findall(r"(?m)^(?:\[[^\]\n]*\] )?FAIL (.*)$", p.stdout)])


if __name__ == "__main__": {"run": lambda n, p, s: run(int(n), p, int(s)), "worker": lambda *a: worker(*map(int, a)), "read": read, "few": few, "test": test}[sys.argv[1]](*sys.argv[2:])
