"""Does somebody who looks for a note find it on the notes page, and change or remove it? A scripted searcher, not a person.
python3 probe.py <plugin r> <plugin v> <out.jsonl> [--second] [--trial], from the top of the repo. No model takes part. Needs playwright and a Chromium.
--second is experiment 331 (second.md): other notes, and no phrase that has one word in two forms, like "repo repos".
The hook of each plugin builds the page from the same made-up notes; a browser gets the phrase, and the script looks where the note is."""
import json, os, random, re, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path.cwd(); E = ROOT / "evals/analysis/experiments/200-299"; MARK = "<!-- managed by self-improve -->"
TRIAL, SECOND = "--trial" in sys.argv, "--second" in sys.argv
FOLDERS = {"280w": E / "E280-set/work", "meaning": ROOT / "dev/meaning"} if TRIAL else {"245": E / "E245-set", "262": E / "E262-set/set"} if SECOND else {"272": E / "E272-set/set", "273": E / "E273-set/set2", "280": E / "E280-set/set"}
SEED = 1 if TRIAL else 3311 if SECOND else 3301
SCREENS = {"desktop": (1280, 800), "phone": (390, 844)}
FILLER = set("about after against also always another because been before being both cannot could does doing done down each else ever every from have having here into just like make more most must need needs never only other ours over please should some such than that their them then there these they this those through under until upon very want were what when where which while will with without would your".split())
load = lambda s, f: json.loads((FOLDERS[s] / f).read_text(encoding="utf-8"))
NOTES = {s: load(s, "notes.json") for s in FOLDERS}
if "262" in NOTES: del NOTES["262"]["access-reviews"]      # used in the first look at the page
tell = lambda text: list(dict.fromkeys(w for w in re.findall(r"[a-z0-9][a-z0-9-]*[a-z0-9]", text.lower()) if len(w) >= 4 and w not in FILLER))


def starts(short, text):
    """Is there a word in the text that begins with the short one? Worked out here, apart from the page's own code."""
    return any(w.startswith(short) for w in re.split(r"[^a-z0-9]+", text.lower()))


def akin(a, b):
    """The same word in another form, as a reader would say: one begins the other, or the first five letters agree."""
    return a.startswith(b) or b.startswith(a) or (len(a) > 5 and len(b) > 5 and a[:5] == b[:5])


def phrases(s):
    """(kind, topic, number of the note, what is typed). Each note gets its phrases from the seed; the words of `own` come from requests that a model wrote for other experiments."""
    out, rnd, few = [], random.Random(f"{SEED}-{s}"), random.Random(f"{SEED}-{s}-short")
    for topic, notes in NOTES[s].items():
        for i, text in enumerate(notes):
            words = tell(text); two = rnd.sample(words, 2)
            while SECOND and akin(*two): two = rnd.sample(words, 2)
            at = text.lower().split(); k = rnd.randrange(len(at) - 1)
            out += [("two words", topic, i, " ".join(two)), ("topic and word", topic, i, f"{topic} {rnd.choice([w for w in words if w not in topic and not (SECOND and any(akin(w, x) for x in topic.split('-')))])}"),
                    ("one word", topic, i, rnd.choice(words)), ("as written", topic, i, " ".join(at[k:k + 2]))]
            small = [w for w in dict.fromkeys(re.findall(r"[a-z0-9]+", text.lower())) if len(w) < 4]
            if small:
                w = few.choice(small); out.append(("short word", topic, i, " ".join(few.sample([w, few.choice([x for x in words if not (SECOND and akin(w, x))])], 2))))
            if len(small) > 1: out.append(("small words", topic, i, " ".join(x[:few.choice((1, 3))] for x in few.sample(small, 2))))      # as somebody types them, some broken off after a letter
    for a in load(s, "same-words.json"):
        if a["topic"] not in NOTES[s]: continue
        note = tell(NOTES[s][a["topic"]][a["note"]] + " " + a["topic"]); own = [w for w in tell(a["request"]) if any(akin(w, n) for n in note)]
        if SECOND: own = [w for k, w in enumerate(own) if not any(akin(w, x) for x in own[:k])]
        own = own[:3]
        if len(own) > 1: out.append(("own words", a["topic"], a["note"], " ".join(own)))
        out.append(("any words", a["topic"], a["note"], " ".join(sorted(tell(a["request"]), key=len)[-2:])))      # also words that the note does not have
    every = " ".join(" ".join(n) for x in NOTES.values() for n in x.values()).lower() + " " + " ".join(t for x in NOTES.values() for t in x)
    strange = [w for w in "walrus trombone glacier saffron origami lighthouse marzipan typhoon cathedral bagpipes".split() if w[:4] not in every]
    known = [w for n in NOTES[s].values() for t in n for w in tell(t)]
    return out + [("nowhere", "", -1, f"{rnd.choice(known)} {rnd.choice(strange)}") for _ in range(90 if SECOND else 60)]


class Home:
    def __init__(self, plugin, sets):
        self.plugin, self.tmp = plugin, Path(tempfile.mkdtemp(prefix="find-")); self.c = self.tmp / "home/.claude"; self.repo = self.tmp / "work"
        for d in (self.c / "rules", self.c / "self-improve", self.repo): d.mkdir(parents=True)
        (self.c / "self-improve/settings.md").write_text("mode: auto\ncap: 30\npage_refresh: on\nsecret_guard: on\nloaded_notes: 0\n")
        for s in sets:
            for topic, notes in NOTES[s].items(): self.file(topic).write_text("\n".join([MARK, f"# {topic}: how we use it", "", *(f"- {n} (2026-11, told by user)" for n in notes), ""]), encoding="utf-8")
        self.hook("page", str(self.repo)); self.page = self.c / "self-improve/notes.html"

    def file(self, topic): return self.c / "rules" / f"{topic}.md"

    def lines(self):
        """Every note that is saved, wherever the plugin has put it."""
        return [l for d in ("rules", "self-improve/notes") for f in sorted((self.c / d).glob("*.md")) for l in f.read_text(encoding="utf-8").splitlines() if l.startswith("- ") and MARK in f.read_text(encoding="utf-8")]

    def hook(self, *args, stdin=""):
        env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")} | {"HOME": str(self.tmp / "home"), "USERPROFILE": str(self.tmp / "home"), "CLAUDE_PLUGIN_ROOT": str(self.plugin), "SELF_IMPROVE_TODAY": "2026-12-08"}
        return subprocess.run(["bash", str(self.plugin / "hooks/si.sh"), *args], cwd=self.repo, env=env, input=stdin.encode(), capture_output=True, timeout=300).stdout.decode()

    def close(self): shutil.rmtree(self.tmp, ignore_errors=True)


COPY = "window.__copied = []; Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: t => { window.__copied.push(t); return Promise.resolve(); } } });"
LOOK = """want => { const rows = [...document.querySelectorAll('.row')].filter(d => d.offsetParent), at = rows.findIndex(d => { const f = d.querySelector('.row-fact'); return f && f.textContent === want; });
  if (at < 0) return [rows.length, false, false, rows.map(d => d.dataset.text)]; const b = rows[at].querySelector('.row-fact').getBoundingClientRect(), bar = document.querySelector('.tools').getBoundingClientRect().bottom;
  return [rows.length, true, b.top >= bar - 1 && b.bottom <= innerHeight + 1, rows.map(d => d.dataset.text)]; }"""


def opened(b, home, screen):
    w, h = SCREENS[screen]; pg = b.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce", has_touch=screen == "phone", is_mobile=screen == "phone").new_page()
    pg.add_init_script(COPY); pg.goto(home.page.as_uri()); pg.wait_for_timeout(300); return pg


def put(pg, phrase, want):
    """The phrase at once, from the top of the page. `tasks` types key by key, and main() compares the two."""
    return pg.evaluate("([p, want]) => { const q = document.getElementById('q'); scrollTo(0, 0); q.focus({ preventScroll: true }); q.value = p; q.dispatchEvent(new Event('input')); return (" + LOOK + ")(want); }", [phrase, want])


def typed(pg, phrase):
    pg.evaluate("() => { const q = document.getElementById('q'); q.value = ''; q.dispatchEvent(new Event('input')); scrollTo(0, 0); q.focus({ preventScroll: true }); }")
    pg.keyboard.type(phrase); pg.evaluate("() => new Promise(r => requestAnimationFrame(() => setTimeout(r, 0)))")


def search(job):
    """One arm, one home, one screen: every phrase typed once."""
    arm, plugin, sets, screen = job; home = Home(Path(plugin), sets); rows = []
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=["--no-sandbox"]); pg = opened(b, home, screen)
        for s in sets:
            for kind, topic, i, phrase in phrases(s):
                n, there, seen, texts = put(pg, phrase, NOTES[s][topic][i] if topic else "")
                rows.append({"part": "search", "arm": arm, "notes": len(sets) * 120, "screen": screen, "set": s, "kind": kind, "topic": topic, "note": i, "typed": phrase, "shown": n, "there": there, "seen": seen,
                             "wrong": sum(phrase not in x and not all(starts(w, x) for w in phrase.split() if len(w) < 4) for x in texts) if kind in ("short word", "small words") else 0})
        b.close()
    home.close(); return rows


def tasks(job):
    """The whole way: type, open the note, change or remove it, copy, paste into the prompt hook; then the files are read."""
    arm, plugin, s, screen = job; rows = []
    todo = [p for p in phrases(s) if p[0] == "two words"][::8 if SECOND else 12]
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=["--no-sandbox"])
        for n, (_, topic, i, phrase) in enumerate(todo):
            home = Home(Path(plugin), [s]); pg = opened(b, home, screen); before = home.lines(); text = NOTES[s][topic][i]; op = ("change", "remove")[n % 2]; new = "The new rule for this is written down in handbook chapter seven."; why = ""
            typed(pg, phrase); _, there, seen, _ = pg.evaluate(LOOK, text)
            if not seen: why = "the note is not on the screen"
            else:
                row = pg.locator(".row:not(.hidden)", has=pg.locator(".row-fact", has_text=text)).first; row.locator("summary").click(); row.get_by_role("button", name="Change" if op == "change" else "Remove", exact=True).click()
                if op == "change": row.locator("textarea").fill(new); row.get_by_role("button", name="Use this wording").click()
                pg.locator("#trayacts button").first.click(); body = pg.evaluate("() => __copied[0]")
                home.hook("prompt", stdin=json.dumps({"session_id": "s1", "transcript_path": "/x.jsonl", "cwd": str(home.repo), "permission_mode": "default", "hook_event_name": "UserPromptSubmit", "prompt": f'<pasted_content id="7f3a">\n{body}\n</pasted_content id="7f3a">'}))
                after = home.lines(); gone = [l for l in before if l not in after]; came = [l for l in after if l not in before]
                if not (len(gone) == 1 and text in gone[0] and (len(came) == 1 and new in came[0] if op == "change" else not came)): why = f"wrong files: gone {gone}, came {came}"
            rows.append({"part": "task", "arm": arm, "screen": screen, "set": s, "op": op, "topic": topic, "note": i, "typed": phrase, "there": there, "seen": seen, "done": not why, "why": why}); pg.context.close(); home.close()
        b.close()
    return rows


def times(arms):
    """How long one input takes, with nothing else running: both pages open side by side, by turns."""
    rows = []
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=["--no-sandbox"]); homes = {a: Home(Path(p), list(FOLDERS)) for a, p in arms.items()}
        for screen in SCREENS:
            pages = {a: opened(b, h, screen) for a, h in homes.items()}
            for typed_ in ("service", "service before"):      # one word, and words that no note has side by side
                for k in range(31):
                    for a in ("rv", "vr")[k % 2]:
                        rows.append({"part": "time", "arm": a, "screen": screen, "typed": typed_, "ms": pages[a].evaluate("p => { const q = document.getElementById('q'), go = x => { q.value = x; q.dispatchEvent(new Event('input')); document.body.offsetHeight; }; go(''); const t = performance.now(); go(p); return performance.now() - t; }", typed_)})
        for h in homes.values(): h.close()
        b.close()
    return rows


def main():
    arms = {"r": str(Path(sys.argv[1]).resolve()), "v": str(Path(sys.argv[2]).resolve())}; t = time.time(); rows = []
    jobs = [(a, p, sets, sc) for a, p in arms.items() for sets in [[s] for s in FOLDERS] + [list(FOLDERS)] for sc in SCREENS]; more = [(a, p, s, sc) for a, p in arms.items() for s in FOLDERS for sc in SCREENS]
    with ProcessPoolExecutor(int(os.environ.get("JOBS", "4"))) as pool:
        for part in (pool.map(search, jobs), pool.map(tasks, more)):
            for r in part: rows += r
    rows += times(arms)
    at = {(x["arm"], x["screen"], x["set"], x["topic"], x["note"]): (x["there"], x["seen"]) for x in rows if x["part"] == "search" and x["kind"] == "two words" and x["notes"] == 120}; T = [x for x in rows if x["part"] == "task"]
    rows.append({"part": "typing", "same": sum(at[x["arm"], x["screen"], x["set"], x["topic"], x["note"]] == (x["there"], x["seen"]) for x in T), "of": len(T)})
    Path(sys.argv[3]).write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8"); print(f"{len(rows)} lines, {time.time() - t:.0f} s")


if __name__ == "__main__": main()
