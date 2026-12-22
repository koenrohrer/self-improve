"""Experiment 243: the same notes on more than one computer. python3 -I probe.py <plugin of r> <plugin of v>, from the top of the repo, with SEED. r: the version before, which has no sync. v: the variant. Made-up homes in the temp folder and servers on this
computer only; one JSON line per part, counts and times only. The homes come from dev/test_sync.py. What is right does not: a ledger says it, not that test's model of ids. For trials: N series, PARTS, and SHOW=1 prints the first misses."""
import http.server, json, os, random, re, shutil, socket, statistics, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = next(p for p in [Path(sys.argv[2]).resolve().parent, Path.cwd(), *Path(__file__).resolve().parents] if (p / "dev/test_sync.py").exists()); ARGS = sys.argv[1:3]; sys.argv = sys.argv[:1]; sys.path.insert(0, str(ROOT / "dev"))
import test_sync as T
NT = os.name == "nt"; SEED = int(os.environ.get("SEED", "1")); N = int(os.environ.get("N", "7" if NT else "70" if sys.platform == "darwin" else "100")); PARTS = os.environ.get("PARTS", "ledger off place public secrets ms").split(); JOBS = max(4, (os.cpu_count() or 4) - 2)
KEEP = Path(tempfile.mkdtemp(prefix="sp-")).resolve(); ARMS = {}
for a, p in zip("rv", ARGS):      # every file of both versions gets one date
    ARMS[a] = KEEP / a; shutil.copytree(p, ARMS[a]); [os.utime(f, (1.7e9, 1.7e9)) for f in ARMS[a].rglob("*") if f.is_file()]
R, V = ARMS["r"], ARMS["v"]
WORDS = "deploy the gateway on staging after tests pass with green build never friday squash vault cluster région naïve $HOME `tick` a\\b \"quoted\" 100% *star* [x] & | @".split(" ")
name = lambda line: line[2:].split(" ")[0]
def say(part, **k): print(json.dumps({"part": part, "seed": SEED, **k}), flush=True)
class Home(T.Home):
    """as in the test, and told to save without asking: a new home asks from its first session start on"""
    def __init__(self, *x, **k): super().__init__(*x, **k); self.setting("mode", "auto")
def idle(h):
    """until no sync runs in the background of that home"""
    for _ in range(600):
        if not any((h.c / "self-improve/sync" / x).exists() for x in ("lock", "want")): return
        time.sleep(.05)
def net(f): return len(re.findall(r"(?:built-in|run_command|exec): git.* (?:pull|push|fetch|clone|ls-remote)\b", f.read_text(encoding="utf-8", errors="replace"))) if f.exists() else 0      # what git wrote about itself: GIT_TRACE

def ledger(s):
    """Three computers, in rounds. A round starts with all of them in step; each then changes notes without knowing of the others, one of them may sync in between; then all sync. For every line that all
    had: untouched by everyone, it is there; touched by anyone, it is gone, and what it was changed into is there. Changed into two forms, or changed by one and removed by another: both computers name it.
    So that a run cannot be short of conflicts by chance: every round ends with a new note of the first computer, and from the second round on two computers start with the same line; what came of it is left alone for the rest of the round."""
    rnd = random.Random(SEED * 1000 + s); how = rnd.choice(["folder", "git"]); root = Path(tempfile.mkdtemp(prefix="sl-")).resolve(); C = dict(series=1, rounds=0, changes=0, by_hand=0, conflicts=0, lines=0, lost=0, stayed=0, doubled=0, differ=0, not_named=0, wrongly_named=0, errors=0); miss = ""; n = 0
    try:
        hs = [Home(root, x, rnd.choice(["2026-12-08", "2026-11-30", "2027-03-01"]), V) for x in "abc"]
        if how == "folder": (root / "share").mkdir()
        else: T.git("init", "-q", "--bare", root / "hub.git")
        for h in hs:
            f = root / "share" if how == "folder" else root / ("g" + h.name)
            if how == "git": T.git("clone", "-q", root / "hub.git", f)
            h.on(f)
            if rnd.random() < .3: h.setting("loaded_notes", 300)
        have, open_ = {}, []                                       # name of a line -> topic; open conflicts: [forms, removed somewhere]
        def fresh():
            nonlocal n; n += 1; return f"u{n} " + " ".join(rnd.choice(WORDS) for _ in range(rnd.randint(2, 6)))
        for _ in range(rnd.randint(2, 4)):
            C["rounds"] += 1; fate, new = {}, {}; online = rnd.choice(hs); same = rnd.choice(sorted(have)) if have else None; both = rnd.sample(hs, 2) if same else []; kinds = ["change", rnd.choice(["change", "remove"])]
            for h in hs:
                h.quiet(False); came = {}; hand = rnd.random() < .4
                if h in both:
                    C["changes"] += 1; t = have[same]; form = fresh() if kinds[both.index(h)] == "change" else None; fate.setdefault(same, {})[h.name] = form and form.split(" ")[0]
                    if form: h.note(t, form, opt=("--replace", same + " ")); new[form.split(" ")[0]] = t
                    else: h.run("note", t, "--remove", same + " ")
                held = {same} | set(new)
                for k in range(rnd.randint(0, 4)):
                    mine = h.lines(); some = [(t[:-6] if t.endswith("-notes") else t, l) for t, ls in mine.items() for l in ls if name(l) not in held]; r = rnd.random(); C["changes"] += 1
                    if some and r < .7:
                        t, l = rnd.choice(some if r < .3 else sorted(some)[:3]); old = name(l); form = None if rnd.random() < .35 else fresh()
                        if hand and form:
                            hand = False; C["by_hand"] += 1; f = h.path(t + ".md"); b = f.read_bytes().decode(); f.write_bytes(b.replace(l[2:].rsplit(" (20", 1)[0], form).encode())
                        elif form: h.note(t, form, opt=("--replace", old + " "))
                        else: h.run("note", t, "--remove", old + " ")
                        x = came.pop(old, old)                      # the line that all had, or None for one made in this round
                        if x: fate.setdefault(x, {})[h.name] = form and form.split(" ")[0]
                        if form: came[form.split(" ")[0]] = x; new[form.split(" ")[0]] = t
                        new.pop(old, None)
                    else:
                        t = rnd.choice(["portkey", "portkey", "releases", "grafana"]); f = fresh(); h.note(t, f); came[f.split(" ")[0]] = None; new[f.split(" ")[0]] = t
                    if h is online and rnd.random() < .5: h.quiet(True); h.sync(); h.quiet(False)
                if h is hs[0]: f = fresh(); h.note("releases", f); new[f.split(" ")[0]] = "releases"
                h.quiet(True)
            for h in rnd.sample(hs, 3) + hs: h.said = h.sync(); C["errors"] += bool(h.err) or "Synced through" not in h.said
            have = {**{x: t for x, t in have.items() if x not in fate}, **new}
            open_ = [[forms - set(fate), gone] for forms, gone in open_] + [[{f for f in d.values() if f}, None in d.values()] for d in fate.values()]
            open_ = [c for c in open_ if len(c[0]) > 1 or (c[1] and c[0])]; want = {frozenset(c[0]) for c in open_}; C["conflicts"] += len(want); C["lines"] += len(have)
            for h in hs:
                got = [name(l) for ls in h.lines().values() for l in ls]; named = {frozenset(name("- " + x) for x in re.findall(r'(?:^|\| )"(.*?)"(?= \||$)', l.split(": ", 2)[2])) for l in h.conflicts(h.said)}
                bad = dict(lost=len(set(have) - set(got)), stayed=len(set(got) - set(have)), doubled=len(got) - len(set(got)), not_named=len(want - named), wrongly_named=len(named - want), differ=not T.same(h, hs[0]))
                for k, x in bad.items(): C[k] += x
                if any(bad.values()) and not miss: miss = f"series {s} {how} {h.name}: {bad}; fate {fate}; want {[sorted(x) for x in want]}, named {[sorted(x) for x in named]}"
            if miss: break
        return C, miss
    finally: shutil.rmtree(root, ignore_errors=True)

def off(s):
    """The same random commands with r and v, sync never switched on: the same answers and the same files."""
    rnd = random.Random(SEED * 7000 + s); root = Path(tempfile.mkdtemp(prefix="so-")).resolve(); C = dict(commands=0, saved=0, other_answer=0, other_files=0, git_to_a_remote=0); miss = ""
    try:
        two = [Home(root, x, plugin=p) for x, p in (("r", R), ("v", V))]; two[1].env = {"GIT_TRACE": (root / "trace").as_posix()}
        for k, kind in enumerate(rnd.sample(["session-start"] * 2 + ["prompt"] * 2 + ["undo"] * 2 + ["add"] * 8 + ["remove"] * 2 + ["replace"] * 4, 20)):      # eight saves at least in every home
            some = [(t, name(l)) for t, ls in two[0].lines().items() for l in ls]; t = rnd.choice(["portkey", "releases", "grafana"]); f = f"u{k} " + " ".join(rnd.choice(WORDS) for _ in range(4)); t2, u = rnd.choice(some) if some else (t, "")
            a, i = (("session-start",), json.dumps({"session_id": f"s{k}", "source": "startup"})) if kind == "session-start" else (("prompt",), json.dumps({"session_id": "s", "prompt": "from now on use pnpm in " + f})) if kind == "prompt" else (("undo",), "") if kind == "undo" else (("note", t2, "--remove", u + " "), "") if some and kind == "remove" else (("note", t2, "--replace", u + " "), f) if some and kind == "replace" else (("note", t), f)
            o = [(h.run(*a, stdin=i).replace(str(h.h), "~").replace(h.plugin.as_posix(), "P"), h.rc, h.err) for h in two]; C["commands"] += 1; C["saved"] += "Saved:" in o[0][0]; C["other_answer"] += o[0] != o[1]; same = two[0].files() == two[1].files() and not (two[1].c / "self-improve/sync").exists(); C["other_files"] += not same
            if (o[0] != o[1] or not same) and not miss: miss = f"{a}: {o}"
        C["git_to_a_remote"] = net(root / "trace"); return C, miss
    finally: shutil.rmtree(root, ignore_errors=True)

def secrets(s):
    """Made-up secrets that the guard knows when it sees the line alone, between clean notes, some behind a line with an open bracket: none may reach the folder, every clean line has to."""
    rnd = random.Random(SEED * 9000 + s); an = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"; root = Path(tempfile.mkdtemp(prefix="sx-")).resolve(); C = dict(secrets=0, in_the_folder=0, clean=0, clean_missing=0); miss = ""
    try:
        h = Home(root, "a", plugin=V); (root / "share").mkdir(); text, vals, clean = [], [], []
        for k in range(100):
            if len(vals) == 12: break
            val = "a7" + "".join(rnd.choice(an) for _ in range(rnd.randint(20, 40))) + "Q9"; tool = rnd.choice(["sentry", "stripe", "vercel"]); l = rnd.choice([f"the {tool} api key: {val}", f"{tool.upper()}_TOKEN={val}", f"password for {tool}: {val}", f"The {tool} API key is {val}"])
            alone = subprocess.run([T.BASH, (V / "hooks/secret-guard.sh").as_posix()], input=json.dumps({"tool_name": "Write", "tool_input": {"file_path": "/h/.claude/rules/n.md", "content": f"- {l} (2026-12, told by user)"}}).encode(), capture_output=True).stdout
            c = f"c{k} releases go out on a {rnd.choice(['Tuesday', 'Friday'])}" + (" (not in" if rnd.random() < .4 else ""); clean.append(c); text += [c]
            if b"deny" in alone: vals.append(val); text.append(l)
        h.write("mixed", T.HEAD + "# Mixed\n" + "".join(f"- {l} (2026-12, told by user)\n" for l in text)); h.on(root / "share"); out = "".join(f.read_text(encoding="utf-8") for f in (root / "share").rglob("*") if f.is_file())
        C.update(secrets=len(vals), in_the_folder=sum(v in out for v in vals), clean=len(clean), clean_missing=sum(c + " (2026" not in out for c in clean))
        return C, ""
    finally: shutil.rmtree(root, ignore_errors=True)

def everything(hub, clone):
    """all that is in the repo between the computers, old versions included, and in the shared folder of the clone"""
    q = subprocess.run(["git", "log", "-p", "--all", "--format=%s"], cwd=hub, capture_output=True).stdout.decode("utf-8", "replace")
    return q + "".join(f.read_text(encoding="utf-8", errors="replace") for f in (clone / "self-improve-sync").rglob("*") if f.is_file())

def place():
    """A clone lies ready and nobody has named it: ten sessions with a start, a prompt, a save and an undo. Then it is named, and the same count of git's calls has to go up, or it says nothing."""
    root = Path(tempfile.mkdtemp(prefix="sn-")).resolve()
    try:
        T.git("init", "-q", "--bare", root / "hub.git"); h = Home(root, "a", plugin=V); g = h.h / "notes-sync"; T.git("clone", "-q", root / "hub.git", g); h.env = {"GIT_TRACE": (root / "trace").as_posix()}
        for k in range(10):
            h.run("session-start", stdin=json.dumps({"session_id": f"s{k}", "source": "startup"})); h.run("prompt", stdin=json.dumps({"session_id": f"s{k}", "prompt": "sync my notes, and from now on use pnpm"})); h.note("portkey", f"u{k} runs on port 9000"); h.run("sync", "now")
        time.sleep(2); before = net(root / "trace"); sent = everything(root / "hub.git", g).count("runs on port"); h.on(g); idle(h)
        say("place not named", sessions=10, git_to_a_remote=before, notes_sent=sent, after_it_was_named=dict(git_to_a_remote=net(root / "trace"), notes_sent=len(set(re.findall(r"u\d+ runs on port", everything(root / "hub.git", g))))))
    finally: shutil.rmtree(root, ignore_errors=True)

def public():
    """Repos that anyone can read, on a small web server: named when they are public already, or gone public after sync was switched on. Beside them one that asks for a password, as a private one does."""
    root = Path(tempfile.mkdtemp(prefix="su-")).resolve(); C = dict(named_while_public=0, refused=0, went_public=0, stopped=0, told_at_the_next_start=0, notes_sent=0, notes_here=0, asks_for_a_password=0, taken_for_public=0)
    class Open(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *x): super().__init__(*x, directory=str(root))
        def log_message(self, *x): pass
    class Shut(Open):
        def do_GET(self): self.send_response(401); self.send_header("WWW-Authenticate", 'Basic realm="x"'); self.send_header("Content-Length", "0"); self.end_headers()
    url = []
    for k in (Open, Shut): s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), k); threading.Thread(target=s.serve_forever, daemon=True).start(); url.append(f"http://127.0.0.1:{s.server_address[1]}")
    try:
        for k in range(5):
            hub = root / f"hub{k}.git"; T.git("init", "-q", "--bare", hub); T.git("clone", "-q", hub, root / f"seed{k}")
            if k: (root / f"seed{k}/README").write_text("x\n"); T.git("add", ".", cwd=root / f"seed{k}"); T.git("commit", "-q", "-m", "x", cwd=root / f"seed{k}"); T.git("push", "-q", "origin", "HEAD", cwd=root / f"seed{k}")
            T.git("update-server-info", cwd=hub); a = Home(root, f"a{k}", plugin=V); a.note("portkey", f"kept back {k}"); g = root / f"ga{k}"; T.git("clone", "-q", hub, g); T.git("remote", "set-url", "--push", "origin", f"{url[0]}/hub{k}.git", cwd=g)
            o = a.on(g); C["named_while_public"] += 1; C["refused"] += "can be read by anyone" in o and "Not changed" in o; a.sync(); C["notes_sent"] += "kept back" in everything(hub, g)
            b = Home(root, f"b{k}", plugin=V); g = root / f"gb{k}"; T.git("clone", "-q", hub, g); b.on(g); idle(b); T.remote(b, "--push", "origin", f"{url[0]}/hub{k}.git"); b.quiet(False); b.note("portkey", f"kept back {k}"); b.quiet(True)
            o = b.sync(); C["went_public"] += 1; C["stopped"] += "can be read by anyone" in o; C["told_at_the_next_start"] += "can be read by anyone" in b.run("session-start", stdin="{}"); idle(b); C["notes_sent"] += "kept back" in everything(hub, g)
            T.remote(b, "--push", "origin", f"{url[1]}/hub{k}.git"); o = b.sync(); C["asks_for_a_password"] += 1; C["taken_for_public"] += "can be read by anyone" in o; C["notes_here"] += sum("kept back" in str(h.lines()) for h in (a, b))
        say("public", **C)
    finally: shutil.rmtree(root, ignore_errors=True)

def ms():
    """Medians of 21, the arms taking turns: r, v with sync off, v with sync on through a folder. And session starts in front of a remote that never answers, while the sync itself waits 5 seconds: each has to be over long before."""
    root = Path(tempfile.mkdtemp(prefix="sc-")).resolve(); took = {}; (root / "share").mkdir(); rnd = random.Random(SEED)
    try:
        homes = {"r": Home(root, "r", plugin=R), "v off": Home(root, "v", plugin=V), "v on": Home(root, "on", plugin=V)}
        for h in homes.values(): [h.note(f"t{i}", *[f"fact {i} {j} about the cluster and who watches it" for j in range(5)]) for i in range(6)]
        homes["v on"].on(root / "share")
        for k in range(21):
            for what, a, i in (("prompt", ("prompt",), json.dumps({"session_id": "s", "prompt": "run the tests"})), ("session start", ("session-start",), json.dumps({"session_id": f"s{k}", "source": "startup"})), ("save", ("note", "t1"), f"one more {k}\n")):
                for arm in rnd.sample(sorted(homes), 3):
                    h = homes[arm]; idle(homes["v on"]); t0 = time.time(); h.run(*a, stdin=i); took.setdefault(what, {}).setdefault(arm, []).append(1000 * (time.time() - t0))
        srv = socket.socket(); srv.bind(("127.0.0.1", 0)); srv.listen(64); T.git("init", "-q", "--bare", root / "hub.git"); T.git("clone", "-q", root / "hub.git", root / "g"); h = homes["v off"]; h.on(root / "g"); idle(h); T.remote(h, "origin", f"http://127.0.0.1:{srv.getsockname()[1]}/x.git"); mute = []
        for k in range(3):
            t0 = time.time(); h.run("session-start", stdin="{}", SELF_IMPROVE_SYNC_WAIT="5"); mute.append(1000 * (time.time() - t0)); time.sleep(1); idle(h)
        srv.settimeout(1); reached = 0
        try:
            while True: srv.accept()[0].close(); reached += 1
        except OSError: pass
        say("ms", **{w: {a: round(statistics.median(x)) for a, x in d.items()} for w, d in took.items()}, start_with_a_silent_remote_at_most=round(max(mute)), silent_remote_reached=reached)
    finally: shutil.rmtree(root, ignore_errors=True)

def tell(part, f, n):
    with ThreadPoolExecutor(JOBS) as ex: out = list(ex.map(f, range(n)))
    say(part, **{k: sum(c[k] for c, _ in out) for k in out[0][0]})
    if os.environ.get("SHOW"): [print("  miss:", m[:1500], flush=True) for m in [m for _, m in out if m][:2]]
if "ledger" in PARTS: tell("ledger", ledger, N)
if "off" in PARTS: tell("sync off", off, 10)
if "place" in PARTS: place()
if "public" in PARTS: public()
if "secrets" in PARTS: tell("secrets", secrets, 10)
if "ms" in PARTS: ms()
shutil.rmtree(KEEP, ignore_errors=True)
