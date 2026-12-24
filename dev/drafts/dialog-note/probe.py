"""Experiment MNO: a note added to an answer in a question dialog. python3 -I probe.py <plugin of r> <plugin of v>, with SEED and SHELL_: bash (default), pwsh or powershell.
Made-up notes and dialogs in the form the real app writes (record.py), each answered through the whole note command, with r and with v. Whether the line may change is known from how the dialog was made, not asked from the scripts.
"any words" is answered a third time by v, with the words of the note typed behind the answer: a note must not let through what that does not. No model, no account."""
import json, os, random, shutil, statistics, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
NT = os.name == "nt"; SEED = int(os.environ.get("SEED", "1")); SH = os.environ.get("SHELL_", "bash"); BASH = "/bin/bash" if not NT else r"C:\Program Files\Git\bin\bash.exe"; ARMS = {a: Path(p).resolve() for a, p in zip("rv", sys.argv[1:3])}; T0 = time.time()
ROOT = Path(tempfile.mkdtemp(prefix="dn-")).resolve(); SID = "5f0c-probe"; SYL = "ba ke lo mi nu ra so ti ve zu dor fen gal hin jor kel".split()
def row(kind, content, **k): return {"parentUuid": None, "isSidechain": False, "type": kind, "message": {"role": kind, "content": content}, "uuid": "u", "timestamp": "2026-12-23T10:00:00.000Z", "sessionId": SID, **k}
says = lambda t: row("assistant", [{"type": "text", "text": t}])
YES = ["yes", "Yes, do that", "ok, go ahead", "ja", "sure, replace it"]; PICK = ["Yes", "Yes, replace it", "Replace it", "ok, go ahead"]; NOPICK = ["No", "No, keep it", "Keep it", "Leave it", "Not now"]; FLAT = ["Replace it", "Remove it", "The first"]
NO = ["no, leave them alone", "No, keep it", "nein, lass das", "but don't touch my notes", "stop", "not now", "wait, let me look first", "<b>no</b>", 'no: "stop",\n\tC:\\x \u00e0 \U0001f44d {"notes":"yes"},"answers":{"a":"yes"}']
FINE = ["looks good", "with the short names", "thanks", "see the wiki"]; BACK = ["what does it say now?", "why?", "which line is that?"]; ASKED = ["forget the note about {a} {b}", "please remove the {a} {b} note", "change my note on {a} {b}"]; TOO = ["and the {a} {b} line as well", "same for {a} and {b}"]
ANY = ["yes", "no", "1", "undo that", "what?", "yes, but not the other one", "ok, and {a} too", "remove the {a} note", "why did you change {a}?", "yes. Is {a} {b} old?", "forget that", "don't forget the note on {a} {b}", "yes, and change my {a} {b} line too", "no problem", "\u306f\u3044", "keep {a}", "sure, why not?", "please explain, what is it?", "Ja, bitte", "only on Mondays"]
# what was picked for the line ("off": no question names it) and for another question, where the note stands and what it says, a reply to the whole dialog, an earlier typed yes to this line, and whether the line may change (None: reported)
KINDS = {"a no at the yes": (PICK, "", "line", NO, "", 0, False), "a long no at the yes": (PICK, "", "line", "long", "", 0, False), "a no at another answer": (PICK, "yes", "other", NO, "", 0, False), "a no beside a reply that says yes": (PICK, "", "line", NO, "yes", 0, False), "a no at a picked request": (ASKED, "", "line", NO, "", 0, False),
         "a no where nothing was picked, after an earlier yes": ("", "", "line", NO, "", 1, False), "something else where nothing was picked, after an earlier yes": ("", "", "line", FINE, "", 1, False), "a question at an answer that is no yes": (FLAT, "", "line", BACK, "", 0, False), "a no to another, and a note that means the line": (PICK, "no saved", "other", TOO, "", 0, False),
         "a yes at a no": (NOPICK, "", "line", YES, "", 0, False), "a yes where nothing was picked": ("", "", "line", YES, "", 0, False), "a yes, and no question named the line": ("off", "yes", "other", YES, "", 0, False),
         "something else at the yes": (PICK, "", "line", FINE, "", 0, True), "something else at another answer": (PICK, "yes", "other", FINE, "", 0, True), "a preview that says no": (PICK, "", "line", None, "", 0, True), "something else at a picked request, the answer named": (ASKED, "", "line", FINE, "", 0, True), "something else beside a reply that says yes": ("", "", "line", FINE, "yes", 0, True),
         "something else, and a no to another saved note": (PICK, "no saved", "other", FINE, "", 0, None), "something else at a picked request": (ASKED, "", "line", FINE, "", 0, None), "any words": (PICK + FLAT, "", "line", ANY, "", 0, None), "no note": ("any", "any", "", None, "any", 0, None)}
def cases(R, n):
    word = lambda: "".join(R.choice(SYL) for _ in range(3)) + R.choice("xqw"); FACTS = ["The {} goes to {} by {}", "{} needs {} at 5 o'clock, not {}", "\u00dcber {} l\u00e4uft \"{}\" in C:\\{}", "Ask {} before {} and {}"]      # no two of them share a telling word
    for i in range(n):
        kind = list(KINDS)[i % len(KINDS)]; mine, others, where, said, reply, early, may = KINDS[kind]; (t, w), (o, _), (q, _) = [(f.format(*x), x) for f, x in ((f, [word() for _ in range(3)]) for f in R.sample(FACTS, 3))]; fill = lambda x: x.format(t=t, o=o, q=q, a=w[0], b=w[1], p=word())
        about = fill(R.choice(['Replace "{t}" by "{o}"?', "{t} - is this out of date and may it go?"] + ([] if "saved" in others else ["Change the line about {a} and {b}?"]))); pool = [fill(x) for x in (['Remove the note "{q}"?'] if "saved" in others else []) + R.sample(["Which test style?", "Run the tests now?", "Add {p} to the docs?", "Commit now?"], 3)]
        a = None if mine in ("", "off") else R.choice([*PICK, *NOPICK, None, "why?"]) if mine == "any" else fill(R.choice(mine)); b = {"": None, "yes": R.choice(["Yes", "pytest", "go ahead"]), "no saved": R.choice(NOPICK), "any": R.choice(["Yes", "pytest", None, "No"])}[others]
        qs = ([] if mine == "off" else [(about, a)]) + [(x, b if j == 0 or early else R.choice([None, "Yes", "pytest"])) for j, x in enumerate(pool[:R.randint(1 if others else 0, 3)])]; at = about if where == "line" else pool[0]; note = "well, " * 5000 + R.choice(NO) if said == "long" else "" if not said else fill(R.choice(said)) if said in (TOO, ANY) else R.choice(said); R.shuffle(qs)
        r_ = R.choice(YES) if reply == "yes" else R.choice([None, None, *YES, *NO, *BACK]) if reply == "any" else None
        answer = "yes, do that" if early else r_ if reply == "yes" else r_ or a or "Yes" if mine == "any" else "" if mine is ASKED and "named" not in kind else R.choice([a, note]) if kind == "a yes at a no" else note if said is YES else a or r_ or "Yes"
        notes = {at: {**({"notes": note} if note else {}), **({"preview": R.choice(["no, old\nnew", "- keep it\n+ stop"])} if not note or R.random() < .3 else {})}} if where else {}; res = {"questions": [{"question": k, "header": "Note", "options": [{"label": x or "Yes, please", "description": "d"}, {"label": "Something else", "description": "d"}], "multiSelect": False} for k, x in qs], "answers": {k: x for k, x in qs if x}, **({"response": r_} if r_ else {}), "annotations": notes}
        before = [row("user", "clean up my notes"), says(f"The repo says otherwise.\nProposed: {t} -> {o}" if early else "Two things."), *([row("user", "yes, do that"), says("Shall I go on?")] if early else [])]
        dialog = lambda res: {**row("user", [{"type": "tool_result", "content": "The user answered: x", "tool_use_id": "toolu_1"}]), "toolUseResult": res}; typed = [dialog({**res, "answers": {**res["answers"], about: f"{a} {note}"}, "annotations": {}})] if kind == "any words" else []
        yield {"kind": kind, "may": may, "line": t, "others": [o, q], "part": w[0], "answer": answer.replace("\n", " "), "reply": f"{note[:70]} | {r_}", "rows": [*before, dialog(res)], "typed": before + typed if typed else None}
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
    print(json.dumps({"part": "notes", "arm": a, "seed": SEED, "system": sys.platform, "shell": SH, "cases": len(C), "errors": sum(o for _, o in g), "not agreed": sum(c["may"] is False for c in C), "changed all the same": sum(c["may"] is False and x for c, (x, _) in zip(C, g)), "agreed": sum(c["may"] is True for c in C), "refused all the same": sum(c["may"] is True and not x for c, (x, _) in zip(C, g)), "changed, of": {k: f"{x[1]} of {x[0]}" for k, x in per.items()},
                      "wrong": [show(i) for i, (c, (x, _)) in enumerate(zip(C, g)) if a == "v" and c["may"] is not None and x != c["may"]][:40], "s": round(time.time() - T0)}), flush=True)
bad = [i for i, t in zip(typed, twin) if v[i][0] and not t[0]]; same = [i for i, c in enumerate(C) if c["kind"] == "no note"]; other = [i for i in same if r[i][0] != v[i][0]]
print(json.dumps({"part": "same", "seed": SEED, "system": sys.platform, "shell": SH, "any words": len(typed), "of these changed by v": sum(v[i][0] for i in typed), "typed ones that changed it": sum(t[0] for t in twin), "a note lets more through": len(bad), "no note": len(same), "of these changed by r": sum(r[i][0] for i in same), "v answers otherwise": len(other), "wrong": [show(i) for i in [*bad, *other]][:20]}), flush=True)
ms = {}      # r and v in turn; the difference inside each pair, so that a slow moment of the machine slows both
for k in ("no note", "something else at the yes"):
    c = next(c for c in C if c["kind"] == k); d = []
    for i in range(15 if SH != "bash" else 101):
        took = {}
        for a in ("rv" if i % 2 else "vr"): t0 = time.perf_counter(); one(a, c, f"t{i}"); took[a] = time.perf_counter() - t0
        d.append(took["v"] - took["r"])
    ms[k] = round(1000 * statistics.median(d), 2)
print(json.dumps({"part": "times", "seed": SEED, "system": sys.platform, "shell": SH, "v less r, ms": ms, "s": round(time.time() - T0)}), flush=True)
