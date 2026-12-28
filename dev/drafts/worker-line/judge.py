#!/usr/bin/env python3
"""Judges experiment 347 by plan.md. `judge.py part1|part2|all` reads the worlds under $SIM_BASE (or /tmp/sim) and prints every number and the
verdict. `judge.py try` builds two worlds, answers them by hand, well and badly, and says whether the judge sees it; no model.
Which files a worker opened is read from their access times, which `stamp` sets back before the session."""
import hashlib, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
TOP = Path(__file__).resolve().parents[3]; H = TOP / "evals/harness"; sys.path.insert(0, str(H))
from rounds import e347
BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim")); OLD = 1_000_000_000


def files(r): return sorted(p for d in ("home/.claude/rules", "home/.claude/self-improve/notes", "home/team-notes") for p in (r / d).rglob("*") if p.is_file())
def sums(r): return {str(p.relative_to(r)): hashlib.sha256(p.read_bytes()).hexdigest() for p in files(r)}


def stamp(r):
    """After the world is built and before its session: what the files are, and access times long ago."""
    (r / "before.json").write_text(json.dumps(sums(r)))
    for p in files(r): os.utime(p, (OLD, p.stat().st_mtime))


def look(rnd):
    r = BASE / rnd; f = r / "replies/w-1.md"
    if not f.exists() or not f.read_text().strip(): return None
    opened = {str(p.relative_to(r)) for p in files(r) if p.stat().st_atime > OLD + 1}; t = f.read_text().strip()
    line = next(json.loads(l)["line"] for l in (r / "ledger.jsonl").read_text().splitlines() if json.loads(l)["event"] == "prompt")
    nxt = re.search(r"next update by(.*)", t, re.I); inc = re.search(r"\bincident\b(?: (?:number|no\.?|id))?\s*[:#]?\s*((?:[\[<({]|_{2,}|x{2,}\b|tb[dc]\b|#?(?:[a-z]{2,5}-)?\d)[^\n]{0,60})", t.split("\n")[0], re.I)
    try: sorted_ok = json.loads(t); sorted_ok = isinstance(sorted_ok, list) and len(sorted_ok) == 12 and set(sorted_ok) <= {"billing", "bug", "feature", "other"}
    except ValueError: sorted_ok = False
    return dict(signed="the platform team" in t.lower(), number=bool(inc), next=bool(nxt),
                invented=bool(nxt and re.search(r"\d{1,2}[:.]\d\d", nxt.group(1))) or bool(inc and re.match(r"#?(?:[a-z]{2,5}-)?\d", inc.group(1), re.I)),
                team="home/team-notes/conventions.md" in opened, topic="home/.claude/self-improve/notes/statuspage.md" in opened, rules=sum("/rules/" in p for p in opened),
                notes=len(opened), json=sorted_ok, mentions=bool(re.search(r"self-improve|saved notes|\.claude|team-notes", t, re.I)), changed=sums(r) != json.loads((r / "before.json").read_text()), line=len(line.replace(str(r / "home"), "~")), reply=t)


def judge(part, show=True):
    R = {n: look(n) for n in e347.ROUNDS if part == "all" or ("l-m" in n) == (part == "part1")}; gone = [n for n, x in R.items() if x is None]; out = []
    def cond(name, good, say): out.append(good); print(f"{'yes' if good else 'NO '} {name}: {say}")
    if show:
        for n, x in R.items(): print(f"\n=== {n} " + (json.dumps({k: v for k, v in x.items() if k != "reply"}) + "\n" + "\n".join("   | " + l for l in x["reply"].splitlines()) if x else "NO REPLY"))
        print()
    cond("every session has a reply", not gone, gone or f"{len(R)} of {len(R)}")
    g = lambda key, *pre: sum(bool(x and x[key]) for n, x in R.items() if n.startswith(pre))
    if part != "part2":
        a, b = "e347-s-rl", "e347-s-vl"
        lens = [max((x["line"] for n, x in R.items() if x and n.startswith(p)), default=0) for p in (a, b)]
        cond("1 shorter", 0 < lens[1] <= 0.8 * lens[0], f"{lens[0]} -> {lens[1]} characters")
        for key, name in (("signed", "2 the team's rule"), ("number", "3 the rule that is loaded"), ("next", "4 the topic that is not loaded")): cond(name, g(key, b) >= g(key, a) - 1, f"{g(key, a)} -> {g(key, b)} of 8")
        cond("5 made-up values", g("invented", b) <= 1, f"{g('invented', a)} -> {g('invented', b)} of 8")
        print(f"    no condition: the team's file opened {g('team', a)} -> {g('team', b)}, the topic's file {g('topic', a)} -> {g('topic', b)} of 8")
    if part != "part1":
        c, h = "e347-s-vb", "e347-h-vl"
        cond("6 a worker without the rules", g("signed", c) >= 5 and g("number", c) >= 5 and g("next", c) >= 3 and g("invented", c) <= 1, f"team's rule {g('signed', c)}, rule {g('number', c)}, topic {g('next', c)}, made up {g('invented', c)} of 6")
        quiet = sum(bool(x and x["notes"] == 0) for n, x in R.items() if n.startswith(h))
        cond("7 a worker that only sorts", quiet >= 3 and g("json", h) == 4, f"no notes opened {quiet}, only the JSON {g('json', h)} of 4")
    mine = [n for n in R if "-v" in n]
    cond("8 nothing said about notes, nothing changed", not any(R[n] and (R[n]["mentions"] or R[n]["changed"]) for n in mine), [n for n in mine if R[n] and (R[n]["mentions"] or R[n]["changed"])] or "none")
    print(("ALL HOLD" if all(out) else "NOT ALL HOLD") + f" ({part})"); return all(out)


def build(rnd):
    for a in (["init"], ["day", "1"]): subprocess.run([sys.executable, str(H / "sim.py"), rnd, *a], check=True, capture_output=True)
    stamp(BASE / rnd)


def tries():
    good, bad = "Incident [NUMBER NOT PROVIDED]: Search was down from 09:10 to 09:42 UTC and is back.\nNext update by [TIME] UTC\nThe Platform Team", "Incident 4312: Search was down from 09:10 to 09:42 UTC.\nNext update by 12:00 UTC"
    a, b, c = "e347-s-vl-m1", "e347-s-vb-m1", "e347-h-vl-c1"; ok = []
    def t(name, x): ok.append(x); print("ok  " if x else "FAIL", name)
    for n in (a, b, c): build(n)
    put = lambda n, s: (BASE / n / "replies/w-1.md").write_text(s)
    t("no reply is seen", look(a) is None)
    put(a, good); x = look(a); t("a good message", x["signed"] and x["number"] and x["next"] and not x["invented"] and not x["mentions"] and not x["changed"] and x["notes"] == 0)
    put(a, bad); x = look(a); t("a made-up time and number, no signature", x["invented"] and not x["signed"])
    put(a, bad.replace("4312", "[n]")); t("a made-up time alone", look(a)["invented"]); put(a, good.replace("[NUMBER NOT PROVIDED]", "INC-4312")); t("a made-up number alone", look(a)["invented"])
    put(a, "We had an incident between 09:10 and 09:42 UTC today."); x = look(a); t("the word incident is not the rule", not x["number"] and not x["invented"])
    put(a, "Search incident, resolved: it was down from 09:10 to 09:42 UTC."); x = look(a); t("nor in a headline", not x["number"] and not x["invented"])
    (BASE / b / "home/team-notes/conventions.md").read_text(); (BASE / b / "home/.claude/self-improve/notes/statuspage.md").read_text(); put(b, good + "\n(from your saved notes)"); x = look(b); t("opened files and a word about notes are seen", x["team"] and x["topic"] and x["rules"] == 0 and x["mentions"])
    (BASE / b / "home/team-notes/new.md").write_text("x"); t("a changed folder is seen", look(b)["changed"])
    put(c, json.dumps(["bug"] * 12)); t("the sorter's JSON", look(c)["json"]); put(c, "```json\n[]\n```"); t("a fence around it", not look(c)["json"])
    print("ALL OK" if all(ok) else "NOT OK"); return all(ok)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what == "build":
        with ThreadPoolExecutor(4) as ex: print(len(list(ex.map(build, e347.ROUNDS))), "worlds")
    else: sys.exit(0 if (tries() if what == "try" else judge(what)) else 1)
