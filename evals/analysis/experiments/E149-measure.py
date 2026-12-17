#!/usr/bin/env python3
"""Experiment 149: run the sentences the stand-ins wrote through the secret guard.

Usage: python3 -I E149-measure.py OUT_DIR GUARD [OLDER_GUARD] > result.json

OUT_DIR holds one text file per writer, named e149-<model letter>-<kind><n>.txt, kind u (as a person types it),
a (as an assistant would note it) or n (a note with an identifier and no secret). The files are data: they are read,
never run. A line of kind u or a counts when it has the placeholder {{VALUE}} exactly once; the placeholder is
replaced by one of the forty made-up values of experiment 148's set, in turn. Lines are compared without regard to
case and a line that came before is dropped.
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
VALUES = [v for _, _, v, _ in E148.SHAPES]
NAME = r"(?:key|secret|token|passw(?:or)?d|passphrase|pwd|credentials?)"
WORD = r"[(]?[A-Za-z][A-Za-z0-9'-]{0,19}[)]?"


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
    for f in sorted(out.glob("e149-*.txt")):
        sid = f.stem
        kind = sid.split("-")[2][0]
        for raw in f.read_text(errors="replace").splitlines():
            line = re.sub(r"^\s*(?:[-*\u2022]\s+|\d{1,2}[.)]\s+)", "", raw).strip()   # a bullet or a number in front, if the writer put one
            if not line:
                continue
            if kind in "ua" and line.count("{{VALUE}}") != 1:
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
        if r["kind"] in "ua":
            r["shape"] = shape(text)
            text = text.replace("{{VALUE}}", VALUES[n % 40])
            n += 1
        r["denied"] = [call(g, text) for g in guards]
    json.dump({"guards": guards, "dropped": dropped, "rows": rows}, sys.stdout, indent=1)
    for kind in "uan":
        rs = [r for r in rows if r["kind"] == kind]
        print(kind, len(rs), [sum(r["denied"][i] for r in rs) for i in range(len(guards))], file=sys.stderr)


if __name__ == "__main__":
    main()
