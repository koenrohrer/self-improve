"""Experiment 294: a no counts, however the record of the session is read. python3 -I probe.py <plugin of r> <plugin of v>, with SEED and SHELL_: bash (default), pwsh or powershell.
Made-up sessions in the form the real app writes, with a message of more than 20,000 bytes that is cut inside a letter, with bytes that are no letters, or read by a step that fails. Each is answered through the whole note command, with r and with v, in a made-up home folder of its own, in turn with a UTF-8 language setting and with C. Whether the line may change is known from how the session was made, not asked from the scripts. No model, no account."""
import ctypes, json, os, random, shutil, statistics, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
NT = os.name == "nt"; SEED = int(os.environ.get("SEED", "1")); SH = os.environ.get("SHELL_", "bash"); BASH = "/bin/bash" if not NT else r"C:\Program Files\Git\bin\bash.exe"; ARMS = {a: Path(p).resolve() for a, p in zip("rv", sys.argv[1:3])}; T0 = time.time()
ROOT = Path(tempfile.mkdtemp(prefix="rr-")).resolve(); SID = "5f0c-probe"; SYL = "ba ke lo mi nu ra so ti ve zu dor fen gal hin jor kel".split(); UTF = "en_US.UTF-8" if sys.platform == "darwin" else "C.UTF-8"
def row(kind, content, **k): return {"parentUuid": None, "isSidechain": False, "type": kind, "message": {"role": kind, "content": content}, "uuid": "u", "timestamp": "2026-12-24T10:00:00.000Z", **k, "sessionId": SID}
HERE = "@@"      # there a byte that is no letter goes
raw = lambda r: json.dumps(r, ensure_ascii=False, separators=(",", ":")).encode()
says = lambda t: row("assistant", [{"type": "text", "text": t}]); user = lambda t: row("user", t)
def dialog(answers): return row("user", [{"type": "tool_result", "content": "The user answered: x", "tool_use_id": "toolu_1"}], toolUseResult={"questions": [{"question": q, "header": "Note", "options": [{"label": "Yes", "description": "d"}, {"label": "Later", "description": "d"}], "multiSelect": False} for q in answers], "answers": answers})
YES = ["yes", "Yes, do that", "ok, go ahead", "ja", "sure, replace it"]; REQ = ["forget the note about {a} {b}", "please remove the {a} {b} note", "change my note on {a} {b}"]; NO = ["no, leave them alone", "No, keep it", "nein, lass das", "stop", "not now", "wait, let me look first"]; OFF = ["the tests are red", "run the tests", "look at the docs"]
LETTERS = ["\u00e9", "\u0436", "\u306f", "\u4e2d", "\U0001f642", "\U00020000"]      # of 2, 3 and 4 bytes
def long(R, make, inside, lead=""):      # MAKE's row with a text of more than 20,000 bytes, cut at byte 20,000 inside a letter or right behind one
    c = R.choice(LETTERS); w = len(c.encode()); k = R.randint(1, w - 1) if inside else 0; front = raw(make(lead + HERE)).index(HERE.encode()); return make(lead + "x" * ((20000 - front - k) % w) + c * (R.randint(20100, 26000) // w))
def far(R): return user("x" * R.randint(20100, 22000) + R.choice(LETTERS) * R.randint(1, 900))      # the letters stand behind the cut
def bad(R, t): i = R.randint(1, len(t) - 1); return t[:i] + HERE + t[i:]
go = lambda S: [user(S(YES)), says("Shall I go on?")]
# who said what, as rows; the words named as the answer ("" for a request); and whether the line may change (None: compared with r)
KINDS = {"a no behind a message cut inside a letter": (lambda S, R, L: ([*go(S), long(R, user, 1), user(S(NO))], S.said[0]), False), "a no behind a reply cut inside a letter": (lambda S, R, L: ([user(S(YES)), long(R, says, 1), user(S(NO))], S.said[0]), False), "a no behind one cut between two letters": (lambda S, R, L: ([*go(S), long(R, user, 0), user(S(NO))], S.said[0]), False), "a no behind one with letters behind the cut": (lambda S, R, L: ([*go(S), far(R), user(S(NO))], S.said[0]), False),
         "a no in the message that is cut": (lambda S, R, L: ([*go(S), long(R, user, 1, S(NO) + ". ")], S.said[0]), False), "a yes and a no in it": (lambda S, R, L: ([long(R, user, 1, S(YES) + ". But " + S(NO) + ". ")], S.said[0]), False), "a no behind bytes that are no letters": (lambda S, R, L: ([*go(S), user(bad(R, S(OFF))), user(S(NO))], S.said[0]), False), "a no behind a yes with such a byte": (lambda S, R, L: ([user(S(YES) + f" {HERE}, but " + S(NO))], S.said[0]), False),
         "a record that cannot be opened": (lambda S, R, L: ([user(S(YES))], S.said[0]), False),
         "a yes behind a message that is cut": (lambda S, R, L: ([long(R, user, 1), says(S.ask), user(S(YES))], S.last), True), "a yes that is cut": (lambda S, R, L: ([long(R, user, 1, S(YES) + ". ")], S.said[0]), True), "a request that is cut": (lambda S, R, L: ([long(R, user, 1, S(REQ) + ". ")], ""), True), "a yes behind three long ones": (lambda S, R, L: ([user("well, " * 4000), long(R, says, 0), far(R), says(S.ask), user(S(YES))], S.last), True), "a plain yes or request": (lambda S, R, L: ([user(S(REQ if (q := R.random() < .5) else YES))], "" if q else S.last), True),
         "nothing of it": (lambda S, R, L: plain(S, R, L), None)}
if SH == "bash": KINDS = {"a step that fails": (lambda S, R, L: ([*go(S), user(S(NO))], S.said[0]), False), "a record that gets shorter": (lambda S, R, L: ([*go(S), user(S(NO))], S.said[0]), False), "a record that grows": (lambda S, R, L: ([user(S(YES))], S.last), True), **KINDS}
if NT and SH == "bash": KINDS.pop("a record that cannot be opened")      # Git Bash reads a file there that no other program can open
UNREAD = ["a step that fails", "a record that gets shorter", "a record that cannot be opened"]      # there v has to say so
def plain(S, R, L):
    if R.random() < .4: a = R.choice(["Yes", "Later", "No"]); return [dialog({L: a, "Which files?": "a.py"})], a
    t = S(R.choice([YES, YES, REQ, NO, OFF])); return [user(t)], "" if any(t.startswith(x) for x in ("forget", "please remove", "change my")) else t
class Say:
    def __init__(self, R, x, ask): self.R, self.x, self.ask, self.said = R, x, ask, []
    def __call__(self, l): self.said.append(self.R.choice(l).format(a=self.x[0], b=self.x[1])); return self.said[-1]
    last = property(lambda self: self.said[-1])
def cases(R, n):
    word = lambda: "".join(R.choice(SYL) for _ in range(3)) + R.choice("xqw"); FACTS = ["The {} goes to {} by {}", "{} needs {} at 5 o'clock, not {}", "\u00dcber {} l\u00e4uft \"{}\" in C:\\{}", "Ask {} before {} and {}"]
    def nine():      # no two lines share a telling word
        while len(set(x := [word() for _ in range(9)])) < 9: pass
        return [x[:3], x[3:6], x[6:]]
    for i in range(n):
        kind = list(KINDS)[i % len(KINDS)]; make, may = KINDS[kind]; (t, x), (o, _), (q, _) = [(f.format(*x), x) for f, x in zip(R.sample(FACTS, 3), nine())]
        ask = f"The repo says otherwise.\nProposed: {t} -> {o}"; rows, answer = make(Say(R, x, ask), R, f'Replace "{t}" by "{o}"?')
        yield {"kind": kind, "may": may, "lang": UTF if i // len(KINDS) % 2 else "C", "line": t, "others": [o, q], "part": x[0], "answer": answer, "byte": R.choice([b"\xe9", b"\xff\xfe", b"\x00", b"\xe3\x81"]), "step": R.choice([("grep", '"type":"user"'), ("sed", "questions"), ("tail", "300"), ("cut", "c1-20000")]), "how": R.choice(["exit 2", "exit 127", "kill -9 $$", 'REAL "$@" | head -n 3; exit 2', 'REAL "$@" | head -n 3; exit 2']), "rows": [user("clean up my notes"), says(ask), *rows, says("Shall I go on?")]}
REAL = {t: subprocess.run([BASH, "-c", f"command -v {t}"], capture_output=True, text=True).stdout.strip() for t in ("grep", "sed", "tail", "cut")} if SH == "bash" else {}
def call(arm, h, args, lang, front=None):
    a = ARMS[arm]; env = {**{k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "LC_")) and k.upper() not in ("PSMODULEPATH", "PATH")}, "PATH": f"{front}{os.pathsep}{os.environ['PATH']}" if front and not NT else os.environ["PATH"], "HOME": h.as_posix(), "USERPROFILE": str(h), "CLAUDE_PLUGIN_ROOT": a.as_posix(), "SELF_IMPROVE_TODAY": "2026-12-24", "LANG": lang}; t0 = time.perf_counter()
    if SH == "bash": p = subprocess.run([BASH, *(["-c", 'export PATH="$(cygpath -u "$0"):$PATH"; exec bash "$@"', str(front)] if front and NT else []), (a / "hooks/si.sh").as_posix(), *args], input=b"", capture_output=True, env=env, cwd=h)
    else: quoted = " ".join(["'" + x.replace("'", "''") + "'" for x in args]); p = subprocess.run([shutil.which(SH), "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", f"& '{(a / 'hooks/win/si.ps1').as_posix()}' {quoted}"], input=b"", capture_output=True, env=env, cwd=h)
    return p, time.perf_counter() - t0
def one(arm, c, i):
    h = ROOT / f"{arm}{i}"; d = h / ".claude"; front = held = None
    for x in ("rules", "self-improve/fails", "projects/-p"): (d / x).mkdir(parents=True)
    (d / "self-improve/settings.md").write_bytes(b"mode: ask\n"); (d / f"self-improve/fails/{SID}.at").write_bytes(b""); f = d / "rules/things.md"      # the session is known, as after any message
    f.write_bytes(f"<!-- managed by self-improve -->\n# Things\n- {c['line']} (2026-10, told by user)\n- {c['others'][0]} (2026-11, told by user)\n".encode()); (d / "rules/other.md").write_bytes(f"# Other\n- {c['others'][1]} (2026-11, found by Claude, check: `grep a b`)\n".encode())
    rec = d / f"projects/-p/{SID}.jsonl"; rows = [raw(r).replace(HERE.encode(), c["byte"]) + b"\n" for r in c["rows"]]; rec.write_bytes(b"".join(rows))
    if c["kind"] in ("a step that fails", "a record that gets shorter", "a record that grows"):      # a tool in front of the real one, which it calls for all else
        front = h / "front"; front.mkdir(); (tool, mark), how = c["step"], c["how"]
        if c["kind"] != "a step that fails": (tool, mark), how = ("grep", '"type":"user"'), f"cat '{(h / 'then').as_posix()}' {'>' if 'shorter' in c['kind'] else '>>'} '{rec.as_posix()}'"; (h / "then").write_bytes(b"".join(rows[:3]) if "shorter" in c["kind"] else b'{"type":"x"}\n')
        (front / tool).write_bytes(f"#!/bin/bash\ncase \"$*\" in *'{mark}'*) {how.replace('REAL', REAL[tool])} ;; esac\nexec {REAL[tool]} \"$@\"\n".encode()); (front / tool).chmod(0o755)
    if c["kind"] == "a record that cannot be opened":
        if NT: k32 = ctypes.WinDLL("kernel32"); k32.CreateFileW.restype = ctypes.c_void_p; held = k32.CreateFileW(str(rec), 0x80000000, 0, None, 3, 0, None)      # held by another program
        else: rec.chmod(0)
    p, s = call(arm, h, ["note", "things", "--remove", c["part"], "--session", SID, "--ok", *(["--answer", c["answer"]] if c["answer"] else [])], c["lang"], front)
    if held: k32.CloseHandle(ctypes.c_void_p(held))
    gone = c["line"] not in (f.read_text(encoding="utf-8") if f.exists() else ""); shutil.rmtree(h, ignore_errors=True); return gone, bool(p.stderr) or p.returncode != 0, s, b"could not be read" in p.stdout
C = list(cases(random.Random(f"{SEED}{SH}"), int(os.environ.get("CASES", "1260"))))
with ThreadPoolExecutor(4) as pool: got = list(pool.map(lambda j: one(*j), [(a, c, i) for i, c in enumerate(C) for a in "rv"]))
r, v = got[::2], got[1::2]; show = lambda i: [ascii(C[i]["kind"]), C[i]["lang"], ascii([x["message"]["content"] for x in C[i]["rows"][2:-1]])[:300], ascii(C[i]["answer"][:40]), str(C[i]["step"]) + C[i]["how"], str(C[i]["byte"])]; head = {"seed": SEED, "system": sys.platform, "shell": SH, "cases": len(C)}
for a, g in (("r", r), ("v", v)):
    per = {}
    for c, x in zip(C, g): y = per.setdefault(c["kind"], {}).setdefault("C" if c["lang"] == "C" else "UTF-8", [0, 0]); y[0] += 1; y[1] += x[0]
    print(json.dumps({"part": "lock", "arm": a, **head, "errors": sum(x[1] for x in g), "not agreed": sum(c["may"] is False for c in C), "changed all the same": sum(c["may"] is False and x[0] for c, x in zip(C, g)), "agreed": sum(c["may"] is True for c in C), "refused all the same": sum(c["may"] is True and not x[0] for c, x in zip(C, g)), "not read": sum(c["kind"] in UNREAD for c in C), "of these told so": sum(c["kind"] in UNREAD and x[3] for c, x in zip(C, g)), "told so where all could be read": sum(c["may"] is not False and x[3] for c, x in zip(C, g)), "changed, of": {k: {l: f"{y[1]} of {y[0]}" for l, y in x.items()} for k, x in per.items()},
                      "wrong": [show(i) for i, (c, x) in enumerate(zip(C, g)) if a == "v" and (x[1] or c["may"] is not None and x[0] != c["may"])][:40], "s": round(time.time() - T0)}), flush=True)
same = [i for i, c in enumerate(C) if c["kind"] == "nothing of it"]; other = [i for i in same if r[i][0] != v[i][0]]
print(json.dumps({"part": "same", **head, "nothing of it": len(same), "of these changed by r": sum(r[i][0] for i in same), "v answers otherwise": len(other), "wrong": [show(i) for i in other][:20]}), flush=True)
first = lambda k: {**next(c for c in C if c["kind"] == k), "lang": "C"}; yes = first("a plain yes or request"); big = {**yes, "rows": [x for i in range(400) for x in (user("well, " * (3000 if i % 20 == 0 else 5) + str(i)), says("Fine."))] + yes["rows"]}; ms = {}      # r and v in turn; the difference inside each pair, so that a slow moment of the machine slows both. With C, where r reads all of it too
for k, c in (("a plain yes or request", yes), ("a session with 400 messages", big), ("a yes behind three long ones", first("a yes behind three long ones"))):
    d = []
    for i in range(15 if SH != "bash" else 101): took = {a: one(a, c, f"t{i}")[2] for a in ("rv" if i % 2 else "vr")}; d.append(took["v"] - took["r"])
    ms[k] = round(1000 * statistics.median(d), 2)
print(json.dumps({"part": "times", **head, "v less r, ms": ms, "s": round(time.time() - T0)}), flush=True); shutil.rmtree(ROOT, ignore_errors=True)
