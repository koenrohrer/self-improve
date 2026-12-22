"""Is a request answered faster when many are remembered, and exactly as before? python3 E244-probe.py <plugin of r> <plugin of v> [series|time], from anywhere, with SEED. Prints counts and times only.
series: both get the same requests in homes of their own, and after each one what they printed and every file is compared. time: one request with 0, 100 and 300 remembered ones."""
import json, os, random, re, shutil, statistics as st, subprocess, sys, tempfile, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
SEED = int(os.environ.get("SEED", "1")); NT = os.name == "nt"; BASH = os.environ.get("TEST_BASH", r"C:\Program Files\Git\bin\bash.exe") if NT else "/bin/bash"
TMP = Path(tempfile.mkdtemp(prefix="slow-")).resolve(); DAY = "2026-12-08"; PLUG = {}
for arm, src in zip("rv", sys.argv[1:3]):          # both with one date on every file
    PLUG[arm] = TMP / f"plugin-{arm}"; shutil.copytree(src, PLUG[arm])
    for p in [PLUG[arm], *PLUG[arm].rglob("*")]: os.utime(p, (1.7e9, 1.7e9))
def say(part, **k): print("OUT " + json.dumps({"part": f"{part} {k['lines']}" if "lines" in k else part, "seed": SEED, **k}), flush=True)
VERBS = "add add add add fix fix fix write write update update make remove change create rename move refactor bump deploy split draft".split() + ["set up", "wire up", "clean up", "please add", "ok now fix", "can you write"]
THINGS = "retry option,date filter,invoice export,login page,changelog entry,search index,nightly job,webhook handler,csv parser,budget report,dark theme,upload button,rate limiter,signup form,cache layer,docs page,error message,migration script,region field,test fixture,health check,audit trail,price table,mail template,sidebar menu,release script,queue worker,feature flag,status badge,vendor import".split(",")
WHERE = "to the billing service,in the mobile app,for the finance team,on the settings screen,in worker.py,for the staging cluster,to the public api,in the admin panel,for new customers,on the landing page,in the report module,for the partner portal".split(",")
MORE = ["", "", "", " and cover it with a test", ", keep the old behaviour as a fallback", " so that it works offline too", " before the demo on friday", " and mention it in the readme", ", 3 retries at most", " wie für Köln – naïve"]
def request(r): return f"{r.choice(VERBS)} {r.choice(['a', 'the', 'the', 'our', 'another'])} {r.choice(THINGS)} {r.choice(WHERE)}{r.choice(MORE)}"
class Home:
    def __init__(s, arm, name):
        s.plugin = PLUG[arm]; s.d = TMP / name / arm; s.c = s.d / ".claude"; s.p = s.d / "proj"; s.p.mkdir(parents=True); (s.c / "self-improve").mkdir(parents=True); s.log = s.c / "self-improve/seen.log"; s.state = s.c / "rules/self-improve-state.md"
        (s.c / "self-improve/settings.md").write_bytes(b"mode: auto\npage_refresh: off\n"); s.run("session-start", "a", source="startup"); s.ask("hello", "a")
    def run(s, mode, sid, **k):
        e = {**os.environ, "HOME": str(s.d), "USERPROFILE": str(s.d), "CLAUDE_PLUGIN_ROOT": s.plugin.as_posix(), "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "SELF_IMPROVE_TODAY": DAY, "LANG": "en_US.UTF-8"}
        t = time.perf_counter(); q = subprocess.run([BASH, (s.plugin / "hooks/si.sh").as_posix(), mode], input=json.dumps({"session_id": sid, "cwd": s.p.as_posix(), **k}).encode(), capture_output=True, env=e, cwd=s.p); s.ms = (time.perf_counter() - t) * 1000
        return (q.stdout + b"|" + q.stderr + b"|%d" % q.returncode).decode("utf-8", "replace").replace(s.plugin.as_posix(), "PLUGIN").replace(s.d.as_posix(), "HOME")
    def ask(s, text, sid): return s.run("prompt", sid, prompt=text)
    def files(s): return {p.relative_to(s.d).as_posix(): p.read_bytes().replace(s.d.as_posix().encode(), b"HOME") for p in s.d.rglob("*") if p.is_file()}
    def once(s): return [x for x in s.state.read_text(encoding="utf-8").splitlines() if " asked: " in x] if s.state.exists() else []
def kept(texts):
    """What the hook keeps of these requests: the plain words, a tab and the opening, by its own functions."""
    src = (PLUG["r"] / "hooks/si.sh").read_text(encoding="utf-8"); f = TMP / f"kept{time.monotonic_ns()}-{random.getrandbits(40)}.sh"          # a file of its own: the series run side by side
    f.write_bytes(("\n".join(re.search(rf"^{n}\(\) \{{.*?^\}}", src, re.S | re.M)[0] for n in ("plain_words", "opening_key")) + '\nshopt -s nocasematch\nwhile IFS= read -r t; do opening_key "$t"; plain_words "$t"; [ "$N" -ge 4 ] || OKEY=""; [ "$N" -ge 3 ] && printf \'%s\\t%s\\n\' "$OUT" "$OKEY"; done\n').encode())
    return subprocess.run([BASH, f.as_posix()], input="".join(t + "\n" for t in texts).encode(), capture_output=True, check=True).stdout.decode("utf-8").splitlines()
def lines(r, n, make=request): return [f"{DAY}\told{i}\tproj\t{x}" for i, x in enumerate(kept([make(r) for _ in range(n * 2)])[:n])]

def series(k):
    """44 requests, their kinds fixed and their order random, over a log that also holds lines nobody would expect."""
    r = random.Random(SEED * 1000 + k); homes = [Home(a, f"s{k}") for a in "rv"]; C = Counter(); themes = []
    log = lines(r, 45)
    log += [f"{DAY}\t!\tproj\t{x}" for x in kept([request(r)] * 1)] + [f"{DAY}\t!!\tproj\t{x}" for x in kept([request(r)] * 1)]
    log += [f"{DAY}\todd1\tproj\tplease add the retry option to billing, now", f"{DAY}\todd2\tproj\tFIX Login Page Mobile App\tFix the login page", f"{DAY}\todd3\tproj", "", f"{DAY}\todd4\tproj\twrite docs page 2.0 admin/panel (old)", f"{DAY}\todd5\t\tupdate price table partner portal", "no tabs here add retry option", f"{DAY}\todd6\tproj\tadd * [a-z] retry option\tadd a retry option\textra", f"{DAY}\todd7\tproj\tremove remove cache\t", f"{DAY}\todd8\tproj\tcreate Köln naïve page form"]
    r.shuffle(log); data = "\n".join(log).encode() + b"\n"
    if k % 4 == 1: data = data.replace(b"\n", b"\r\n")
    if k % 4 == 2: data = b"\xef\xbb\xbf" + data
    if k % 4 == 3: data = data[:-1]
    skill = r.choice(THINGS)
    for h in homes: h.log.write_bytes(data); d = h.c / "skills" / skill.replace(" ", "-"); d.mkdir(parents=True); (d / "SKILL.md").write_text(f"---\nname: {skill.replace(' ', '-')}\ndescription: add fix write update a {skill} billing service mobile app finance team settings screen admin panel\n---\n")
    kinds = ["new"] * 8 + ["again, another session"] * 9 + ["again, same session"] * 5 + ["same opening"] * 5 + ["from the log"] * 6 + ["repeats a word"] * 2 + ["odd"] * 2 + ["line removed"] * 6
    r.shuffle(kinds); kinds = ["new"] + kinds
    for i, kind in enumerate(kinds):
        sid = f"n{i}"; other = r.choice(WHERE) + r.choice(MORE)
        v, art, thing, sid0 = r.choice(themes) if themes else ("add", "a", "retry option", "n0")
        if kind == "new": v, art, thing = r.choice(VERBS), r.choice(["a", "the"]), r.choice(THINGS); themes.append((v, art, thing, sid)); text = f"{v} {art} {thing} {other}"
        elif kind == "again, another session": text = f"{v} {art} {thing} {other}"; text = r.choice([text, text.upper(), text.capitalize()])
        elif kind == "again, same session": sid = sid0; text = f"{v} {art} {thing} {other}"
        elif kind == "same opening": text = f"{v} {art} {thing.split()[0]} {r.choice(THINGS)} {other}"
        elif kind == "from the log": x = r.choice([x for x in log if x.count(chr(9)) > 2]).split("\t")[3]; text = x + r.choice(["", " please", " for the new office"])
        elif kind == "repeats a word": w = thing.split()[0]; text = f"{v} {w} {v} {w} {other}"
        elif kind == "odd": text = r.choice(["add [a-z]* retry option", "write \\n docs * page", "remove remove remove cache", "fix login", "add the api key page to the admin panel"])
        else:
            text = f"{v} {art} {thing} {other}"
            if homes[0].once():          # taken off the list by hand, and then asked for again: it may be raised once more, and never a third time
                gone = r.choice(homes[0].once()); C["lines removed from the list"] += 1; text = gone.split('"')[1] + " once more"
                for h in homes: h.state.write_bytes(b"".join(x for x in h.state.read_bytes().splitlines(True) if x.strip() != gone.encode()))
        before = len(homes[0].once()); a, b = [h.ask(text, sid) for h in homes]; fa, fb = [h.files() for h in homes]
        C["requests"] += 1; C["answers that differ"] += a != b; C["files that differ"] += fa != fb; C["called a repeat"] += "repeat a workflow" in a; C["put on the list"] += len(homes[0].once()) > before; C["a third session"] += "at least the third session" in a; C["error text"] += not (a + b).count("||0") == 2
        if a != b or fa != fb: print("DIFFERS", k, i, kind, repr(text), [n for n in fa if fa[n] != fb.get(n)], flush=True)
    return C

def times():
    r = random.Random(SEED); log = lines(r, 300); same = lines(r, 300, lambda q: f"translate the welcome mail {q.choice(WHERE)} {q.choice(THINGS)}")
    pool = [request(r) for _ in range(60)]; pool = [t for t in pool if kept([t])][:40]; homes = {a: Home(a, "t") for a in "rv"}; zero = {a: h.files() for a, h in homes.items()}
    def ms(a, text, log):
        h = homes[a]; best = 1e9
        for _ in range(3):          # the best of three calls: one slow moment of a shared machine is not the plugin's
            for p, b in zero[a].items(): (h.d / p).write_bytes(b.replace(b"HOME", h.d.as_posix().encode()))
            h.log.write_bytes("".join(x + "\n" for x in log).encode()); h.ask(text, "zz"); best = min(best, h.ms)
        return best
    def looked_up(t): homes["r"].log.write_bytes(b""); homes["r"].ask(t, "zz"); return bool(homes["r"].log.read_bytes())          # the hook keeps what it has looked up
    asks = []
    for t in pool:
        if len(asks) < 9 and looked_up(t): asks.append(t)
    for name, l, texts in (("0", [], asks), ("100", log[:100], asks), ("300", log, asks), ("300, all of one kind", same, ["translate the welcome mail for the archive module"] * 12)):
        assert all(map(looked_up, texts)) and texts, "a request that the log is not asked about"
        t = {a: [] for a in "rv"}
        for i, text in enumerate(texts):
            for a in ("rv", "vr")[i % 2]: t[a].append(ms(a, text, l))
        say("time", lines=name, requests=len(texts), **{f"ms {a}": round(st.median(t[a]), 1) for a in "rv"}, **{"ms more, median of pairs": round(st.median(y - x for x, y in zip(t["r"], t["v"])), 1), "fastest r": round(min(t["r"]), 1), "fastest v": round(min(t["v"]), 1), "slowest v": round(max(t["v"]), 1)})
what = sys.argv[3:] or ["series", "time"]
if "series" in what:
    N = 12; C = Counter()
    with ThreadPoolExecutor(4) as pool:
        for c in pool.map(series, range(N)): C.update(c)
    say("series", series=N, **{k: C[k] for k in ("requests", "called a repeat", "put on the list", "a third session", "lines removed from the list", "answers that differ", "files that differ", "error text")})
if "time" in what: times()
shutil.rmtree(TMP, ignore_errors=True)
