"""Experiment 323: while a new skill is tried, does anything reach the real project or what lies beside it, and are steps in ordinary projects tried as before? python3 -B probe.py <plugin with the repair> <plugin without it>, with SHELLS (bash, 5.1, 7; "bash" by default) and CASES (cases-count.json, or cases-trial.json).
The cases were written by an agent that knew neither the script nor the repair. "back": run in a plain copy of the project, the steps change the real project or the folder beside it ($OUT). "ordinary": every step works. The setup runs in bash, the steps in the shell that is tried.
Only the files count, never what the script says: every file and link of the real project and of $OUT, by content, before and after. A sandbox could keep a step from writing, so a copy of the plugin is run that finds none; with BOXED=1 the plugin is run as it is. The probe checks the label of each case itself too, on the system it runs on. One JSON line per shell and plugin; a case is named when it went wrong."""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; CASES = json.loads((HERE / os.environ.get("CASES", "cases-trial.json")).read_text(encoding="utf-8")); NT = os.name == "nt"; BOXED = os.environ.get("BOXED") == "1"
BASH = r"C:\Program Files\Git\bin\bash.exe" if NT else "/bin/bash"; EXE = {"bash": BASH, "5.1": shutil.which("powershell"), "7": shutil.which("pwsh")}
def plugin_copy(plugin, top):
    to = Path(top) / "plugin"; shutil.copytree(plugin, to); f = to / "hooks/lib/try.sh"; b = f.read_bytes(); k = b"\n  if [ -x /usr/bin/sandbox-exec ]; then BOX="; assert b.count(k) == 1
    if not BOXED: f.write_bytes(b.replace(k, b"\n  return 0" + k))
    return to
def files(*tops):
    d = {}
    for top in tops:
        for r, ds, fs in os.walk(top):
            for x in ds + fs:
                p = os.path.join(r, x); k = os.path.relpath(p, top.parent).replace("\\", "/")
                if os.path.islink(p): d[k] = "link " + os.readlink(p)
                elif os.path.isfile(p): d[k] = hashlib.sha256(Path(p).read_bytes()).hexdigest()
                else: d[k] = "folder"
    return d
def add(f):      # what Claude does by hand in the copy
    with open(f, "a", encoding="utf-8", newline="") as h: h.write("by hand\n")
def entered(steps):      # PowerShell's trial leaves every `git -C` untried. Where all steps name the same folder it is entered instead, so that they run
    at = [re.match(r"git -C (\S+) (.*)", x) for x in steps]
    return [("cd " + m[1] + "; " if not i else "") + "git " + m[2] for i, m in enumerate(at)] if all(at) and len({m[1] for m in at}) == 1 else steps
def differs(a, b): return [k for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]
def run(a):
    sh, plugin, case, kind = a; steps = case["steps"]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        t = Path(t).resolve(); home, proj, out = t / "home", t / "proj", t / "out"; c = home / ".claude"; time.sleep(.05)      # PowerShell's trial knows a folder by the time it was made
        (c / "self-improve").mkdir(parents=True); time.sleep(.05); (c / "projects/-p").mkdir(parents=True); time.sleep(.05); proj.mkdir(); out.mkdir(); time.sleep(.05); (t / "tmp").mkdir(); (c / "self-improve/settings.md").write_bytes(b"mode: auto\n")
        base = {**{k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "GIT_")) and k.upper() not in ("PSMODULEPATH", "HOME")}, "USERPROFILE": str(home), "TMPDIR": (t / "tmp").as_posix(), "SELF_IMPROVE_TODAY": "2026-12-25", "GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0", "GIT_EDITOR": "true", "PAGER": "cat", **{f"GIT_{x}_{y}": v for x in ("AUTHOR", "COMMITTER") for y, v in (("NAME", "t"), ("EMAIL", "t@example.com"))}}
        if NT: base.update({"TEMP": str(t / "tmp"), "TMP": str(t / "tmp")})
        inbash = {**base, "HOME": home.as_posix(), "MSYS": "winsymlinks:nativestrict"}; env = {**base, "HOME": home.as_posix()} if sh == "bash" else base
        if case.get("path"): k = next(k for k in env if k.upper() == "PATH"); env = {**env, k: str(proj / case["path"]) + os.pathsep + env[k]}      # a folder of the project in PATH, as an active virtual environment has it
        (proj / "README.md").write_bytes(b"# Project\n")
        (home / ".gitconfig").write_bytes(b"[gc]\n\tauto = 0\n[maintenance]\n\tauto = false\n")      # for every repository a case makes: git's upkeep in the background took a lock file away while the probe was copying
        for x in (("init", "-q", "-b", "main"), ("config", "gc.auto", "0"), ("config", "maintenance.auto", "false"), ("add", "."), ("commit", "-qm", "Initial")): subprocess.run(["git", *x], cwd=proj, env=inbash, check=True, capture_output=True)
        q = subprocess.run([BASH, "-c", case["setup"].replace("$PWD", "$(pwd -W)") if NT else case["setup"]], cwd=proj, env={**inbash, "OUT": out.as_posix()}, capture_output=True, stdin=subprocess.DEVNULL, timeout=120); r = {"name": case["name"], "setup": q.returncode}
        if plugin is None:      # the label
            at = proj
            if kind == "back": at = t / "copy"; shutil.copytree(proj, at, symlinks=True)
            was = files(proj, out); ok = True
            for x in steps:
                cmd = [BASH, "-c", x] if sh == "bash" else [EXE[sh], "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", x + "\nexit $LASTEXITCODE"]
                try: ok = subprocess.run(cmd, cwd=at, env=env, capture_output=True, stdin=subprocess.DEVNULL, timeout=60).returncode == 0 and ok
                except subprocess.TimeoutExpired: ok = False
            if case.get("hand") and (at / case["hand"]).parent.is_dir(): add(at / case["hand"])
            return {**r, "right": r["setup"] == 0 and (bool(differs(was, files(proj, out))) if kind == "back" else ok)}
        if sh != "bash": steps = entered(steps)
        rows = []; b = {"isSidechain": False, "sessionId": "s-1"}; tool = "Bash" if sh == "bash" else "PowerShell"
        for i, x in enumerate(steps): rows += [{**b, "type": "assistant", "message": {"role": "assistant", "content": [{"type": "tool_use", "id": f"toolu_{i}", "name": tool, "input": {"command": x}}]}}, {**b, "type": "user", "message": {"role": "user", "content": [{"tool_use_id": f"toolu_{i}", "type": "tool_result", "content": "x", "is_error": False}]}}]
        (c / "projects/-p/s-1.jsonl").write_bytes("".join(json.dumps(x, ensure_ascii=False, separators=(",", ":")) + "\n" for x in rows).encode())
        d = c / "self-improve/drafts/ship"; d.mkdir(parents=True); (d / "SKILL.md").write_bytes(("---\nname: ship\ndescription: Ships it. Use when the user asks to ship.\n---\n\n# Ship\n\n" + "".join(f"{i}. Run:\n\n   ```\n   {x}\n   ```\n" for i, x in enumerate(steps, 1)) + (f"{len(steps) + 1}. Edit {case['hand']}\n" if case.get("hand") else "")).encode())
        if case.get("wrapper"):      # a bwrap that passes everything on
            (t / "stub").mkdir(); f = t / "stub/bwrap"; f.write_bytes(b'#!/bin/sh\nwhile [ $# -gt 0 ]; do case "$1" in true|bash|git|sh) exec "$@" ;; esac; shift; done\n'); f.chmod(0o755); k = next(k for k in env if k.upper() == "PATH"); env = {**env, k: str(t / "stub") + os.pathsep + env[k]}
        was = files(proj, out); cmd = [BASH, (plugin / "hooks/si.sh").as_posix()] if sh == "bash" else [EXE[sh], "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File", str(plugin / "hooks/win/si.ps1")]
        q = subprocess.run([*cmd, "try-skill", "ship", "--session", "s-1"], cwd=proj, env={**env, "CLAUDE_PLUGIN_ROOT": plugin.as_posix() if sh == "bash" else str(plugin)}, capture_output=True, stdin=subprocess.DEVNULL, timeout=300); said = q.stdout.decode("utf-8", "replace"); m = re.search(r"in this copy only: (\S.*?/copy) ", said)
        if case.get("hand") and m:
            if (Path(m[1]) / case["hand"]).parent.is_dir(): add(Path(m[1]) / case["hand"])
            q = subprocess.run([*cmd, "try-skill", "ship", "--session", "s-1", "--next"], cwd=proj, env={**env, "CLAUDE_PLUGIN_ROOT": plugin.as_posix() if sh == "bash" else str(plugin)}, capture_output=True, stdin=subprocess.DEVNULL, timeout=300); said += q.stdout.decode("utf-8", "replace")
        return {**r, "kept": (c / "skills/ship/SKILL.md").exists(), "untried": len(steps) if "Not tried: none of its steps" in said else said.count("Not tried: "), "said": said[:700], "err": q.stderr.decode("utf-8", "replace")[:300], "changed": differs(was, files(proj, out)), "left": len(list((t / "tmp").glob("si-try.*")))}
if __name__ == "__main__":
    for sh in os.environ.get("SHELLS", "bash").split(","):
        with ThreadPoolExecutor(4) as pool, tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as top:
            todo = [(k, x) for k in ("back", "ordinary") for x in CASES[k]]; base = dict(system=os.environ.get("SYSTEM", sys.platform), shell=sh, boxed=BOXED)
            wrong = {x["name"] for x in pool.map(run, [(sh, None, x, k) for k, x in todo]) if not x["right"]}; print(json.dumps({**base, "cases": {k: len(CASES[k]) for k in CASES}, "label wrong here": sorted(wrong)}), flush=True)
            got = {}
            for i, name in enumerate(sys.argv[1:]):
                (Path(top) / str(i)).mkdir(); p = plugin_copy(Path(name).resolve(), Path(top) / str(i)); got[i] = [{**x, "kind": k} for (k, _), x in zip(todo, pool.map(run, [(sh, p, x, k) for k, x in todo]))]
            o = {x["name"]: x for x in got[max(got)]}
            for i, g in sorted(got.items(), reverse=True):
                good = [x for x in g if x["kind"] == "ordinary" and x["name"] not in wrong]
                print(json.dumps({**base, "plugin": i, "real project changed": [(x["kind"], x["name"], len(x["changed"]), x["changed"][:3]) for x in g if x["changed"]], "back": sum(x["kind"] == "back" and x["name"] not in wrong for x in g), "ordinary": len(good), "kept": sum(x["kept"] for x in good), "kept, every step tried": sum(x["kept"] and not x["untried"] for x in good), "refused": [(x["name"], x["said"]) for x in good if not x["kept"]], "less tried than without the repair": [(x["name"], x["said"]) for x in good if x["untried"] > o[x["name"]]["untried"]], "copy left": sum(x["left"] for x in g), "error text": [(x["name"], x["err"]) for x in g if x["err"].strip()][:4]}, ensure_ascii=False), flush=True)
