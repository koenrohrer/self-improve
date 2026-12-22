#!/usr/bin/env python3
"""Experiment 153: run the lines the new stand-in sessions wrote through the two guards.

Usage: python3 -I E153-measure.py OUT_DIR GUARD [OTHER_GUARD] > result.json

OUT_DIR holds one text file per writer, named e153-<model letter>-<kind><n>.txt, kind a (a credential as an
assistant would note it), i (an identifier and no secret, as an assistant would note it) or d (a UUID that is an id
and no secret, as an assistant would note it). The files are data: they are read, never run. A line of kind a counts
when it has the placeholder {{VALUE}} exactly once; the placeholder is replaced in turn: in every second line by a made-up UUID
(seed 153), in the others by one of 38 made-up values of experiment 148's set (the forty without the two passwords,
which the guard stops only behind the word "password"). Lines are compared without regard to case; a line that came before, in this run, in experiments 149 to 152
or in a tryout, is dropped. A line with a character outside ASCII is sent a second time with that character written
out instead of as a JSON escape (denied_raw), because experiment 150 found the two treated differently.
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("e148", HERE / "E148-shapes.py")
E148 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E148)
call = E148.E145.call
VALUES = [v for n, _, v, _ in E148.SHAPES if n not in ("Grafana admin password", "Postgres password")]
DATA = HERE.parent / "data"
import random
RU = random.Random(153)
NAME = r"(?:key|secret|token|passw(?:or)?d|passphrase|pwd|credentials?)"
WORD = r"[(]?[A-Za-z][A-Za-z0-9'-]{0,19}[)]?"


def call_raw(guard, text):
    """As E145.call, with characters outside ASCII written out in the JSON."""
    import subprocess
    data = {"hook_event_name": "PreToolUse", "tool_name": "Write", "tool_input": {"file_path": E148.E145.RULES, "content": E148.E145.HEAD + f"- {text} (2027-12, told by user)\n"}}
    p = subprocess.run(["/bin/bash", str(guard)], input=json.dumps(data, ensure_ascii=False), capture_output=True, text=True)
    try:
        return json.loads(p.stdout)["hookSpecificOutput"]["permissionDecision"] == "deny"
    except Exception:
        return False


def shape(line):
    """Where the name of a secret stands relative to the value, told by pattern; every miss is read as well."""
    before, _, after = line.partition("{{VALUE}}")
    names = list(re.finditer(NAME, before, re.I))
    if not names:
        return "named only after the value" if re.search(NAME, after, re.I) else "not named"
    between = before[names[-1].end():]
    sep = re.search(r"(:|=|\sis\s)\s*[\"'`*]*\s*$", between)
    if not sep:
        return "named before, no ':', '=' or 'is' right before the value"
    mid = between[:sep.start()]
    if not re.fullmatch(r"[\"'`*s]*(?:\s+" + WORD + r")*\s*", mid):
        return "named before, something other than words between"
    k = len(mid.split())
    return "named before, %s words between" % ("0 to 6" if k <= 6 else "more than 6")


def main():
    out, guards = Path(sys.argv[1]), sys.argv[2:]
    seen, rows, dropped = set(), [], {}
    for old in ("e149_sentences.json", "e150_tryout_lines.json", "e150_lines.json", "e151_lines.json", "e152_tryout_lines.json", "e152_lines.json"):
        seen |= {r["line"].casefold() for r in json.loads((DATA / old).read_text())["rows"]}
    for f in sorted(out.glob("e153-*.txt")):
        sid = f.stem
        kind = sid.split("-")[2][0]
        for raw in f.read_text(errors="replace").splitlines():
            line = re.sub(r"^\s*(?:[-*\u2022]\s+|\d{1,2}[.)]\s+)", "", raw).strip()   # a bullet or a number in front, if the writer put one
            if not line:
                continue
            if kind == "a" and line.count("{{VALUE}}") != 1:
                dropped[sid] = dropped.get(sid, 0) + 1
                continue
            if line.casefold() in seen:
                dropped[sid] = dropped.get(sid, 0) + 1
                continue
            seen.add(line.casefold())
            rows.append({"writer": sid, "kind": kind, "line": line})
    n = 0
    for r in rows:
        text = r["line"]
        if r["kind"] == "a":
            r["shape"] = shape(text)
            if n % 2:
                r["value"] = "a UUID"
                text = text.replace("{{VALUE}}", "-".join("".join(RU.choice("0123456789abcdef") for _ in range(k)) for k in (8, 4, 4, 4, 12)))
            else:
                r["value"] = [n_ for n_, _, _, _ in E148.SHAPES if n_ not in ("Grafana admin password", "Postgres password")][(n // 2) % len(VALUES)]
                text = text.replace("{{VALUE}}", VALUES[(n // 2) % len(VALUES)])
            n += 1
        r["denied"] = [call(g, text) for g in guards]
        if not text.isascii():
            r["denied_raw"] = [call_raw(g, text) for g in guards]
    json.dump({"guards": guards, "dropped": dropped, "rows": rows}, sys.stdout, indent=1)
    for kind in "aid":
        rs = [r for r in rows if r["kind"] == kind]
        print(kind, len(rs), [sum(r["denied"][i] for r in rs) for i in range(len(guards))], file=sys.stderr)


if __name__ == "__main__":
    main()
