#!/usr/bin/env python3
"""Experiment 308, before the run: do the old and the new guard read the same out of made-up texts? Usage: compare_guard.py OLD NEW SEED COUNT

Each text goes through the parser (tool, path, command, folder, content) and the unescaping of both guards, in the bash of this machine, with no
language set and with a UTF-8 one. Every answer must be the same, byte for byte. A third guard with a fault put in on purpose must be found out.
It writes only into a folder of its own that Python makes and takes away again."""
import json, os, random, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

OLD, NEW, SEED, COUNT = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
WIN = os.name == "nt"; BASH = r"C:\Program Files\Git\bin\bash.exe" if WIN else "/bin/bash"; END = "\x1e"      # END stands between two texts and two answers
UTF8 = "en_US.UTF-8" if sys.platform == "darwin" else "C.UTF-8"
r = random.Random(SEED)
BITS = ['"', "\\", "\\\\", '\\"', '\\\\"', '\\\\\\"', "\n", "\t", "\r", " ", "a", "n", "r", "t", "u", "content", '"content":', '":"', "{", "}", "é", "\u2028", "\u2014", "\u2192",
        "\u200b", "\u00a0", "'", "`", "x" * 30, "y" * 700, "\\n", "\\r", "\\u2014", "\\u200b", "\\u200B", "\\u2066", "\\ufeff", "\\u00ad", "\\u3000", "\\u2192", "\\u003c", "\\u003E",
        "\\u00f6", "\\u12", "\x7f", "\x01", "*", "?", "[a]", "$x", "."]
junk = lambda n: "".join(r.choice(BITS) for _ in range(r.randint(0, n)))

def text():
    n = r.choice([3, 8, 20, 80]); tool = r.choice(["Write", "Edit", "MultiEdit", "Bash", "NotebookEdit"]); at = "/h/.claude/rules/a.md"
    given = {"Write": lambda: {"file_path": at, "content": junk(n)}, "Edit": lambda: {"file_path": "C:\\u\\.claude\\rules\\a.md", "old_string": junk(5), "new_string": junk(n)},
             "MultiEdit": lambda: {"file_path": at, "edits": [{"old_string": junk(4), "new_string": junk(n)} for _ in range(3)]},
             "Bash": lambda: {"command": junk(n), "description": junk(4)}, "NotebookEdit": lambda: {"notebook_path": at, "new_source": junk(n)}}[tool]()
    t = json.dumps({"session_id": "s", "cwd": junk(2), "tool_name": tool, "tool_input": given}, ensure_ascii=r.random() < .5, indent=r.choice([None, 2]))
    if r.random() < .15: t = junk(40)                                                                  # no JSON at all
    if r.random() < .1: t = t.replace("\\u007f", "\x7f").replace("\\u0001", "\x01")                    # the two signs bash 3.2 uses itself
    return t.replace(END, "")

LOOP = r'''
n=0
while IFS= read -r -d $'\x1e' INPUT; do
  LT=""; GT=""; [ $((n % 3)) != 1 ] || { LT="<"; GT=">"; }; n=$((n + 1))
  parse; printf '%s\n' "T$TOOL" "P$TARGET" "C$CMD" "W$CWD" "X$TEXT"
  unescape "$TEXT$CMD"; printf 'U%s\n' "$OUT"; unescape "$INPUT"; printf 'V%s\036' "$OUT"
done
'''

with tempfile.TemporaryDirectory() as d:
    d = Path(d); texts = [text() for _ in range(COUNT)]; feed = "".join(t + END for t in texts).encode("utf-8")
    def functions(guard):      # all of the guard up to where it begins to act
        s = Path(guard).read_text(encoding="utf-8"); mark = '\nif [ "${1:-}" = "--parse" ]'; assert s.count(mark) == 1; return s[:s.index(mark)] + "\n"
    new = functions(NEW); fast = r"i*[!\\]\\|i*[!\\]\\\\\\)"; assert new.count(fast) == 1
    arms = {"old": functions(OLD), "new": new, "faulty": new.replace(fast, r"i*\\)")}
    for name, s in arms.items(): (d / f"{name}.sh").write_bytes((s + LOOP).encode("utf-8"))      # as bytes: Python on Windows would write its own line ends
    def answers(job):
        name, lang = job; p = subprocess.run([BASH, str(d / f"{name}.sh")], input=feed, capture_output=True, env={**({k: v for k, v in os.environ.items() if k.upper() in ("SYSTEMROOT", "TEMP", "TMP")} if WIN else {}), "PATH": "/usr/bin:/bin", "HOME": str(d), "LANG": lang})
        return p.stdout.split(END.encode())[:-1], p.stderr.decode("utf-8", "replace")
    jobs = [(name, lang) for lang in ("C", UTF8) for name in arms]
    with ThreadPoolExecutor(3) as ex: got = dict(zip(jobs, ex.map(answers, jobs)))

print(subprocess.run([BASH, "--version"], capture_output=True, text=True).stdout.split("\n")[0], "seed", SEED); bad = 0
for lang in ("C", UTF8):
    old, new, faulty = (got[(name, lang)][0] for name in arms); whole = len(old) == len(new) == len(faulty) == COUNT
    differ = [i for i in range(min(len(old), len(new))) if old[i] != new[i]]; found = sum(a != b for a, b in zip(old, faulty)); quiet = got[("old", lang)][1] == got[("new", lang)][1]
    print(f"{lang}: {len(old)} and {len(new)} of {COUNT} answered, {len(differ)} differ; the faulty guard was found out in {found}; the same error text: {quiet}")
    for i in differ[:5]: print("  text", ascii(texts[i])[:600]); print("  old ", ascii(old[i])[:600]); print("  new ", ascii(new[i])[:600])
    if not quiet: print(ascii(got[("old", lang)][1])[:500]); print(ascii(got[("new", lang)][1])[:500])
    bad += not whole or bool(differ) or not found or not quiet
sys.exit(bool(bad))
