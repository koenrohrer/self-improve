#!/usr/bin/env python3
"""Windows only: who dies when the plugin stops a git fetch that never answers? probe.py run <minutes> <plugin> | probe.py read
run: under watch.py, five workers side by side start the update as a session does, against a remote that never answers, again and again. The copy of the plugin writes down whom it signals; nothing else is changed in it.
     Beside them stand bystanders that have nothing to do with the plugin: programs whose own parent has ended, as Windows has many.
read: every process that ended by a signal of Git Bash (exit code 128 + its number, or the code of Ctrl+C) and was not started by the fetch."""
import json, os, re, shutil, socket, subprocess, sys, tempfile, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; D = Path(os.environ["RUNNER_TEMP"]) / "win-stop"; BASH = r"C:\Program Files\Git\bin\bash.exe"


def git(d, *a): subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *a], cwd=d, check=True, capture_output=True)


def worker(n, until, port):
    d = D / f"w{n}"; home = d / "home"; team = home / "team"; (home / ".claude/self-improve").mkdir(parents=True); src = d / "src"; src.mkdir()
    git(src, "init", "-q", "-b", "main"); (src / "a.md").write_text("- one\n"); git(src, "add", "."); git(src, "commit", "-qm", "one"); git(home, "clone", "-q", str(src), str(team)); git(team, "remote", "set-url", "origin", f"http://127.0.0.1:{port}/x.git")
    (home / ".claude/self-improve/settings.md").write_text(f"mode: auto\ncompany_notes: {team.as_posix()}\ncompany_update: on\n"); failed = home / ".claude/self-improve/team-notes.failed"
    e = {**{k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}, "HOME": str(home), "USERPROFILE": str(home), "SELF_IMPROVE_TEAM_WAIT": "0", "SI_WHO": (D / f"who-{n}").as_posix(), "CLAUDE_PLUGIN_ROOT": (D / "plugin").as_posix()}; i = 0
    while time.time() < until:
        failed.unlink(missing_ok=True); t = time.time(); i += 1
        subprocess.run([BASH, "-c", f'( trap "" HUP; bash "{(D / "plugin/hooks/si.sh").as_posix()}" team-update < /dev/null > /dev/null 2>&1 & )'], env=e, cwd=home)
        while not failed.exists() and time.time() - t < 20: time.sleep(0.05)
        with (D / f"rounds-{n}").open("a") as o: o.write(f"{i} {time.time() - t:.1f} {failed.exists()}\n")


def run(minutes, plugin):
    shutil.rmtree(D, ignore_errors=True); D.mkdir(); shutil.copytree(plugin, D / "plugin"); f = D / "plugin/hooks/lib/team.sh"; t = f.read_text(encoding="utf-8"); at = '|| { kill -- "-$pid" 2>/dev/null'
    if at in t: t = t.replace(at, '|| { printf \'%s signals group %s\\n%s\\n\' "$(date +%s.%N)" "$pid" "$(ps -e | awk -v p="$pid" \'NR == 1 || $1 == p || $2 == p || $3 == p\')" >> "$SI_WHO"; kill -- "-$pid" 2>/dev/null')
    f.write_text(t, encoding="utf-8", newline="\n"); subprocess.Popen([sys.executable, str(HERE / "watch.py"), str(D / "log.jsonl")], creationflags=0x8 | 0x200, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=(D / "watch.err").open("w"))
    for _ in range(int(os.environ.get("BYSTANDERS", "150"))):      # cmd starts it and ends: its parent id is free again, and Windows gives it to the next program
        subprocess.run(["cmd", "/c", "start", "/b", "ping", "-n", "3000", "127.0.0.1"], stdout=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
    s = socket.socket(); s.bind(("127.0.0.1", 0)); s.listen(500); until = time.time() + 60 * float(minutes)
    ps = [subprocess.Popen([sys.executable, __file__, "worker", str(n), str(until), str(s.getsockname()[1])]) for n in range(5)]
    print("workers ended with", [p.wait() for p in ps], flush=True)


def read():
    (D / "log.jsonl.stop").write_text(""); time.sleep(1); rows = [json.loads(l) for l in (D / "log.jsonl").read_text(encoding="utf-8").splitlines() if l.endswith("}")]; who = "".join(p.read_text(errors="replace") for p in D.glob("who-*"))
    print("rounds:", sum(len(p.read_text().splitlines()) for p in D.glob("rounds-*")), " groups signalled:", who.count("signals group"), " processes seen:", sum("new" in r for r in rows), (D / "watch.err").read_text()[-500:])
    born = {(r["new"], r["from"]): r for r in rows if "new" in r}
    def parent(r):      # the process that had this parent id when r began, or None: it had ended
        c = [x for (p, t), x in born.items() if p == r["ppid"] and t <= r["from"]]; c = max(c, key=lambda x: x["from"], default=None); e = c and next((y for y in rows if y.get("end") == c["new"] and y["from"] == c["from"]), None); return c if c and (not e or e["to"] >= r["from"] - 0.5) else None
    codes = {}; wrong = []
    for r in rows:
        if "end" not in r or r["code"] not in (*range(129, 160), 0xC000013A): continue
        x = r; chain = []
        while x and len(chain) < 12: chain.append(x); x = parent(x)
        mine = any(re.search(r"\bfetch\b|remote-https?|getprocaddr|^git", (c["line"] + " " + c["exe"])) for c in chain); key = f"{r['exe']} {r['code']} {'of a fetch' if mine else 'NOT OF A FETCH'}"; codes[key] = codes.get(key, 0) + 1
        if not mine: wrong.append((r, chain))
    print("ended by a signal:"); [print(f"  {n:5d}  {k}") for k, n in sorted(codes.items(), key=lambda x: -x[1])]
    for r, chain in wrong[:25]:
        print(f"\n{r['exe']} {r['end']} ended with {r['code']} at {r['to']:.3f}, began {r['from']:.3f}, parent id {r['ppid']}: {r['line'][:160]}"); print("   its own line of parents:", " < ".join(f"{c.get('exe')} {c.get('end') or c.get('new')}" for c in chain))
        same = [x for x in rows if "new" in x and x["new"] == r["ppid"] and x["from"] <= r["to"]]; print("   who had its parent id:", "; ".join(f"{x['exe']} from {x['from']:.3f} ({x['line'][-90:]})" for x in sorted(same, key=lambda x: x["from"])[-4:]))
    if who: print("\nthe first two groups:\n" + who[:1500])


if __name__ == "__main__": {"run": run, "worker": lambda n, u, p: worker(int(n), float(u), int(p)), "read": read}[sys.argv[1]](*sys.argv[2:])
