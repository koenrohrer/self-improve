#!/usr/bin/env python3
"""Every number on evals/experiments.html is the repo's. Reads files and changes nothing.

    python3 dev/test_experiments_page.py            compare the page with the repo
    python3 dev/test_experiments_page.py --bite     change numbers on a copy in memory, one at a time: each has to be noticed

It does not use the page's builder, except to see that building again gives the same page. It reads the page as a browser would, takes
each text on it back to its source, and allows no digit anywhere that it has not compared."""
import json, random, re, sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
T = lambda rel: (ROOT / rel).read_text(encoding="utf-8")
PAGE = T("evals/experiments.html")
VOID = {"meta", "input", "br", "link", "img"}


class Page(HTMLParser):
    """The text of the page: per experiment and field, and everything outside a field."""
    def __init__(self, s):
        super().__init__(convert_charrefs=True)
        self.stack, self.fields, self.rest, self.loads, self.shape = [], {}, [], [], {}
        self.feed(s); self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "details" and "x" in (a.get("class") or "").split():
            self.now = a["id"]; self.shape[self.now] = ("rel" in a["class"].split(), a["data-topic"])
        if tag == "li" and "value" in a:
            self.handle_data(f" {a['value']} ")                  # the number of a list item is an attribute, and seen all the same
        self.loads += [f"{tag} {k}={v[:60]}" for k, v in attrs if v and (k in ("src", "srcset") or (tag == "link" and k == "href"))]
        self.rest += [v for k, v in attrs if v and k in ("aria-label", "title", "placeholder", "alt", "data-topic")]
        if tag not in VOID:
            self.stack.append((tag, a.get("data-f")))

    def handle_endtag(self, tag):
        assert self.stack.pop()[0] == tag, (tag, self.getpos())

    def handle_data(self, s):
        if any(t in ("script", "style") for t, _ in self.stack):
            return
        f = next((f for _, f in self.stack if f), None)
        if f:
            self.fields[(self.now, f)] = self.fields.get((self.now, f), "") + s + ("" if f != "record" else " ")
        else:
            self.rest.append(s)


def plain(md):
    """Markdown without the two things in it that a reader does not see: the line under a table's head, and where a link goes."""
    return re.sub(r"\]\(https://[^)\s]+\)", "]", re.sub(r"(?m)^\s*\|(?:\s*:?-+:?\s*\|)+\s*$", "", md))


def words(s):
    """Words and numbers in order, in small letters (the page begins a line with a capital). A number keeps its point, comma, sign and percent sign."""
    return re.findall(r"[-+]?\d+(?:[.,:/]\d+)*%?|[^\W\d_]+", s.lower())


def compare(page):
    bad = []
    def same(name, got, want):
        if got != want:
            i = next((i for i, (g, w) in enumerate(zip(got, want)) if g != w), min(len(got), len(want))) if isinstance(got, list) else 0
            bad.append(f"{name}: page {str(got[i:i + 6] if isinstance(got, list) else got)[:90]}, repo {str(want[i:i + 6] if isinstance(want, list) else want)[:90]}")
    p = Page(page)
    f = p.fields
    ids = [f"e{int(k[1:])}" for k in RES if re.fullmatch(r"E\d+", k)]
    same("the experiments on the page", sorted(p.shape), sorted(ids))
    if bad:
        return bad
    for e in ids:
        n = int(e[1:]); d = RES[f"E{n}"]; g = lambda k: f.pop((e, k), None)
        doc = DOCS[n]; cells = GOLD[n]
        same(f"{e} number", g("n"), str(n))
        same(f"{e} title", words(g("title") or ""), words(plain(doc.split("\n", 1)[0].split(": ", 1)[1])))
        for k, want in (("question", d.get("question")), ("ran", cells[0]), ("result", cells[1]), ("decision", d.get("decision"))):
            got = g(k)
            same(f"{e} {k}", got and words(got), want and words(plain(want)))
        for k in ("sessions", "turns"):
            same(f"{e} {k}", g(k), None if d.get(k) is None else f"{d[k]:,}")
        same(f"{e} plugin", g("plugin"), d.get("plugin"))
        same(f"{e} topic", (g("topic"), p.shape[e][1]), (TOPIC.get(n),) * 2)
        # released: the changelog's entry for the version on the page has to name the experiment
        v = g("version")
        same(f"{e} marked as released", p.shape[e][0], v is not None)
        said = d.get("decision") or ""
        same(f"{e} released", v, None if said.startswith(("not ", "nothing")) else next(iter(re.findall(r"\d+\.\d+\.\d+", said)), None))
        if v and not names(ENTRY.get(v, ""), n):
            bad.append(f"{e}: the changelog's entry for {v} does not name it")
        got = g("record")
        same(f"{e} record", words(got or ""), words(plain(doc.split("\n", 1)[1])))
    same("fields nobody compared", sorted(f), [])
    # what is left: the totals, in this order, and not one digit more
    n, rel = len(ids), sum(r for r, _ in p.shape.values())
    size = lambda t: sum(x == t for _, x in p.shape.values())
    totals = [n, rel, n - rel, SESSIONS, TURNS, *VERSION.split("."), n, rel, n - rel, *(size(t) for t in TOPICS)]
    left = re.sub(r"e12\b", "", " ".join(p.rest))                      # the example in the search field
    same("the totals", re.findall(r"\d[\d,]*", left), [str(t) for t in totals])
    same("things loaded from elsewhere", p.loads + re.findall(r"url\((?!data:)[^)]*\)|@import[^;]*", page), [])
    return bad


def names(entry, n):
    return any(any(int(a) <= n <= int(b or a) for a, b in re.findall(r"(\d+)(?: to (\d+))?", m)) for m in re.findall(r"[Ee]xperiments? ((?:\d+|, | and | to )+)", entry))


DATA = json.loads(T("evals/data/results.json")); RES = DATA["experiments"]; VERSION = DATA["plugin_version"]
TOPICS = json.loads(T("evals/data/topics.json"))["topics"]; TOPIC = {n: t for t, ns in TOPICS.items() for n in ns}
DOCS = {int(re.match(r"E(\d+)-", p.name).group(1)): p.read_text(encoding="utf-8") for p in (ROOT / "evals/analysis/experiments").glob("*/E*-*.md")}
GOLD = {}
for line in T("dev/GOLDEN.md").splitlines():
    if re.match(r"\| E\d+ \|", line):
        k, *cells = line.strip()[1:-1].replace("\\|", "\2").split("|")
        GOLD[int(k.strip()[1:])] = [c.strip().replace("\2", "|") for c in cells]
parts = re.split(r"(?m)^## (.+)$", T("CHANGELOG.md")); ENTRY = dict(zip(parts[1::2], parts[2::2]))
SESSIONS, TURNS = re.search(r"of them with sessions, ([\d,]+) in all, ([\d,]+) scripted turns", T("evals/README.md")).groups()

results = []
def ok(name, cond, detail=""):
    results.append((name, bool(cond), str(detail)))

unsorted_ = sorted(int(k[1:]) for k in RES if re.fullmatch(r"E\d+", k) and int(k[1:]) not in TOPIC)
ok("every experiment has a topic: add its number to one list in evals/data/topics.json", not unsorted_, unsorted_)
twice = [n for n in TOPIC if sum(n in ns for ns in TOPICS.values()) > 1]
ok("no experiment has two topics", not twice, twice)
# the page takes both totals from one sentence of evals/README.md; 184 sessions and 3,289 turns of it are from before results.json gave them for each experiment
sums = [f"{b + sum(d.get(k) or 0 for d in RES.values()):,}" for b, k in ((184, "sessions"), (3289, "turns"))]
ok("the totals of sessions and turns are what the experiments add up to", sums == [SESSIONS, TURNS], f"{sums} against {[SESSIONS, TURNS]}")
faults = compare(PAGE)
ok("every text and every number on the page is the repo's", not faults, "; ".join(faults[:5]))
sys.path.insert(0, str(ROOT / "evals")); sys.dont_write_bytecode = True
import experiments_page
ok("building the page again changes nothing (python3 evals/experiments_page.py)", experiments_page.build() == PAGE)
INDEX = T("evals/analysis/experiments/README.md")
ok("building the index again changes nothing", experiments_page.index() == INDEX)
gone = [x for t in (INDEX.replace("](", "](evals/analysis/experiments/"), T("evals/analysis/README.md").replace("](experiments/", "](evals/analysis/experiments/")) for x in re.findall(r"\]\((evals/analysis/experiments/[^)#]+)", t) if not (ROOT / x).exists()]
ok("every link to an experiment leads to its record", not gone, gone[:5])

if "--bite" in sys.argv:
    # one digit changed at a time, wherever a reader sees one: some of every kind of field, and every total
    rnd = random.Random(26); body = PAGE.index("<body>"); end = PAGE.index("<script>", body)
    spots, kind = {}, "total"
    for m in re.finditer(r"<[^>]*>|\d", PAGE[body:end]):
        t = m.group(0)
        if t.isdigit(): spots.setdefault(kind, []).append(body + m.start())
        elif 'data-f="' in t: kind = t.split('data-f="')[1].split('"')[0]
        elif t in ("</summary>", "</dl>"): kind = "total"                 # outside an experiment every number is a total
    tried = missed = 0
    for kind, at in sorted(spots.items()):
        picked = at if kind == "total" else rnd.sample(at, min(6, len(at)))
        for i in picked:
            tried += 1
            if not compare(PAGE[:i] + str((int(PAGE[i]) + 1) % 10) + PAGE[i + 1:]):
                missed += 1; print("not noticed:", kind, repr(PAGE[i - 60:i + 20]))
    ok("a changed number is noticed", tried and not missed, f"{missed} of {tried} not noticed")
    print(f"changed {tried} numbers, one at a time, in {len(spots)} kinds of places ({', '.join(sorted(spots))}): {tried - missed} noticed")

bad = [r for r in results if not r[1]]
for name, good, detail in bad:
    print("FAIL", name, "\n    ", detail[:900])
print(f"{len(results) - len(bad)}/{len(results)} passed")
sys.exit(1 if bad else 0)
