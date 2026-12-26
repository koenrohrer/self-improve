#!/usr/bin/env python3
"""The probe of experiment 366: notes that go on in indented lines, shown, changed, removed and brought back.
Run: SEED=36601 python3 probe.py b/plugin v/plugin [ROUNDS]     b: without the change, v: with it. By script only, in made-up homes. Exit code 1 when a condition fails.
What a file should look like is worked out here in Python from how it was put together, not read from the plugin."""
import json, os, random, re, shutil, statistics, subprocess, sys, tempfile, time
from pathlib import Path

B, V = (Path(a).resolve() for a in sys.argv[1:3]); ROUNDS = int(sys.argv[3]) if len(sys.argv) > 3 else 24
SEED = int(os.environ.get("SEED", "1")); BASH = shutil.which("bash"); MARK = "<!-- managed by self-improve -->"; WIN = os.name == "nt"
WORDS = "deploys gateway staging friday tokens budget alarm region cluster tags release owner queue ticket nightly mirror".split()
bad, seen = {n: [] for n in range(1, 7)}, dict.fromkeys(("tail", "wrapped", "list", "bare", "tab", "crlf", "repo", "change", "remove", "undo", "command", "own list"), 0)
short = lambda x: str(x)[:600]


class Home:
    def __init__(self, plugin, files):
        self.p, self.tmp = plugin, Path(os.path.realpath(tempfile.mkdtemp(prefix="long-"))); self.repo = self.tmp / "work"; self.c = self.tmp / "home/.claude"; self.n = 0
        for d in (self.repo, self.c / "rules", self.c / "self-improve"): d.mkdir(parents=True)
        (self.c / "self-improve/settings.md").write_text("mode: auto\ncap: 99\nloaded_notes: 0\n")
        self.f = {k: (self.repo / "CLAUDE.local.md" if k == "repo" else self.c / f"rules/{k}.md") for k in files}
        for k, data in files.items(): self.f[k].write_bytes(data)

    def run(self, *a, text=""):
        e = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}
        e.update(HOME=str(self.tmp / "home"), USERPROFILE=str(self.tmp / "home"), CLAUDE_PLUGIN_ROOT=self.p.as_posix(), SELF_IMPROVE_TODAY="2026-12-08")
        return subprocess.run([BASH, (self.p / "hooks/si.sh").as_posix(), *a], cwd=self.repo, env=e, input=text.encode(), capture_output=True, timeout=300).stdout.decode("utf-8", "replace")

    def page(self):      # what the page is given: file -> its notes, by the page's own rule
        self.run("page", self.repo.as_posix()); html = (self.c / "self-improve/notes.html").read_text(encoding="utf-8")
        d = json.loads(re.search(r'<script type="application/json" id="data">(.*?)</script>', html, re.S)[1]); self.key = d["key"]; out = {}
        for x in d["files"] + [d["repo"]] * bool(d["repo"]):
            k = "repo" if x["name"] == "this-repo" else x["name"]
            out[k] = (x["path"], [l for l in x["lines"] if re.match(r"-\s+\S", l) and (k != "repo" or re.search(r"\(2026-\d\d, (told by user|found by Claude).*\)\s*$", l))])
        self.hist = d["history"]; return out

    def paste(self, op, where, *lines):
        self.n += 1; body = f"Save these edits from my notes page ({self.key}):\n#e{self.n}x {op} {where}\n" + "".join(l + "\n" for l in lines) + "End of the edits."
        return self.run("prompt", text=json.dumps({"session_id": "s1", "cwd": self.repo.as_posix(), "hook_event_name": "UserPromptSubmit", "prompt": body}))

    def undo_last(self):
        self.page()
        if not self.hist: return ""
        i = max(j for j, l in enumerate(self.hist) if l.startswith("@")); n = self.hist[i].split()[0][1:]
        return self.paste("undo", n, *[{"-": "old ", "+": "new "}[l[0]] + l[1:] for l in self.hist[i + 1:] if l[0] in "-+"])

    def read(self, k): return self.f[k].read_bytes() if self.f[k].exists() else None
    def close(self): shutil.rmtree(self.tmp, ignore_errors=True)


def draw(R, repo):      # one file: a list of (kind, lines); a kind of None is not a note
    src = lambda: R.choice(["(2026-11, told by user)", "(2026-10, found by Claude, check: `make x`)"])
    say = lambda: " ".join(R.sample(WORDS, 3)) + f" {R.randrange(10**6)}"; out = []
    for i in range(R.randrange(3, 7)):
        kind = R.choice(["one", "tail", "wrapped", "list", "tab"] + ([] if repo else ["bare"] * 3)); a, b, c, s = say(), say(), say(), src()
        out.append((kind, {"one": [f"- {a} {s}"], "tail": [f"- {a} {s}", f"  except {b}"], "wrapped": [f"- {a},", f"  {b}", f"  {c} {s}"], "list": [f"- {a}: {s}", f"  - {b}", f"  - {c}"],
                           "tab": [f"- {a} {s}", f"\t{b}"], "bare": [f"- {a}", f"  {b}"]}[kind]))
        if R.random() < .4: out.append((None, R.choice([[""], ["", "My own words here."], ["", "## A title"], ["", "  indented, behind a blank line"]])))
    if repo: out.insert(0, (None, ["My own list:", "- my point", "  - a note below it (2026-11, told by user)", "- my other point", "  that goes on", ""])); seen["own list"] += 1
    return out


def whole(lines):      # the note as one line, its source at the end
    if len(lines) == 1: return lines[0]
    m = re.match(r"(.*?)( \(2026-\d\d, .*\))?$", lines[0]); return " ".join([m[1], *(l.strip() for l in lines[1:])]) + (m[2] or "")


def data(parts, form):
    nl = "\r\n" if "c" in form else "\n"; ls = [l for _, p in parts for l in p]; return (nl.join(ls) + ("" if "n" in form else nl)).encode()


def rounds(R):
    for r in range(ROUNDS):
        forms = {k: "".join(x for x in "cn" if R.random() < .25) for k in ("tool", "repo")}; parts = {k: draw(R, k == "repo") for k in forms}; parts["tool"].insert(0, (None, [MARK, "# Tool", ""]))
        for k in forms:      # a file that ends in a blank line without a line end looks like one that has the line end: undo loses that line in b as well
            if any(p == [""] for _, p in parts[k]): forms[k] = forms[k].replace("n", "")
        files = {k: data(parts[k], forms[k]) for k in forms}; hb, hv = Home(B, files), Home(V, files); pg = hv.page(); hb.page()
        for k in forms:
            want = [whole(p) for kind, p in parts[k] if kind]; seen["crlf"] += "c" in forms[k]
            if pg[k][1] != want: bad[1].append(f"{k}: {pg[k][1]}\n   want {want}")
            for h in (hb, hv):
                if h.read(k) != files[k]: bad[1].append("the page changed a file")
        for step in range(3):      # a change or a removal, then its undo; the next one goes on from there
            k = R.choice(list(forms)); at = [i for i, (kind, _) in enumerate(parts[k]) if kind]; i = R.choice(at); kind, lines = parts[k][i]; line = whole(lines); op = R.choice(["change", "remove"])
            if len(at) == 1 and op == "remove": continue
            new = "new wording " + str(R.randrange(10**6)); cmd = kind != "bare" and R.random() < .4      # cmd: Claude's own command, with a part of the note's last line
            part = re.sub(r" \(2026.*", "", lines[-1]).strip(); before = hv.read(k); topic = k
            if cmd: out = hv.run("note", topic, "--replace" if op == "change" else "--remove", part, "--dir", hv.repo.as_posix(), text=new)
            else: out = hv.paste(op, pg[k][0], "old " + line, *(["new " + new] if op == "change" else []))
            after = parts[k][:i] + ([(kind, [f"- {new} (2026-12, told by user)"])] if op == "change" else []) + parts[k][i + 1:]
            if hv.read(k) != data(after, forms[k]): bad[2].append(f"{op} {kind} {k} cmd={cmd}: {out[-300:]}\n   {hv.read(k)}\n   want {data(after, forms[k])}")
            hv.undo_last(); parts[k][i] = ("bare" if kind == "bare" else "one", [line])      # the command never finds a note without a source; all of it is back in its place, as one line
            if hv.read(k) != data(parts[k], forms[k]): bad[3].append(f"{op} {kind} {k} cmd={cmd}:\n   {hv.read(k)}\n   want {data(parts[k], forms[k])}")
            for x in (kind if len(lines) > 1 else "one", k, op, "undo", *["command"] * cmd):
                if x in seen: seen[x] += 1
            if len(lines) > 1 and step == 0:      # b, on the same files: the rest stays, or nothing happens
                hb.paste(op, pg[k][0], "old " + lines[0], *(["new " + new] if op == "change" else []))
                if hb.read(k) != data(after, forms[k]): rounds.left += 1
                else: bad[4].append(f"b does it right: {kind} {op}")
        hb.close(); hv.close()


def plain(R):      # notes of one line only: every byte and every reply as before
    for r in range(max(4, ROUNDS // 2)):
        parts = [(k, p) for k, p in draw(R, False) if k in (None, "one") and not (k is None and p[-1].startswith("  "))] + [("one", [f"- {w} {i} (2026-11, told by user)"]) for i, w in enumerate(R.sample(WORDS, 4))]
        files = {"tool": (MARK + "\n# Tool\n\n").encode() + data(parts, "")}; hs = Home(B, files), Home(V, files); got = []
        ws = [p[0] for k, p in parts if k]; a, c = R.sample(ws, 2); w = re.sub(r" \(2026.*", "", a)[2:]
        for h in hs:
            pg = h.page(); o = [json.dumps(pg["tool"][1]), h.paste("change", pg["tool"][0], "old " + c, "new other words"), h.run("note", "tool", "--remove", w), h.run("note", "tool", "--remove", "2026"), h.undo_last(), h.run("note", "tool", text="one more"), h.run("undo")]
            got.append([re.sub(re.escape(str(x)), "X", y) for y in o for x in [h.tmp]] + [h.read("tool"), (h.c / "self-improve/history.md").read_bytes(), (h.c / "self-improve/log.md").read_bytes()])
        got = [[y.replace(str(p.as_posix()), "P") if isinstance(y, str) else y for y in g] for g, p in zip(got, (B, V))]
        for x, y in zip(*got):
            if x != y: bad[5].append(f"{short(x)}\n   {short(y)}")
        for h in hs: h.close()


def speed(R):
    lines = [f"- {' '.join(R.sample(WORDS, 6))} {i} (2026-11, told by user)" for i in range(60)]; files = {n: ("\n".join([MARK, "# T", "", *lines]) + "\n").encode() for n in ("a", "b", "c", "d")}
    hs = Home(B, files), Home(V, files); out = {}
    for name, do in (("page", lambda h, i: h.run("page", h.repo.as_posix())), ("replace", lambda h, i: h.run("note", "a", "--replace", lines[i % 60].split(" (")[0], text=lines[i % 60].split(" (")[0][2:]))):
        q = []
        for i in range(12 if WIN else 40):
            t = {}
            for j in ((0, 1) if i % 2 else (1, 0)): t0 = time.perf_counter(); do(hs[j], i); t[j] = time.perf_counter() - t0
            q.append(t[1] / t[0])
        out[name] = statistics.median(q)
        if out[name] > 1.10: bad[6].append(f"{name}: {out[name]:.2f} times as long")
    for h in hs: h.close()
    return out


rounds.left = 0; R = random.Random(SEED); rounds(R); plain(R); t = speed(R)
few = [k for k, n in seen.items() if n < 3]
print(f"seed {SEED}; seen {seen}; b left something behind or did nothing {rounds.left} times; time {', '.join(f'{k} {x:.2f}' for k, x in t.items())}")
if not rounds.left: bad[4].append("b never went wrong")
for n, l in bad.items(): print(f"condition {n}: " + ("holds" if not l else f"FAILS {len(l)} times, first:\n   {l[0]}"))
print("condition 7: " + ("holds" if not few else f"too few of {few}")); sys.exit(bool(few or any(bad.values())))
