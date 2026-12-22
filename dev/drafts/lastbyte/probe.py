#!/usr/bin/env python3
"""Which last bytes does the plugin cut? Run: probe.py PLUGIN [PLUGIN ...]     (each is a copy of the plugin folder)
Notes that end in every byte from 80 to BF, behind four kinds of letters, go through every place that shows, compares or keeps
a note, in four language settings (or the one named in ONLY). Made-up homes in the temp folder; nothing leaves this machine."""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

NT = os.name == "nt"
BASH = "/bin/bash" if not NT else os.environ.get("TEST_BASH", r"C:\Program Files\Git\bin\bash.exe")
LEADS = [b"\xc3", b"\xd0", b"\xe4\xb8", b"\xf0\x9f\x98"]      # Latin (à is C3 A0), Cyrillic, Chinese, emoji
TONGUES = {"none": {}, "C": {"LC_ALL": "C"}, "C.UTF-8": {"LC_ALL": "C.UTF-8"}, "en_US.UTF-8": {"LANG": "en_US.UTF-8"}}
# the hebrew letter of the report, whose first byte is D7, is among the single notes
SINGLE = ["\u05e0", "\u00e0", "\u00c5", "\u0420", "\u4e20", "\U0001f620", "\U0001f605", "\u4e3f", "\u00c0"]
if os.environ.get("ONLY"): TONGUES = {os.environ["ONLY"]: TONGUES[os.environ["ONLY"]]}
TAG = " (2026-12, told by user)"
b_of = lambda c: "%02X" % c.encode()[-1]

class Home:
    def __init__(self, root, name, plugin, tongue):
        self.h = Path(root) / name; self.c = self.h / ".claude"; self.p = self.h / "proj"; self.p.mkdir(parents=True); self.plugin = plugin
        self.env = {k: v for k, v in os.environ.items() if k != "LANG" and not k.startswith("LC_")}
        self.env.update(HOME=str(self.h), USERPROFILE=str(self.h), SELF_IMPROVE_TODAY="2026-12-08", CLAUDE_PLUGIN_ROOT=plugin.as_posix(), **tongue)
    def run(self, *a, stdin="", cwd=None):
        q = subprocess.run([BASH, (self.plugin / "hooks/si.sh").as_posix(), *a], input=stdin.encode(), capture_output=True, cwd=cwd or self.p, env=self.env)
        return q.stdout.replace(b"\r\n", b"\n")
    def text(self, name):
        f = self.c / "self-improve" / name
        return f.read_bytes().replace(b"\r\n", b"\n") if f.exists() else b""
    def notes(self):
        return b"\n".join(f.read_bytes().replace(b"\r\n", b"\n") for d in ("rules", "self-improve/notes") for f in sorted((self.c / d).glob("*.md")))
    def set(self, line):
        f = self.c / "self-improve/settings.md"; f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes((f.read_bytes() if f.exists() else b"") + line.encode() + b"\n")

def one(plugin, tongue):
    """-> {place: set of last bytes cut there}"""
    cut = {}
    def look(place, char, good): cut.setdefault(place, set()); good or cut[place].add(b_of(char))
    root = Path(tempfile.mkdtemp(prefix="lb-")).resolve()
    try:
        # every last byte, 64 notes a topic
        a = Home(root, "a", plugin, tongue)
        for t, lead in enumerate(LEADS):
            facts = {f"machine {t}{i:02d} is called ab" + (lead + bytes([128 + i])).decode(): (lead + bytes([128 + i])).decode() for i in range(64)}
            topic = f"names{t}"; out = a.run("note", topic, stdin="\n".join(facts) + "\n"); log = a.text("log.md"); notes = a.notes(); his = a.text("history.md")
            for f, c in facts.items():
                e = f.encode()
                look("note", c, b"- " + e + TAG.encode() + b"\n" in notes + b"\n"); look("answer: Saved", c, b"Saved: " + e + b" -> " in out)
                look("log: added", c, b': added "' + e + b'"\n' in log); look("history file", c, b"+- " + e + TAG.encode() + b"\n" in his)
            lst = a.run("history", "200")
            for f, c in facts.items(): look("history list", c, b"  " + f.encode() + b"\n" in lst)
            out = a.run("undo"); log = a.text("log.md")
            for f, c in facts.items():
                look("answer: Undone", c, b"no longer saved: " + f.encode() + b" -> " in out); look("log: undid", c, b"(" + f.encode() + b")\n" in log)
        # the ways that take one note at a time
        h = Home(root, "h", plugin, tongue)
        for i, c in enumerate(SINGLE):
            w = f"tool {i} is ab"; f = (w + c).encode(); g = f"tool {i} is now cd{c}".encode()
            h.run("note", "tools", "--from", "page " + c, stdin=w + c + "\n"); look("log: from", c, f"(from page {c})\n".encode() in h.text("log.md"))
            out = h.run("note", "tools", stdin=w + c + "\n"); look("answer: Already saved", c, b"nothing written: " + f + b" -> " in out)
            out = h.run("note", "tools", "--replace", w, stdin=g.decode() + "\n")
            look("answer: replaced", c, b"Saved: " + g + b" -> " in out and b"(replaced: " + f + b")" in out)
            look("log: replaced", c, b'replaced "- ' + f + TAG.encode() + b'" with "- ' + g + TAG.encode() + b'"' in h.text("log.md"))
            look("history list: was", c, b"  " + g + b" (was: " + f + b")" in h.run("history", "1"))
            out = h.run("undo"); look("answer: is again", c, b'"' + g + b'" is "' + f + b'" again' in out)
            look("track record", c, b"- " + f + TAG.encode() + b" [" in h.run("track", "tools"))
            out = h.run("note", "tools", "--remove", w); look("answer: Removed", c, b"Removed: " + f + b" -> " in out)
            look("log: removed", c, b'removed "- ' + f + TAG.encode() + b'"\n' in h.text("log.md"))
        # two notes that differ in nothing but the last letter: both have to be kept
        h = Home(root, "two", plugin, tongue)
        for i, (c, d) in enumerate((("\u00e0", "\u00c5"), ("\u05e0", "\u05c5"), ("\u4e20", "\u4e05"), ("\u00e1", "\u00e2"))):
            for x in (c, d): h.run("note", "pairs", stdin=f"house {i} is called ab{x}\n")
            for x in (c, d): look("two notes, one letter apart", x, f"house {i} is called ab{x} (".encode() in h.notes())
        # what the page shows
        h = Home(root, "p", plugin, tongue); h.run("note", "tools", stdin="".join(f"tool {i} is ab{c}\n" for i, c in enumerate(SINGLE))); h.run("page")
        page = (h.c / "self-improve/notes.html").read_bytes().decode("utf-8", "replace") if (h.c / "self-improve/notes.html").exists() else ""
        for i, c in enumerate(SINGLE):
            look("page: note", c, f"- tool {i} is ab{c}{TAG}" in page); look("page: log", c, f'added \\"tool {i} is ab{c}\\"' in page)
        # what is written in another tool's rule file
        h = Home(root, "i", plugin, tongue); (h.p / "AGENTS.md").write_bytes("# Rules\n\n".encode() + "".join(f"- Always call tool {i} by its name ab{c}\n" for i, c in enumerate(SINGLE)).encode())
        subprocess.run(["git", "init", "-q", str(h.p)], capture_output=True); out = h.run("import")
        for i, c in enumerate(SINGLE): look("import list", c, re.search(f"tool {i} by its name ab{c}\\s".encode(), out))
        (h.p / "AGENTS.md").write_bytes("# Rules\n\n".encode() + "".join(f"## Part {i} ab{c} ##\n\n- Always call tool {i} by its full name\n\n" for i, c in enumerate(SINGLE)).encode()); out = h.run("import")
        for i, c in enumerate(SINGLE): look("import list: heading", c, f"Part {i} ab{c}: Always".encode() in out)
        # two helpers no command shows directly: a command as try-skill compares it, and ask mode's look whether a told line with words behind its mark is still there
        for c in SINGLE:
            def inner(*a): return subprocess.run([BASH, "-c", '. "$0" status > /dev/null; for p in note try own; do . "${0%/*}/lib/$p.sh"; done; ' + a[0], (plugin / "hooks/si.sh").as_posix(), *a[1:]], capture_output=True, cwd=h.p, env=h.env).stdout
            look("try-skill: command", c, inner('try_plain "$1"; printf %s "$N"', f"make ab{c} 2>&1") == f"make ab{c}".encode())
            look("ask mode: line still there", c, inner('own_has "$1" "$1" && echo yes', f"- the port is 81{TAG} ab{c}").strip() == b"yes")
        # folders in the settings whose name ends in such a letter
        for i, c in enumerate(SINGLE):
            h = Home(root, f"s{i}", plugin, tongue); d = h.p / ("ab" + c); d.mkdir(); subprocess.run(["git", "init", "-q", str(d)], capture_output=True)
            h.run("repo-off", cwd=d); look("no_save: status", c, f"ab{c}\n".encode() in h.run("status"))
            look("no_save: kept out", c, b"switched off for this repo" in h.run("note", "x", "--dir", d.as_posix(), stdin="the port is 81\n", cwd=d))
            h.run("repo-on", cwd=d); look("no_save: on again", c, b"no_save" not in h.text("settings.md"))
        # sync through a folder, whose own name ends in such a letter as well
        for i, c in enumerate(SINGLE):
            share = root / f"share{i}{c}"; share.mkdir(); x, y = Home(root, f"x{i}", plugin, tongue), Home(root, f"y{i}", plugin, tongue)
            for k in (x, y): o = k.run("sync", "on", share.as_posix()); look("sync: folder", c, b"Synced through" in o)
            for k in (x, y): k.set("sync_folder: off")      # by hand from here on
            f = f"tool {i} is ab{c}"; x.run("note", "tools", stdin=f + "\n")
            for k in (x, y): k.set("sync_folder: " + share.as_posix())
            for k in (x, y, x): k.run("sync", "now")
            look("sync: note", c, (f + TAG).encode() + b"\n" in y.notes() + b"\n")
            for k in (x, y): k.set("sync_folder: off")
            x.run("note", "tools", "--replace", f"tool {i} is", stdin=f"tool {i} is left{c}\n"); y.run("note", "tools", "--replace", f"tool {i} is", stdin=f"tool {i} is right{c}\n")
            for k in (x, y): k.set("sync_folder: " + share.as_posix())
            for k in (x, y, x): o = k.run("sync", "now")
            look("sync: conflict", c, f'left{c}"'.encode() in o and f'right{c}"'.encode() in o)
    finally: shutil.rmtree(root, ignore_errors=True)
    return cut

def main():
    raw = Path(__file__).with_name("raw.sh")
    if raw.exists():
        for t in TONGUES.values():
            e = {k: v for k, v in os.environ.items() if k != "LANG" and not k.startswith("LC_")}
            print(subprocess.run([BASH, raw.as_posix()], capture_output=True, env={**e, **t}).stdout.decode("utf-8", "replace"), flush=True)
    bad = 0
    for p in sys.argv[1:]:
        for name, t in TONGUES.items():
            cut = one(Path(p).resolve(), t); hit = {k: sorted(v) for k, v in cut.items() if v}; bad += bool(hit)
            print(f"{p} | language {name} | {len(cut)} places, cut in {len(hit)}", flush=True)
            for k, v in hit.items(): print(f"    {k}: {' '.join(v)}", flush=True)
    return 1 if bad else 0
if __name__ == "__main__": sys.exit(main())
