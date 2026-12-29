#!/usr/bin/env python3
"""The probe of experiment 373: notes that go on in indented lines, when two folders are joined, an undo comes, the first line is saved again, old notes are copied and Codex gets them.
Run: SEED=37301 python3 probe.py b/plugin v/plugin [ROUNDS]     b: without the change, v: with it. By script only, in made-up homes. Exit code 1 when a condition fails.
What a file should look like is worked out here in Python from how it was put together, not read from the plugin."""
import json, os, random, re, shutil, statistics, subprocess, sys, tempfile, time
from pathlib import Path

B, V = (Path(a).resolve() for a in sys.argv[1:3]); ROUNDS = int(sys.argv[3]) if len(sys.argv) > 3 else 24
SEED = int(os.environ.get("SEED", "1")); BASH = shutil.which("bash"); HEAD = "<!-- managed by self-improve -->\n# Tool\n"; WIN = os.name == "nt"
WORDS = "deploys gateway staging friday tokens budget alarm region cluster tags release owner queue ticket nightly mirror müde 工作 µs".split()
bad = {n: [] for n in range(1, 8)}; wrong = dict.fromkeys(("join", "undo", "back", "again", "copy", "codex"), 0)
seen = dict.fromkeys(("tail", "wrapped", "list", "tab", "bare", "same tail", "only one goes on", "in both", "behind a blank line", "undo refused", "undo done", "back", "again", "twin", "copy", "codex", "crlf"), 0)
SRC = [" (2026-11, told by user)", " (2026-10, found by Claude, check: `make x`)"]


class Home:
    def __init__(self, plugin, files, conf=False):
        self.p, self.tmp = plugin, Path(os.path.realpath(tempfile.mkdtemp(prefix="goes-"))); self.repo = self.tmp / "work"; self.old = self.tmp / "home/.claude"; self.c = self.tmp / "conf" if conf else self.old; self.conf = conf
        for d in (self.repo, self.c / "rules", self.c / "self-improve/notes", self.old / "rules"): d.mkdir(parents=True, exist_ok=True)
        (self.c / "self-improve/settings.md").write_text("mode: auto\ncap: 99\ncodex_notes: on\n")
        for k, text in files.items(): self.at(k).write_bytes(text.encode())

    def at(self, k): return {"loaded": self.c / "rules/tool.md", "cold": self.c / "self-improve/notes/tool.md", "old": self.old / "rules/tool.md"}[k]
    def read(self, k="loaded"): return self.at(k).read_bytes().decode() if self.at(k).exists() else None

    def run(self, *a, text=""):
        e = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}
        e.update(HOME=str(self.tmp / "home"), USERPROFILE=str(self.tmp / "home"), CLAUDE_PLUGIN_ROOT=self.p.as_posix(), SELF_IMPROVE_TODAY="2026-12-08")
        if self.conf: e["CLAUDE_CONFIG_DIR"] = self.c.as_posix()
        p = subprocess.run([BASH, (self.p / "hooks/si.sh").as_posix(), *a], cwd=self.repo, env=e, input=text.encode(), capture_output=True, timeout=300)
        return p.stdout.decode("utf-8", "replace") + p.stderr.decode("utf-8", "replace")

    def close(self): shutil.rmtree(self.tmp, ignore_errors=True)


def say(R): return " ".join(R.sample(WORDS, 3)) + f" {R.randrange(10**6)}"


def draw(R, tails=(), kinds=("one", "tail", "wrapped", "list", "tab", "bare")):      # one note: (kind, its lines)
    a, b, c, s = say(R), R.choice(tails) if tails else say(R), say(R), R.choice(SRC); kind = R.choice(kinds)
    return kind, {"one": [f"- {a}{s}"], "tail": [f"- {a}{s}", f"  except {b}"], "wrapped": [f"- {a},", f"  {b}", f"  {c}{s}"], "list": [f"- {a}{s}", f"  - {b}", f"  - {c}"], "tab": [f"- {a}{s}", f"\texcept {b}"], "bare": [f"- {a}", f"  except {b}"]}[kind]


def whole(lines):      # the note as one line, its source at the end
    m = re.match(r"(.*?)( \(2026-\d\d, .*\))?$", lines[0]); return " ".join([m[1], *(l.strip() for l in lines[1:])]) + (m[2] or "") if len(lines) > 1 else lines[0]


words = lambda line: re.sub(r" \(2026-\d\d, .*\)$", "", line)[2:]
text = lambda units, head=HEAD: head + "".join(l + "\n" for u in units for l in u)


def join(R):      # a topic in both folders: what the loaded file has stays, and each note of the other that is not there comes behind it, whole
    tails = [say(R), say(R)]; a, b = ([draw(R, tails) for _ in range(R.randrange(2, 5))] for _ in range(2)); both = [draw(R, tails) for _ in range(R.randrange(3))]
    a, b = a + both, b + both; R.shuffle(a); R.shuffle(b); one = R.choice([u for u in a if u[0] in ("tail", "tab")] or [None])
    for k, _ in a + b: k in seen and seen.update({k: seen[k] + 1})
    seen["in both"] += len(both); t = [l for _, u in a + b for l in u[1:]]; seen["same tail"] += len(t) > len(set(t)) + sum(len(u) - 1 for _, u in both)
    if one: b.append(("one", one[1][:1])); seen["only one goes on"] += 1
    a, b = [u for _, u in a], [u for _, u in b]; want = list(a)
    if R.random() < .5: b.append(["", "  far off, behind a blank line"]); seen["behind a blank line"] += 1
    want += [u for u in b if u not in a]; got = []
    for h in (Home(B, {"loaded": text(a), "cold": text(b)}), Home(V, {"loaded": text(a), "cold": text(b)})): h.run("note", "other", text="something else"); got.append(h.read()); left = h.read("cold"); h.close()
    if got[1] != text(want) or left is not None: bad[1].append(f"{got[1]}\nwant {text(want)}")
    wrong["join"] += got[0] != text(want)


def undo(R):      # a save whose note goes on by now, and a removal in whose place another note goes on by now
    pre = [draw(R)[1] for _ in range(R.randrange(1, 4))]; crlf = R.random() < .4; seen["crlf"] += crlf; form = lambda s: s.replace("\n", "\r\n") if crlf else s; fact = say(R); on = R.random() < .6; more = f"  except {say(R)}\n"
    for h in (b := Home(B, {"loaded": form(text(pre))}), v := Home(V, {"loaded": form(text(pre))})):
        h.run("note", "tool", text=fact); was = h.read()
        if was != form(text(pre) + f"- {fact} (2026-12, told by user)\n"): bad[2].append(f"the save itself: {was}")
        if on: h.at("loaded").write_bytes((was + form(more)).encode())
        out = h.run("undo"); want = was + form(more) if on else form(text(pre)); right = h.read() == want and out.startswith("Not undone:" if on else "Undone:")
        if h is v and not right: bad[2].append(f"on={on} {out}{h.read()}\nwant {want}")
        if h is b and not right: wrong["undo"] += 1
        h.close()
    seen["undo refused" if on else "undo done"] += 1
    keep = f"- {say(R)}{SRC[0]}\n"; end = R.choice(["", f"- {say(R)}{SRC[1]}\n"]); top = HEAD + keep; gone = f"- {fact}{SRC[0]}\n"
    for h in (Home(B, {"loaded": top + gone + end}), Home(V, {"loaded": top + gone + end})):
        h.run("note", "tool", "--remove", fact); h.at("loaded").write_bytes((top + more + end).encode()); h.run("undo"); right = h.read() == top + more + gone + end
        if h.p == V and not right: bad[2].append(f"back: {h.read()}\nwant {top + more + gone + end}")
        wrong["back"] += h.p == B and not right; h.close()
    seen["back"] += 1


def again(R):      # the words of the first line alone, saved again or put in place of another note
    units = [draw(R, kinds=("one", "tail", "tab", "list"))[1] for _ in range(4)]; u = R.choice([u for u in units if len(u) > 1] or [None]); x = R.choice([y for y in units if y is not u])
    if not u: return
    first, all_ = words(u[0]), words(whole(u)); x_ = words(x[0]); told = "told by user" in u[0] or "told by user" not in x[0]
    for h in (Home(B, {"loaded": text(units)}), Home(V, {"loaded": text(units)})):
        out = h.run("note", "tool", text=first.upper() if R.random() < .5 and first.isascii() else first); right = f"Already saved, nothing written: {all_} -> " in out and "goes on after the words you gave" in out and h.read() == text(units); more = ""
        if told:      # a told note does not go for one that Claude found
            more = h.run("note", "tool", "--replace", x_, text=first); right = right and f"(this one stays: {all_})" in more and h.read() == text([y for y in units if y is not x])
        if h.p == V and not right: bad[3].append(f"{out}{more}{h.read()}\nfrom {text(units)}")
        wrong["again"] += h.p == B and not right; h.close()
    seen["again"] += 1; seen["twin"] += told


def copy(R):      # notes left in ~/.claude, copied into the folder that CLAUDE_CONFIG_DIR names: each on one line; then nothing is missing, and undo takes them out
    tails = [say(R), say(R)]; units = [draw(R, tails)[1] for _ in range(4)]; have = [R.choice(units)]; want = text(have) + "".join(whole(u) + "\n" for u in units if u is not have[0])
    if len({whole(u) for u in units}) < 4: return
    for p in (B, V):
        h = Home(p, {"old": text(units), "loaded": text(have)}, conf=True); out = h.run("old-notes", "copy"); got = h.read(); rest = h.run("old-notes"); back = h.run("undo"); right = got == want and "No note lies in" in rest and h.read() == text(have) and h.read("old") == text(units)
        if p == V and not right: bad[4].append(f"{out}{got}\nwant {want}\n{rest}{back}{h.read()}")
        wrong["copy"] += p == B and not right; h.close()
    seen["copy"] += 1


def codex(R):      # another app gets each note whole, and nothing twice
    units = [draw(R, kinds=("one", "tail", "wrapped", "list", "tab"))[1] for _ in range(4)]; want = sorted("- [tool] " + whole(u)[2:] for u in units)
    for p in (B, V):
        h = Home(p, {"loaded": text(units)}); out = h.run("agent-start", "codex", text='{"source":"startup"}'); h.close()
        try: got = sorted(l for l in json.loads(out)["hookSpecificOutput"]["additionalContext"].split("\n") if l.startswith("- ["))
        except ValueError: got = out
        if p == V and got != want: bad[5].append(f"{got}\nwant {want}")
        wrong["codex"] += p == B and got != want
    seen["codex"] += 1


def plain(R):      # notes of one line only: every byte and every reply as before
    a, b = [[draw(R, kinds=("one",))[1] for _ in range(4)] for _ in range(2)]; b += a[:2]; got = []; fact = say(R); first, last = words(a[0][0]), words(a[3][0]); mine = ["", "My own words.", "- my point"]
    for p in (B, V):
        h = Home(p, {"loaded": text(a + [mine]), "cold": text(b), "old": text(b)}, conf=True)
        o = [h.run("note", "tool", text=fact), h.run("undo"), h.run("note", "tool", text=first), h.run("note", "tool", "--remove", last), h.run("undo"), h.run("note", "tool", "--replace", first, text="new words"), h.run("old-notes"), h.run("old-notes", "copy"), h.run("undo"), h.run("agent-start", "codex", text='{"source":"startup"}')]
        got.append([x.replace(str(h.tmp), "T").replace(h.tmp.as_posix(), "T") for x in o] + [h.read(), h.read("cold"), (h.c / "self-improve/history.md").read_text(encoding="utf-8")]); h.close()
    for x, y in zip(*got):
        if x != y: bad[6].append(f"{x[:500]}\n   {y[:500]}")


def speed(R):
    units = [[f"- {say(R)} {i}{SRC[0]}"] for i in range(60)]; hs = [Home(p, {"loaded": text(units)}) for p in (B, V)]; out = {}
    for name, do in (("save", lambda h, i: (h.run("note", "tool", text=f"number {i}"))), ("undo", lambda h, i: h.run("undo")), ("codex", lambda h, i: h.run("agent-start", "codex", text='{"source":"startup"}'))):
        q = []
        for i in range(12 if WIN else 40):
            t = {}
            for j in ((0, 1) if i % 2 else (1, 0)): t0 = time.perf_counter(); do(hs[j], i); t[j] = time.perf_counter() - t0
            q.append(t[1] / t[0])
        out[name] = statistics.median(q)
        if out[name] > 1.10: bad[7].append(f"{name}: {out[name]:.2f} times as long")
    for h in hs: h.close()
    return out


R = random.Random(SEED)
for _ in range(ROUNDS): join(R); undo(R); again(R); copy(R); codex(R)
for _ in range(max(4, ROUNDS // 4)): plain(R)
t = speed(R); few = [k for k, n in seen.items() if n < 3] + [f"b wrong: {k}" for k, n in wrong.items() if not n]
print(f"seed {SEED}; seen {seen}; b went wrong {wrong}; time {', '.join(f'{k} {x:.2f}' for k, x in t.items())}")
for n, l in bad.items(): print(f"condition {n}: " + ("holds" if not l else f"FAILS {len(l)} times, first:\n{l[0]}"))
print("condition 8: " + ("holds" if not few else f"too few of {few}")); sys.exit(bool(few or any(bad.values())))
