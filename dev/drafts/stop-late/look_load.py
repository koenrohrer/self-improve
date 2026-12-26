#!/usr/bin/env python3
"""A look after experiment 327: where does the time of a stop go, and is it the change or the load that the test makes? Windows only. Usage: look_load.py ROUNDS OLD_STOP.SH NEW_STOP.SH
The job of strangers.py is stopped with the old and the new stop.sh in turn, first with nothing beside it and then with the crowd of strangers.py: 150 programs that wait, three Git Bash windows that start programs all the time and up to
twenty-five new programs a second. Written down for each: Git Bash looking for the job's programs, PowerShell ending them, and the wait for the job after that."""
import subprocess, sys, tempfile, threading, time
from pathlib import Path
BASH = r"C:\Program Files\Git\bin\bash.exe"; ROUNDS = int(sys.argv[1]); STOP = {"old": sys.argv[2], "new": sys.argv[3]}; d = Path(tempfile.mkdtemp()); QUIET = dict(stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
JOB = r'''. "$0"; note="$1"
powershell.exe() { echo "$EPOCHREALTIME" > "$note.look"; command powershell.exe "$@"; }
set -m; ( for i in {1..30}; do sleep 1000 & done; while :; do ( : ); /usr/bin/true; done ) > /dev/null 2>&1 & p=$!; set +m; sleep 2; a=$EPOCHREALTIME; win_stop "$p"; b=$EPOCHREALTIME; wait "$p"; echo "$a $(cat "$note.look") $b $EPOCHREALTIME" > "$note"'''
WINDOW = 'while [ ! -e "$1/end" ]; do ( : ); ( sleep 0.2 ); done'
def crowd(done, beside):
    while not done.is_set(): beside.append(subprocess.Popen(f"cmd /c ping -n {100000 if len(beside) % 10 == 0 else 5} 127.0.0.1", **QUIET)); time.sleep(.04)
windows = []
for load in ("alone", "crowd"):
    if load == "crowd":
        for _ in range(150): subprocess.run('cmd /c start "" /b ping -n 100000 127.0.0.1', **QUIET)
        windows = [subprocess.Popen([BASH, "-c", WINDOW, "x", d.as_posix()], **QUIET) for _ in range(3)]
    seen = {"old": [], "new": []}
    for n in range(ROUNDS):
        for kind in (("old", "new"), ("new", "old"))[n % 2]:
            note = d / f"{load}{n}{kind}"; done = threading.Event(); beside = []; t = threading.Thread(target=crowd, args=(done, beside))
            if load == "crowd": t.start()
            try: r = subprocess.run([BASH, "-c", JOB, Path(STOP[kind]).as_posix(), note.as_posix()], **QUIET, timeout=600)
            finally:
                done.set()
                if load == "crowd": t.join()
            a, look, b, c = (float(x.replace(",", ".")) for x in note.read_text().split()); seen[kind].append((look - a, b - look, c - b))
            print(load, n, kind, *(f"{x:.1f}" for x in seen[kind][-1]), flush=True)
            for p in beside:
                if p.poll() is None: subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], **QUIET)
    for kind, rows in seen.items():
        print(f"RESULT {load} {kind}: " + "; ".join(f"{k} {sorted(x)[len(x) // 2]:.1f}, highest {max(x):.1f}" for k, x in zip(("Git Bash looking", "PowerShell ending", "waiting after it"), zip(*rows))) + f"; win_stop over 30 seconds {sum(r[0] + r[1] > 30 for r in rows)} of {len(rows)}", flush=True)
(d / "end").touch(); [w.wait(60) for w in windows]; subprocess.run(["taskkill", "/F", "/IM", "PING.EXE"], **QUIET)
