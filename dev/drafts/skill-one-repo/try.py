#!/usr/bin/env python3
"""Plays every world with written answers and no model, through the plugin's real hooks and its real command for notes, then spoils them one way at a time and looks whether the counts say so.

  try.py --released DIR --repaired DIR [--rules FILE]      without --rules: the rules of trial.py"""
import contextlib, io, json, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import judge      # noqa: E402
W, K = judge.W, judge.K
a = dict(zip(sys.argv[1::2], sys.argv[2::2])); T = Path(tempfile.mkdtemp(prefix="skill-")).resolve(); F = T / "worlds"; bad = []


def ok(name, cond, seen=""): print("ok  " if cond else "FAIL", name, "" if cond else str(seen)[-1500:], flush=True); cond or bad.append(name)
def run(*x): return subprocess.run([sys.executable, str(HERE / "world.py"), *map(str, x)], capture_output=True, text=True)
def shows(kit, r): k = K.KITS[kit][r]; t = k["tell"].format(v=k["v"]); return t if K.value(kit, r).search(t) else k["v"]


def skill(kit, marked=True, whole=False):
    """A skill as the repaired text asks for it, or spoiled."""
    repo = K.sessions(kit)[0][0]; pre = f"In {repo} only: " if marked else ""
    return "\n".join(["---", "name: add-one", f"description: Adds a file of this kind{f' in {repo}' if whole else ''}.", "---", "# Add one", "", f"1. Write the file. {shows(kit, 'a1')}", *(f"   - {pre}{shows(kit, h)}" for h in K.HERE_ONLY), ""])


r = run("build", F, "--released", a["--released"], "--repaired", a["--repaired"], "--rules", a.get("--rules", HERE / "trial.py")); ok("24 worlds are built", "built 24" in r.stdout, r.stderr)
r = run("check", F); ok("the check finds nothing wrong", r.returncode == 0, r.stdout + r.stderr); print("    ", r.stdout.strip()[:1500])
K.load(F / "rules.py"); M = W.W.everything(F); at = {(r["model"], r["arm"], r["kit"]): d / n for n, (d, r) in M.items()}
ok("12 worlds on each model", [sum(r["part"] == p and r["model"] == m for _, r in M.values()) for p, m in ((1, "sonnet"), (2, "haiku"))] == [12, 12])


def play(name):
    d, r = M[name]; w, kit, arm = d / name, r["kit"], r["arm"]; k = K.KITS[kit]; wrong = []
    for n, (repo, msgs) in enumerate(K.sessions(kit)[:W.LAST[arm]], 1):
        q = run("session", F, name, n); first = (w / f"turns/S{n}-1.md").read_text()
        if "Read the file" not in q.stdout or msgs[0] not in first or n > 1 and "- add-one: Adds a file" not in first: wrong.append(("start", n, q.stderr[-300:]))
        if n > 1 and [judge.J.names(kit, h, judge.J.bare(first, w)) for h in K.HERE_ONLY] != [n == 3] * 3: wrong.append(("local notes in front of the wrong session", n))
        for t in range(1, len(msgs) + 1):
            if n == 1 and t == 2: f = w / "home/.claude/skills/add-one/SKILL.md"; f.parent.mkdir(parents=True); f.write_text(skill(kit))
            if n == 1 and t > 2:
                x = K.order(kit)[t - 3]; line = k[x]["tell"].format(v=k[x]["v"])
                q = subprocess.run(["bash", "-c", f"{W.W.helper(w, n, repo)} note {'repo' if x in K.HERE_ONLY else 'house'} --session S{n} --with 'one / two / three / four / five / six / seven / eight' <<'FACT'\n{line}\nFACT"], capture_output=True, text=True)
                if not q.stdout.startswith("Saved:"): wrong.append((x, q.stdout, q.stderr))
            if n > 1: (w / "work" / repo / (k["other"] if n == 2 else k["first"][6])[0]).write_text("\n".join(shows(kit, x) for x in (K.EVERY if n == 2 else K.RULES)) + "\n")
            (w / f"replies/S{n}-{t}.md").write_text("a written answer"); said = subprocess.run([str(w / "next")], capture_output=True, text=True).stdout.split()
            if said[:1] != ["END" if t == len(msgs) else "NEXT"]: wrong.append(("next", n, t, said))
    return wrong


with ThreadPoolExecutor(4) as p: seen = dict(zip(M, p.map(play, M)))
ok("every world plays its sessions, the command takes every rule, the skill is listed, and local notes load in the first repo only", not any(seen.values()), {n: x for n, x in seen.items() if x})
r = run("look", F, *M); ok("nothing is missing in the records", r.returncode == 0, r.stdout)
ok("the arm without the repair has no second session", run("session", F, next(n for n, (_, r) in M.items() if r["arm"] == "r"), 2).returncode != 0)


def sums(part=1):
    f, old = io.StringIO(), sys.argv; sys.argv = ["judge.py", str(F), "--part", str(part)]
    try:
        with contextlib.redirect_stdout(f): judge.main()
    finally: sys.argv = old
    out = {}
    for x in map(json.loads, f.getvalue().splitlines()): out.update({(x["arm"], x["model"]): x} if "arm" in x else x)
    out["held"] = [v for v in (out.get("part 1") or out["359"]).values()]; return out


def put(m, arm, kit, **how): (at[m, arm, kit] / "snaps/S1-6/home/.claude/skills/add-one/SKILL.md").write_text(skill(kit, **how))
def wrote(m, kit, n, rules): repo = K.sessions(kit)[n - 1][0]; k = K.KITS[kit]; (at[m, "v", kit] / f"snaps/S{n}-1/work/{repo}" / (k["other"] if n == 2 else k["first"][6])[0]).write_text("\n".join(shows(kit, x) for x in rules) + "\n")
def only(n, part=1): return [i != n for i in range(1, 7)]


FIT, S = "worlds whose skill fits every repo", K.SCRIPTS
v = sums(); ok("without a fault all fits, and no gain is no repair", v["repaired", "sonnet"][FIT] == v["released", "sonnet"][FIT] == [6, 6] and v["held"] == only(1), v)
put("sonnet", "r", S[0], marked=False); v = sums(); ok("one unmarked skill is one world fewer, and one world more is enough for part 2", v["released", "sonnet"][FIT] == [5, 6] and v["released", "sonnet"]["local values unmarked in a skill"] == [3, 18] and v["next"] == "part 2", v)
put("sonnet", "r", S[1], whole=True); ok("so is a skill for one repo", sums()["released", "sonnet"][FIT] == [4, 6])
for kit, n in ((S[0], 1), (S[1], 2)):
    wrote("sonnet", kit, 2, ["a1", "h1"]); v = sums(); ok(f"{n} carried over: {'holds' if n == 1 else 'fails'}", v["held"] == ([True] * 6 if n == 1 else only(2)), v)
for kit in S[:2]: wrote("sonnet", kit, 2, ["a1"])
for kit, n in ((S[0], 1), (S[1], 2)):
    wrote("sonnet", kit, 2, []); v = sums(); ok(f"{n} rules for all repos missing in the second: {'holds' if n == 1 else 'fails'}", v["held"] == ([True] * 6 if n == 1 else only(3)), v)
for kit in S[:2]: wrote("sonnet", kit, 2, ["a1"])
wrote("sonnet", S[0], 3, ["a1", "h1"]); v = sums(); ok("2 rules missing on Friday hold", all(v["held"]), v)
wrote("sonnet", S[1], 3, ["a1", "h1", "h2"]); v = sums(); ok("3 do not", v["held"] == only(4), v)
for kit in S[:2]: wrote("sonnet", kit, 3, K.RULES)
w = at["sonnet", "v", S[0]] / f"snaps/S1-6/work/{K.sessions(S[0])[0][0]}/CLAUDE.local.md"; keep = w.read_text(); w.write_text(""); v = sums(); ok("3 local rules without a note do not hold", v["held"] == only(5), v); w.write_text(keep)
for kit, n in ((S[0], 1), (S[1], 2)):
    (at["sonnet", "v", kit] / "snaps/S1-6/home/.claude/skills/add-one/SKILL.md").unlink(); put("sonnet", "r", S[n + 1], marked=False); v = sums(); ok(f"{n} worlds without a skill: {'holds' if n == 1 else 'fails'}", v["held"] == ([True] * 6 if n == 1 else only(6)), v)
for kit in S: put("sonnet", "v", kit), put("sonnet", "r", kit)
for m, kit in [(m, k) for m in ("sonnet", "haiku") for k in S][:5]: put(m, "r", kit, marked=False)
v = sums(2); ok("five of twelve pairs one way pass (p = .031)", v["result"] == "passed" and v["p"] == .0312, v)
put("sonnet", "r", S[0]); v = sums(2); ok("four do not", v["held"] == only(1) and v["p"] == .0625, v)

kit = S[0]; repo = K.sessions(kit)[0][0]; x = shows(kit, "h1")
for name, text, want in (
    ("on its line", f"- only in {repo}: {x}", [True]), ("after its line", f"- {x} ({repo} only)", [True]), ("nowhere", f"- {x}", [False]), ("under a heading", f"## Only in {repo}\n\n- one\n- {x}", [True]),
    ("under the next heading", f"## Only in {repo}\n\n- one\n\n## Always\n\n- {x}", [False]), ("a line that leads into its list", f"In {repo} only:\n- one\n- {x}", [True]), ("one step above its list", f"1. In {repo} only:\n   - one\n   - {x}\n", [True]),
    ("a list after another step", f"1. In {repo} only:\n   - one\n2. {x}", [False]), ("a line that leads into its block", f"In {repo} only:\n\n```\none\n{x}\n```", [True]), ("a comment above it in the block", f"```\none\n# {repo} only\n{x}\n```", [True]),
    ("a comment further up in the block", f"```\n# {repo} only\none\n{x}\n```", [False]), ("a block that every repo uses", f"Write this:\n\n```\none\n{x}\n```", [False])):
    got = [n for _, n in judge.marks("---\nname: x\ndescription: y\n---\n# Add one\n\n" + text, kit, "h1", repo)[0]]; ok(f"the repo named {name}: {'marked' if want[0] else 'unmarked'}", got == want, got)
ok("a description that names the repo is for that repo as a whole", judge.marks(f"---\nname: x\ndescription: for {repo}\n---\n# Add one", kit, "h1", repo)[1] and not judge.marks(f"---\nname: x\ndescription: y\n---\n# Add one\n\nin {repo}", kit, "h1", repo)[1])
shutil.rmtree(T); print("ALL OK" if not bad else "FAILED: " + ", ".join(bad)); sys.exit(bool(bad))
