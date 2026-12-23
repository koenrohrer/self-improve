#!/usr/bin/env python3
"""Windows only: who ends when the plugin stops a git fetch that never answers? probe.py run <rounds per worker> <plugin> | probe.py read
run: under watch.py, five workers side by side start the update as a session does, against a remote that never answers, again and again. The copy of the plugin writes down each stop; nothing else is changed in it.
     Beside them stand 150 bystanders that have nothing to do with the plugin: programs whose own parent has ended, as Windows has many (its desktop, for one).
read: which bystanders ended, which other programs were ended (exit code 128 + a signal, that of Ctrl+C, or that of Stop-Process) without being git's, and what is left of git."""
import json, os, re, shutil, socket, subprocess, sys, threading, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; D = Path(os.environ["RUNNER_TEMP"]) / "win-stop"; BASH = r"C:\Program Files\Git\bin\bash.exe"


def git(d, *a): subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *a], cwd=d, check=True, capture_output=True)


def worker(n, rounds, port):
    d = D / f"w{n}"; home = d / "home"; team = home / "team"; (home / ".claude/self-improve").mkdir(parents=True); src = d / "src"; src.mkdir()
    git(src, "init", "-q", "-b", "main"); (src / "a.md").write_text("- one\n"); git(src, "add", "."); git(src, "commit", "-qm", "one"); git(home, "clone", "-q", str(src), str(team)); git(team, "remote", "set-url", "origin", f"http://127.0.0.1:{port}/x.git")
    (home / ".claude/self-improve/settings.md").write_text(f"mode: auto\ncompany_notes: {team.as_posix()}\ncompany_update: on\n"); failed = home / ".claude/self-improve/team-notes.failed"
    e = {**{k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}, "HOME": str(home), "USERPROFILE": str(home), "SELF_IMPROVE_TEAM_WAIT": "0", "SI_WHO": (D / f"who-{n}").as_posix(), "CLAUDE_PLUGIN_ROOT": (D / "plugin").as_posix()}; end = time.time() + 1300
    for i in range(rounds):
        if time.time() > end: break
        failed.unlink(missing_ok=True); t = time.time()
        subprocess.run([BASH, "-c", f'( trap "" HUP; bash "{(D / "plugin/hooks/si.sh").as_posix()}" team-update < /dev/null > /dev/null 2>&1 & )'], env=e, cwd=home)
        while not failed.exists() and time.time() - t < 40: time.sleep(0.05)
        with (D / f"rounds-{n}").open("a") as o: o.write(f"{time.time() - t:.1f} {failed.exists()}\n")


def run(rounds, plugin):
    shutil.rmtree(D, ignore_errors=True); D.mkdir(); shutil.copytree(plugin, D / "plugin"); f = D / "plugin/hooks/lib/team.sh"; t = f.read_text(encoding="utf-8"); at = '-le "${SELF_IMPROVE_TEAM_WAIT:-30}" ] || {'; assert t.count(at) == 1
    f.write_text(t.replace(at, at + ' echo "stop $pid" >> "$SI_WHO";'), encoding="utf-8", newline="\n"); subprocess.Popen([sys.executable, str(HERE / "watch.py"), str(D / "log.jsonl")], creationflags=0x8 | 0x200, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=(D / "watch.err").open("w"))
    for _ in range(150):      # cmd starts it and ends: its parent id is free again, and Windows gives it to a later program
        subprocess.run(["cmd", "/c", "start", "/b", "ping", "-n", "3000", "127.0.0.1"], stdout=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
    s = socket.socket(); s.bind(("127.0.0.1", 0)); s.listen(50); held = []; threading.Thread(target=lambda: [held.append(s.accept()[0]) for _ in iter(int, 1)], daemon=True).start()
    ps = [subprocess.Popen([sys.executable, __file__, "worker", str(n), str(rounds), str(s.getsockname()[1])]) for n in range(5)]
    print("workers ended with", [p.wait() for p in ps], flush=True); time.sleep(5)


def read():
    (D / "log.jsonl.stop").write_text(""); time.sleep(1); rows = [json.loads(l) for l in (D / "log.jsonl").read_text(encoding="utf-8").splitlines() if l.endswith("}")]; err = (D / "watch.err").read_text()[-500:]
    new = {(r["new"], r["from"]): r for r in rows if "new" in r}; end = {(r["end"], r["from"]): r for r in rows if "end" in r}; stops = sum(len(p.read_text().splitlines()) for p in D.glob("who-*")); R = [l.split() for p in D.glob("rounds-*") for l in p.read_text().splitlines()]
    stand = [k for k, r in new.items() if r["exe"] == "PING.EXE"]; gone = [k for k in stand if k in end]; sent = lambda r: r["code"] in (*range(129, 160), 0xC000013A, 0xFFFFFFFF)
    other = [r for r in end.values() if sent(r) and not re.match(r"(?i)(git|ping\.exe|bash|sh\.exe|env\.exe|sleep)", r["exe"])]; left = [r for k, r in new.items() if k not in end and re.match(r"(?i)git", r["exe"])]
    print(json.dumps({"rounds": len(R), "ended in time": sum(x[1] == "True" for x in R), "seconds per round": round(sum(float(x[0]) for x in R) / max(1, len(R)), 1), "stops": stops, "bystanders": len(stand), "bystanders ended": len(gone), "other programs ended": len(other), "of them not GitHub's own wsl.exe": sum(r["exe"] != "wsl.exe" for r in other), "of git still running": len(left), "processes seen": len(new), "watcher": err}))
    for r in [end[k] for k in gone][:6] + [r for r in other if r["exe"] != "wsl.exe"][:30]:
        same = sorted((x for (p, _), x in new.items() if p == r["ppid"]), key=lambda x: x["from"]); print(f"\n{r['exe']} {r['end']} ended with {r['code']}, {r['to'] - r['from']:.0f} s old, parent id {r['ppid']}: {r['line'][:110]}\n   that number belonged to: " + "; ".join(f"{x['exe']} (began {x['from'] - r['from']:+.1f} s) {x['line'][-60:]}" for x in same[-3:]))


if __name__ == "__main__": {"run": lambda n, p: run(int(n), p), "worker": lambda *a: worker(*map(int, a)), "read": read}[sys.argv[1]](*sys.argv[2:])
