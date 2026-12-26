#!/usr/bin/env python3
"""Experiment 353: probe.py <plugin b> <plugin v>. The first repo note, taught in a worktree inside the repo: with a CLAUDE.md in both folders, does it outlive the worktree, and is no rule lost?
b is 0.2.138 with the change of 344, v the same with this change. Homes, repos, sessions of the real Claude Code and the stand-in for the model's server are those of ../worktree-agents/probe.py. The conditions stand in plan.md."""
import sys
from pathlib import Path
b, v = sys.argv[1:3]; sys.argv[1:] = [b, b, v]; there = Path(__file__).resolve().parents[1] / "worktree-agents/probe.py"; __file__ = str(there)      # it finds the test files from its own place
exec(compile(there.read_text(encoding="utf-8").split("\njobs = [")[0], str(there), "exec"))
SUB = f"{S}/{A}"; ONLY = "CLAUDE.md in the worktree alone, AGENTS.md too, subfolder"
BOTH = {"CLAUDE.md": ({C: 1}, {}, {}, None), "CLAUDE.md and AGENTS.md": ({C: 1, A: 1}, {}, {}, None), "CLAUDE.md, AGENTS.md in a subfolder": ({C: 1, SUB: 1}, {}, {}, None), "CLAUDE.md, AGENTS.md above the repo": ({C: 1}, {}, {A: 1}, None),
        "CLAUDE.md that names AGENTS.md, one in a subfolder": ({C: "@AGENTS.md\n", A: 1, SUB: 1}, {}, {}, None), "CLAUDE.md, both kinds are loaded, subfolder": ({C: 1, A: 1, SUB: 1}, {}, {}, "claude-md-and-agents-md"),
        "CLAUDE.md, both files in a subfolder": ({C: 1, f"{S}/{C}": 1, SUB: 1}, {}, {}, None), "CLAUDE.md, a notes file without text": ({C: 1, A: 1}, {"CLAUDE.local.md": NONE}, {}, None)}
REST = {"no rules": ({}, {}, {}, None), "AGENTS.md": ({A: 1}, {}, {}, None), ".claude/CLAUDE.md and AGENTS.md": ({".claude/CLAUDE.md": 1, A: 1}, {}, {}, None), "AGENTS.md in a subfolder": ({SUB: 1}, {}, {}, None), "an empty CLAUDE.md and AGENTS.md": ({C: "", A: 1}, {}, {}, None),
        "CLAUDE.md with a comment and AGENTS.md": ({C: NONE, A: 1}, {}, {}, None), "CLAUDE.md in the main folder alone, AGENTS.md too, subfolder": ({A: 1, SUB: 1}, {C: 1}, {}, None), ONLY: ({C: 1, A: 1, SUB: 1}, {}, {}, None), "CLAUDE.md, notes": ({C: 1}, N, {}, None)}
FRONT = {"CLAUDE.md with only front matter and AGENTS.md": ({C: "---\nowner: team\n---\n", A: 1}, {}, {}, None)}
FORMS = {"matter": "---\na: b\n---\n", "matter, no newline at end": "---\na: b\n---", "empty matter": "---\n---\n", "crlf": "---\r\na: b\r\n---\r\n", "blanks after the marks": "---  \na: b\n---  \n", "blank line first": "\n---\na: b\n---\n", "blank before mark": "  ---\na: b\n---\n",
"matter then comment": "---\na: b\n---\n<!-- x -->\n", "comment then matter": "<!-- x -->\n---\na: b\n---\n", "matter then text": "---\na: b\n---\nhello\n", "no end": "---\na: b\n", "prose, not yaml": "---\nplain words here\n---\n", "broken yaml": "---\na: [b\n: : x\n---\n", "four dashes": "----\na: b\n----\n", "mark first (bom)": "\ufeff---\na: b\n---\n",
"text on the end mark": "---\na: b\n--- hello\n", "two matters": "---\na: b\n---\n---\nc: d\n---\n", "paths": "---\npaths: src/**\n---\n", "dots end": "---\na: b\n...\n", "indented end": "---\na: b\n  ---\n", "blank inside": "---\n\n---\n", "dashes text": "---a\nb\n---\n", "rule only": "---\n", "rule text rule text": "---\nwords\n\n---\nmore\n"}      # which CLAUDE.md counts for Claude Code, and for the plugin?
KINDS = {**BOTH, **REST, **FRONT, **{f"form: {k}": ({C: t, A: 1}, {}, {}, None) for k, t in FORMS.items()}}; WATCH = ("CLAUDE.md", "AGENTS.md")
def form(job):      # does Claude Code load AGENTS.md beside this CLAUDE.md, and does the plugin take the file for none, which it shows by the line it puts on top?
    k, arm, shell = job; w = World("-".join((shell, "form", str(list(FORMS).index(k)))).replace(" ", ""), f"form: {k}", arm, shell); (w.main / C).write_bytes(FORMS[k].encode()); none = bool(w.session(".")[0]); w.note("NOTE-MARK the deploy goes out on Monday", ".")
    return k, shell, none, (w.main / "CLAUDE.local.md").read_text(encoding="utf-8").startswith("@AGENTS.md")
class World(World):
    def __init__(self, name, kind, arm, shell):
        super().__init__(name, kind, arm, shell)
        if kind == ONLY: (self.main / C).unlink()      # as on a branch that has none
jobs = [(k, a, s) for s in SHELLS for k in (*BOTH, *REST, *FRONT) for a in "bv"]; homes = [(k, a, s) for s in SHELLS for k in FRONT for a in "bv"]; forms = [(k, "v", s) for s in SHELLS for k in FORMS]; random.Random(SEED).shuffle(jobs)
with ThreadPoolExecutor(max(2, os.cpu_count() or 2)) as ex: got = {r["job"]: r for r in ex.map(case, jobs)}; home = {r["job"]: r for r in ex.map(at_home, homes)}; seen = list(ex.map(form, forms))
print(subprocess.run([EXE, "--version"], capture_output=True, text=True).stdout.strip(), len(got) + len(home) + len(seen), "cases", flush=True); GOES = "goes when the worktree"
for s in SHELLS:
    G = lambda k, a: got[k, a, s]; now = lambda k, a, p: G(k, a)["after"][p]; was = lambda k, a, p: G(k, a)["before"][p.replace(Y, X)]
    for k in (*BOTH, *REST, *FRONT): print(f"     {s}, {k}: " + "; ".join(f"{a} in {'+'.join(G(k, a)['in'])}, rules " + "/".join(f"{len(now(k, a, p)[0])} of {len(was(k, a, p))}" for p in PLACES(k)) + (", outlives" if G(k, a)["later"] else "") for a in "bv"), flush=True)
    bad = [(k, p) for k in (*BOTH, *REST, *FRONT) for p in PLACES(k) if not now(k, "b", p)[0] <= now(k, "v", p)[0]]; hold(f"{s}: 1. no rule is missing with v that is loaded with b", not bad, bad)
    bad = [(k, p) for k in BOTH for p in PLACES(k) if not was(k, "v", p) <= now(k, "v", p)[0]]; hold(f"{s}: 2. with a CLAUDE.md in both folders, what a session was given before the save it is given after it", not bad, bad)
    bad = [k for k in BOTH if not G(k, "v")["later"] or G(k, "v")["in"] != ["main"] or GOES in G(k, "v")["said"] or not all(now(k, "v", p)[1] for p in PLACES(k))]; hold(f"{s}: 3. there the note is in the main folder, is loaded in every place, and outlives the worktree", not bad, bad)
    lost = [k for k in BOTH if not G(k, "b")["later"]]; hold(f"{s}: 4. the test sees the fault: with b none of them outlives the worktree", len(lost) == len(BOTH), lost)
    same = lambda r: (r["in"], r["file"], GOES in r["said"], r["later"], r["after"]); bad = [k for k in REST if same(G(k, "b")) != same(G(k, "v"))]; hold(f"{s}: 5. in every other kind all is as with b", not bad, bad)
    w = {(k, n): x for k in WATCH for n, x in G(k, "v")["watched"].items()}; free = [G(k, "v")["free"] for k in WATCH]; hold(f"{s}: 6. ask mode and the secret guard watch the file in both places, and reading it and other files are free", len(w) == 44 and all(w.values()) and not any(free), (len(w), [n for n, x in w.items() if not x], free))
    keeps = lambda k, a: all(was(k, a, p) <= now(k, a, p)[0] for p in PLACES(k)) and home[k, a, s]["before"] <= home[k, a, s]["after"][0]; bad = [k for k in FRONT if not keeps(k, "v") or keeps(k, "b") or G(k, "v")["in"] != ["worktree"]]; hold(f"{s}: 7. beside a CLAUDE.md with only front matter AGENTS.md stays loaded, after a first note in a worktree and in the main folder; with b it does not", not bad, bad)
    bad = [(k, "for Claude Code", none, "for the plugin", ours) for k, sh, none, ours in seen if sh == s and none != ours]; hold(f"{s}: 8. a CLAUDE.md counts as one without text exactly where it does for Claude Code, in {len(FORMS)} forms", not bad and len({none for _, _, none, _ in seen}) == 2, bad)
shutil.rmtree(top, ignore_errors=True); print("passed" if not wrong else f"NOT PASSED: {wrong}"); sys.exit(bool(wrong))
