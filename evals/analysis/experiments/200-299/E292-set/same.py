"""Row 40: does the plugin under test answer a long request as the plugin that reads 16,000 characters from each end does?
python3 same.py <plugin of r, 0.2.135> <plugin of v>, with SEED and N, from the top of the repo. Made-up homes only.
r is 0.2.135 with one change: 16,000 characters in Git Bash too, taken out of the input the plain way. After every request the
answer, the exit status, the error output and every file in the home are compared. w is v with a line that notes which way was
taken; o, in Git Bash only, is 0.2.135 as released (6,000 characters): it shows that these requests can tell a difference."""
import collections, json, os, random, re, shutil, subprocess, sys, tempfile
from pathlib import Path
BASH = r"C:\Program Files\Git\bin\bash.exe" if os.name == "nt" else "/bin/bash"; SEED = int(os.environ.get("SEED", "1")); N = int(os.environ.get("N", "120")); rnd = random.Random(f"same {SEED}")
TMP = Path(tempfile.mkdtemp(prefix="wssame")).resolve(); SAW = TMP / "saw"; DATA = Path("evals/analysis/data")
MSG = [x["text"] for f in ("heldout.json", "batch2.json", "batch3.json") for x in json.loads((DATA / f).read_text(encoding="utf-8"))]
CUES = ["undo that", "undo", "pause saving", "don't save anything this session", "off the record: the budget is cut", "resume saving", "/self-improve:home", "what have you saved?", "forget that rule", "no, use the ledger queue, not the router", "that’s wrong, the quota is 40",
        "fyi our team always tags invoices with the region", "from now on keep your answers short", "remember that we deploy on tuesday", "I prefer tables over lists", "I’m allergic to peanuts", "I keep getting this error today", "do the same for the vendor file", "once more please", "one for the webhook too",
        "before you push, ask me", "show me the plan first, then go", "we should move the bucket", "we call it the digest", "the sandbox expires every friday", "I like this one", "save automatically", "keep asking", "yes, save it", "is the gateway invoice ledger right?", "topic3 and topic12 are both slow", "Remove this note from ~/.claude/rules/topic1.md: x"]
L = "gateway invoice ledger cluster schema retry webhook tenant region budget vendor payroll sandbox metric replica bucket quota digest scanner router".split()
def log(): return f'2026-12-09 12:00:{rnd.randrange(60):02d} ERROR "something" failed in module {rnd.choice("xyz")}, path C:\\Users\\x\\n{rnd.randrange(99)}\n'
def words(): return " ".join(rnd.choice(L) if rnd.random() < .02 else "".join(rnd.choice("abcdefghiklmnoprstu") for _ in range(rnd.randint(1, 9))) for _ in range(12)) + rnd.choice([" ", "\n", ". ", ", "])
def code(): return rnd.choice(['if (a["x"] == \'\\n\') { return "C:\\\\new\\\\t"; }\n', '\tprintf("%s\\n", s);  // größe — naïve\n', '{"prompt": "z", "cwd": "/a b", "n": [1,2]},\n', "it’s “quoted” … \\\\ \\\" end\n", "日本語 テスト ünï\r\n", "<a href='#'>self improve</a> &amp; $(x) `y`\n"])
def said(): return rnd.choice(MSG) + rnd.choice(["\n", " ", ". ", "\n\n"])
def blob(): return "".join(rnd.choice("abcdef0123/+") for _ in range(400)) + ("" if rnd.random() < .9 else " ")
def fill(kind, size):      # said and code all through would fit every pattern: the rest of a request says nothing
    out = []; n = 0; part = [kind() for _ in range(60)]
    while n < size: x = rnd.choice(part); out.append(x); n += len(x)
    return "".join(out)[:size]
SIZES = [(3300, 4100), (4001, 12000), (12001, 39000), (39800, 40300), (40001, 95000), (99000, 130000), (130000, 520000)]
def request(i):
    size = rnd.randint(*SIZES[i % len(SIZES)]); kind = rnd.choice([log, log, words, words, code, blob, said]); t = fill(kind, size); where = []
    for _ in range(rnd.choice([0, 1, 1, 1, 2, 3])):
        place = rnd.choice(["start", "6 to 16 from the start", "middle", "6 to 16 from the end", "end"]); cue = rnd.choice(CUES if rnd.random() < .6 else MSG); a = rnd.randint(6000, 15500); where.append(place)
        k = {"start": 0, "6 to 16 from the start": min(a, len(t)), "middle": len(t) // 2, "6 to 16 from the end": max(0, len(t) - a), "end": len(t)}[place]
        t = t[:k] + ("" if k == 0 else rnd.choice(["\n", " ", ". "])) + cue + ("" if k == len(t) else rnd.choice(["\n", " ", ". "])) + t[k:]
    return t, kind.__name__, where
def plug(name, src, *subs):
    p = TMP / name / "plugin"; shutil.copytree(src, p)
    for f, a, b in subs: x = p / f; t = x.read_bytes().decode(); assert t.count(a) == 1, (f, a, t.count(a)); x.write_bytes(t.replace(a, b).encode())
    for q in [p, *p.rglob("*")]: os.utime(q, (1.7e9, 1.7e9))
def run(arm, mode, q):
    h = TMP / arm / "home"; keep = {x: os.environ[x] for x in ("PATH", "TEMP", "TMP", "SYSTEMROOT", "SELF_IMPROVE_OS", "LANG") if x in os.environ}
    return subprocess.run([BASH, (TMP / arm / "plugin/hooks/si.sh").as_posix(), mode], input=q, capture_output=True, cwd=TMP / arm / "proj", env={**keep, "HOME": str(h), "USERPROFILE": str(h), "CLAUDE_PLUGIN_ROOT": (TMP / arm / "plugin").as_posix(), "SELF_IMPROVE_TODAY": "2026-12-01", "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "SAW": SAW.as_posix()})
def put(arm, rel, text, at=1.7e9): p = TMP / arm / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(text.encode()); os.utime(p, (at, at))
def home(arm, settings):
    for x in ("home", "proj", "off"): shutil.rmtree(TMP / arm / x, ignore_errors=True)
    for x in ("proj", "off"): (TMP / arm / x).mkdir()
    put(arm, "home/.claude/self-improve/settings.md", settings + f"no_save: {(TMP / arm / 'off').as_posix()}\n"); put(arm, "home/.claude/self-improve/log.md", "# log\n")
    put(arm, "home/.claude/rules/self-improve-state.md", "# self-improve state\n\n## Done once\n- 2026-11-20: rotate the vendor report\n")
    put(arm, "proj/CLAUDE.local.md", "".join(f"- Tests of part {j} need the {L[j]} fixture (2026-11, told by user)\n" for j in range(6)))
    for i in range(20): put(arm, ("home/.claude/rules" if i < 8 else "home/.claude/self-improve/notes") + f"/topic{i}.md", "<!-- managed by self-improve -->\n# T\n" + "".join(f"- The {L[(i + j) % 20]} {L[(i * 3 + j) % 20]} of topic{i} goes to queue number {j} (2026-11, told by user)\n" for j in range(5)))
    for m, f in (("session-start", {"source": "startup"}), ("page-refresh", {"stop_hook_active": False})): run(arm, m, json.dumps({"session_id": "s0", "cwd": (TMP / arm / "proj").as_posix(), **f}).encode())
def plain(b, arm): return re.sub(rb"(" + TMP.name.encode() + rb"[\\/]+)" + arm.encode() + rb"(?=[\\/])", rb"\1@", b)
def files(arm): return {f.relative_to(TMP / arm).as_posix(): plain(f.read_bytes(), arm) for x in ("home", "proj", "off") for f in sorted((TMP / arm / x).rglob("*")) if f.is_file()}
def after(b, a): i = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b))); return [x[max(0, i - 60):i + 160].decode("utf-8", "replace") for x in (a, b)]
R, V = (Path(x).resolve() for x in sys.argv[1:3]); GIT_BASH = os.name == "nt"; ARMS = ["r", "v", "w"] + (["o"] if GIT_BASH else []); WIDE = ("hooks/lib/prompt.sh", "&& part=6000", "&& part=16000")
plug("r", R, WIDE); plug("v", V); plug("w", V, ("hooks/lib/prompt.sh", "  long_prompt || {", "  long_prompt && printf 'cut\\n' >> \"$SAW\" || {"), ("hooks/lib/prompt.sh", '  [[ $SAID == said*" ." ]] || SAID=""\n', '  [[ $SAID == said*" ." ]] || SAID=""\n  printf \'%s\\n\' "awk ${SAID:-gave nothing}" >> "$SAW"\n'))
if GIT_BASH: plug("o", R)
SETS = ["mode: auto\nloaded_notes: 8000\n", "mode: ask\nloaded_notes: 8000\n", "mode: auto\nsteer: full\nfact_cues: wide\n", "mode: ask\nfact_cues: wide\n"]; T = collections.Counter(); NAMES = collections.Counter(); ANSWERS = set(); ODD = []; block = -(-N // len(SETS))
for i in range(N):
    if i % block == 0:
        for a in ARMS: home(a, SETS[i // block])
        for b in ARMS[1:]:
            if files(b) != files("r"): T[f"homes of {b} that start different"] += 1
    text, kind, where = request(i); sid = rnd.choice(["s0", "s1", "s2", f"n{i}", f"n{i}"]); proj = "off" if rnd.random() < .05 else "proj"; ascii_, sep, extra, first = rnd.random() < .5, rnd.choice([(",", ":"), (", ", ": ")]), rnd.choice([{}, {"permission_mode": "default"}]), rnd.random() < .2
    before = [x for x, p in ((f"fails/{sid}", .1), (f"sessions/{sid}.compacted", .08), (f"sessions/{sid}.small", .15), (f"paused/{sid}", .05)) if rnd.random() < p]; saved = rnd.choice([1.7e9, 4e9]); got = {}
    for a in ARMS:
        for x in before: put(a, "home/.claude/self-improve/" + x, "paused 2026-12-01\n" if x.startswith("paused") else "x\n", 1.75e9)
        os.utime(TMP / a / "home/.claude/self-improve/log.md", (saved, saved)); q = {"session_id": sid, "cwd": (TMP / a / proj).as_posix(), "hook_event_name": "UserPromptSubmit"}
        q = {"prompt": text, **q, **extra} if first else {**q, **extra, "prompt": text}; SAW.write_bytes(b""); o = run(a, "prompt", json.dumps(q, ensure_ascii=ascii_, separators=sep).encode()); got[a] = (o.returncode, plain(o.stdout, a), plain(o.stderr, a), files(a))
        if a == "w": saw = SAW.read_text(encoding="utf-8").splitlines()
    T["requests"] += 1; T["with an answer"] += bool(got["v"][1].strip()); T["exit 0 without an error"] += got["v"][0] == 0 and not got["v"][2]; ANSWERS.add(got["v"][1])
    T["over 4,000 characters"] += len(text) > 4000; T["by the new way, awk"] += any(x.startswith("awk said") for x in saw); T["awk gave nothing"] += "awk gave nothing" in saw; T["by the new way, cut"] += "cut" in saw
    for x in saw: NAMES.update(x.split()[2:-1] if x.startswith("awk said") else [])
    T["same"] += got["v"] == got["r"]; T["same with the count of ways"] += got["w"] == got["r"]
    if GIT_BASH: T["released, 6,000 characters: other answer or files"] += got["o"] != got["r"]
    if got["v"] != got["r"]:
        r, v = got["r"], got["v"]; ODD.append(i); fs = [f for f in sorted({*r[3], *v[3]}) if r[3].get(f) != v[3].get(f)]
        print(json.dumps({"part": "different", "request": i, "characters": len(text), "filler": kind, "cues": where, "status": [r[0], v[0]], "answer, r and v": after(v[1], r[1]) if r[1] != v[1] else "same", "errors": after(v[2], r[2]) if r[2] != v[2] else "same", "files": {f: after(v[3].get(f, b""), r[3].get(f, b"")) for f in fs[:3]}}), flush=True)
        for f in fs:                                  # the next requests start alike again
            p = TMP / "v" / f
            if f in r[3]: p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(re.sub(rb"(" + TMP.name.encode() + rb"[\\/]+)@", rb"\1v", r[3][f]))
            else: p.unlink()
print(json.dumps({"part": "same answers", "seed": SEED, "system": f"{sys.platform}{', as ' + os.environ['SELF_IMPROVE_OS'] if 'SELF_IMPROVE_OS' in os.environ else ''}", **T, "different answers seen": len(ANSWERS), "patterns that fitted": len(NAMES), "which": dict(NAMES.most_common()), "differ": ODD}), flush=True)
shutil.rmtree(TMP, ignore_errors=True)
