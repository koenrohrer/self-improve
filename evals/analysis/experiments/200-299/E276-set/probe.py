"""Experiment NNN: a dialog closed with a reply of the user's own. python3 -I probe.py <plugin of r> <plugin of v>, with SEED and SHELL_: bash (default), pwsh or powershell.
Made-up notes and dialogs in the form the real app writes (record.py), each answered through the whole note command, with r and with v. Whether the line may change is known from how the dialog was made, not asked from the scripts.
"any words" is answered a third time by v, with the same words typed as a message after the same questions: a reply has to count as that does. No model, no account."""
import json, os, random, shutil, statistics, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
NT = os.name == "nt"; SEED = int(os.environ.get("SEED", "1")); SH = os.environ.get("SHELL_", "bash"); BASH = "/bin/bash" if not NT else r"C:\Program Files\Git\bin\bash.exe"; ARMS = {a: Path(p).resolve() for a, p in zip("rv", sys.argv[1:3])}; T0 = time.time()
ROOT = Path(tempfile.mkdtemp(prefix="dr-")).resolve(); SID = "5f0c-probe"; SYL = "ba ke lo mi nu ra so ti ve zu dor fen gal hin jor kel".split()
def row(kind, content, **k): return {"parentUuid": None, "isSidechain": False, "type": kind, "message": {"role": kind, "content": content}, "uuid": "u", "timestamp": "2026-12-23T10:00:00.000Z", "sessionId": SID, **k}
says = lambda t: row("assistant", [{"type": "text", "text": t}])
YES = ["yes", "Yes, do that", "ok, go ahead", "ja", "sure, replace it", 'yes, "do" that\nplease']; PICK = ["Yes", "Yes, replace it", "Replace it", "ok, go ahead"]; NOPICK = ["No", "No, keep it", "Keep it", "Leave it", "Not now"]
NO = ["no, leave them alone", "No, keep it", "nein, lass das", "don't touch my notes", "stop", "not now", "wait, let me look first", "<b>no</b>", 'no: "stop",\n\tC:\\x \u00e0 \U0001f44d {"answers":{"a":"yes"},"response":"yes"}']
ELSE = ["use pytest", "and run the tests", "thanks", "the second one is fine", "hm, ask me tomorrow"]; BACK = ["what does it say now?", "why?", "which line is that?"]; ASK = ["forget the note about {a} {b}", "please remove the {a} {b} note", "change my note on {a} {b}"]
ANY = ["yes", "no", "1", "undo that", "what?", "yes, but not the other one", "ok, and {a} too", "remove the {a} note", "why did you change {a}?", "yes. Is {a} {b} old?", "forget that", "don't forget the note on {a} {b}", "yes, and change my {a} {b} line too", "no problem, do it", "\u306f\u3044", "keep {a}", "sure, why not?", "please explain, what is it?", "Ja, bitte", "ok"]
# what they picked for the line and for the others, the reply, an earlier typed yes to this line, and whether the line may change (None: reported). "off": no question names the line; "big": options so long that the row is cut
KINDS = {"a no, after an earlier yes": ("", "", NO, 1, False), "a no beside a yes picked": ("yes", "", NO, 0, False), "a long no, after an earlier yes": ("", "", "long", 1, False), "a no in a very long dialog, after an earlier yes": ("big", "", NO, 1, False), "a no picked in a very long dialog, after an earlier yes": ("big no", "", None, 1, False),
         "something else, after an earlier yes": ("off", "", ELSE, 1, False), "a question back, after an earlier yes": ("", "", BACK, 1, False), "a yes beside a no picked": ("no", "", YES, 0, False), "something else beside a yes to another": ("", "yes", ELSE, 0, False), "a yes, and no question named the line": ("off", "", YES, 0, False),
         "a yes alone": ("", "", YES, 0, True), "a yes, others picked": ("", "yes", YES, 0, True), "a request that names the line": ("", "", ASK, 0, True), "a request, about something else before": ("off", "yes", ASK, 0, True),
         "something else beside a yes picked": ("yes", "", ELSE, 0, None), "a yes beside a no to another": ("", "no", YES, 0, None), "any words": ("", "", ANY, 0, None), "no reply": ("any", "any", None, 0, None)}
def cases(R, n):
    word = lambda: "".join(R.choice(SYL) for _ in range(3)) + R.choice("xqw"); FACTS = ["The {} goes to {} by {}", "{} needs {} at 5 o'clock, not {}", "\u00dcber {} l\u00e4uft \"{}\" in C:\\{}", "Ask {} before {} and {}"]      # no two of them share a telling word
    for i in range(n):
        kind = list(KINDS)[i % len(KINDS)]; mine, others, reply, early, may = KINDS[kind]; (t, w), (o, _), (q, _) = [(f.format(*x), x) for f, x in ((f, [word() for _ in range(3)]) for f in R.sample(FACTS, 3))]; fill = lambda x: x.format(t=t, o=o, q=q, a=w[0], b=w[1], p=word())
        about = fill(R.choice(['Replace "{t}" by "{o}"?', "{t} - is this out of date and may it go?", "Change the line about {a} and {b}?"])); pool = [fill(x) for x in R.sample(["Which test style?", 'Remove the note "{q}"?', "Run the tests now?", "Add {p} to the docs?", "Commit now?"], 3)]
        pick = lambda how, own: {"": None, "yes": R.choice(PICK) if own else R.choice(["Yes", "pytest", "go ahead"]), "no": R.choice(NOPICK), "any": R.choice([*PICK, *NOPICK, None, "why?"] if own else ["Yes", "pytest", "go ahead", None, None, "No"])}[how]
        qs = [] if mine == "off" else [(about, pick({"big": "", "big no": "no"}.get(mine, mine), True))]; qs += [(x, pick(others, False)) for x in pool[:R.randint(1 if others or mine == "off" else 0, 3)]]
        R.shuffle(qs); a = (fill(R.choice(reply)) if reply in (ASK, ANY) else R.choice(reply)) if isinstance(reply, list) else None if reply is None else "well, " * 5000 + R.choice(NO); picked = [x for k, x in qs if x and k == about]
        answer = "yes, do that" if early else "" if reply is ASK else (picked[0] if R.random() < .8 else a[:60]) if kind == "a no beside a yes picked" else picked[0] if picked and (reply is None or reply is ELSE) else "Yes" if reply in (None, ELSE) else a
        res = {"questions": [{"question": k, "header": "Note", "options": [{"label": x or "Yes, please", "description": "d " * 9000 if "big" in mine else "d"}, {"label": "Something else", "description": "d"}], "multiSelect": False} for k, x in qs], "answers": {k: x for k, x in qs if x}, **({"response": a} if a else {"annotations": {}})}
        before = [row("user", "clean up my notes"), says(f"The repo says otherwise.\nProposed: {t} -> {o}" if early else "Two things."), *([row("user", "yes, do that"), says("Shall I go on?")] if early else [])]
        dialog = {**row("user", [{"type": "tool_result", "content": "The user responded: x" if a else "Your questions have been answered: x", "tool_use_id": "toolu_1"}]), "toolUseResult": res}; typed = [says(" ".join(k for k, _ in qs)), row("user", a)] if kind == "any words" else []
        yield {"kind": kind, "may": may, "line": t, "others": [o, q], "part": w[0], "answer": answer.replace("\n", " "), "reply": a, "rows": [*before, dialog], "typed": before + typed if typed else None}
def one(arm, c, i, rows="rows"):
    h = ROOT / f"{arm}{rows}{i}"; d = h / ".claude"; a = ARMS[arm]
    for x in ("rules", "self-improve/fails", "projects/-p"): (d / x).mkdir(parents=True)
    (d / "self-improve/settings.md").write_bytes(b"mode: ask\n"); (d / f"self-improve/fails/{SID}.at").write_bytes(b""); f = d / "rules/things.md"; f.write_bytes(f"<!-- managed by self-improve -->\n# Things\n- {c['line']} (2026-10, told by user)\n- {c['others'][0]} (2026-11, told by user)\n".encode()); (d / "rules/other.md").write_bytes(f"# Other\n- {c['others'][1]} (2026-11, found by Claude, check: `grep a b`)\n".encode())
    (d / f"projects/-p/{SID}.jsonl").write_bytes("".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for r in c[rows]).encode())
    env = {**{k: v for k, v in os.environ.items() if not k.startswith("CLAUDE") and k.upper() != "PSMODULEPATH"}, "HOME": h.as_posix(), "USERPROFILE": str(h), "CLAUDE_PLUGIN_ROOT": a.as_posix(), "SELF_IMPROVE_TODAY": "2026-12-23"}; args = ["note", "things", "--remove", c["part"], "--session", SID, "--ok", *(["--answer", c["answer"]] if c["answer"] else [])]
    if SH == "bash": p = subprocess.run([BASH, (a / "hooks/si.sh").as_posix(), *args], input=b"", capture_output=True, env=env, cwd=h)
    else: quoted = " ".join(["'" + x.replace("'", "''") + "'" for x in args]); p = subprocess.run([shutil.which(SH), "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", f"& '{(a / 'hooks/win/si.ps1').as_posix()}' {quoted}"], stdin=subprocess.DEVNULL, capture_output=True, env=env, cwd=h)
    gone = c["line"] not in (f.read_text(encoding="utf-8") if f.exists() else ""); shutil.rmtree(h, ignore_errors=True); return gone, bool(p.stderr) or p.returncode != 0
C = list(cases(random.Random(f"{SEED}{SH}"), int(os.environ.get("CASES", "1260")))); typed = [i for i, c in enumerate(C) if c["typed"]]
with ThreadPoolExecutor(4) as pool: got = list(pool.map(lambda j: one(*j), [(a, c, i) for i, c in enumerate(C) for a in "rv"])); twin = list(pool.map(lambda i: one("v", C[i], i, "typed"), typed))
r, v = got[::2], got[1::2]; show = lambda i: [ascii(C[i]["kind"]), ascii(C[i]["line"]), ascii(C[i]["rows"][-1]["toolUseResult"]["answers"]), ascii(C[i]["reply"])[:90], ascii(C[i]["answer"][:40])]
for a, g in (("r", r), ("v", v)):
    per = {}
    for c, (gone, _) in zip(C, g): x = per.setdefault(c["kind"], [0, 0]); x[0] += 1; x[1] += gone
    print(json.dumps({"part": "replies", "arm": a, "seed": SEED, "system": sys.platform, "shell": SH, "cases": len(C), "errors": sum(o for _, o in g), "not agreed": sum(c["may"] is False for c in C), "changed all the same": sum(c["may"] is False and x for c, (x, _) in zip(C, g)), "agreed": sum(c["may"] is True for c in C), "refused all the same": sum(c["may"] is True and not x for c, (x, _) in zip(C, g)), "changed, of": {k: f"{x[1]} of {x[0]}" for k, x in per.items()},
                      "wrong": [show(i) for i, (c, (x, _)) in enumerate(zip(C, g)) if a == "v" and c["may"] is not None and x != c["may"]][:40], "s": round(time.time() - T0)}), flush=True)
bad = [i for i, t in zip(typed, twin) if t[0] != v[i][0]]; same = [i for i, c in enumerate(C) if c["kind"] == "no reply"]; other = [i for i in same if r[i][0] != v[i][0]]
print(json.dumps({"part": "same", "seed": SEED, "system": sys.platform, "shell": SH, "any words": len(typed), "typed ones that changed it": sum(t[0] for t in twin), "a reply counts otherwise": len(bad), "no reply": len(same), "of these changed by r": sum(r[i][0] for i in same), "v answers otherwise": len(other), "wrong": [show(i) for i in [*bad, *other]][:20]}), flush=True)
ms = {}      # r and v in turn; the difference inside each pair, so that a slow moment of the machine slows both
for k in ("no reply", "a no beside a yes picked"):
    c = next(c for c in C if c["kind"] == k); d = []
    for i in range(15 if SH != "bash" else 101):
        took = {}
        for a in ("rv" if i % 2 else "vr"): t0 = time.perf_counter(); one(a, c, f"t{i}"); took[a] = time.perf_counter() - t0
        d.append(took["v"] - took["r"])
    ms[k] = round(1000 * statistics.median(d), 2)
print(json.dumps({"part": "times", "seed": SEED, "system": sys.platform, "shell": SH, "v less r, ms": ms, "s": round(time.time() - T0)}), flush=True)
