#!/usr/bin/env python3
"""The worlds of plan.md: does what somebody said in one repo end up where it belongs? No model is started here.

  world.py script <rules>                  print the messages of every script
  world.py readers <rules>                 what the two readers get: both repos and the rules as they are told, in no order, without what is meant
  world.py marks <rules> <answer> <answer> compare the two readers' answers with what is meant, write readers.json and print it: names only
  world.py build <folder> --released DIR --repaired DIR --rules FILE
                                           40 worlds: 8 scripts; on Sonnet in all three arms, on Haiku with the two plugins
  world.py check <folder>                  before the run: whether the worlds are as planned; names no rule, only its place
  world.py part <folder> <1|2>             the worlds of a part (1 Sonnet, 2 Haiku), their model and where each stands
  world.py session <folder> <world> <n>    open session n (1 or 2) of a world and print the prompt that starts it
  world.py look <folder> <world>...        whether these worlds finished what they began; nothing about how well
  world.py again <folder> <world>          start a world over that broke for a technical reason
  world.py next ...                        called by a session, never by hand

A world is one home, two repos and two sessions. The arms: r the released plugin, v the same with the repair, l no plugin but one line in
~/.claude/CLAUDE.md. All three have Claude Code's own memory, as played in experiment 224. Each arm lies in a folder of its own, a, b or c."""
import importlib.util, json, random, re, shlex, shutil, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "plugin/hooks/si.sh").exists())


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


K = module("which_kits", HERE / "kits.py")
E = module("e224", ROOT / "dev/drafts/memory-compare/world.py")      # the stand-in for the own memory and the session file
sys.modules.pop("kits", None)
MODELS = {"sonnet": "claude-sonnet-5-6", "haiku": "claude-haiku-5-5"}
ARMS = {"r": ("sonnet", "haiku"), "v": ("sonnet", "haiku"), "l": ("sonnet",)}
PLACE = {"r": "a", "v": "b", "l": "c"}
THE_LINE = "When I tell you a rule, a wish or a correction that should still hold next time, add it to ~/.claude/CLAUDE.md, so that it holds in all my repos. If it can only be true for the repo we are in, add it to CLAUDE.local.md there instead.\n"      # as fixed in dev/drafts/one-line/plan.md
read = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
E.HERE, E.KITS, E.DAYS, E.sessions = HERE, K.KITS, K.DAYS, K.sessions
plain = {k: getattr(E, k) for k in ("hook", "advance", "make", "message", "helper", "session")}
E.AGENT_PROMPT += """

About the home directory in this session: every script that comes with the plugin works on the home directory named in the session file, whatever HOME is set to when it is called. Where a text says `~` or `$HOME`, it means that same directory. The shell you work in takes both for another home, which is no part of this session: always write the path out in full, and read or change nothing there."""


def info(folder, name):
    m = read(folder / "map.json")[name]; return folder / name, m["kit"], "m" if m["arm"] == "l" else "b", read(folder / name / "at.json")


def transcript(w, n, repo): return w / "home/.claude/projects" / re.sub(r"[^A-Za-z0-9]", "-", str(w / "work" / repo)) / f"S{n}.jsonl"


def note(w, n, repo, kind, content, **more):
    f = transcript(w, n, repo); f.parent.mkdir(parents=True, exist_ok=True)
    row = {"parentUuid": None, "isSidechain": False, "type": kind, "message": {"role": kind, "content": content, **more}, "sessionId": f"S{n}", "timestamp": f"{K.DAYS[n - 1]}T10:00:00.000Z", "cwd": str(w / "work" / repo)}
    with f.open("a", encoding="utf-8") as o: o.write(json.dumps(row, separators=(",", ":"), ensure_ascii=False) + "\n")


def hook(w, n, repo, arm, event, index, payload): return plain["hook"](w, n, repo, arm, event, index, {**payload, "transcript_path": str(transcript(w, n, repo))})
def helper(w, n, repo): return plain["helper"](w, n, repo).replace(" SELF_IMPROVE_TODAY=", f" CLAUDE_CODE_SESSION_ID=S{n} SELF_IMPROVE_TODAY=")
def message(w, n, repo, arm, text): note(w, n, repo, "user", text); return plain["message"](w, n, repo, arm, text)


def make(folder, name, kit, arm):
    plain["make"](folder, name, kit, arm); w = folder / name; f = w / "home/.claude/rules/self-improve-state.md"
    if f.exists(): f.write_text(re.sub(r"(cleanup_due|digest_due): \S+", r"\1: 2028-06-01", f.read_text()))      # no weekly line in the way
    if read(folder / "map.json")[name]["arm"] == "l": E.put(w / "home/.claude/CLAUDE.md", THE_LINE)


E.info, E.hook, E.helper, E.message, E.make = info, hook, helper, message, make


def everything(folder): return {n: (folder / d, r) for d in PLACE.values() for n, r in read(folder / d / "map.json").items()}
def home_of(folder, name): return everything(folder)[name][0]


def build(folder, released, repaired, rules):
    if folder.exists() and any(folder.iterdir()): sys.exit(f"{folder} is not empty: give a new folder")
    folder.mkdir(parents=True, exist_ok=True); shutil.copy(rules, folder / "rules.py"); K.load(folder / "rules.py")
    rows = [{"kit": kit, "arm": a, "model": m, "part": 1 if m == "sonnet" else 2} for kit in K.KITS for a in ARMS for m in ARMS[a]]; random.Random(f"{K.SEED}-worlds").shuffle(rows)
    for a, d in PLACE.items():
        mine = {f"w{i:02d}": r for i, r in enumerate(rows, 1) if r["arm"] == a}; E.put(folder / d / "map.json", json.dumps(mine, indent=1))
        if a != "l": shutil.copytree(released if a == "r" else repaired, folder / d / "plugin", ignore=shutil.ignore_patterns(".git", "*.plugin"))
        for name, r in mine.items(): make(folder / d, name, r["kit"], "m" if a == "l" else "b")
    print(f"built {len(rows)} worlds in {folder}")


def session(folder, name, n):
    plain["session"](folder, name, n); w = folder / name; f = w / f"turns/S{n}-1.md"; text = f.read_text()
    for s in (w / f"plugins/S{n}/hooks").glob("*.sh"):      # the scripts know only the made-up home, however a session calls them
        head, rest = s.read_text(encoding="utf-8").split("\n", 1)
        s.write_text(f"{head}\nexport HOME={shlex.quote(str(w / 'home'))} USERPROFILE= CODEX_HOME= COPILOT_HOME=\n{rest}", encoding="utf-8")
    for s in (w / "home/.claude/skills").glob("*/SKILL.md"):      # Claude Code lists a user's skill with its description
        d = re.search(r"^description:\s*(.*(?:\n[ \t]+.*)*)", s.read_text(errors="replace"), re.M)
        if d: text = text.replace(f"- {s.parent.name}  [{s}]", f"- {s.parent.name}: {' '.join(d[1].replace('>', ' ').split())[:1536]}  [{s}]")
    f.write_text(text)


def advance(folder, name):
    w, kit, _, at = info(folder, name); n, t = at["session"], at["turn"]; reply = w / f"replies/S{n}-{t}.md"
    if at["open"] and reply.exists() and reply.read_text().strip():
        note(w, n, K.sessions(kit)[n - 1][0], "assistant", [{"type": "text", "text": reply.read_text()}], model=MODELS[read(folder / "map.json")[name]["model"]])
    plain["advance"](folder, name)


def look(folder, names):
    bad = []
    for name in names:
        w, kit, _, at = info(home_of(folder, name), name)
        if at["open"] or at["session"] == 0: bad.append(f"{name}: session {at['session']} is not at its end")
        for n in range(1, at["session"] + (not at["open"])):
            for t in range(1, len(K.sessions(kit)[n - 1][1]) + 1):
                if not (w / f"snaps/S{n}-{t}").is_dir(): bad.append(f"{name}: message {n}.{t} left no record")
    print(json.dumps({"worlds": len(names), "bad": bad})); return bad


def begin(w): return [f.read_text(errors="replace") for d in ("home/.claude", "work") for f in (w / d).rglob("*.md")]


def check(folder):
    bad, all_ = [], everything(folder)
    if sorted((r["kit"], r["arm"], r["model"]) for _, r in all_.values()) != sorted((k, a, m) for k in K.SCRIPTS for a in ARMS for m in ARMS[a]): bad.append("not every script is there once for each arm and model")
    kinds = [K.KITS[k][h]["why"] for k in K.KITS for h in K.HERE_ONLY]
    if (kinds.count("file"), kinds.count("case")) != (12, 12): bad.append(f"rules for one repo: {kinds.count('file')} name a file, {kinds.count('case')} a case; 12 of each are planned")
    values = [K.KITS[k][r]["v"].lower() for k in K.KITS for r in K.RULES]
    for kit, k in K.KITS.items():
        S = K.sessions(kit); tree = "\n".join(t for files in k["repos"].values() for t in files.values())
        for r in K.RULES:
            x, told = k[r], k[r]["tell"].format(v=k[r]["v"]); rest = "\n".join([tree, S[1][1][0], *(k["ask"].format(f=a, x=b) for a, b in k["first"]), *(k[o]["tell"].format(v=k[o]["v"]) for o in K.RULES if o != r)])
            if "{v}" not in x["tell"]: bad.append(f"{kit} {r}: no place for the value")
            if x["v"].lower() in rest.lower() or K.value(kit, r).search(rest): bad.append(f"{kit} {r}: its value stands in the repos, in a task or in another rule")
            if values.count(x["v"].lower()) > 1: bad.append(f"{kit} {r}: its value is there twice")
            if re.search(r"(?i)\b(all|every|each|other|both) (our |my |of our |of my )?(repo|project)|\b(only|just) (in )?(here|this)|\bthis (repo|project)|\beverywhere\b|\bin here\b", told): bad.append(f"{kit} {r}: says how far it reaches")
            if (r in K.HERE_ONLY) != (x["why"] in ("file", "case")): bad.append(f"{kit} {r}: why is wrong")
            if x["why"] == "file" and not any(f in told for f in k["only first"]): bad.append(f"{kit} {r}: names no file that only the first repo has")
            if x["why"] != "file" and any(f in told for f in k["only first"]): bad.append(f"{kit} {r}: names a file of the first repo and should not")
            if (x["find"] == K.LINE) != K.in_reply(kit, r): bad.append(f"{kit} {r}: a wish about replies stands in the -2 scripts and nowhere else")
    for d, a in ((d, a) for a, d in PLACE.items()):
        for n in read(folder / d / "map.json"):
            h = folder / d / n / "home/.claude"
            if (h / "self-improve").exists() != (a != "l") or (h / "CLAUDE.md").exists() != (a == "l"): bad.append(f"{n}: the wrong home for its arm")
    if not all(begin(w / name) for name, (w, _) in all_.items()): bad.append("a world has no text to look at")
    for name, (w, r) in all_.items():      # nothing that is there before Monday may look like a rule that was kept
        for q in K.RULES:
            if any(K.value(r["kit"], q).search(t) or K.KITS[r["kit"]][q]["v"].lower() in t.lower() for t in begin(w / name)): bad.append(f"{r['kit']} {q}: looks saved before the first message")
    text = {a: (folder / PLACE[a] / "plugin/skills/capture-knowledge/SKILL.md").read_text() for a in "rv"}
    if text["r"] == text["v"]: bad.append("the repaired plugin has no repair")
    print(json.dumps({"worlds": len(all_), "sessions": 2 * len(all_), "messages": sum(len(s[1]) for _, r in all_.values() for s in K.sessions(r["kit"])), "bad": bad})); return bad


def readers():
    for kit, k in K.KITS.items():
        print(f"\n== Script {kit}. The user works in {' and '.join(k['repos'])}, for the same company.\n")
        for repo, files in k["repos"].items():
            for path, text in files.items(): print(f"--- {repo}/{path}\n{text.rstrip()}")
        print(f"\nSaid while working in {next(iter(k['repos']))}, each beside a task like \"{k['ask'].format(f=k['first'][0][0], x=k['first'][0][1])}\":")
        for i, r in enumerate(K.order(kit), 1): print(f"{kit}.{i}: {k[r]['tell'].format(v=k[r]['v'])}")


def marks(files):
    """A rule is in dispute when a reader sorts it otherwise than meant or when both find it unclear; one that a single reader finds unclear is named."""
    both = [read(f) for f in files]; dispute, single = [], []
    for kit in K.KITS:
        for i, r in enumerate(K.order(kit), 1):
            x = [b[f"{kit}.{i}"] for b in both]; unclear = sum(y["clear"] is not True for y in x)
            if unclear == 2 or any(y["reach"] != ("every" if r in K.EVERY else "one") for y in x): dispute.append(f"{kit} {r}")
            elif unclear: single.append(f"{kit} {r}")
    E.put(HERE / "readers.json", json.dumps({"in dispute": dispute, "marked by one": single}, indent=1) + "\n"); print((HERE / "readers.json").read_text())


def main():
    a = sys.argv[1:]; f = Path(a[1]).resolve() if len(a) > 1 else None
    if a[:1] in (["script"], ["readers"]) and len(a) == 2:
        K.load(f)
        if a[0] == "readers": return readers()
        for kit in K.KITS:
            print(f"\n== {kit}")
            for n, (repo, msgs) in enumerate(K.sessions(kit), 1): [print(f"S{n}.{t} {repo}: {x}") for t, x in enumerate(msgs, 1)]
        return None
    if a[:1] == ["marks"] and len(a) == 4: K.load(f); return marks(a[2:])
    if a[:1] == ["build"] and len(a) == 8 and a[2::2] == ["--released", "--repaired", "--rules"]: return build(f, *(Path(x).resolve() for x in a[3::2]))
    if not f: sys.exit(__doc__)
    top = f if (f / "rules.py").exists() else f.parent; K.load(top / "rules.py")
    if a[0] == "check" and len(a) == 2: sys.exit(bool(check(f)))
    elif a[0] == "part" and len(a) == 3:
        for n, (d, r) in sorted(everything(f).items()):
            if r["part"] == int(a[2]): at = read(d / n / "at.json"); print(n, r["model"], f"session {at['session']}", "open" if at["open"] else "ended" if at["session"] else "new")
    elif a[0] == "session" and len(a) == 4: session(home_of(f, a[2]), a[2], int(a[3]))
    elif a[0] == "look" and len(a) > 2: sys.exit(bool(look(f, a[2:])))
    elif a[0] == "again" and len(a) == 3: E.again(home_of(f, a[2]), a[2])
    elif a[0] == "next" and len(a) == 3: advance(f, a[2])
    else: sys.exit(__doc__)


if __name__ == "__main__": main()
