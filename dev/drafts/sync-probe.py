"""Draft probe for the experiment on item 9: the same notes on more than one computer. python3 sync-probe.py <plugin of r> <plugin of v>, with SEED and N. r has no sync. Made-up homes in the temp
folder; prints counts and times only, and the first miss of each kind. The homes come from dev/test_sync.py; what is right does not: here a ledger says it, not a model of ids."""
import json, os, random, re, shutil, socket, statistics, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = next(p for p in Path(__file__).resolve().parents if (p / "dev/test_sync.py").exists()); sys.path.insert(0, str(ROOT / "dev"))
R, V = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(); SEED = int(os.environ.get("SEED", "1")); N = int(os.environ.get("N", "100")); PARTS = os.environ.get("PARTS", "ledger off secrets cost").split()
import test_sync as T
JOBS = (os.cpu_count() or 4) if os.name == "nt" else max(2, (os.cpu_count() or 4) - 2)
WORDS = "deploy the gateway on staging after tests pass with green build never friday squash vault cluster région naïve $HOME `tick` a\\b \"quoted\" 100% *star* [x] & | @".split(" ")
name = lambda line: line[2:].split(" ")[0]

def ledger(s):
    """Three computers, in rounds. A round starts with all of them in step; each then changes notes without knowing of the others, one of them may sync in between; then all sync. For every line that all
    had: untouched by everyone, it is there; touched by anyone, it is gone, and what it was changed into is there. Changed into two forms, or changed by one and removed by another: both computers name it."""
    rnd = random.Random(SEED * 1000 + s); how = rnd.choice(["folder", "git"]); root = Path(tempfile.mkdtemp(prefix="sl-")).resolve(); C = dict(series=1, rounds=0, changes=0, by_hand=0, conflicts=0, lines=0, lost=0, stayed=0, doubled=0, differ=0, not_named=0, wrongly_named=0, errors=0); miss = ""; n = 0
    try:
        hs = [T.Home(root, x, rnd.choice(["2026-12-08", "2026-11-30", "2027-03-01"]), V) for x in "abc"]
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
            C["rounds"] += 1; fate, new = {}, {}; online = rnd.choice(hs)
            for h in hs:
                h.quiet(False); came = {}; hand = rnd.random() < .4
                for k in range(rnd.randint(0, 4)):
                    mine = h.lines(); some = [(t[:-6] if t.endswith("-notes") else t, l) for t, ls in mine.items() for l in ls]; r = rnd.random(); C["changes"] += 1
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
                h.quiet(True)
            for h in rnd.sample(hs, 3) + hs + hs: h.said = h.sync(); C["errors"] += bool(h.err) or "Synced through" not in h.said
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
    rnd = random.Random(SEED * 7000 + s); root = Path(tempfile.mkdtemp(prefix="so-")).resolve(); C = dict(commands=0, other_answer=0, other_files=0); miss = ""
    try:
        two = [T.Home(root, x, plugin=p) for x, p in (("r", R), ("v", V))]
        for k in range(20):
            some = [(t, name(l)) for t, ls in two[0].lines().items() for l in ls]; r = rnd.random(); t = rnd.choice(["portkey", "releases", "grafana"]); f = f"u{k} " + " ".join(rnd.choice(WORDS) for _ in range(4)); t2, u = rnd.choice(some) if some else (t, "")
            a, i = (("session-start",), json.dumps({"session_id": f"s{k}", "source": "startup"})) if r < .15 else (("prompt",), json.dumps({"session_id": "s", "prompt": "from now on use pnpm in " + f})) if r < .3 else (("undo",), "") if r < .4 else (("note", t2, "--remove", u + " "), "") if some and r < .5 else (("note", t2, "--replace", u + " "), f) if some and r < .65 else (("note", t), f)
            o = [(h.run(*a, stdin=i).replace(str(h.h), "~").replace(h.plugin.as_posix(), "P"), h.rc, h.err) for h in two]; C["commands"] += 1; C["other_answer"] += o[0] != o[1]; same = two[0].files() == two[1].files() and not (two[1].c / "self-improve/sync").exists(); C["other_files"] += not same
            if (o[0] != o[1] or not same) and not miss: miss = f"{a}: {o}"
        return C, miss
    finally: shutil.rmtree(root, ignore_errors=True)

def secrets(s):
    """Made-up secrets that the guard knows when it sees the line alone, between clean notes, some behind a line with an open bracket: none may reach the folder, every clean line has to."""
    rnd = random.Random(SEED * 9000 + s); an = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"; root = Path(tempfile.mkdtemp(prefix="sx-")).resolve(); C = dict(secrets=0, in_the_folder=0, clean=0, clean_missing=0); miss = ""
    try:
        h = T.Home(root, "a", plugin=V); (root / "share").mkdir(); text, vals, clean = [], [], []
        for k in range(12):
            val = "a7" + "".join(rnd.choice(an) for _ in range(rnd.randint(20, 40))) + "Q9"; tool = rnd.choice(["sentry", "stripe", "vercel"]); l = rnd.choice([f"the {tool} api key: {val}", f"{tool.upper()}_TOKEN={val}", f"password for {tool}: {val}", f"The {tool} API key is {val}"])
            alone = T.subprocess.run([T.BASH, (V / "hooks/secret-guard.sh").as_posix()], input=json.dumps({"tool_name": "Write", "tool_input": {"file_path": "/h/.claude/rules/n.md", "content": f"- {l} (2026-12, told by user)"}}).encode(), capture_output=True).stdout
            c = f"c{k} releases go out on a {rnd.choice(['Tuesday', 'Friday'])}" + (" (not in" if rnd.random() < .4 else ""); clean.append(c); text += [c]
            if b"deny" in alone: vals.append(val); text.append(l)
        h.write("mixed", T.HEAD + "# Mixed\n" + "".join(f"- {l} (2026-12, told by user)\n" for l in text)); h.on(root / "share"); out = "".join(f.read_text(encoding="utf-8") for f in (root / "share").rglob("*") if f.is_file())
        C.update(secrets=len(vals), in_the_folder=sum(v in out for v in vals), clean=len(clean), clean_missing=sum(c + " (2026" not in out for c in clean))
        return C, ""
    finally: shutil.rmtree(root, ignore_errors=True)

def cost():
    """Milliseconds, medians of 21, the arms taking turns: r, v with sync off, v with sync on through a folder, and a session start in front of a remote that does not answer."""
    root = Path(tempfile.mkdtemp(prefix="sc-")).resolve(); took = {}; (root / "share").mkdir()
    try:
        homes = {"r": T.Home(root, "r", plugin=R), "v off": T.Home(root, "v", plugin=V), "v on": T.Home(root, "on", plugin=V)}
        for h in homes.values(): [h.note(f"t{i}", *[f"fact {i} {j} about the cluster and who watches it" for j in range(5)]) for i in range(6)]
        homes["v on"].on(root / "share")
        for k in range(21):
            for what, a, i in (("prompt", ("prompt",), json.dumps({"session_id": "s", "prompt": "run the tests"})), ("session start", ("session-start",), json.dumps({"session_id": f"s{k}", "source": "startup"})), ("save", ("note", "t1"), f"one more {k}\n")):
                for arm in sorted(homes, key=lambda x: (hash((x, k)) if k % 2 else -hash((x, k)))):
                    h = homes[arm]
                    for _ in range(200):                             # no sync in the background while something is measured
                        if not (h.c / "self-improve/sync/lock").exists() and not (h.c / "self-improve/sync/want").exists(): break
                        time.sleep(.05)
                    t0 = time.time(); h.run(*a, stdin=i); took.setdefault(what, {}).setdefault(arm, []).append(1000 * (time.time() - t0))
        srv = socket.socket(); srv.bind(("127.0.0.1", 0)); srv.listen(8); T.git("init", "-q", "--bare", root / "hub.git"); T.git("clone", "-q", root / "hub.git", root / "g"); h = homes["v off"]; h.on(root / "g"); T.remote(h, "origin", f"http://127.0.0.1:{srv.getsockname()[1]}/x.git"); t0 = time.time()
        h.run("session-start", stdin="{}", SELF_IMPROVE_SYNC_WAIT="5"); took["session start, remote mute"] = {"v on": [1000 * (time.time() - t0)]}
        for _ in range(300):
            if not (h.c / "self-improve/sync/lock").exists(): break
            time.sleep(.1)
        return {w: {a: round(statistics.median(x)) for a, x in d.items()} for w, d in took.items()}
    finally: shutil.rmtree(root, ignore_errors=True)

def tell(part, f, n):
    with ThreadPoolExecutor(JOBS) as ex: out = list(ex.map(f, range(n)))
    print(json.dumps({"part": part, "seed": SEED, **{k: sum(c[k] for c, _ in out) for k in out[0][0]}}), flush=True)
    for m in [m for _, m in out if m][:2]: print("  miss:", m[:1500], flush=True)
if "ledger" in PARTS: tell("ledger", ledger, N)
if "off" in PARTS: tell("sync off", off, max(4, N // 10))
if "secrets" in PARTS: tell("secrets", secrets, max(4, N // 10))
if "cost" in PARTS: print(json.dumps({"part": "ms", "seed": SEED, **cost()}), flush=True)
