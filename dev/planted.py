#!/usr/bin/env python3
"""A set of planted notes (dev/planted/) put into a throwaway home and git repos, and `si.sh stale` run on it. Used by test_stale.py.
Run: python3 dev/planted.py SET.json [--plugin DIR] [--blind]     --blind: the counts only, not the notes"""
import json, os, re, subprocess, sys, tempfile
from pathlib import Path
NT = os.name == "nt"; BASH = os.environ.get("TEST_BASH", r"C:\Program Files\Git\bin\bash.exe" if NT else "/bin/bash")
PLUGIN = Path(__file__).resolve().parent.parent / "plugin"
def put(p, text): p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(text.encode())
def repo(w, name, d):
    """One repo of the set in the folder d: a first commit with everything, a second without what is gone."""
    env = {"HOME": str(d), "PATH": os.environ["PATH"], **{x: os.environ[x] for x in ("TEMP", "TMP", "SYSTEMROOT") if x in os.environ}}; r = w["repos"][name]; files = r["files"]
    def git(*a): subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "core.hooksPath=/dev/null", "-c", "core.autocrlf=false", *a], cwd=d, env=env, check=True, capture_output=True)
    everything = "\n".join(n["text"] for n in w["notes"] if n.get("kind") == "gone"); d.mkdir(parents=True, exist_ok=True); git("init", "-q")
    for f, t in {**files, **r["deleted"]}.items(): put(d / f, t)
    # what the notes call and the files no longer have was there once
    for m in re.finditer(r"\b(?:npm run|make|yarn|pnpm(?: run)?|just) ([a-z][\w:-]+)", everything):
        for f in files:
            if f.endswith("package.json") and f'"{m[1]}"' not in files[f] and "scripts" in files[f]: put(d / f, (d / f).read_text().replace('"scripts": {', '"scripts": {\n    "%s": "x",' % m[1], 1))
            if f.endswith(("Makefile", "justfile")) and not re.search(rf"^{re.escape(m[1])}:", files[f], re.M) and m[1] not in ("sure", "a", "the"): put(d / f, (d / f).read_text() + f"\n{m[1]}:\n\ttrue\n")
    git("add", "-A"); git("commit", "-qm", "start")
    for f, t in files.items(): put(d / f, t)
    for f in r["deleted"]: (d / f).unlink()
    git("add", "-A"); git("commit", "-qm", "later", "--allow-empty")
def line(n): return f"- {n['text']} ({n['month']}, " + ("told by user" if n["source"] == "told" else f"found by Claude, check: `{n['check']}`") + ")"
def notes(w, home, code):
    """The set's notes and its track record in the home folder; the repos lie in the folder code."""
    where = {}; c = home / ".claude"; si = c / "self-improve"
    for n in w["notes"]: where.setdefault(n["where"], []).append(n)
    for t, some in where.items():
        lines = "".join(line(n) + "\n" for n in some)
        if t.startswith("repo:"): put(code / t[5:] / "CLAUDE.local.md", lines)
        else: put(c / f"rules/{t}.md", f"<!-- managed by self-improve -->\n# {t}\n" + lines)
    put(si / "repos.list", "".join(f"{(code / t[5:]).as_posix()}\n" for t in where if t.startswith("repo:")))
    put(si / "track.tsv", f"# since {w['since']}\n" + "".join(f"{n.get('used', 0)}\t{w['today'] if n.get('used') else ''}\t0\t{n.get('checked', 0)}\t{n.get('last_checked', '')}\t{n['text']}\n" for n in w["notes"] if n.get("used") or n.get("checked")))
def score(path, plugin=PLUGIN):
    """-> (stale notes named, good notes named, all of them, the script's text)"""
    w = json.loads(Path(path).read_text(encoding="utf-8")); root = Path(tempfile.mkdtemp(prefix="pl-")).resolve(); home = root / "home"; home.mkdir()
    env = {"HOME": str(home), "USERPROFILE": str(home), "SELF_IMPROVE_TODAY": w["today"], "CLAUDE_PLUGIN_ROOT": Path(plugin).as_posix(), "PATH": os.environ["PATH"], **({"LANG": "en_US.UTF-8"} if sys.platform == "darwin" else {}), **{x: os.environ[x] for x in ("TEMP", "TMP", "SYSTEMROOT") if x in os.environ}}
    for name in w["repos"]: repo(w, name, root / "code" / name)
    notes(w, home, root / "code")
    p = subprocess.run([BASH, (Path(plugin) / "hooks/si.sh").as_posix(), "stale"], capture_output=True, env=env, cwd=root / "code" / w["session_repo"]); out = (p.stdout + p.stderr).decode("utf-8", "replace").replace("\r\n", "\n")
    hit = [n for n in w["notes"] if re.search(r"^\d+\. \[[^\]]*\] - " + re.escape(n["text"]) + r" \(", out, re.M)]
    by = {n["id"]: n["text"] for n in w["notes"]}
    for n in w["notes"]: n["paired"] = n.get("kind") == "contradicted" and f"- {n['text']} (" in out and re.search(r"^\[[^\]]*\] - " + re.escape(n["text"]) + r" \(.*\n(?:   newer: .*\n)?   newer: - " + re.escape(by[n["by"]]) + r" \(", out, re.M) is not None
    return [n for n in hit if n["label"] == "stale"], [n for n in hit if n["label"] == "good"], w["notes"], out
if __name__ == "__main__":
    a = sys.argv[1:]; plugin = Path(a[a.index("--plugin") + 1]).resolve() if "--plugin" in a else PLUGIN
    s, g, all_, out = score(a[0], plugin); kinds = {}
    for n in all_:
        if n["label"] == "stale": k = kinds.setdefault(n["kind"], [0, 0]); k[1] += 1; k[0] += n in s
    print(f"{Path(a[0]).name}: stale notes offered {len(s)} of {sum(k[1] for k in kinds.values())} " + str({k: f"{x} of {y}" for k, (x, y) in kinds.items()}) + f"; good notes offered {len(g)} of {sum(n['label'] == 'good' for n in all_)}")
    print(f"  to compare: {(chr(10) + out).count(chr(10) + '[')} older notes with {out.count('   newer: ')} newer ones, among them {sum(n['paired'] for n in all_)} of the {sum(n.get('kind') == 'contradicted' for n in all_)} contradicted notes beside the note that contradicts them")
    if "--blind" not in a:
        print(out)
        for n in all_:
            if n["label"] == "stale" and n not in s and not n["paired"]: print("MISSED", n["kind"], n["text"])
        for n in g: print("WRONG", n["text"])
