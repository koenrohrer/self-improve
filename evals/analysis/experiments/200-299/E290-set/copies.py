#!/usr/bin/env python3
"""Which of the plugin's own files keep a password after it was taken out of the note?  copies.py <plugin r, which saves it> <plugin v, which is asked>, with SEED

Made-up home folders and made-up values only. One line of JSON per case: which files hold the value, or one of its two halves in any capitals, before
the cure, right after it, at the end of that turn, at the next request and at the next session; and which of them the scan names. No value is printed."""
import json, os, random, re, shutil, string, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
def put(f, s): f.write_bytes(s.encode())      # the same line ends on Windows
BASH = "/bin/bash" if os.name != "nt" else os.environ.get("TEST_BASH", r"C:\Program Files\Git\bin\bash.exe")
FORMS = ("({})", "<{}>", "{}")
CURES = ("replace", "remove", "edit", "all")      # the last: every line the scan names is changed by hand
PLACES = ("portkey", "grafana", "repo")      # a topic that loads in every session, one that does not, the notes of the repo
STAGES = ("before", "at once", "end of turn", "next request", "next session")


def value(rnd):      # two halves of six signs, each with small letters, capitals and digits that take turns
    half = lambda: "".join(rnd.choice(s) for s in (string.ascii_uppercase, string.ascii_lowercase, string.digits, string.ascii_lowercase, string.ascii_uppercase, string.digits))
    return half() + "-" + half()


class World:
    def __init__(self, page="on"):
        self.root = Path(tempfile.mkdtemp(prefix="sbrk-")).resolve(); self.home = self.root / "home"; self.proj = self.root / "proj"; self.share = self.root / "share"
        self.c = self.home / ".claude"; self.si = self.c / "self-improve"
        for d in (self.si, self.c / "rules", self.proj, self.share): d.mkdir(parents=True)
        self.page = page

    def settings(self, guard):      # what sync wrote there stays
        f = self.si / "settings.md"; old = f.read_text(encoding="utf-8") if f.exists() else f"mode: auto\ncap: 30\npage_refresh: {self.page}\nsecret_guard: on\nloaded_notes: 700\npin: portkey\n"
        put(f, re.sub(r"(?m)^secret_guard: .*$", f"secret_guard: {guard}", old))

    def run(self, plugin, script, *args, stdin=""):
        e = {k: v for k, v in os.environ.items() if os.name == "nt" or k == "PATH"}
        e.update(HOME=str(self.home), USERPROFILE=str(self.home), CLAUDE_PLUGIN_ROOT=Path(plugin).as_posix(), SELF_IMPROVE_TODAY="2027-12-10", CLAUDE_CODE_DISABLE_AUTO_MEMORY="1", LANG="en_US.UTF-8")
        p = subprocess.run([BASH, (Path(plugin) / "hooks" / script).as_posix(), *args], input=stdin.encode(), capture_output=True, env=e, cwd=self.proj, timeout=120)
        return p.stdout.decode("utf-8", "replace")

    def hook(self, plugin, mode, **f): return self.run(plugin, "si.sh", mode, stdin=json.dumps({"session_id": f.pop("sid", "s-1"), "cwd": str(self.proj), **f}))

    def holding(self, v):      # every file under the made-up folder that holds the value or a half of it
        bits = [x.lower().encode() for x in (v, *v.split("-"))]; out = []
        for f in sorted(self.root.rglob("*")):
            try: has = f.is_file() and any(b in f.read_bytes().lower() for b in bits)
            except FileNotFoundError: continue      # a lock that was let go in between holds nothing
            if has: out.append(f.relative_to(self.root).as_posix().replace("home/.claude/", ""))
        return out

    def note_file(self, place):
        if place == "repo": return self.proj / "CLAUDE.local.md"
        f = self.c / f"rules/{place}.md"; return f if f.exists() else self.si / f"notes/{place}.md"


def one(old, new, place, form, cure, rnd, page="on"):
    w = World(page); v = value(rnd); shown = form.format(v); topic = place
    try:
        w.settings("off")      # as an older guard, or the switch, let it in
        w.run(old, "si.sh", "session-start", stdin=json.dumps({"session_id": "s-0", "cwd": str(w.proj), "source": "startup"}))
        for t, facts in {"grafana": [f"Grafana dashboards of team {i} are edited in the folder Drafts and moved to Live by the team lead" for i in range(6)],
                         "portkey": ["Portkey budget alerts go to the channel ai-spend"], "repo": ["the queue is emptied by hand before a release"]}.items():
            for x in facts: w.run(old, "si.sh", "note", t, *(["--with", "who may see the wallboard / screen in the hall"] if t == "grafana" else []), stdin=x + "\n")
        fact = {"portkey": "Portkey staging console password: ", "grafana": "Grafana wallboard password: ", "repo": "orders queue password: "}[place]
        reply = w.run(old, "si.sh", "note", topic, *(["--with", "log in to the console / open the staging page"] if topic != "repo" else []), stdin=fact + shown + "\n")
        w.run(old, "si.sh", "page"); w.run(old, "si.sh", "sync", "on", w.share.as_posix(), "--private"); w.run(old, "si.sh", "sync", "now")
        w.hook(old, "prompt", prompt="where is the password of the staging console wallboard and of the orders queue?"); w.hook(old, "page-refresh")
        f = w.note_file(place); assert v in f.read_text(encoding="utf-8"), f"the value was not saved: {place}: {reply.replace(v, chr(42))}"
        w.settings("on"); seen = {"before": w.holding(v)}
        scan = w.run(new, "secret-guard.sh", "--scan"); names = sorted({m.replace("~/.claude/", "") for m in re.findall(r"(?m)^(.+?):\d+(?: to \d+)?: ", scan)}); page_named = "notes.html shows the notes as they were" in scan
        time.sleep(1.1)      # the older bash compares whole seconds
        part = fact.split(" password")[0]; good = f"{part} password is in the vault under kv/staging"
        if cure == "replace": said = w.run(new, "si.sh", "note", topic, "--replace", part + " password", stdin=good + "\n")
        elif cure == "remove": said = w.run(new, "si.sh", "note", topic, "--remove", part + " password")
        else:
            said = "edited"
            for g in {f, *((w.proj / n if n == "CLAUDE.local.md" else w.c / n for n in names) if cure == "all" else ())}: put(g, g.read_text(encoding="utf-8").replace(shown, "in the vault under kv/staging"))
        assert not f.exists() or v not in f.read_text(encoding="utf-8"), f"the cure did not work: {said}"
        seen["at once"] = w.holding(v); w.hook(new, "page-refresh"); w.run(new, "si.sh", "sync", "now"); seen["end of turn"] = w.holding(v)
        w.hook(new, "prompt", prompt="what does the parser module do with an empty line?"); seen["next request"] = w.holding(v)
        w.hook(new, "session-start", sid="s-2", source="startup"); w.hook(new, "prompt", sid="s-2", prompt="what does the parser module do with an empty line?"); w.hook(new, "page-refresh", sid="s-2"); seen["next session"] = w.holding(v)
        return {"part": "copies", "place": place, "form": form.format("x"), "cure": cure, "page": page, "scan": names, "page named": page_named, "shown": v in scan + said, **{"at " + s: seen[s] for s in STAGES}}
    finally: shutil.rmtree(w.root, ignore_errors=True)


def turns(old, new, n):      # the end of a turn, r and v in pairs: when nothing changed, and when a note was changed by hand
    w = World()
    try:
        w.settings("on")
        for i in range(24): put(w.c / f"rules/topic-{i}.md", f"<!-- managed by self-improve -->\n# Topic {i}\n" + "".join(f"- Rule {j} of team {i} about widget{j} holds on Friday (2027-05, told by user)\n" for j in range(12)))
        w.hook(old, "session-start", source="startup"); w.hook(old, "prompt", prompt="what are the rules of team 3 about widget2 on Friday?"); w.run(old, "si.sh", "page"); time.sleep(1.1)
        for p in (old, new, old, new): w.hook(p, "page-refresh")
        for what in ("nothing changed", "a note changed by hand"):
            ms = {"r": [], "v": []}
            for i in range(n):
                for a, p in ((("r", old), ("v", new)) if i % 2 else (("v", new), ("r", old))):
                    if what != "nothing changed": f = w.note_file("topic-3"); t = f.read_text(encoding="utf-8"); put(f, t.replace("Friday", "Monday") if "Friday" in t else t.replace("Monday", "Friday"))
                    t0 = time.perf_counter(); w.hook(p, "page-refresh"); ms[a].append(1000 * (time.perf_counter() - t0))
            mid = lambda x: round(sorted(x)[len(x) // 2], 1)
            print(json.dumps({"part": "end of turn", "what": what, "pairs": n, "r": mid(ms["r"]), "v": mid(ms["v"]), "v_less_r": mid([v - r for r, v in zip(ms["r"], ms["v"])]), "seed": SEED}), flush=True)
    finally: shutil.rmtree(w.root, ignore_errors=True)


if __name__ == "__main__":
    old, new = (Path(a).resolve() for a in sys.argv[1:3]); SEED = int(os.environ.get("SEED", "1"))
    todo = [(place, form, cure, page) for page in ("on", "off") for place in PLACES for form in (FORMS[:1] if page == "off" or os.name == "nt" else FORMS) for cure in CURES]      # Windows starts programs slowly: one form there
    with ThreadPoolExecutor(3) as ex:
        for x in ex.map(lambda c: one(old, new, *c[:3], random.Random(f"{SEED} {c}"), c[3]), todo): print(json.dumps({**x, "seed": SEED}), flush=True)
    turns(old, new, 15 if os.name == "nt" else 41)
