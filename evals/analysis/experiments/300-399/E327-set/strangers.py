#!/usr/bin/env python3
"""Experiment 327, the other direction: does stopping a job end a program that the plugin did not start? Windows only. Usage: strangers.py STOPS STOP.SH [--careless|--gap]
A job of thirty programs that wait and one that starts programs all the time is stopped again and again, with strangers beside it, and after each stop all of them have to be there still:
- programs whose own parent ended long ago, so that its number is free and a program of the job may get it: the case that ended other people's programs before;
- programs that begin while the job is being stopped, some of them in numbers that were just freed, and start a program of their own at once;
- three other Git Bash windows that start programs all the time, and note when one of these is ended.
--careless takes out the look at when a program began. --gap lets go of the ended programs' numbers, reads the list again only after 3 seconds and does not ask when they ended, so that a stranger in such a number has time to start
its own: the fault that was found in the first form of the repair, made larger. With either a stranger has to be ended, or the probe could not have seen it: then it ends with 1, and also when it breaks off."""
import subprocess, sys, tempfile, threading, time
from pathlib import Path
BASH = r"C:\Program Files\Git\bin\bash.exe"; STOPS = int(sys.argv[1]); d = Path(tempfile.mkdtemp()); text = Path(sys.argv[2]).read_text(encoding="utf-8")
if "--careless" in sys.argv:
    for a, b in ((" -and $c.Began -ge $p.Began", ""), (" -and $c.Began -ge $up.Began -and $c.Began -le $up.Ended", "")): assert text.count(a) == 1, a; text = text.replace(a, b)
if "--gap" in sys.argv:
    for a, b in (("try { $held = $null -ne $now.Handle } catch { }", "$held = $true"), ("Ended = $now.ExitTime; Held = $now", "Ended = [datetime]::MaxValue"), ("$i -lt 5; $i++) {", "$i -lt 5; $i++) { [Threading.Thread]::Sleep(3000)")): assert text.count(a) == 1, a; text = text.replace(a, b)
stop = d / "stop.sh"; stop.write_text(text, encoding="utf-8", newline="\n"); QUIET = dict(stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
LIST = r'''foreach ($p in ([wmisearcher]"SELECT ProcessId, ParentProcessId, CreationDate FROM Win32_Process WHERE Name = 'PING.EXE'").Get()) { "$($p.ProcessId) $($p.ParentProcessId) $($p.CreationDate)" }'''
def pings():
    for t in range(5):      # with this many programs Windows now and then has no room to start one more
        r = subprocess.run(["powershell.exe", "-NoProfile", "-Command", LIST], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip(): return {tuple(l.split()) for l in r.stdout.splitlines() if l.strip()}
        time.sleep(1)
    raise SystemExit("the programs could not be listed")
def orphans(n):      # each one's parent, a cmd, ends at once
    for _ in range(n): subprocess.run('cmd /c start "" /b ping -n 100000 127.0.0.1', **QUIET)
WINDOW = r'''while [ ! -e "$1/end" ]; do ( exit 7 ); [ $? = 7 ] || echo "a program of window $2 was ended" >> "$1/bad"; ( sleep 0.2; exit 8 ); [ $? = 8 ] || echo "a sleep of window $2 was ended" >> "$1/bad"; done; echo whole > "$1/window$2"'''
windows = [subprocess.Popen([BASH, "-c", WINDOW, "x", d.as_posix(), str(i)], **QUIET) for i in range(3)]
JOB = r'''. "$0"; note="$1"
powershell.exe() { echo "$SI_STOP" >> "$note"; command powershell.exe "$@"; }
set -m; ( for i in {1..30}; do sleep 1000 & done; while :; do ( : ); /usr/bin/true; done ) > /dev/null 2>&1 & p=$!; set +m; sleep 2; a=$EPOCHREALTIME; win_stop "$p"; b=$EPOCHREALTIME; wait "$p"; echo "$a $b $EPOCHREALTIME" > "$note.times"; echo stopped'''
orphans(150); time.sleep(1); wrong = []; parts = []; slow = 0; begun = 0; parents = 0; took_over = 0; at_once = 0; ours = set(); began_beside = []; here = pings(); print(len(here), "strangers whose parent has ended", flush=True); assert len(here) >= 140
for n in range(STOPS):
    note = d / f"numbers{n}"; done = threading.Event(); beside = []
    def crowd():      # begins strangers for as long as the stop takes
        while not done.is_set():
            beside.append(subprocess.Popen(f"cmd /c ping -n {100000 if len(beside) % 10 == 0 else 5} 127.0.0.1", **QUIET)); time.sleep(.04)      # the cmd ends when its ping does: with 0 after four seconds, with something else when one of the two was ended
    t = threading.Thread(target=crowd); t.start(); s = time.time()
    r = subprocess.run([BASH, "-c", JOB, stop.as_posix(), note.as_posix()], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=600); done.set(); t.join(); slow += time.time() - s > 30
    whole = time.time() - s; a, b, c = (float(x.replace(",", ".")) for x in Path(f"{note}.times").read_text().split()); parts.append((whole, b - a, c - b))
    if whole > 30: print(f"stop {n}: {whole:.0f} s in all, {b - a:.0f} in win_stop, {c - b:.0f} waiting for the job after it", flush=True)
    numbers = set(note.read_text().split()[1:]) if note.exists() else set(); ours |= numbers
    if r.stdout.strip() != b"stopped" or not numbers: wrong.append(f"stop {n}: the job was not stopped: {r.stdout!r} {numbers}")
    time.sleep(.2); now = pings(); gone = here - now; wrong += [f"stop {n}: stranger {g} is gone; the job had {sorted(numbers)}" for g in gone]; here -= gone
    wrong += [f"stop {n}: stranger {p.pid}, begun beside it, is gone" for p in beside if p.poll()]; begun += len(beside)
    parents += sum(g[1] in numbers for g in now); took_over += sum(str(p.pid) in ours for p in beside); at_once += sum(str(p.pid) in numbers for p in beside)
    alive = [p for p in beside if p.poll() is None]
    for i in range(0, len(alive), 100): subprocess.run(["taskkill", "/F", "/T", *(x for p in alive[i:i + 100] for x in ("/PID", str(p.pid)))], **QUIET)
    for p in beside: p.kill(); p.wait()
    if gone: orphans(len(gone)); here = {g for g in pings()}
    if n % 25 == 24: orphans(25); here = pings()      # new ones, whose parents' numbers were freed only now
(d / "end").touch(); [w.wait(60) for w in windows]; bad = (d / "bad").read_text().splitlines() if (d / "bad").exists() else []; wrong += bad + [f"window {i} did not come to its end" for i in range(3) if not (d / f"window{i}").exists()]
subprocess.run(["taskkill", "/F", "/IM", "PING.EXE"], **QUIET)
for w in wrong[:20]: print("WRONG", w)
print(f"{STOPS} stops, {slow} over 30 seconds; {len(here)} strangers stood by at the end, {begun} began beside a stop, {took_over} of them in a number a job had had before, {at_once} in one of the job that was being stopped; {parents} times a stranger's ended parent had had the number of a program of the job; {len(wrong)} wrong")
print("seconds, middle and highest: " + "; ".join(f"{k} {sorted(x)[len(x) // 2]:.1f} {max(x):.1f}" for k, x in zip(("in all", "in win_stop", "waiting after it"), zip(*parts))))
ended = sum("stranger" in w or "was ended" in w for w in wrong)
if "--careless" in sys.argv or "--gap" in sys.argv: print("as it has to be here, strangers were ended:", ended); sys.exit(not ended)
sys.exit(bool(wrong))
