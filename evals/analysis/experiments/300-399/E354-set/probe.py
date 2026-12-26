#!/usr/bin/env python3
"""Experiment 354: probe.py <plugin b> <plugin v>. A CLAUDE.md with only front matter: does the team's AGENTS.md stay loaded after the first repo note?
b is the join without the change, v the same with it. Homes, repos, sessions of the real Claude Code and the stand-in for the model's server are those of ../worktree-agents/probe.py. The conditions stand in plan.md."""
import sys
from pathlib import Path
b, v = sys.argv[1:3]; sys.argv[1:] = [b, b, v]; there = Path(__file__).resolve().parents[1] / "worktree-agents/probe.py"; __file__ = str(there)      # it finds the test files from its own place
exec(compile(there.read_text(encoding="utf-8").split("\njobs = [")[0], str(there), "exec"))
import re
FORMS = {"matter": "---\na: b\n---\n", "matter, no newline at end": "---\na: b\n---", "empty matter": "---\n---\n", "crlf": "---\r\na: b\r\n---\r\n", "blanks after the marks": "---  \na: b\n---  \n", "matter then comment": "---\na: b\n---\n<!-- x -->\n", "prose, not yaml": "---\nplain words here\n---\n",
         "broken yaml": "---\na: [b\n: : x\n---\n", "a byte order mark first": "\ufeff---\na: b\n---\n", "paths": "---\npaths: src/**\n---\n", "indented end": "---\na: b\n  ---\n", "blank inside": "---\n\n---\n", "end after words": "---\na: b ---\n", "a comment on the end mark": "---\na: b\n--- <!-- x -->\n",
         "blank line first": "\n---\na: b\n---\n", "blank before the mark": "  ---\na: b\n---\n", "comment then matter": "<!-- x -->\n---\na: b\n---\n", "matter then text": "---\na: b\n---\nhello\n", "no end": "---\na: b\n", "four dashes": "----\na: b\n----\n", "text on the end mark": "---\na: b\n--- hello\n",
         "two matters": "---\na: b\n---\n---\nc: d\n---\n", "dots at the end": "---\na: b\n...\n", "text on the first mark": "---a\nb\n---\n", "a rule only": "---\n", "dashes in a word": "---\na---b: c\n---\n", "four dashes at the end": "---\na: b\n----\n", "end after words, then text": "---\na: b ---\nhello\n---\n", "text between two rules, and after": "---\nwords\n\n---\nmore\n"}
PIECES = ["---", "---", "---", "---", "--- ", " ---", "----", "", "", "  ", "a: b", "a: b ---", "a---b", "words", "<!-- x -->", "<!-- x -->", "<!-- a", "b -->", "- a line", "# A title", "<!-- x --> y"]; rnd = random.Random(f"forms {SEED}"); DRAWN = 40
for i in range(DRAWN): nl = rnd.choice(["\n", "\n", "\r\n"]); n = rnd.randint(1, 6); FORMS[f"drawn {i}"] = nl.join(([rnd.choice(["---", "--- "])] if rnd.random() < .6 else []) + [rnd.choice(PIECES) for _ in range(n)]) + rnd.choice([nl, nl, ""])
OLD = list(KINDS); FM = "---\nowner: team\n---\n"
FRONT = {"front matter, .claude/CLAUDE.md": ({D: 1, ".claude/CLAUDE.md": FM, A: 1}, {}, {}, None), "front matter in CLAUDE.md": ({C: FM, A: 1, D: 1}, {}, {}, None), "front matter in the notes file": ({A: 1}, {"CLAUDE.local.md": FM}, {}, None)}
KINDS = {**KINDS, **FRONT, **{f"form: {k}": ({C: "", A: 1}, {}, {}, None) for k in FORMS}}; WATCH = ("AGENTS.md, notes",)
def form(job):      # the first note of a repo, taught in the main folder: what is loaded before and after it?
    k, arm, shell = job; w = World("-".join((shell, arm, "form", str(list(FORMS).index(k)))).replace(" ", ""), f"form: {k}", arm, shell); (w.main / C).write_bytes(FORMS[k].encode()); before = w.session(".")[0]; said = w.note("NOTE-MARK the deploy goes out on Monday", "."); after = w.session(".")
    return {"job": job, "before": before, "after": after, "said": said, "file": (w.main / "CLAUDE.local.md").read_bytes()}
jobs = [(k, a, s) for s in SHELLS for k in (*OLD, *FRONT) for a in "bv"]; forms = [(k, a, s) for s in SHELLS for k in FORMS for a in "bv"]; random.Random(SEED).shuffle(jobs)
with ThreadPoolExecutor(max(2, os.cpu_count() or 2)) as ex: got = {r["job"]: r for r in ex.map(case, jobs)}; first = {r["job"]: r for r in ex.map(form, forms)}
print(subprocess.run([EXE, "--version"], capture_output=True, text=True).stdout.strip(), len(got) + len(first), "cases", flush=True)
for s in SHELLS:
    G = lambda k, a: got[k, a, s]; F = lambda k, a: first[k, a, s]; none = [k for k in FORMS if F(k, "v")["before"]]; keeps = lambda k, a: F(k, a)["before"] <= F(k, a)["after"][0] and F(k, a)["after"][1]; lost = [k for k in FORMS if not keeps(k, "b")]
    print(f"     {s}: {len(FORMS)} forms, {len(none)} count as none for Claude Code; b loses AGENTS.md in {len(lost)}, v in {sum(not keeps(k, 'v') for k in FORMS)}", flush=True)
    bad = [(k, FORMS[k]) for k in FORMS if not keeps(k, "v")]; hold(f"{s}: 1. after the first note a session is given what it was given before, and the note", not bad, bad)
    bad = [(k, FORMS[k]) for k in FORMS if F(k, "v")["file"].startswith(b"@AGENTS.md") != (k in none) or ("loads it as before" in F(k, "v")["said"]) != (k in none)]; hold(f"{s}: 2. a CLAUDE.md counts as none exactly where it does for Claude Code, and the reply says so there", not bad, bad)
    named = list(FORMS)[:14]; bad = [k for k in named if k not in lost]; hold(f"{s}: 3. the test sees the fault: b loses AGENTS.md in the first 14 forms", not bad, bad)
    bad = [k for k in FORMS if k not in lost and F(k, "b")["file"] != F(k, "v")["file"]]; hold(f"{s}: 4. where b loses nothing, both write the same bytes", not bad, bad)
    cut = lambda r: (r["in"], r["file"], "goes when the worktree" in r["said"], "loads it as before" in r["said"], r["later"], r["before"], r["after"])
    bad = [k for k in OLD if cut(G(k, "b")) != cut(G(k, "v"))]; hold(f"{s}: 5. in the 20 kinds of 344, with a note from a worktree, all is as with b", not bad, bad)
    bad = [(k, p) for k in FRONT for p in PLACES(k) if not G(k, "v")["before"][p.replace(Y, X)] <= G(k, "v")["after"][p][0]] + [k for k in FRONT if not G(k, "v")["after"][X][1]]; seen = [k for k in FRONT if any(not G(k, "b")["before"][p.replace(Y, X)] <= G(k, "b")["after"][p][0] for p in PLACES(k))]; hold(f"{s}: 6. a note from a worktree leaves the rules loaded beside front matter in each of three places", not bad, (bad, "with b lost in", seen))
shutil.rmtree(top, ignore_errors=True); print("passed" if not wrong else f"NOT PASSED: {wrong}"); sys.exit(bool(wrong))
