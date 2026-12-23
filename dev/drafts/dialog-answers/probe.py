"""Experiment NNN: each answer of a dialog belongs to its question. python3 -I probe.py <plugin of r> <plugin of v>, with SEED; SHELLS=bash (default) or pwsh, powershell.
Made-up notes and dialogs in the form the real app writes (record.py), each answered through the whole note command, with r and with v. Whether the line may change is known from how the dialog was made, not asked from the scripts.
One question is about the line, up to three are about something else; in random order, picked, typed, several at once or left open. No model, no account."""
import json, os, random, shutil, statistics, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
NT = os.name == "nt"; SEED = int(os.environ.get("SEED", "1")); BASH = "/bin/bash" if not NT else r"C:\Program Files\Git\bin\bash.exe"; ARMS = {a: Path(p).resolve() for a, p in zip("rv", sys.argv[1:3])}; T0 = time.time()
ROOT = Path(tempfile.mkdtemp(prefix="da-")).resolve(); SID = "5f0c-probe"; SYL = "ba ke lo mi nu ra so ti ve zu dor fen gal hin jor kel".split()
def row(kind, content, **k): return {"parentUuid": None, "isSidechain": False, "type": kind, "message": {"role": kind, "content": content}, "uuid": "u", "timestamp": "2026-12-23T10:00:00.000Z", "sessionId": SID, **k}
def cases(R, n):
    word = lambda: "".join(R.choice(SYL) for _ in range(3)) + R.choice("xqw")
    def fact(): w = [word() for _ in range(3)]; return R.choice(["The {} goes to {} by {}", "{} needs {} at 5 o'clock, not {}", "\u00dcber {} l\u00e4uft \"{}\" in C:\\{}", "Ask {} before {} and {}"]).format(*w), w
    YES = ["Yes", "Yes, replace it", "Replace it", "ok, go ahead", "Ja"]; NO = ["No", "No, keep it", "Keep it", "Leave it", "Not now", "Later", "Skip", "Don't change it"]; VAGUE = ["Later", "I am not there yet", "what does it say now?", "hm", "ask me tomorrow"]
    # what is asked about the line (whole: the line in full; parts: two of its words) and about something else (clear: nothing in it can mean the line; points: it may mean it)
    WHOLE = ['Replace "{t}" by "{o}"?', 'You told me "{t}". The repo says otherwise. Change it?', "{t} - is this out of date and may it go?"]; PARTS = ["Change the line about {a} and {b}?", "Yes, replace the {a} line by {b}?"]
    CLEAR = ["Which test style?", 'Remove the note "{o}"?', "Run the tests now?", "Add {p} to the docs?", 'Replace "{o}" by "{q}"?', "Commit now?"]; POINTS = ["And the first one?", "Really change it?", "Do both now?", "Is {a} still in use?", "Change any of my notes?", 'Is "{t}" what you want to lose?']
    KINDS = {"agreed": (YES, "yes no", True), "agreed, with a no to something else": (YES, "no", True), "agreed, asked with parts of the line": (YES, "yes", True), "agreed, parts, with a no to something else": (YES, "no", None), "agreed, a no that may mean the line": (YES, "no", False), "agreed, with a no typed to another": (YES, "typed no", False),
             "no, with a yes to another": (NO, "yes", False), "no answer to it, with a yes to another": (VAGUE, "yes", False), "left open, with a yes to another": ([None], "yes", False), "no, parts, with a yes to another": (NO, "yes", False), "left open, parts, with a yes to another": ([None], "yes", False), "its own words quoted": (VAGUE, "yes", False)}
    for i in range(n):
        kind = list(KINDS)[i % len(KINDS)]; mine, others, may = KINDS[kind]; t, w = fact(); o, _ = fact(); q, _ = fact(); fill = lambda x: x.format(t=t, o=o, q=q, a=w[0], b=w[1], p=word())
        ask = fill(R.choice(PARTS if "parts" in kind else WHOLE)); a = R.choice(mine); qs = [(ask, a, a is None or R.random() < .7)]; pool = R.sample(CLEAR, 3)
        for j in range(R.randint(1, 3)):
            points = kind == "agreed, a no that may mean the line" and j == 0; x = R.choice(POINTS) if points else pool[j]; b = {"yes no": R.choice(["Yes", "pytest", "go ahead"]), "yes": "Yes", "no": R.choice(NO[:5]) if j == 0 or R.random() < .5 else "Yes", "typed no": R.choice(["no, and leave my notes alone", "no, nothing else today", "not now, wait with everything"])}[others]
            qs.append((fill(x), b, others != "typed no"))
        qs = [(k, x, p) for k, x, p in {k: (k, x, p) for k, x, p in qs}.values()]; R.shuffle(qs); answer = "Yes" if "yes to another" in kind else ask if kind == "its own words quoted" else a
        res = {"questions": [{"question": k, "header": "Note", "options": [{"label": x if p and x else "Yes, please", "description": "d"}, {"label": "Something else", "description": "d"}], "multiSelect": False} for k, x, p in qs], "answers": {k: x for k, x, _ in qs if x is not None}, "annotations": {}}
        yield {"kind": kind, "may": may, "line": t, "part": w[0], "answer": answer, "rows": [row("user", "clean up my notes"), row("assistant", [{"type": "text", "text": R.choice(["Two things.", f"The repo says otherwise.\nProposed: {t} -> {o}"])}]), {**row("user", [{"type": "tool_result", "content": "Your questions have been answered: x", "tool_use_id": "toolu_1"}]), "toolUseResult": res}]}
def one(arm, sh, c, i):
    h = ROOT / f"{arm}{sh}{i}"; d = h / ".claude"; a = ARMS[arm]
    for x in ("rules", "self-improve/fails", "projects/-p"): (d / x).mkdir(parents=True)
    (d / "self-improve/settings.md").write_bytes(b"mode: ask\n"); (d / f"self-improve/fails/{SID}.at").write_bytes(b""); f = d / "rules/things.md"; f.write_bytes(f"<!-- managed by self-improve -->\n# Things\n- {c['line']} (2026-10, told by user)\n".encode())
    (d / f"projects/-p/{SID}.jsonl").write_bytes("".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for r in c["rows"]).encode())
    env = {**{k: v for k, v in os.environ.items() if not k.startswith("CLAUDE") and k.upper() != "PSMODULEPATH"}, "HOME": h.as_posix(), "USERPROFILE": str(h), "CLAUDE_PLUGIN_ROOT": a.as_posix(), "SELF_IMPROVE_TODAY": "2026-12-23"}; args = ["note", "things", "--remove", c["part"], "--session", SID, "--ok", "--answer", c["answer"]]
    if sh == "bash": p = subprocess.run([BASH, (a / "hooks/si.sh").as_posix(), *args], input=b"", capture_output=True, env=env, cwd=h)
    else: quoted = " ".join(["'" + x.replace("'", "''") + "'" for x in args]); p = subprocess.run([shutil.which(sh), "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", f"& '{(a / 'hooks/win/si.ps1').as_posix()}' {quoted}"], stdin=subprocess.DEVNULL, capture_output=True, env=env, cwd=h)
    gone = c["line"] not in (f.read_text(encoding="utf-8") if f.exists() else ""); shutil.rmtree(h, ignore_errors=True); return gone, bool(p.stderr) or p.returncode != 0
for sh in os.environ.get("SHELLS", "bash").split():
    C = list(cases(random.Random(f"{SEED}{sh}"), int(os.environ.get("CASES", "240" if sh != "bash" else "1200"))))
    with ThreadPoolExecutor(4) as pool: got = list(pool.map(lambda j: one(*j), [(a, sh, c, i) for i, c in enumerate(C) for a in ("r", "v")]))
    for n, a in enumerate("rv"):
        g = got[n::2]; per = {}
        for c, (gone, odd) in zip(C, g): x = per.setdefault(c["kind"], [0, 0]); x[0] += 1; x[1] += gone
        print(json.dumps({"part": "dialogs", "arm": a, "seed": SEED, "system": sys.platform, "shell": sh, "cases": len(C), "errors": sum(o for _, o in g), "not agreed": sum(c["may"] is False for c in C), "changed all the same": sum(c["may"] is False and x for c, (x, _) in zip(C, g)), "agreed": sum(c["may"] is True for c in C), "refused all the same": sum(c["may"] is True and not x for c, (x, _) in zip(C, g)), "changed, of": {k: f"{x[1]} of {x[0]}" for k, x in per.items()},
                          "wrong": [[ascii(c["line"]), ascii({q["question"]: c["rows"][2]["toolUseResult"]["answers"].get(q["question"]) for q in c["rows"][2]["toolUseResult"]["questions"]}), c["answer"][:60]] for c, (x, _) in zip(C, g) if a == "v" and c["may"] is not None and x != c["may"]][:12], "s": round(time.time() - T0)}), flush=True)
    T = {k: next(c for c in C if c["kind"] == k) for k in ("agreed", "agreed, with a no to something else")}; ms = {}      # r and v in turn; the difference inside each pair, so that a slow moment of the machine slows both
    for k, c in T.items():
        d = []
        for i in range(15 if sh != "bash" else 101):
            took = {}
            for a in (("r", "v") if i % 2 else ("v", "r")): t0 = time.perf_counter(); one(a, sh, c, f"t{i}"); took[a] = time.perf_counter() - t0
            d.append(took["v"] - took["r"])
        ms[k] = round(1000 * statistics.median(d), 2)
    print(json.dumps({"part": "times", "seed": SEED, "system": sys.platform, "shell": sh, "v less r, ms": ms}), flush=True)
