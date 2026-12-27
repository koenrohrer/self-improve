"""Does somebody who types a word that the note does not have still find it on the notes page? A scripted searcher, not a person.
python3 probe.py <plugin r> <plugin v> <out.jsonl> [--trial], from the top of the repo. No model takes part. Needs playwright and a Chromium.
The homes, the browser and the way of looking are those of ../notes-page-find/probe.py; here are the notes, the phrases and the conditions of experiment 341."""
import json, multiprocessing, os, random, sys, time
from pathlib import Path
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "notes-page-find"))
import probe as P

TRIAL = "--trial" in sys.argv; SEED = 2 if TRIAL else 3411; E = P.E
SETS = {"280w": E / "E280-set/work", "meaning": P.ROOT / "dev/meaning"} if TRIAL else {"245": E / "E245-set", "50": None}
P.FOLDERS = SETS; P.NOTES = {s: json.loads((f / "notes.json" if f else P.ROOT / "evals/analysis/data/e50_notes.json").read_text(encoding="utf-8")) for s, f in SETS.items()}
if not TRIAL: P.NOTES["50"] = {t: n for t, n in P.NOTES["50"].items() if t not in P.NOTES["245"]}      # a topic is one file
SMALL = "the/to/i/how do i/a/in/is/our/for the/of/on/we do it/can you/who has the".split("/")
STRANGE = "walrus trombone glacier saffron origami lighthouse marzipan typhoon cathedral bagpipes".split()


def phrases(s):
    """(kind, topic, number of the note, what is typed)."""
    out, rnd = [], random.Random(f"{SEED}-{s}"); tell = P.tell
    notes = [(t, i, x) for t, n in P.NOTES[s].items() for i, x in enumerate(n)]; every = " ".join(x.lower() + " " + t for n in P.NOTES.values() for t, m in n.items() for x in m)
    strange = [w for w in STRANGE if w[:4] not in every]
    for topic, i, text in notes:
        words = tell(text); two = rnd.sample(words, 2)
        while P.akin(*two): two = rnd.sample(words, 2)
        other = rnd.choice([w for t, _, x in rnd.sample(notes, 12) if t != topic for w in tell(x) if w[:4] not in (text + " " + topic).lower()])
        at = text.lower().split(); k = rnd.randrange(len(at) - 1)
        out += [("one wrong word", topic, i, " ".join(rnd.sample(two + [other], 3))), ("two words", topic, i, " ".join(two)), ("one word", topic, i, rnd.choice(words)), ("as written", topic, i, " ".join(at[k:k + 2]))]
    for a in json.loads((SETS[s] / "same-words.json").read_text(encoding="utf-8")) if SETS[s] else []:
        w = tell(a["request"])
        out += [("first words", a["topic"], a["note"], " ".join(w[:3])), ("any words", a["topic"], a["note"], " ".join(sorted(w, key=len)[-2:])), ("whole question", a["topic"], a["note"], " ".join(a["request"].split()))]
    often = {}
    for t, _, x in notes:
        for w in set(tell(x + " " + t)): often[w] = often.get(w, 0) + 1
    common = sorted(w for w, n in often.items() if n > max(3, sum(len(n) for x in P.NOTES.values() for n in x.values()) / 20))      # in more than a twentieth of all notes of the largest home, and so of this one
    out += [("small word", "", -1, " ".join(rnd.sample([rnd.choice(strange), w], 2))) for w in SMALL * 2] + [("common word", "", -1, " ".join(rnd.sample([rnd.choice(strange), rnd.choice(common)], 2))) for _ in range(20 if common else 0)]
    return out + [("strangers", "", -1, " ".join(rnd.sample(strange, 2))) for _ in range(30)]


def elsewhere():
    """Questions about something the notes do not cover: the requests of the first set, and their first words, asked in the home that has the second alone."""
    return [(k, "", -1, w) for a in json.loads((SETS[list(SETS)[0]] / "same-words.json").read_text(encoding="utf-8")) for k, w in (("question elsewhere", " ".join(a["request"].split())), ("first words elsewhere", " ".join(P.tell(a["request"])[:3])))]


P.phrases = phrases
SAID = "() => { const n = document.getElementById('nomatch'); return n.offsetParent && n.textContent.includes('These have some') ? 1 : 0; }"


def search(job):
    arm, plugin, sets, screen = job; home = P.Home(Path(plugin), sets); rows = []; size = sum(len(n) for s in sets for n in P.NOTES[s].values())
    with P.sync_playwright() as pw:
        b = pw.chromium.launch(args=["--no-sandbox"]); pg = P.opened(b, home, screen)
        for s in sets:
            for kind, topic, i, phrase in phrases(s) + (elsewhere() if sets == list(SETS)[1:] else []):
                n, there, seen, _ = P.put(pg, phrase, P.NOTES[s][topic][i] if topic else "")
                rows.append({"part": "search", "arm": arm, "home": "+".join(sets), "notes": size, "screen": screen, "set": s, "kind": kind, "topic": topic, "note": i, "typed": phrase, "shown": n, "there": there, "seen": seen, "nearest": pg.evaluate(SAID)})
        b.close()
    home.close(); return rows


def tasks(job):
    """The whole way for searches with one wrong word: type key by key, press Enter, then change or remove the note that opened, copy, paste into the hook, read the files."""
    arm, plugin, s, screen = job; rows = []
    with P.sync_playwright() as pw:
        b = pw.chromium.launch(args=["--no-sandbox"])
        for n, (_, topic, i, phrase) in enumerate([p for p in phrases(s) if p[0] == "one wrong word"][::8]):
            home = P.Home(Path(plugin), [s]); pg = P.opened(b, home, screen); before = home.lines(); text = P.NOTES[s][topic][i]; op = ("change", "remove")[n % 2]; new = "The new rule for this is written down in handbook chapter seven."; why = ""; first = False
            P.typed(pg, phrase); _, there, seen, _ = pg.evaluate(P.LOOK, text)
            if not seen: why = "the note is not on the screen"
            else:
                pg.keyboard.press("Enter"); first = pg.evaluate("t => { const d = document.querySelector('.row[open] .row-fact'); return !!d && d.textContent === t; }", text)
                row = pg.locator(".row:not(.hidden)", has=pg.locator(".row-fact", has_text=text)).first
                if not first: row.locator("summary").click()
                row.get_by_role("button", name="Change" if op == "change" else "Remove", exact=True).click()
                if op == "change": row.locator("textarea").fill(new); row.get_by_role("button", name="Use this wording").click()
                pg.locator("#trayacts button").first.click(); body = pg.evaluate("() => __copied[0]")
                home.hook("prompt", stdin=json.dumps({"session_id": "s1", "transcript_path": "/x.jsonl", "cwd": str(home.repo), "permission_mode": "default", "hook_event_name": "UserPromptSubmit", "prompt": f'<pasted_content id="7f3a">\n{body}\n</pasted_content id="7f3a">'}))
                after = home.lines(); gone = [l for l in before if l not in after]; came = [l for l in after if l not in before]
                if not (len(gone) == 1 and text in gone[0] and (len(came) == 1 and new in came[0] if op == "change" else not came)): why = f"wrong files: gone {gone}, came {came}"
            rows.append({"part": "task", "arm": arm, "screen": screen, "set": s, "op": op, "topic": topic, "note": i, "typed": phrase, "seen": seen, "enter": first, "done": not why, "why": why}); pg.context.close(); home.close()
        b.close()
    return rows


def times(arms):
    rows = []
    with P.sync_playwright() as pw:
        b = pw.chromium.launch(args=["--no-sandbox"]); homes = {a: P.Home(Path(p), list(SETS)) for a, p in arms.items()}
        for screen in P.SCREENS:
            pages = {a: P.opened(b, h, screen) for a, h in homes.items()}
            for w in ("service", "who is it that has to look at the service before a release goes out to all of the customers"):
                for k in range(31):
                    for a in ("rv", "vr")[k % 2]:
                        rows.append({"part": "time", "arm": a, "screen": screen, "typed": w, "ms": pages[a].evaluate("p => { const q = document.getElementById('q'), go = x => { q.value = x; q.dispatchEvent(new Event('input')); document.body.offsetHeight; }; go(''); const t = performance.now(); go(p); return performance.now() - t; }", w)})
        for h in homes.values(): h.close()
        b.close()
    return rows


def main():
    arms = {"r": str(Path(sys.argv[1]).resolve()), "v": str(Path(sys.argv[2]).resolve())}; t = time.time(); rows = []
    jobs = [(a, p, sets, sc) for a, p in arms.items() for sets in [[s] for s in SETS] + [list(SETS)] for sc in P.SCREENS]; more = [(a, p, s, sc) for a, p in arms.items() for s in SETS for sc in P.SCREENS]
    with multiprocessing.get_context("fork").Pool(int(os.environ.get("JOBS", "4"))) as pool:
        for part in (pool.map_async(search, jobs, 1), pool.map_async(tasks, more, 1)):
            for r in part.get(): rows += r
    rows += times(arms)
    Path(sys.argv[3]).write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8"); print(f"{len(rows)} lines, {time.time() - t:.0f} s")


if __name__ == "__main__": main()
