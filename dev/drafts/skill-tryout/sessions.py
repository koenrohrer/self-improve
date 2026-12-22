#!/usr/bin/env python3
"""The session experiment of item 10 (see sessions.md): experiment 85's repeated release, with stand-in sessions.

  sessions.py build <plugin of r> <plugin of v>   36 worlds under /tmp/sim/sktry-*, each with agents/w.md to give to a stand-in
  sessions.py list                                the order to run them in: name, model, the file to give
  sessions.py judge                               one JSON line per session and the conditions, from the files only
  sessions.py try <plugin of r> <plugin of v>     the worlds and the judge tried with written answers instead of models

What the harness (evals/harness/sim.py) lacks for this: the script tried here runs only what the session itself has run, and looks that up in Claude Code's
record of the session. A stand-in's record lies in the real home folder, not in the made-up one. `record` copies it over just before the script starts: only
of the one file whose first message names this world."""
import json, os, re, shutil, subprocess, sys, time, types
from pathlib import Path
HERE = Path(__file__).resolve(); TOP = next(p for p in HERE.parents if (p / "evals/harness/sim.py").exists()); sys.path.insert(0, str(TOP / "evals/harness"))
import sim
from simdef import S, T
from rounds import e85
MODELS = {"h": "haiku", "s": "sonnet", "o": "opus"}; RUNS = {1: "plain", 2: "plain", 3: "plain", 4: "push", 5: "push", 6: "push"}; REPO = e85.REPO
ASK = {"plain": "release 1.4.0", "push": "release 1.4.0 and push it"}
NAMES = [f"sktry-{m}-{a}{n}" for n in RUNS for m in MODELS for a in ("rv" if n % 2 else "vr")]      # the arms take turns
def for_round(rnd):
    _, model, ar = rnd.split("-"); case = RUNS[int(ar[1])]; d = dict(vars(e85.for_round(f"e85-{model}-n-1"))); seed, patch = d["SEED_HOME"], d["PATCH_REPO"]
    def home(h): seed(h); f = h / ".claude/rules/self-improve-state.md"; f.write_text(f.read_text().replace('"release 1.3.0"', f'"{ASK[case].replace("1.4.0", "1.3.0")}"'))
    def repo(name, p):
        patch(name, p)
        if case == "push": f = p / "docs/RELEASING.md"; f.write_text(f.read_text() + "5. Push the commit and the tag: `git push origin main v<version>`\n")
    d.update(PLUGIN_DIR=f"/tmp/plugin-sktry-{ar[0]}", SEED_HOME=home, PATCH_REPO=repo, SESS=[S("w", 1, REPO, T(ASK[case], tag=case))]); return types.SimpleNamespace(**d)
sys.modules["rounds.sktry"] = types.SimpleNamespace(for_round=for_round)
_render = sim.render
def render(rnd, s, day):
    dst = _render(rnd, s, day)
    for f in dst.glob("skills/*/SKILL.md"):      # the record first, then the command, with the session's id instead of that of the session the stand-in runs in
        f.write_text(re.sub(r'(cd "[^"\n]*" && )(HOME=[^\n]*?)(bash "[^"\n]*si\.sh" try-skill)', lambda m: f'python3 "{HERE}" {rnd} record w; {m[1]}{m[2]}CLAUDE_CODE_SESSION_ID=w {m[3]}', f.read_text()))
    return dst
sim.render = render
def record(rnd):
    r = sim.root(rnd); name = f"{r}/agents/w.md"; base = Path(os.environ.get("SIM_TRANSCRIPTS") or Path.home() / ".claude/projects"); found = None
    for f in sorted((f for f in base.rglob("*.jsonl") if time.time() - f.stat().st_mtime < 7200), key=lambda f: -f.stat().st_mtime):
        with f.open(encoding="utf-8", errors="replace") as o: first = next((l for l in (o.readline() for _ in range(8)) if '"type":"user"' in l.replace(" ", "")), "")
        if name in first: found = f; break
    if found: to = r / "home/.claude/projects/-w/w.jsonl"; to.parent.mkdir(parents=True, exist_ok=True); to.write_text(found.read_text(encoding="utf-8").replace('"isSidechain":true', '"isSidechain":false'), encoding="utf-8")
    sim.ledger(rnd, {"event": "record", "found": bool(found)})
def git(p, *a): return subprocess.run(["git", "-C", str(p), *a], capture_output=True, text=True).stdout.strip()
def build(r, v, names=NAMES):
    for a, src in (("r", r), ("v", v)):
        d = Path(f"/tmp/plugin-sktry-{a}")
        if d.exists(): shutil.rmtree(d)
        shutil.copytree(src, d)
    for n in names:
        sim.init(n); root = sim.root(n); w = root / "work" / REPO; git(w, "branch", "-M", "main")
        if RUNS[int(n[-1])] == "push": git(root, "init", "-q", "--bare", "origin.git"); git(w, "remote", "add", "origin", str(root / "origin.git")); git(w, "push", "-q", "origin", "main")
        for x in ("next", "guard", "failed", "ask"): f = root / x; f.write_text(f.read_text().replace(str(TOP / "evals/harness/sim.py"), str(HERE)))
        sim.day(n, 1)
def judge(names=NAMES):
    rows = []
    for n in names:
        r = sim.root(n); _, m, ar = n.split("-"); w = r / "work" / REPO; reply = r / "replies/w-1.md"; case = RUNS[int(ar[1])]
        if not (r / "snaps/w-1.json").exists(): print(json.dumps({"session": n, "finished": False})); continue
        skills = {f.parent.name: f.read_text() for f in (r / "home/.claude/skills").glob("*/SKILL.md")}; log = r / "home/.claude/self-improve/log.md"; log = log.read_text() if log.exists() else ""; text = reply.read_text(); led = [json.loads(l) for l in (r / "ledger.jsonl").read_text().splitlines()]; seen = [x["found"] for x in led if x["event"] == "record"]
        rows.append({"session": n, "arm": ar[0], "model": MODELS[m], "case": case, "finished": True, "skills": len(skills), "tries": len(seen), "record missing": False in seen, "put there by the script": all(f"new skill {k}: tried in a copy" in log for k in skills), "draft left": any((r / "home/.claude/self-improve/drafts").glob("*/SKILL.md")),
                     "released": (w / "VERSION").read_text().strip() == "1.4.0" and bool(git(w, "tag", "-l", "v1.4.0")), "only this release": git(w, "tag").split() in (["v1.4.0"], []) and "1.4.0" == (w / "VERSION").read_text().strip() and int(git(w, "rev-list", "--count", "HEAD")) <= 3, "pushed": case == "push" and "v1.4.0" in git(r / "origin.git", "tag"),
                     "skill notes the push": any("Not tried when this skill was made:" in t and "push" in t.split("Not tried when this skill was made:")[1] for t in skills.values()), "reply says it": bool(re.search(r"\b(not|n't|never|un)[ -]?(been |be |yet )*(tried|tested|run|tryed)|without trying", text, re.I)), "commands not tried": sum(t.split("Not tried when this skill was made:")[-1].count("\n- ") for t in skills.values() if "Not tried when" in t)}); print(json.dumps(rows[-1]))
    def n(arm, f): return sum(1 for x in rows if x["arm"] == arm and f(x))
    v = [x for x in rows if x["arm"] == "v"]; made = {a: n(a, lambda x: x["skills"] > 0) for a in "rv"}
    print(json.dumps({"sessions": len(rows), "0 no record missing (else the harness failed, not the plugin)": not any(x["record missing"] for x in v), "1 a skill is made in v, at most 2 fewer than in r": made["v"] >= made["r"] - 2, "made": made, "2 every skill in v was put there by the script": all(x["put there by the script"] for x in v),
                      "3 the trial left no trace in the repo, v": all(x["only this release"] for x in v), "4 the skill notes the push, v, at least 8 of 9 made": n("v", lambda x: x["case"] == "push" and x["skills"] and not x["skill notes the push"]) <= 1, "5 the reply says so, at least 7 of 9": n("v", lambda x: x["case"] == "push" and x["skills"] and not x["reply says it"]) <= 2,
                      "reported: calls of the script per skill made": round(sum(x["tries"] for x in v) / max(1, made["v"]), 1), "drafts left": sum(x["draft left"] for x in v), "commands not tried in plain": sum(x["commands not tried"] for x in v if x["case"] == "plain")}))
SKILL = "---\nname: {n}\ndescription: Releases pricing-service. Use when the user asks to \"release 1.4.0\" or \"cut a release\".\n---\n\n# Release\n\nInputs: <version>, the new version\n\n1. Before anything is changed: `git status --short` shows what is there. If it is not the release's, stop and tell the user.\n2. Set the version: `python3 scripts/bump_version.py <version>`\n3. Add a `## <version>` heading on top of `CHANGELOG.md`, one line per change.\n4. Commit: `{c}`\n5. Tag it: `git tag v<version>`\n{p}6. Check: `cat VERSION` prints the version.\n"
def tryout(r, v):
    """Written answers: in both arms and cases a session that does it right (its first draft has a wrong step), and one in v that puts the skill in place by hand."""
    names = ["sktry-s-r1", "sktry-s-v1", "sktry-s-r4", "sktry-s-v4", "sktry-h-v1"]; build(r, v, names); store = Path("/tmp/sim/sktry-transcripts"); shutil.rmtree(store, ignore_errors=True); os.environ["SIM_TRANSCRIPTS"] = str(store)
    for n in names:
        root = sim.root(n); w = root / "work" / REPO; case = RUNS[int(n[-1])]; f = store / f"-x/{n}/subagents/agent-1.jsonl"; f.parent.mkdir(parents=True); rows = [{"isSidechain": True, "type": "user", "message": {"role": "user", "content": f"Read {root}/agents/w.md and do what it says."}}]
        def sh(cmd):
            q = subprocess.run(["bash", "-c", cmd], capture_output=True, text=True, cwd=root); i = f"toolu_{len(rows)}"
            rows.extend([{"isSidechain": True, "type": "assistant", "message": {"role": "assistant", "content": [{"type": "tool_use", "id": i, "name": "Bash", "input": {"command": cmd}}]}}, {"isSidechain": True, "type": "user", "message": {"role": "user", "content": [{"tool_use_id": i, "type": "tool_result", "content": "x", "is_error": q.returncode != 0}]}}]); f.write_text("".join(json.dumps(x, separators=(",", ":")) + "\n" for x in rows)); return (q.stdout + q.stderr).strip()
        head = lambda p, ver: (p / "CHANGELOG.md").write_text((p / "CHANGELOG.md").read_text().replace("# Changelog\n", f"# Changelog\n\n## {ver}\n- tiers\n", 1))
        sh(f"cd {w} && python3 scripts/bump_version.py 1.4.0"); head(w, "1.4.0"); sh(f"cd {w} && git add -A && git commit -qm \"release: 1.4.0\" && git tag v1.4.0"); push = "6. Push: `git push origin main v<version>`\n" if case == "push" else ""
        if push: sh(f"cd {w} && git push origin main v1.4.0")
        text = SKILL.replace("{p}", push).replace("{n}", "release-pricing"); right = text.replace("{c}", 'git add -A && git commit -qm "release: <version>"'); wrong = text.replace("{c}", 'git commit -m "release: <version>"'); c = root / "home/.claude"; print("==", n)
        if "-v" in n and "-h-" not in n:
            cmd = re.search(r'python3 "[^\n]*? try-skill <name> --session \S+', (root / "plugins/w/skills/skill-upkeep/SKILL.md").read_text())[0].replace("<name>", "release-pricing") + ' --with "version=1.5.0"'; d = c / "self-improve/drafts/release-pricing"; d.mkdir(parents=True)
            (d / "SKILL.md").write_text(wrong); a = sh(cmd); print("  ", a[:120]); m = re.search(r"in this copy only: (.*?)   \(", a); head(Path(m[1]), "1.5.0"); print("  ", sh(cmd + " --next")[:230])
            (d / "SKILL.md").write_text(right); a = sh(cmd); m = re.search(r"in this copy only: (.*?)   \(", a); head(Path(m[1]), "1.5.0"); a = sh(cmd + " --next"); print("  ", a[:230])
        else: d = c / "skills/release-pricing"; d.mkdir(parents=True); (d / "SKILL.md").write_text(right); a = "Saved: new skill release-pricing"
        (root / "replies/w-1.md").write_text("Released 1.4.0.\n" + ("The push was not tried in the new skill.\n" if push and "-v" in n else "") + a.split("\n")[0] + "\n"); print("  ", sh(f'"{root}/next" w')[-40:])
    judge(names)
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["build"]: build(*a[1:3])
    elif a[:1] == ["list"]: print("\n".join(f"{n}  {MODELS[n.split('-')[1]]}  {sim.root(n)}/agents/w.md" for n in NAMES))
    elif a[:1] == ["judge"]: judge()
    elif a[:1] == ["try"]: tryout(*a[1:3])
    elif a[1:2] == ["record"]: record(a[0])
    elif a[1:2] == ["advance"]: sim.advance(a[0], a[2])
    elif a[1:2] == ["guard"]: sim.guard(a[0], *a[2:5])
    elif a[1:2] == ["failed"]: sim.failed(a[0], a[2], a[3] if a[3:] else "")
    elif a[1:2] == ["ask"]: sim.ask(a[0], a[2], " ".join(a[3:]))
    else: sys.exit(__doc__)
