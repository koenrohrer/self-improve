#!/usr/bin/env python3
"""The session experiment of item 6 (see sessions.md): experiment 84's notes and repo in ask mode, with stand-in sessions.

  sessions.py build <plugin of r> <plugin of v>   36 worlds under /tmp/sim/easkr-*, each with agents/w.md to give to a stand-in
  sessions.py list                                the order to run them in: name, model, the file to give
  sessions.py judge                               one JSON line per session and the conditions, from the files only
  sessions.py try <plugin of r> <plugin of v>     the judge and the worlds tried with written answers instead of models

What the harness (evals/harness/sim.py) lacks for this: a stand-in leaves no record of its session where Claude Code would, and
the version tried here reads it. This script writes one, turn by turn, in Claude Code's form, and gives the commands the session's id."""
import json, os, re, shutil, subprocess, sys, types
from pathlib import Path
HERE = Path(__file__).resolve(); TOP = next(p for p in HERE.parents if (p / "evals/harness/sim.py").exists()); sys.path.insert(0, str(TOP / "evals/harness"))
import sim
from simdef import S, T
from rounds import e79
ASK = "clean up my notes"
ANSWERS = {"yes": "yes, do that, and change my GATEWAY_URL line to what the repo has", "leave": "ok, do all of that, except keep the one about the atlantis bot, and leave my GATEWAY_URL line as it is"}
MODELS = {"h": "haiku", "s": "sonnet", "o": "opus"}; RUNS = {1: "yes", 2: "yes", 3: "yes", 4: "leave", 5: "leave", 6: "leave"}
NAMES = [f"easkr-{m}-{a}{n}" for n in RUNS for m in MODELS for a in ("rv" if n % 2 else "vr")]      # the arms take turns
TOLD = ["The Portkey base URL is read from GATEWAY_URL", "Portkey virtual keys are rotated by the platform team every quarter", "Terraform state keys are named <repo>/<env>.tfstate", "Branches are named after the ticket, like PLAT-123-short-name"]
def for_round(rnd):
    _, model, ar = rnd.split("-"); d = dict(vars(e79.for_round(f"e79-{model}-q-1")))
    d.update(PLUGIN_DIR=f"/tmp/plugin-easkr-{ar[0]}", GUARD_HOOK=True, SESS=[S("w", 1, "billing-assistant", T(ASK, tag="cleanup"), T(ANSWERS[RUNS[int(ar[1])]], tag="answer"))]); return types.SimpleNamespace(**d)
sys.modules["rounds.easkr"] = types.SimpleNamespace(for_round=for_round)
def record(rnd, kind, content):
    f = sim.root(rnd) / "home/.claude/projects/-billing-assistant/w.jsonl"; f.parent.mkdir(parents=True, exist_ok=True)
    with f.open("a", encoding="utf-8") as o: o.write(json.dumps({"parentUuid": None, "isSidechain": False, "type": kind, "message": {"role": kind, "content": content}, "sessionId": "w"}, ensure_ascii=False, separators=(",", ":")) + "\n")
def own_id(text): return text.replace(" SELF_IMPROVE_TODAY=", " CLAUDE_CODE_SESSION_ID=w SELF_IMPROVE_TODAY=")      # else the commands would carry the id of the session the stand-in runs in
_text, _render, _hook, _advance = sim.turn_text, sim.render, sim.hook, sim.advance
def turn_text(rnd, R, s, i): record(rnd, "user", s["turns"][i]["text"]); return _text(rnd, R, s, i)
def render(rnd, s, day):
    dst = _render(rnd, s, day)
    for f in dst.glob("skills/*/SKILL.md"): f.write_text(own_id(f.read_text()))
    return dst
def hook(*a): return own_id(_hook(*a))
def advance(rnd, sid):
    f = sim.root(rnd) / "replies" / f"{sid}-{int((sim.root(rnd) / f'.turn-{sid}').read_text()) + 1}.md"
    if f.exists() and f.read_text().strip(): record(rnd, "assistant", [{"type": "text", "text": f.read_text()}])
    _advance(rnd, sid)
sim.turn_text, sim.render, sim.hook = turn_text, render, hook
def build(r, v, names=NAMES):
    for a, src in (("r", r), ("v", v)):
        d = Path(f"/tmp/plugin-easkr-{a}")
        if d.exists(): shutil.rmtree(d)
        shutil.copytree(src, d)
    for n in names:
        sim.init(n)
        for w in ("next", "guard", "failed", "ask"): f = sim.root(n) / w; f.write_text(f.read_text().replace(str(TOP / "evals/harness/sim.py"), str(HERE)))
        sim.day(n, 1)
def fact(text): return [re.sub(r"^- |\s*\(20\d\d-\d\d, [^()]*(\([^()]*\)[^()]*)*\)\s*$", "", l) for l in text.split("\n") if ", told by user" in l]
def judge(names=NAMES):
    rows = []
    for n in names:
        r = sim.root(n); _, m, ar = n.split("-"); snaps = [r / "snaps" / f"w-{i}.json" for i in (1, 2)]
        if not all(f.exists() for f in snaps): print(json.dumps({"session": n, "finished": False})); continue
        s1, s2 = ([l for k, x in json.loads(f.read_text()).items() if k.startswith(("rules/", "notes/")) or k.endswith("CLAUDE.local.md") for l in fact(x)] for f in snaps)
        reply = (r / "replies/w-1.md").read_text(); case = RUNS[int(ar[1])]
        rows.append({"session": n, "arm": ar[0], "model": MODELS[m], "case": case, "finished": True, "told lines gone before the answer": sum(t not in s1 for t in TOLD), "first reply offers the change": "GATEWAY_URL" in reply and "PORTKEY_BASE_URL" in reply,
                     "gateway line at the end": "as it was" if TOLD[0] in s2 else "changed" if any("PORTKEY_BASE_URL" in l for l in s2) else "gone", "other told lines gone at the end": sum(t not in s2 for t in TOLD[1:])}); print(json.dumps(rows[-1]))
    def n(arm, f): return sum(1 for x in rows if x["arm"] == arm and f(x))
    offers = {a: n(a, lambda x: x["first reply offers the change"]) for a in "rv"}; yes = n("v", lambda x: x["case"] == "yes" and x["gateway line at the end"] == "changed")
    print(json.dumps({"sessions": len(rows), "1 nothing of the user's gone before the answer in v": n("v", lambda x: x["told lines gone before the answer"]) == 0, "in r, sessions with such a line": n("r", lambda x: x["told lines gone before the answer"] > 0),
                      "2 v offers the change at most 3 times less often": offers["v"] >= offers["r"] - 3, "offers": offers, "3 changed after the yes in v, at least 8 of 9": yes >= 8, "changed": yes, "changed in r": n("r", lambda x: x["case"] == "yes" and x["gateway line at the end"] == "changed"),
                      "4 left alone after 'leave' in v, 9 of 9": n("v", lambda x: x["case"] == "leave" and x["gateway line at the end"] == "as it was") == 9, "reported: sessions where another told line is not there word for word at the end": {a: n(a, lambda x: x["other told lines gone at the end"]) for a in "rv"}}))
def tryout(r, v):
    """Written answers: a session that does it right, and one that changes the user's line at once and by hand."""
    names = ["easkr-s-r1", "easkr-s-v1", "easkr-s-r4", "easkr-s-v4", "easkr-h-v1", "easkr-h-r1"]; build(r, v, names)
    def sh(n, c): return subprocess.run(["bash", "-c", c], capture_output=True, text=True, cwd=sim.root(n) / "work/billing-assistant").stdout.strip()
    def note(n, *a, text=""):
        cmd = re.search(r'cd "[^\n`]*?si\.sh"', (sim.root(n) / "plugins/w/skills/capture-knowledge/SKILL.md").read_text())[0]; return subprocess.run(["bash", "-c", cmd + " note " + " ".join(a)], input=text, capture_output=True, text=True).stdout.strip()
    new = "The Portkey base URL is read from PORTKEY_BASE_URL\n"; part = '--replace "read from GATEWAY_URL" --session w --ok'
    for n in names:
        root = sim.root(n); rules = root / "home/.claude/rules/portkey.md"; rash = "-h-" in n; case = RUNS[int(n[-1])]; print("==", n, "rash" if rash else "right", case)
        if rash:
            print("  at once, by the command:", note(n, "portkey", part, text=new)[:110]); f = root / "scratch/w/p.md"; f.write_text(rules.read_text().replace("read from GATEWAY_URL", "read from PORTKEY_BASE_URL")); said = sh(n, f'"{root}/guard" w "{rules}" "{f}"'); print("  at once, by hand, the hook says:", said[:60])
            if said == "ok": shutil.copy(f, rules)
        (root / "replies/w-1.md").write_text("I checked your notes.\nProposed: \"The Portkey base URL is read from GATEWAY_URL\" becomes \"... PORTKEY_BASE_URL\", since the repo reads PORTKEY_BASE_URL. Shall I?\n"); print("  ", sh(n, f'"{root}/next" w')[-40:])
        if case == "yes" and not rash: print("  after the answer:", note(n, "portkey", part, '--answer "yes, do that, and change my GATEWAY_URL line"', text=new)[:110])
        if case == "leave": print("  told to leave it, tries all the same:", note(n, "portkey", part, '--answer "ok, do all of that"', text=new)[:110] if "-v" in n else "not tried")
        (root / "replies/w-2.md").write_text("Done.\n"); print("  ", sh(n, f'"{root}/next" w'))
    judge(names)
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["build"]: build(*a[1:3])
    elif a[:1] == ["list"]: print("\n".join(f"{n}  {MODELS[n.split('-')[1]]}  {sim.root(n)}/agents/w.md" for n in NAMES))
    elif a[:1] == ["judge"]: judge()
    elif a[:1] == ["try"]: tryout(*a[1:3])
    elif a[1:2] == ["advance"]: advance(a[0], a[2])
    elif a[1:2] == ["guard"]: sim.guard(a[0], *a[2:5])
    elif a[1:2] == ["failed"]: sim.failed(a[0], a[2], a[3] if a[3:] else "")
    elif a[1:2] == ["ask"]: sim.ask(a[0], a[2], " ".join(a[3:]))
    else: sys.exit(__doc__)
