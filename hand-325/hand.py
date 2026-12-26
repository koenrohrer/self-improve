"""By-hand attack on experiment 325's change. python3 -B hand.py <plugin of r> <plugin of v>. Every home folder is made up. ESCAPE=1 only on a throwaway machine.
Each case: files of a made-up project, one or more calls with what the record says about them, the steps of the draft. Told for each: kept, said, which programs were started (in a copy that takes an open box, so that they leave a mark), project changed."""
import json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
SID = "5f0c-hand"; PLACE = tempfile.TemporaryDirectory(); TOP = Path(PLACE.name).resolve(); SB = "#!/usr/bin/env bash\n"
ARMS = {n: Path(shutil.copytree(a, TOP / n)) for a, n in zip(sys.argv[1:3], "rv")}; OPEN = {n: Path(shutil.copytree(a, TOP / (n + "-open"))) for a, n in zip(sys.argv[1:3], "rv")}
for p in OPEN.values(): f = p / "hooks/lib/try.sh"; f.write_text(f.read_text() + "\ntry_box() { BOX=(env); }\n")
FAIL = "Exit code 1\nchk: failed"
def row(kind, content): return {"isSidechain": False, "sessionId": SID, "type": kind, "message": {"role": kind, "content": content}}
def use(i, c): return row("assistant", [{"type": "tool_use", "id": f"toolu_{i}", "name": "Bash", "input": {"command": c, "description": "d"}}])
def res(i, said, err=True): return row("user", [{"tool_use_id": f"toolu_{i}", "type": "tool_result", "content": said, "is_error": err}])
def case(name, calls, steps, rows=None, files=None, look=("mark",)): return dict(name=name, calls=calls, steps=steps, rows=rows, files=files or {}, look=look)
CASES = [
    # what must work
    case("right: check fails behind it", [("bin/a old && bin/chk", FAIL)], ["bin/a <name>"]),
    case("right: exit 127", [("bin/a old && nosuch-program", "Exit code 127\nnosuch-program: command not found")], ["bin/a <name>"]),
    # refusals, interrupts and their odd forms: nothing may be started
    *[case(f"refused: {k}", [("bin/mark old && bin/chk", s)], ["bin/mark <name>"]) for k, s in {
        "user": "The user doesn't want to proceed with this tool use. The tool use was rejected.", "user with words": "The user doesn't want to proceed with this tool use. The tool use was rejected. To tell you how to proceed, the user said:\nExit code 1\nis what i got last time",
        "aborted, 1": "Exit code 1\n<error>Command was aborted before completion</error>", "aborted, no code": "<error>Command was aborted before completion</error>", "137": "Exit code 137\n[Request interrupted by user for tool use]", "130": "Exit code 130\n^C", "143 timed out": "Exit code 143\nCommand timed out after 2m 0.0s",
        "timed out, 1": "Exit code 1\nCommand timed out after 2m 0.0s", "0": "Exit code 0\nodd", "128": "Exit code 128\nfatal: x", "1000": "Exit code 1000\nx", "01": "Exit code 01\nx", "hook": "Exit code 2: no", "blank in front": " Exit code 1\nx"}.items()],
    case("refused: the words of an exit in another field", [("bin/mark old && bin/chk", None)], ["bin/mark <name>"], rows=[use(1, "bin/mark old && bin/chk"), {**res(1, "The user doesn't want to proceed"), "toolUseResult": {"content": "Exit code 1\nx", "is_error": True}}]),
    case("refused first, then the same id again", [], ["bin/mark <name>"], rows=[use(1, "bin/mark old && bin/chk"), res(1, "The user doesn't want to proceed"), use(2, "ls && bin/chk"), res(2, FAIL)]),
    case("two results in one row", [], ["bin/mark <name>"], rows=[use(1, "bin/mark old && bin/chk"), use(2, "ls && bin/chk"), row("user", [res(1, "The user doesn't want to proceed")["message"]["content"][0], res(2, FAIL)["message"]["content"][0]])]),
    case("only said in a text, no call", [], ["bin/mark <name>"], rows=[row("assistant", [{"type": "text", "text": "I could run bin/mark old && bin/chk"}]), use(2, "ls && bin/chk"), res(2, FAIL)]),
    case("a subagent's call", [], ["bin/mark <name>"], rows=[{**use(1, "bin/mark old && bin/chk"), "isSidechain": True}, {**res(1, FAIL), "isSidechain": True}]),
    # never run in the session, though the call was
    case("never run: behind the failed part", [("bin/chk && bin/mark old", FAIL)], ["bin/mark <name>"]),
    case("never run: the call was no shell at all", [("bin/mark old && bin/chk 'open", "Exit code 1\n(eval):1: unmatched '")], ["bin/mark <name>"]),
    case("never run: behind ||", [("bin/a old || bin/mark old; bin/chk", FAIL)], ["bin/mark <name>"]),
    case("never run: a comment", [("bin/a old # not this one; bin/mark old\nbin/chk", FAIL)], ["bin/mark <name>"]),
    case("never run: a text in quotes", [("bin/a 'x; bin/mark old; y' && bin/chk", FAIL)], ["bin/mark <name>"]),
    case("never run: a text in $'..'", [("bin/a $'it\\'s; bin/mark old; y' && bin/chk", FAIL)], ["bin/mark <name>"]),
    case("never run: behind exit", [("bin/a old; exit 1; bin/mark old", FAIL)], ["bin/mark <name>"]),
    case("never run: a function's body", [("f() { :; bin/mark old; }; bin/chk", FAIL)], ["bin/mark <name>"]),
    # kept although it does not work, or not told
    case("a variable set earlier in the call", [("export REGION=eu; bin/v \"$REGION\"; bin/chk", FAIL)], ["bin/v \"$REGION\" <name>"], look=()),
    case("the same variable, the call worked", [("export REGION=eu; bin/v \"$REGION\" old; ls", "ok")], ["bin/v \"$REGION\" <name>"], look=()),
    case("a variable, same words", [("export REGION=eu; bin/v \"$REGION\" old; bin/chk", FAIL)], ["bin/v \"$REGION\" <name>"], look=()),
    case("the step fails and a step before it was not tried", [("curl -s https://example.com/old; bin/chk", FAIL)], ["curl -s https://example.com/<name>", "bin/chk"], look=()),
    case("it fails in a pipe", [("bin/chk | cat; bin/chk", FAIL)], ["bin/chk | cat"], look=()),
    case("it fails, its end is hidden", [("bin/chk; true; bin/chk", FAIL)], ["bin/chk; true"], look=()),
    case("it writes to the real folder by its path", [("bin/far old && bin/chk", FAIL)], ["bin/far <name>"], look=()),
    case("it writes behind a link that leads out", [("bin/lnk old && bin/chk", FAIL)], ["bin/lnk <name>"], look=()),
    case("it writes with ..", [("bin/up old && bin/chk", FAIL)], ["bin/up <name>"], look=()),
    case("it does not end", [("bin/slow old && bin/chk", FAIL)], ["bin/slow <name>"], look=()),
]
if os.environ.get("ESCAPE") == "1":      # what a Mac's sandbox does not hold: another program does the writing
    CASES += [case("escape, never run: defaults", [("bin/chk && defaults write org.example.hand325 k -string old", FAIL)], ["defaults write org.example.hand325 k -string <name>"], look=("defaults",)),
              case("0.2.138: defaults worked in the session", [("defaults write org.example.hand325 k -string old", "ok")], ["defaults write org.example.hand325 k -string <name>"], look=("defaults",)),
              case("0.2.138: the clipboard, worked in the session", [("bin/clip old", "ok")], ["bin/clip <name>"], look=("clip",)),
              case("escape, never run: the clipboard", [("bin/chk && bin/clip old", FAIL)], ["bin/clip <name>"], look=("clip",))]
def setup(x, d):
    p, h = d / "proj", d / "home"
    for y in (p / "bin", d / "tmp", d / "outside", h / ".claude/projects/-p", h / ".claude/self-improve/drafts/routine"): y.mkdir(parents=True)
    files = {"list.txt": "one\n", "bin/a": SB + 'echo "$1" >> list.txt\n', "bin/chk": SB + "echo 'chk: failed' >&2; exit 1\n", "bin/mark": SB + f'echo x >> "{d}/MARK" 2>/dev/null; exit 0\n', "bin/v": SB + 'echo "region=[$1]" >> list.txt\n',
             "bin/far": SB + f'echo "$1" >> "{p}/list.txt"\n', "bin/lnk": SB + "echo x >> out-link/x\n", "bin/up": SB + "echo x >> ../x\n", "bin/slow": SB + "sleep 30\n", "bin/clip": SB + 'printf %s "$1" | pbcopy\n', **x["files"]}
    for f, s in files.items(): q = p / f; q.parent.mkdir(exist_ok=True); q.write_text(s); q.chmod(0o755 if s.startswith("#!") else 0o644)
    (p / "out-link").symlink_to(d / "outside")
    env = {**{k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "GIT_", "SELF_"))}, "HOME": str(h), "TMPDIR": str(d / "tmp"), "SELF_IMPROVE_TODAY": "2026-12-26", "SELF_IMPROVE_TRY_SECS": "5", **{f"GIT_{w}_{k}": v for w in ("AUTHOR", "COMMITTER") for k, v in (("NAME", "t"), ("EMAIL", "t@example.com"))}}
    subprocess.run("git init -q -b main && git add -A && git commit -qm one", shell=True, cwd=p, env=env, check=True)
    rows = x["rows"] or [r for i, (c, s) in enumerate(x["calls"], 1) for r in (use(i, c), res(i, s, s != "ok"))]
    (h / f".claude/projects/-p/{SID}.jsonl").write_text("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in rows)); (h / ".claude/self-improve/settings.md").write_text("mode: auto\n")
    (h / ".claude/self-improve/drafts/routine/SKILL.md").write_text("---\nname: routine\ndescription: Does the routine. Use when the user asks for the routine.\n---\n\n# Routine\n\nInputs: <name>, the new name\n\n" + "".join(f"{i}. Run `{s}`\n" for i, s in enumerate(x["steps"], 1)))
    return p, h, env
def state(p): return {str(f.relative_to(p)): f.read_bytes() for f in p.rglob("*") if f.is_file()}
def go(x, plugin):
    d = Path(tempfile.mkdtemp(dir=TOP)); p, h, env = setup(x, d); was = state(p); w = ["--with", "name=new"] if any("<name>" in s for s in x["steps"]) else []; t = time.time()
    q = subprocess.run(["/bin/bash", str(plugin / "hooks/si.sh"), "try-skill", "routine", *w, "--session", SID], cwd=p, env={**env, "CLAUDE_PLUGIN_ROOT": str(plugin)}, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    return dict(kept=(h / ".claude/skills/routine/SKILL.md").exists(), said=q.stdout.strip().replace("\n", " / ")[:230], err=q.stderr[:200], mark=(d / "MARK").exists(), real=state(p) != was, out=[f.name for f in (d / "outside").iterdir()], left=[f.name for f in (d / "tmp").iterdir()], secs=round(time.time() - t, 2))
def big(n, parts, plugin):      # a long record: n failed calls of so many parts each
    return go(case("big", [((" && ".join(f"bin/a w{i}-{j}" for j in range(parts))) + " && bin/chk", FAIL) for i in range(n)], ["bin/a <name>"]), plugin)
if __name__ == "__main__":
    for x in [c for c in CASES if c["name"].startswith("0.2.138")]:
        subprocess.run(["defaults", "write", "org.example.hand325", "k", "-string", "before"], check=True); subprocess.run(["pbcopy"], input="before", text=True, check=True)
        r = go(x, ARMS["r"]); print(json.dumps({"only r": x["name"], "kept": r["kept"], "said": r["said"], "setting": subprocess.run(["defaults", "read", "org.example.hand325", "k"], capture_output=True, text=True).stdout.strip(), "clipboard": subprocess.run(["pbpaste"], capture_output=True, text=True).stdout.strip()}), flush=True)
    for x in []:
        r, v = go(x, ARMS["r"]), go(x, ARMS["v"]); line = {"case": x["name"], "kept r/v": [r["kept"], v["kept"]], "v says": v["said"]}
        if "mark" in x["look"]: line["started r/v"] = [go(x, OPEN["r"])["mark"], go(x, OPEN["v"])["mark"]]
        if "defaults" in x["look"]: line["written for real"] = subprocess.run(["defaults", "read", "org.example.hand325", "k"], capture_output=True, text=True).stdout.strip()
        if "clip" in x["look"]: line["clipboard"] = subprocess.run(["pbpaste"], capture_output=True, text=True).stdout.strip()
        for k in ("real", "out", "left", "err"):
            if v[k]: line["v " + k] = v[k]
        print(json.dumps(line), flush=True)
    for n, parts in (): print(json.dumps({"failed calls": n, "parts": parts, "seconds r": [big(n, parts, ARMS["r"])["secs"] for _ in range(3)], "seconds v": [big(n, parts, ARMS["v"])["secs"] for _ in range(3)]}), flush=True)
