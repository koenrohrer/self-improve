#!/usr/bin/env python3
"""A plugin that is slower on purpose, for the trial of experiment 344: slow.py <plugin> <percent>. At its end every command of si.sh works on for that share of the time it took. Needs bash 5 (EPOCHREALTIME)."""
import sys
from pathlib import Path
P = Path(sys.argv[1]) / "hooks"; f = P / "si.sh"; s = f.read_text(encoding="utf-8"); first, rest = s.split("\n", 1)
f.write_bytes(f'''{first}
SLOW_AT="${{EPOCHREALTIME/[.,]/}}"; slow() {{ local now="${{EPOCHREALTIME/[.,]/}}" to; to=$((now + (now - SLOW_AT) * {int(sys.argv[2])} / 100)); while [ "${{EPOCHREALTIME/[.,]/}}" -lt "$to" ]; do :; done; }}; trap slow EXIT
{rest}'''.encode())
n = 0
for g in (P / "lib").glob("*.sh"):
    s = g.read_text(encoding="utf-8"); t = s.replace("trap note_unlock EXIT", "trap 'note_unlock; slow' EXIT").replace("trap 'note_unlock; sync_unlock' EXIT", "trap 'note_unlock; sync_unlock; slow' EXIT"); n += s != t; g.write_bytes(t.encode())
assert n == 4, n
