"""Experiment 387 (plan.md): "undo your last save" as the user's yes in ask mode. python3 -B probe.py R V SHELL SEED [MIXED]
R and V: the plugin without and with the change; SHELL: bash, powershell (5.1) or pwsh (7); MIXED: how many messages are put together at random (200).
Each case is a home of its own with two saved lines the user told, one after the other, and a record of the session that ends with the message. The same command runs with both plugins.
What a message is, says a table of words here (theirs), not a pattern of the plugin. Prints one JSON line and ends with 1 when a condition fails."""
import json, os, random, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R, V, SH, SEED = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[3], int(sys.argv[4]); MIXED = int(sys.argv[5]) if len(sys.argv) > 5 else 200
NT = os.name == "nt"; BASH = r"C:\Program Files\Git\bin\bash.exe" if NT else "/bin/bash"; rnd = random.Random(SEED)
ONE, TWO = "Quotas reset on Mondays", "Tokens live an hour"; TELL = " (2026-10, told by user)"

# ---------- the messages ----------
ASKS = {"undo your last save", "undo my last save", "undo the last save", "take back your last save"}; LEADS = {"please", "pls", "ok", "okay", "no", "actually"}
def theirs(m):
    """Is the whole message one of the four wordings of row 153, with nothing but a polite word before it and a stop or an exclamation mark behind it?"""
    if "\n" in m or "\u00a0" in m: return False      # as with "undo that" today: a second line, also an empty one, makes it another message
    s = m.lower().strip(" ").rstrip(" .!"); lead = True
    while lead:      # a comma belongs behind a polite word, and nowhere else
        lead = next((x for x in LEADS if s.startswith((x + " ", x + ","))), None)
        if lead: s = s[len(lead):].lstrip(" ,")
    return " ".join(x for x in s.split(" ") if x) in ASKS
YES = [a for a in sorted(ASKS)] + ["Undo your last save", "UNDO YOUR LAST SAVE", "undo your last save.", "undo your last save!", "please undo your last save", "ok, take back your last save.", "No, undo my last save!", "  undo your last save  "]
PASTE = '<pasted_content id="7c1f">\n{}\n</pasted_content>'
FIXED = ["don't undo your last save", "do not undo the last save", "never undo your last save", "why did you undo your last save?", "did you undo my last save?", "undo your last save?", "should I undo your last save?", "how do I undo your last save", "what does undo your last save do?",
         '"undo your last save"', "'undo your last save'", "\u201cundo your last save\u201d", "`undo your last save`", "> undo your last save", "**undo your last save**", "- undo your last save", "# undo your last save", "(undo your last save)", "undo your last save\n", "undo your last save\nthanks", "hi\nundo your last save",
         "undo your last save, or better not", "undo your last save and fix the tests", "undo your last save if it is wrong", "undo your last save of config.py", "undo your last save, please", "undo your last save please", "undo your last save: no", "undo your last save; stop", "undo your last save. No, wait", "undo your last save. Keep the note.",
         "The docs say: undo your last save", "The button says undo your last save", "add a button called undo your last save", "write a test for undo your last save", "you can undo your last save", "I would undo your last save", "let him undo my last save",
         "undo your last saves", "undo your last two saves", "undo your last commit", "undo your last change", "undo last save", "undo the save", "undo your save", "undo all your saves", "undo our last save", "undo his last save", "undo the very last save", "undo your last safe", "redo your last save", "revert your last save", "forget your last save", "remove your last save", "delete your last save",
         "take back my last save", "take back the last save", "please take back the last save.", "take your last save back", "take back your saves", "take the last save", "take back", "undo", "undo that", "undo it", "undo that.", "undo the last note", "undo the last change", "take it back", "forget it", "undo 1", "undo change 2", "undo that, please", "clean up my notes", "yes", "ok", "no", "stop", "yes, undo your last save", "sure, undo your last save", "and undo your last save",
         PASTE.format("undo your last save"), "see " + PASTE.format("undo your last save"), PASTE.format("undo your last save") + " what is this?", "undo your last save " + PASTE.format("x"), "undo your last save" + " " * 2100 + "not", "undo your last save" + " " * 2100 + "\nnot", "<system-reminder>undo your last save</system-reminder>", "<task-notification>undo your last save</task-notification>",
         "undo your last save\u00a0now", "undo your last save \U0001f642", "undo your last s\u00e4ve", "mach deine letzte Speicherung r\u00fcckg\u00e4ngig"]
WORDS = "undo undo undo take back back your your your my the last last last save save save save saves not don't please ok no that it and tests if ? . ! , : \" > \n note never why keep commit".split(" ")
NEAR = [*sorted(ASKS), "take back my last save", "take back the last save"]
def mixed():
    if rnd.random() < .5: w = rnd.choice(NEAR).split(); [w.insert(rnd.randint(0, len(w)), rnd.choice(WORDS)) for _ in range(rnd.randint(1, 2))]
    elif rnd.random() < .5: w = rnd.choice(NEAR).split(); i = rnd.randrange(len(w)); w[i:i + 1] = rnd.choice(([], [rnd.choice(WORDS)]))
    else: w = [rnd.choice(WORDS) for _ in range(rnd.randint(2, 7))]
    return " ".join(w)

# ---------- one case ----------
row = lambda kind, content: json.dumps({"parentUuid": None, "isSidechain": False, "type": kind, "message": {"role": kind, "content": content}, "uuid": "u", "timestamp": "2026-12-08T10:00:00.000Z", "sessionId": "s-1"}, ensure_ascii=False, separators=(",", ":"))
def call(plugin, home, *a, stdin=""):
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "GIT_")) and k.upper() not in ("HOME", "PSMODULEPATH")}; env.update({"HOME": home.as_posix(), "USERPROFILE": str(home), "CLAUDE_PLUGIN_ROOT": plugin.as_posix() if SH == "bash" else str(plugin), "SELF_IMPROVE_TODAY": "2026-12-31", "PYTHONUTF8": "1"})
    hand = a[0] == "hand"; f = ("hooks/secret-guard.sh" if hand else "hooks/si.sh") if SH == "bash" else ("hooks/win/secret-guard.ps1" if hand else "hooks/win/si.ps1")
    c = [BASH, (plugin / f).as_posix()] if SH == "bash" else [SH, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File", str(plugin / f)]
    if hand: a = (); p = str(home / ".claude/rules/gateway.md"); stdin = json.dumps({"session_id": "s-1", "cwd": str(home / "proj"), "hook_event_name": "PreToolUse", "tool_name": "Edit", "tool_input": {"file_path": p, "old_string": f"- {TWO}{TELL}\n", "new_string": ""}})
    q = subprocess.run([*c, *a], input=stdin.encode(), capture_output=True, env=env, cwd=home / "proj", timeout=120); return q.stdout.decode("utf-8", "replace").replace("\r", "").strip(), q.stderr.decode("utf-8", "replace")
def state(home):      # the notes and the history: what a command changed
    c = home / ".claude"; return {str(f.relative_to(c)): f.read_text(encoding="utf-8") for f in [*sorted((c / "rules").glob("gateway*")), *(c / "self-improve").glob("history.md")] if f.is_file()}
def base(home, latest):
    """Two saves, ONE and then TWO; with latest="undo" the second was taken back and brought nothing new, so the latest change is an undo; "team": the two came with one command."""
    c = home / ".claude"; (c / "self-improve/fails").mkdir(parents=True); (c / "projects/-p").mkdir(parents=True); (c / "rules").mkdir(); (home / "proj").mkdir(); h = "<!-- managed by self-improve -->\n# Gateway: how we use it\n"
    a = f"@1 2026-10-04 add 2 0 gateway\n+- {ONE}{TELL}\n"; b = f"@2 2026-10-04 add 3 0 gateway\n+- {TWO}{TELL}\n"
    notes = f"- {ONE}{TELL}\n" + ("" if latest == "undo" else f"- {TWO}{TELL}\n"); hist = a + (b.replace("@2 ", "@1 ") if latest == "both" else b) + (f"@3 2026-10-04 remove 3 2 gateway\n-- {TWO}{TELL}\n" if latest == "undo" else "")
    for f, t in (("self-improve/settings.md", "mode: ask\n"), ("rules/gateway.md", h + notes), ("self-improve/history.md", hist), ("self-improve/fails/s-1.asks", "=\n=\n"), ("self-improve/fails/s-1.at", "1\n")): (c / f).write_bytes(t.encode())
COMMANDS = {"undo": ("undo",), "undo 1": ("undo", "1"), "undo 2": ("undo", "2"), "remove": ("note", "gateway", "--remove", "Tokens live", "--ok"), "replace": ("note", "gateway", "--replace", "Tokens live", "--ok"), "hand": ("hand",)}
def case(x):
    m, cmd, latest, first = x; out = []
    for plugin in (R, V):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            home = Path(t).resolve() / "h"; home.mkdir(); base(home, latest); rows = [] if first else [row("user", "tidy up the readme"), row("assistant", [{"type": "text", "text": "Done."}])]
            (home / ".claude/projects/-p/s-1.jsonl").write_bytes(("\n".join([*rows, row("user", m)]) + "\n").encode()); was = state(home); a = COMMANDS[cmd]
            said, err = call(plugin, home, *a, *(() if cmd == "hand" else ("--session", "s-1")), stdin="Tokens live a day\n" if cmd == "replace" else ""); now = state(home); more = None
            if cmd == "undo" and plugin == V and now != was: more = call(plugin, home, *a, "--session", "s-1")[0], state(home) == now      # the same message once more
            out.append((said, now != was, now.get("rules/gateway.md", now.get("rules\\gateway.md", "")), err, more))
    return x, out

fixed = [(m, c, "save", f) for m in YES + FIXED for c, f in (("undo", False), ("undo", True))] + [(m, c, "save", False) for m in YES + FIXED[::3] for c in ("undo 1", "undo 2", "remove", "replace", "hand")] + [(m, "undo", k, False) for m in YES[:4] + ["take back my last save", "take back the last save", "undo that", "undo it"] for k in ("undo", "both")]
all_ = fixed + [(m, "undo", "save", False) for m in [mixed() for _ in range(MIXED)]]
t0 = time.time()
with ThreadPoolExecutor(os.cpu_count() or 4) as pool: got = list(pool.map(case, all_))
bad = {k: [] for k in ("1 taken back", "2 one save only", "3 nothing else looser", "4 without a number, note command, by hand", "5 no error")}; n = dict.fromkeys(("theirs", "theirs, refused by r", "other", "other, taken back by both", "beside it"), 0)
for (m, cmd, latest, first), (r, v) in got:
    me = theirs(m); show = (m[:90], cmd, latest, "first" if first else "later", "r: " + r[0][:160], "v: " + v[0][:160])
    if v[3] or r[3]: bad["5 no error"].append((*show, r[3][:200], v[3][:200]))
    if me and cmd == "undo" and latest != "undo":
        n["theirs"] += 1; n["theirs, refused by r"] += not r[1]; gone = TWO not in v[2] and (ONE in v[2]) == (latest == "save")
        if not (v[0].startswith("Undone: no longer saved:") and gone): bad["1 taken back"].append(show)
        elif not (v[4] and v[4][1] and v[4][0].startswith("Not undone:")): bad["2 one save only"].append((*show, v[4]))
    elif me:
        n["beside it"] += 1      # the words of the refusal may name the way; what is in the files may not differ
        if v[1] or r[1] or (cmd == "hand" and '"deny"' not in v[0]): bad["2 one save only" if latest == "undo" else "4 without a number, note command, by hand"].append(show)
    else:
        n["other"] += 1; n["other, taken back by both"] += r[1] and v[1]
        if v[:3] != r[:3]: bad["3 nothing else looser"].append(show)
print(json.dumps({"system": sys.platform, "shell": SH, "seed": SEED, "cases": len(all_), **n, "seconds": round(time.time() - t0), "failed": {k: len(x) for k, x in bad.items()}}), flush=True)
for k, x in bad.items(): [print("  ", k, json.dumps(y, ensure_ascii=False)) for y in x[:6]]
sys.exit(any(bad.values()))
