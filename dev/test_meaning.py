#!/usr/bin/env python3
"""Is the right note found when the request shares no word with it? Run: python3 dev/test_meaning.py
The material, who wrote it and in which order: dev/meaning/README.md. Every note is saved and every request asked through the scripts themselves.

  --plugin DIR   score another plugin folder (the version before, say); one that does not know the words is scored without them
  --set DIR      another set of material, laid out as dev/meaning is; only its numbers are printed
  --show         name each request that missed its note and each wrong note
  --speed        what the words cost an ordinary prompt: the same calls with and without them, in turn"""
import argparse, json, os, random, re, statistics, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent
SET = HERE / "meaning"
sys.path.insert(0, str(SET)); sys.dont_write_bytecode = True
from words import shared
BASH = "/bin/bash" if os.name != "nt" else os.environ.get("TEST_BASH", r"C:\Program Files\Git\bin\bash.exe")
NAMED = re.compile(r"You have saved notes on ([a-z0-9-]+) that are not loaded")
read = lambda name: json.loads((SET / name).read_text(encoding="utf-8"))
results = []
def ok(name, cond, detail=""): results.append((name, bool(cond), detail))

class Home:
    """A throwaway home folder. loaded_notes: 1, so that every topic but the always loaded ones waits outside the session."""
    def __init__(self, plugin):
        self.plugin, self.dir = Path(plugin).resolve(), Path(tempfile.mkdtemp(prefix="meaning-")).resolve()
        self.c, self.proj = self.dir / ".claude", self.dir / "proj"
        self.proj.mkdir(); (self.c / "self-improve").mkdir(parents=True)
        (self.c / "self-improve/settings.md").write_text("mode: auto\npage_refresh: off\nloaded_notes: 1\n")
    def run(self, *args, stdin="", **more):
        env = {**os.environ, "HOME": str(self.dir), "USERPROFILE": str(self.dir), "CLAUDE_PLUGIN_ROOT": self.plugin.as_posix(), "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "SELF_IMPROVE_TODAY": "2026-12-08", **more}
        p = subprocess.run([BASH, (self.plugin / "hooks/si.sh").as_posix(), *args], input=stdin.encode(), capture_output=True, env=env, cwd=self.proj)
        return (p.stdout + p.stderr).decode("utf-8", "replace")
    def note(self, topic, fact, *args): return self.run("note", topic, *args, stdin=fact + "\n")
    def ask(self, text, sid="s", **more): return self.run("prompt", stdin=json.dumps({"session_id": sid, "cwd": self.proj.as_posix(), "prompt": text}, ensure_ascii=False), **more)
    def text(self, rel):
        p = self.c / rel
        return p.read_text(encoding="utf-8") if p.exists() else ""

def stems(text):
    """What stems in si.sh makes of a list of words."""
    out = []
    for w in re.sub(r"[^A-Za-z0-9_]", " ", text).split():
        end = "" if w.endswith("ss") else next((e for e in ("ing", "ed", "es", "s", "e") if w.endswith(e) and len(w) >= len(e) + 3), "")
        w = w[:len(w) - len(end)]
        if w.lower() not in map(str.lower, out): out.append(w)
    return "".join(f" {w}" for w in out) + " "
STOP = set(re.search(r"STOP_WORDS='([^']*)'", (HERE.parent / "plugin/hooks/lib/layers.sh").read_text(encoding="utf-8")).group(1).split())
def line(topic, w, fact):
    """One line of the words file, as related_add writes it: w is the text given with --with, or {"alone", "with"} for a line as 0.2.132 (two lists) or 0.2.133 (one, each word once) left it."""
    parts = {p[:-1] if p.endswith("s") else p for p in [topic, *topic.split("-")]}
    own = " ".join(q for q in re.sub(r"[^A-Za-z0-9_]", " ", fact).split() if len(q) >= 4 and not re.fullmatch(r"[0-9_]+", q) and q.lower() not in STOP and (q[:-1] if q.lower().endswith("s") else q).lower() not in parts)
    if not isinstance(w, str): return "\t".join((topic, stems(w["alone"]), stems(w["with"] + " " + own), fact)) + "\n"
    kept = "".join(stems(" ".join(x for x in re.sub(r"[^A-Za-z0-9_]", " ", one).split() if x.lower() not in STOP))[1:] for one in w.split("/"))
    return "\t".join((topic, "+", " " + kept + "".join(x + " " for x in stems(own).split() if x.lower() not in kept.lower().split()), fact)) + "\n"
def before(text):
    """What 0.2.133 and 0.2.134 kept of the eight requests: each word once."""
    return {"alone": "", "with": " ".join(x for x in re.sub(r"[^A-Za-z0-9_]", " ", text).split() if x.lower() not in STOP)}
def filled(plugin, words=None, seed=None):
    """All 120 notes, with the words of one writer or without: the files as the note command writes them (behaviour() compares), the rest made by one session start."""
    home = Home(plugin); notes = read("notes.json"); lines = []
    order = sorted(notes)
    if seed is not None: random.Random(seed).shuffle(order)
    for n, topic in enumerate(order):
        f = home.c / "rules" / f"{topic}.md"; f.parent.mkdir(exist_ok=True)
        f.write_text("<!-- managed by self-improve -->\n# Topic\n" + "".join(f"- {x} (2026-11, told by user)\n" for x in notes[topic]), encoding="utf-8")
        os.utime(f, (time.time() - 9000 + n * 60,) * 2)      # a fixed order, which decides between topics that fit equally well
        if words: lines += [line(topic, w, x) for w, x in zip(words[topic], notes[topic])]
    if words: (home.c / "self-improve/related.txt").write_text("".join(lines), encoding="utf-8")
    home.run("session-start", stdin=json.dumps({"session_id": "s", "cwd": home.proj.as_posix()}))
    assert len(list((home.c / "self-improve/notes").glob("*.md"))) == len(notes), "not every topic was moved out"
    return home

def score(home, show=False):
    """found: requests without a shared word whose topic is named; beside: other topics named there; ordinary: ordinary requests with any topic named; same: found among the requests that do share words; wrong: every topic named that is not the needed one, over all of these"""
    asks, same, plain = read("requests.json"), read("same-words.json"), read("ordinary.json")
    ask = lambda texts: list(ThreadPoolExecutor(4).map(lambda x: NAMED.findall(home.ask(x[1], f"s{x[0]}")), enumerate(texts)))
    got = ask([a["request"] for a in asks + same] + plain)
    n, m = len(asks), len(asks) + len(same)
    if show:
        for a, g in zip(asks, got):
            if g != [a["topic"]]: print("   ", "missed" if a["topic"] not in g else "beside", a["topic"], a["note"], g, "|", a["request"])
        for o, g in zip(plain, got[m:]):
            if g: print("    ordinary", g, "|", o)
    more = {}
    if (SET / "requests-sonnet.json").exists():          # a second writer for both kinds: a model finds the requests it would have written itself more easily, and longer ordinary requests hold more words
        by2, long = read("requests-sonnet.json"), read("ordinary-opus.json"); every = plain + long; six = [" ".join(every[(i * 7 + j * 41) % len(every)] for j in range(6)) for i in range(100)]
        g2, g3, g4 = ask([a["request"] for a in by2]), ask(long), ask(six)
        more = {"found, second writer": sum(a["topic"] in g for a, g in zip(by2, g2)), "of its": len(by2), "ordinary, longer": sum(map(bool, g3)), "of longer": len(long), "six ordinary in one": sum(map(bool, g4)), "of six": len(six)}
    return {**more, "found": sum(a["topic"] in g for a, g in zip(asks, got)), "of": n, "beside": sum(x != a["topic"] for a, g in zip(asks, got) for x in g),
            "ordinary": sum(bool(g) for g in got[m:]), "of ordinary": len(plain), "same": sum(a["topic"] in g for a, g in zip(same, got[n:])), "of same": len(same),
            "wrong": sum(x != a["topic"] for a, g in zip(asks + same, got) for x in g) + sum(len(g) for g in got[m:])}

def speed(a, b):
    """The ordinary requests in two homes in turn, three rounds, the best of the three for each request, so that a slow moment of the machine does not count: median ms in each, median of the differences, and how many of those that name nothing got a longer text in b."""
    t = {a: [], b: []}; longer = set(); texts = read("ordinary.json")
    for text in texts * 3:
        out = {}
        for h in (a, b): s = time.perf_counter(); out[h] = h.ask(text); t[h].append((time.perf_counter() - s) * 1000); out[h] = out[h].replace(h.plugin.as_posix(), "")      # a text may name the plugin's folder
        if not NAMED.search(out[a] + out[b]) and len(out[b]) > len(out[a]): longer.add(text)
    t = {h: [min(x[i::len(texts)]) for i in range(len(texts))] for h, x in t.items()}
    return {"ms": round(statistics.median(t[a]), 1), "ms with words": round(statistics.median(t[b]), 1), "difference": round(statistics.median(y - x for x, y in zip(t[a], t[b])), 1), "longer": len(longer)}

def behaviour(plugin):
    h = Home(plugin); W = ["--with", "WireGuard asks the freelancer for a login / two hotels where no laptop is connecting / which agency has Tunnels with anyconnect on a freelancer's laptop"]
    fact = "Contractors get vpn access through the Gatekeeper form, never by mail"; ask = "the freelancer sits in a hotel and cannot connect the laptop"
    out = h.note("vpn", fact)
    ok("without the words a request that says it differently names nothing", not NAMED.search(h.ask(ask)), out)
    ok("the note is listed as one without words", h.run("related") == f"vpn\t{fact}\n", h.run("related"))
    out = h.note("vpn", fact, *W)
    ok("a note that is there gets its words, and is not written again", out.startswith("Already saved, nothing written but its related words") and h.text("self-improve/notes/vpn.md").count("Gatekeeper") == 1, out)
    ok("the words are kept as filled() writes them", h.text("self-improve/related.txt") == line("vpn", W[1], fact), h.text("self-improve/related.txt"))
    odd = "Größe und Maß of a crate – naïve, 5 % off"; h.note("crate", odd, "--with", "how wide is the box"); h.note("crate", odd, "--with", "how wide is the parcel"); rows = [x for x in h.text("self-improve/related.txt").splitlines() if x.startswith("crate\t")]
    ok("words given again replace those that were there, also beside a note with other letters than a to z", len(rows) == 1 and " parcel " in rows[0] and " box " not in rows[0] and rows[0].endswith("\t" + odd), rows)
    f = h.c / "self-improve/related.txt"; was = f.read_bytes(); f.write_bytes(b"\xef\xbb\xbf" + was.replace(b"\n", b"\r\n")); h.note("crate", "Another fact on crates", "--with", "stack them by two")
    ok("a word list that an editor on Windows saved is still read", [x.split("\t")[0] for x in h.text("self-improve/related.txt").replace("\r", "").splitlines()] == ["vpn", "crate", "crate"], f.read_bytes())
    h.run("note", "crate", "--remove", "Größe und Maß"); h.run("note", "crate", "--remove", "Another fact on crates")
    ok("then the list is empty", h.run("related").startswith("Every note"), h.run("related"))
    ok("four of its words name it, in other forms, two of them from two requests", NAMED.findall(h.ask(ask)) == ["vpn"], h.ask(ask))
    ok("the track record counts it for that topic, once per request", h.text("self-improve/track.new").splitlines()[-2:] == ["2026-12-08\tvpn"] * 2, h.text("self-improve/track.new"))
    ok("small words of the requests are not kept", not {"for", "the", "which", "with", "where"} & set(re.findall(r" ([a-z]+)=", h.text("self-improve/notes/.related"))) and " which " not in h.text("self-improve/related.txt"), h.text("self-improve/notes/.related"))
    ok("three of its words do not", not NAMED.search(h.ask("book a hotel for the freelancer of the agency")))
    ok("one word alone does not", not NAMED.search(h.ask("draw a tunnel in the level editor")))
    ok("the words are not in the note, the index or the log", not any("anyconnect" in h.text(f).lower() for f in ("self-improve/notes/vpn.md", "rules/self-improve-index.md", "self-improve/log.md")))
    ok("the bare name is not enough when other words are known", not NAMED.search(h.ask("rename the variable vpn to tunnel_id")))
    ok("the name and two other words of the topic are", NAMED.findall(h.ask("vpn is down on the freelancer's laptop")) == ["vpn"], h.ask("vpn is down on the freelancer's laptop"))
    h.note("vpn", "The vpn invoice goes to Marlow")
    ok("a topic that has a note without words is named by its name alone, as before", NAMED.findall(h.ask("rename the variable vpn to tunnel_id")) == ["vpn"])
    h.run("note", "vpn", "--remove", "Marlow")
    ok("capitals and letters with accents, in the language a terminal sets", NAMED.findall(h.ask("Für den FREELANCER: Laptop, Hôtel – AGENCY cannot CONNECT", LANG="en_US.UTF-8", LC_ALL="en_US.UTF-8")) == ["vpn"])
    table = [x.split() for x in (plugin / "hooks/si.sh").read_text(encoding="utf-8").split("\n") if ") " in x and " load " in x and "layers" in x.split()]
    ok("every command that sorts the notes loads the words too", len(table) >= 4 and all("related" in x for x in table), table)
    best = 99
    for sid in ("long-1", "long-2", "long-3"):          # the first request of a session, which takes longest; the best of three, so that a slow moment of the machine does not count
        s = time.perf_counter(); out = h.ask(ask + " " + "Größe – naïve plain words, " * 1500, sid, LC_ALL="en_US.UTF-8"); best = min(best, time.perf_counter() - s)
    ok("40,000 letters are answered within the hook's five seconds", NAMED.findall(out) == ["vpn"] and best < 5, f"{best:.1f} s {out[:300]}")
    h.note("printer", "The label printer on floor two needs driver nine", "--with", "zebra toner / sticker paper jam queue")
    h.note("vpn", "The vpn drops every connection at midnight", "--with", "night disconnect session kick")
    ok("the words of another note of the topic add little", not NAMED.search(h.ask("kick the freelancer out of the laptop pool")))
    out = h.note("vpn", "Contractors get vpn access from the Harbor desk", "--replace", "Gatekeeper form", "--with", "openvpn / supplier visit badge / the badge of a supplier is gone")
    ok("a replaced note takes its words with it", "wireguard" not in h.text("self-improve/related.txt").lower() + h.text("self-improve/notes/.related").lower() and NAMED.findall(h.ask("the supplier forgot the badge for the visit to the harbor")) == ["vpn"], out)
    h.run("undo")
    ok("undo leaves no words of the note it took back", "openvpn" not in h.text("self-improve/related.txt") + h.text("self-improve/notes/.related"), h.text("self-improve/related.txt"))
    h.run("note", "vpn", "--remove", "midnight")
    ok("a removed note leaves none either", "midnight" not in h.text("self-improve/related.txt") and "disconnect" not in h.text("self-improve/notes/.related"), h.text("self-improve/related.txt"))
    p = h.c / "self-improve/notes/printer.md"; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(h.text("self-improve/notes/printer.md").replace("driver nine", "driver ten"))
    h.run("session-start", stdin=json.dumps({"session_id": "s", "cwd": h.proj.as_posix()}))
    ok("a note changed by hand loses its words at the next session start, and no empty file stays", h.text("self-improve/related.txt") == h.text("self-improve/notes/.related") == "", h.text("self-improve/related.txt"))
    notes, w = read("notes.json"), read("words-opus.json"); some = [(x, i) for x in sorted(notes)[::6] for i in (0, 3)]
    for x, i in some: h.note(x, notes[x][i], "--with", w[x][i])
    ok("ten notes of the set are kept as filled() writes them", sorted(h.text("self-improve/related.txt").splitlines(True)) == sorted(line(x, w[x][i], notes[x][i]) for x, i in some), h.text("self-improve/related.txt"))
    for x, i in some: h.run("note", x, "--remove", notes[x][i])
    many = [("alpha", "lantern harbor"), ("bravo", "lantern harbor"), ("charlie", "lantern orchid"), ("delta", "lantern"), ("echo", "lantern"), ("foxtrot", "lantern")]
    for x, w1 in many: h.note(x, f"Rule number one of {x}", "--with", w1)
    points = {k: int(v) for k, v in re.findall(r" (\w+)=:(\d+)", h.text("self-improve/notes/.related"))}
    ok("the fewer topics have a word, the more it counts, and one that most have counts nothing", points.get("orchid", 0) > points.get("harbor", 0) > 0 and "lantern" not in points, points)
    h.note("golf", "Rule number one of golf", "--with", "orchid blooms / orchid pots / meadow")
    row = re.search(r" orchid=([^;]*);", h.text("self-improve/notes/.related")); pair = [int(x) for x in re.findall(r":(\d+)", row[1])] if row else []
    ok("a word of two requests counts more than a word of one", len(set(pair)) == 2, row and row[0])
    for x in [x for x, _ in many] + ["golf"]: h.run("note", x, "--remove", "Rule number one")
    h.note("vpn", fact)
    for name, old in (("two lists that 0.2.132", {"alone": "wireguard anyconnect", "with": "freelancer hotels laptop agency"}), ("eight requests that 0.2.134", before(W[1]))):
        (h.c / "self-improve/related.txt").write_text(line("vpn", old, fact), encoding="utf-8")
        h.run("session-start", stdin=json.dumps({"session_id": "s", "cwd": h.proj.as_posix()}))
        ok(f"the {name} kept still name their note", NAMED.findall(h.ask("wireguard on the laptop of a freelancer in a hotel")) == ["vpn"], h.text("self-improve/notes/.related"))
        ok(f"the {name} kept are listed for the notes check, which gives such a note its requests", f"vpn\t{fact}\n" in h.run("related"), h.run("related"))
    for name, index in (("0.2.132", " printer vpn \nf freelancer=1 0-;\nh hotel=1+ 0;\nl laptop=0 1+;\n"), ("0.2.134", " printer vpn \nf freelancer=60 0;\nh hotel=60 0;\nl laptop=60 0 1;\n")):
        (h.c / "self-improve/notes/.related").write_text(index); out = h.ask("the freelancer has a laptop in the hotel")
        ok(f"an index that a session on {name} wrote meanwhile does no harm", "error" not in out and not NAMED.search(out), out)
    h.run("note", "vpn", "--remove", "Gatekeeper")
    secret = "ghp_" + "a1B2c3D4e5F6g7H8i9J0" + "k1L2m3N4o5P6q7R8"
    out = h.note("vpn", "The vpn gateway is called lighthouse", "--with", "wireguard " + secret)
    ok("a secret among the words is refused", out.startswith("Not saved:") and "lighthouse" not in h.text("self-improve/notes/vpn.md") and secret not in h.text("self-improve/related.txt"), out)
    f = h.c / "self-improve/related.txt"; f.write_text("vpn\t " + secret + " \t \tx\n")
    p = subprocess.run([BASH, (h.plugin / "hooks/secret-guard.sh").as_posix(), "--scan"], capture_output=True, env={**os.environ, "HOME": str(h.dir), "USERPROFILE": str(h.dir)}, cwd=h.proj); out = p.stdout.decode("utf-8", "replace")
    ok("the guard's scan reads the words too, and shows no value", "related.txt:1" in out and secret not in out, out); f.unlink()
    out = h.note("repo", "The vpn config of this repo lives in ops", *W)
    ok("a repo's own note keeps no words: it is always loaded there", out.startswith("Saved:") and not h.text("self-improve/related.txt"), out)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plugin", default=HERE.parent / "plugin"); ap.add_argument("--set", type=Path); ap.add_argument("--show", action="store_true"); ap.add_argument("--speed", action="store_true")
    a = ap.parse_args(); SET = a.set or SET; writers = sorted(f.stem[6:] for f in SET.glob("words-*.json"))
    if a.speed: print(speed(filled(a.plugin), filled(a.plugin, read(f"words-{writers[0]}.json")))); sys.exit()
    knows = "--with" in (Path(a.plugin) / "hooks/lib/note.sh").read_text(encoding="utf-8")
    arms = ["no words"] + (writers if knows else [])
    with ThreadPoolExecutor(3) as pool: homes = list(pool.map(lambda w: filled(a.plugin, None if w == "no words" else read(f"words-{w}.json")), arms))
    scores = {}
    for w, h in zip(arms, homes): scores[w] = score(h, a.show); print(f"{w:10}", scores[w], flush=True)
    if a.show or a.set: sys.exit()
    # What this version reaches on this set, less a little: the rule was chosen on it, so this holds a level and proves none (dev/meaning/README.md).
    none = scores["no words"]; asks = read("requests.json") + read("requests-sonnet.json")
    ok("the set: 200 requests over 30 topics, none sharing a word with its note", len(asks) == 200 and not [x for x in asks if shared(x["request"], x["topic"], read("notes.json")[x["topic"]][x["note"]])])
    ok("without words hardly any is found", none["found"] <= 2, none)
    for w, least, second in (("opus", 72, 50), ("sonnet", 75, 66)):
        s = scores.get(w, none)
        ok(f"with the words of {w} at least {least} of 100 are found, and {second} of the second writer's 100", s["found"] >= least and s["found, second writer"] >= second, s)
        ok(f"with the words of {w} no request that shares words with its note is served worse", s["same"] >= none["same"] and s != none, s)
        ok(f"with the words of {w} no more ordinary requests get a note than with 0.2.134", s["ordinary"] + s["ordinary, longer"] <= {"opus": 8, "sonnet": 10}[w], s)
        ok(f"with the words of {w} most long requests about other things get none", s["six ordinary in one"] <= s["of six"] / 2, s)
    behaviour(a.plugin)
    bad = [x for x in results if not x[1]]
    for name, _, detail in bad: print("FAILED:", name, "|", str(detail)[:600])
    print(f"{len(results) - len(bad)} passed, {len(bad)} failed"); sys.exit(bool(bad))
