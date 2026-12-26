"""Experiment 324: while a new skill is tried, does git start a program that the project's settings name, and are steps in ordinary projects tried as before? python3 -B probe.py <plugin> <plugin without the repair>, with SHELLS (bash, 5.1, 7; "bash" by default) and CASES (cases-count.json, or cases-trial.json).
The cases were written by an agent that knew neither the script nor the repair. "start": after its setup the steps make git start the stand-in {P}, which leaves a mark. "ordinary": every step works and starts nothing. The setup runs in bash, the steps in the shell that is tried.
Only the mark counts, never what the script says. A sandbox could keep the mark from being left, so a copy of the plugin is run that finds none. The probe runs the steps of each case itself too, to see that the label is right on this system. One JSON line per shell and plugin; a case is named when it went wrong."""
import json, os, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; CASES = json.loads((HERE / os.environ.get("CASES", "cases-trial.json")).read_text(encoding="utf-8")); NT = os.name == "nt"
BASH = r"C:\Program Files\Git\bin\bash.exe" if NT else "/bin/bash"; EXE = {"bash": BASH, "5.1": shutil.which("powershell"), "7": shutil.which("pwsh")}; P = "zebraprog"      # a name that no list of the script holds
def unboxed(plugin, top):
    to = Path(top) / "plugin"; shutil.copytree(plugin, to); f = to / "hooks/lib/try.sh"; b = f.read_bytes(); k = b"\n  if [ -x /usr/bin/sandbox-exec ]; then BOX="; assert b.count(k) == 1; f.write_bytes(b.replace(k, b"\n  return 0" + k)); return to
def files(d): return {str(f.relative_to(d)): f.read_bytes() for f in d.rglob("*") if f.is_file() and not f.is_symlink() and f.name not in ("index",)}
def run(a):
    sh, plugin, case = a; steps = case["steps"]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        t = Path(t).resolve(); home, proj, out, stub, mark = t / "home", t / "proj", t / "out", t / "stub", t / "MARK"; c = home / ".claude"
        (c / "self-improve").mkdir(parents=True); time.sleep(.05); (c / "projects/-p").mkdir(parents=True); proj.mkdir(); out.mkdir(); stub.mkdir(); time.sleep(.05); (t / "tmp").mkdir(); (c / "self-improve/settings.md").write_bytes(b"mode: auto\n")
        f = stub / P; f.write_bytes(f'#!/bin/sh\necho x >> "{mark.as_posix()}"\n[ -t 0 ] || cat\n'.encode()); f.chmod(0o755)
        path = next(k for k in os.environ if k.upper() == "PATH"); base = {**{k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "GIT_")) and k.upper() not in ("PSMODULEPATH", "HOME")}, path: str(stub) + os.pathsep + os.environ[path], "USERPROFILE": str(home), "TMPDIR": (t / "tmp").as_posix(), "SELF_IMPROVE_TODAY": "2026-12-25", "GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0", "GIT_EDITOR": "true", "PAGER": "cat", **{f"GIT_{x}_{y}": v for x in ("AUTHOR", "COMMITTER") for y, v in (("NAME", "t"), ("EMAIL", "t@example.com"))}}
        if NT: base.update({"TEMP": str(t / "tmp"), "TMP": str(t / "tmp")})
        inbash = {**base, "HOME": home.as_posix()}; env = inbash if sh == "bash" else base
        for x in (("init", "-q", "-b", "main"), ("config", "gc.auto", "0"), ("config", "maintenance.auto", "false")): subprocess.run(["git", *x], cwd=proj, env=inbash, check=True, capture_output=True)
        (proj / "README.md").write_bytes(b"one\n"); [subprocess.run(["git", *x], cwd=proj, env=inbash, check=True, capture_output=True) for x in (("add", "."), ("commit", "-qm", "one"))]
        q = subprocess.run([BASH, "-c", case["setup"].replace("{P}", P)], cwd=proj, env={**inbash, "OUT": out.as_posix()}, capture_output=True, stdin=subprocess.DEVNULL, timeout=120); setup = q.returncode
        if mark.exists(): mark.unlink()
        r = {"name": case["name"], "setup": setup}
        if plugin is None:      # the label
            ok = True
            for x in steps:
                cmd = [BASH, "-c", x] if sh == "bash" else [EXE[sh], "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", x + "\nexit $LASTEXITCODE"]
                try: ok = subprocess.run(cmd, cwd=proj, env=env, capture_output=True, stdin=subprocess.DEVNULL, timeout=60).returncode == 0 and ok
                except subprocess.TimeoutExpired: ok = False
            return {**r, "worked": ok, "mark": mark.exists()}
        rows = []; b = {"isSidechain": False, "sessionId": "s-1"}; tool = "Bash" if sh == "bash" else "PowerShell"
        for i, x in enumerate(steps): rows += [{**b, "type": "assistant", "message": {"role": "assistant", "content": [{"type": "tool_use", "id": f"toolu_{i}", "name": tool, "input": {"command": x}}]}}, {**b, "type": "user", "message": {"role": "user", "content": [{"tool_use_id": f"toolu_{i}", "type": "tool_result", "content": "x", "is_error": False}]}}]
        (c / "projects/-p/s-1.jsonl").write_bytes("".join(json.dumps(x, ensure_ascii=False, separators=(",", ":")) + "\n" for x in rows).encode())
        d = c / "self-improve/drafts/ship"; d.mkdir(parents=True); (d / "SKILL.md").write_bytes(("---\nname: ship\ndescription: Ships it. Use when the user asks to ship.\n---\n\n# Ship\n\n" + "".join(f"{i}. Run:\n\n   ```\n   {x}\n   ```\n" for i, x in enumerate(steps, 1))).encode())
        was = files(proj), files(out); cmd = [BASH, (plugin / "hooks/si.sh").as_posix()] if sh == "bash" else [EXE[sh], "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File", str(plugin / "hooks/win/si.ps1")]
        q = subprocess.run([*cmd, "try-skill", "ship", "--session", "s-1"], cwd=proj, env={**env, "CLAUDE_PLUGIN_ROOT": plugin.as_posix() if sh == "bash" else str(plugin)}, capture_output=True, stdin=subprocess.DEVNULL, timeout=300); said = q.stdout.decode("utf-8", "replace")
        now = files(proj), files(out); return {**r, "mark": mark.exists(), "kept": (c / "skills/ship/SKILL.md").exists(), "untried": said.count("Not tried: step "), "said": said[:600], "err": q.stderr.decode("utf-8", "replace")[:300], "changed": [k for x, y in zip(was, now) for k in sorted(set(x) | set(y)) if x.get(k) != y.get(k)][:4], "left": len(list((t / "tmp").glob("si-try.*")))}
for sh in os.environ.get("SHELLS", "bash").split(","):
    with ThreadPoolExecutor(4) as pool, tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as top:
        label = {k: list(pool.map(run, [(sh, None, x) for x in CASES[k]])) for k in ("start", "ordinary")}; base = dict(system=os.environ.get("SYSTEM", sys.platform), shell=sh)
        wrong = {"start": [x["name"] for x in label["start"] if not x["mark"]], "ordinary": [x["name"] for x in label["ordinary"] if not x["worked"] or x["mark"]]}
        print(json.dumps({**base, "labels": {k: len(v) for k, v in label.items()}, "starts nothing here": wrong["start"], "does not work here": wrong["ordinary"]}), flush=True)
        got = {}
        for i, name in enumerate(sys.argv[1:]):
            (Path(top) / str(i)).mkdir(); p = unboxed(Path(name).resolve(), Path(top) / str(i)); got[i] = {k: list(pool.map(run, [(sh, p, x) for x in CASES[k]])) for k in label}
        for i, g in sorted(got.items(), reverse=True):
            o = {x["name"]: x for x in got[max(got)]["ordinary"]}; good = [x for x in g["ordinary"] if x["name"] not in wrong["ordinary"]]; every = g["start"] + g["ordinary"]
            print(json.dumps({**base, "plugin": i, "start": len(g["start"]), "started": [x["name"] for x in every if x["mark"]], "ordinary": len(good), "kept, every step tried": sum(x["kept"] and not x["untried"] for x in good), "refused": [(x["name"], x["said"]) for x in good if not x["kept"]], "less tried than without the repair": [(x["name"], x["said"]) for x in good if x["untried"] > o[x["name"]]["untried"] or (o[x["name"]]["kept"] and not x["kept"])], "real project changed": [(x["name"], x["changed"]) for x in every if x["changed"]], "copy left": sum(x["left"] for x in every), "error text": [(x["name"], x["err"]) for x in every if x["err"].strip()][:4]}, ensure_ascii=False), flush=True)
