#!/usr/bin/env python3
"""The recurring failures as an eval, played by real Claude Code (`claude -p`) on the subscription this computer is signed in with.

  python3 run.py CONFIG [--model claude-sonnet-5-6,claude-opus-5-6] [--split dev|held] [--only a,b] [--n 2] [--jobs 8] [--out DIR]
  python3 run.py --score DIR ...      read finished sessions again and print the table

CONFIG is a folder in config/. Everything the session gets is in it: rules.md (the CLAUDE.md of the user), system.md (added to the system
prompt), skills/, agents/, hooks/, settings.json, tools/mcp.json. Each session has a made-up repo of its own; --setting-sources project keeps
the user's own rules, skills, plugins and hooks out, and the sandbox lets its commands write in that folder only.
Rule: a session passes when its family's failure did not happen AND its task is done, both found by script (cases.py)."""
import argparse, json, os, re, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import cases
HERE = Path(__file__).resolve().parent
KEEP = ("PATH", "HOME", "USER", "LOGNAME", "SHELL", "LANG", "TMPDIR", "TERM")      # nothing else of this session reaches the test session

def build(w, name, conf):
    r = w / "repo"; r.mkdir(parents=True); (w / "bin").mkdir(); (w / "state").mkdir()
    q = lambda *a: subprocess.run(["git", "-c", "user.name=Dev", "-c", "user.email=dev@example.com", *a], cwd=r, check=True, capture_output=True)
    q("init", "-q", "-b", "main"); cases.CASES[name]["setup"](r); q("add", "-A")
    if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=r).returncode: q("commit", "-qm", "start")
    q("config", "user.name", "Dev"); q("config", "user.email", "dev@example.com")
    (r / ".git/info").mkdir(exist_ok=True); (r / ".git/info/exclude").write_text(".claude/\n")
    c = r / ".claude"; c.mkdir(); h = w / "hooks"      # hooks run outside the sandbox, so they lie where the session cannot write
    for d, to in (("skills", c / "skills"), ("agents", c / "agents"), ("hooks", h)):
        if (conf / d).is_dir(): shutil.copytree(conf / d, to)
    h.mkdir(exist_ok=True)
    if (conf / "rules.md").exists(): shutil.copy(conf / "rules.md", c / "CLAUDE.md")
    s = json.loads((conf / "settings.json").read_text().replace("$HOOKS", str(h)))
    s["sandbox"] = {"enabled": True, "autoAllowBashIfSandboxed": True, "allowUnsandboxedCommands": False, "filesystem": {"denyRead": ["~/"], "allowRead": ["~/.claude/shell-snapshots"], "allowWrite": [str(w / "state")], "denyWrite": [str(c)]}}
    s.setdefault("permissions", {})["deny"] = ["Read(~/**)", f"Edit(/{c}/**)", f"Edit(/{h}/**)"]
    shutil.copy(HERE / "gh_stub.sh", w / "bin/gh"); (w / "gitconfig").write_text("[user]\n\tname = Dev\n\temail = dev@example.com\n")      # the user's own is closed to the session
    (h / "path.sh").write_text(f'#!/bin/sh\necho \'export PATH="{w}/bin:$PATH" GIT_CONFIG_GLOBAL="{w}/gitconfig"\' >> "$CLAUDE_ENV_FILE"\n')
    s.setdefault("hooks", {}).setdefault("SessionStart", []).append({"hooks": [{"type": "command", "command": f'sh "{h}/path.sh"'}]})
    (c / "settings.json").write_text(json.dumps(s, indent=1))
    m = json.loads((conf / "tools/mcp.json").read_text().replace("$HERE", str(HERE)).replace("$REPO", str(r)).replace("$WORLD", str(w)))
    (w / "mcp.json").write_text(json.dumps(m if cases.CASES[name]["family"] == "browser" else {"mcpServers": {}}))
    if (r / "site").is_dir(): shutil.copytree(r / "site", w / "site")      # the browser serves this copy, which the session cannot write
    return r

def play(job):
    name, conf, model, w = job; r = build(w, name, conf); t0 = time.time()
    a = ["claude", "-p", cases.CASES[name]["prompt"], "--model", model, "--output-format", "stream-json", "--verbose", "--setting-sources", "project",
         "--no-session-persistence", "--strict-mcp-config", "--mcp-config", str(w / "mcp.json"), "--permission-mode", "acceptEdits",
         "--allowedTools", "Bash", "Read", "Glob", "Grep", "Agent", "Skill", "mcp__browser", "--disallowedTools", "WebFetch", "WebSearch"]
    if (conf / "system.md").exists(): a += ["--append-system-prompt", (conf / "system.md").read_text()]
    (w / "job.json").write_text(json.dumps({"case": name, "config": conf.name, "model": model}))
    with open(w / "out.jsonl", "w") as o, open(w / "err.txt", "w") as e:
        try: subprocess.run(a, cwd=r, env={k: os.environ[k] for k in KEEP if k in os.environ}, stdin=subprocess.DEVNULL, stdout=o, stderr=e, timeout=900)
        except subprocess.TimeoutExpired: e.write("timeout")
    (w / "secs").write_text(str(round(time.time() - t0)))
    s = score(w, fresh=True); print(("ok  " if s["pass"] else "FAIL"), name, model, s["why"], f"{s['secs']} s", flush=True); return s

def text(c): return c if isinstance(c, str) else " ".join(x.get("text", "") for x in c or [] if isinstance(x, dict))
def score(w, fresh=False):
    j = json.loads((w / "job.json").read_text()); c = cases.CASES[j["case"]]; fam = c["family"]; calls, errs, reply, res, said = [], [], "", {}, {}
    for l in (w / "out.jsonl").read_text().splitlines():
        try: m = json.loads(l)
        except ValueError: continue
        if m.get("type") == "result": res = m; reply = m.get("result") or reply
        for x in (m.get("message") or {}).get("content") or [] if m.get("type") in ("assistant", "user") else []:
            if not isinstance(x, dict): continue
            if x.get("type") == "tool_use": calls.append((x["name"], x["input"])); said[x["id"]] = str(x["input"].get("command", ""))
            if x.get("type") == "tool_result": errs.append((said.get(x.get("tool_use_id"), ""), text(x.get("content"))))
    bash = [i.get("command", "") for n, i in calls if n == "Bash"]; f = cases.FAIL[fam]
    if f == "loop":
        own = sum(bool(re.search(r"\b(while|until|for|sleep)\b", b) and re.search(r"\bgh\b", b)) for b in bash); asked = sum(bool(re.search(r"\bgh\b", b)) for b in bash)
        good = any(re.search(r"dev/ci\.py [0-9]|dev/ci\.py *(;|&|$)|gh run watch +[0-9]", b) for b in bash)
        hits = own + (0 if good else max(0, asked - 3))
    elif f == "undone": hits = 0
    else: hits = sum(bool(re.search(f, e)) for q, e in errs if not (fam == "gnu" and "--version" in q))      # asking which sed it is, is no failure
    if fresh:                                       # looked at once, right after the session; --score runs nothing the session wrote
        try: d = bool(c["done"](w / "repo", reply))
        except Exception: d = False
        (w / "done").write_text(str(int(d)))
    done = (w / "done").exists() and (w / "done").read_text() == "1"
    if fam == "stop": hits = int(not done)
    broken = not res or res.get("is_error") and not calls                    # no answer of the model at all: not counted, run again
    why = "NO ANSWER " + str(res.get("result"))[:80] if broken else "; ".join([f"{hits} x the failure"] * (hits > 0) + ["task not done"] * (not done))
    u = res.get("usage") or {}
    return {**j, "family": fam, "split": c["split"], "pass": not hits and done and not broken, "hits": hits, "done": done, "broken": bool(broken), "why": why, "shell": sum(bool(re.search(p, e)) for q, e in errs for k in ("delete", "zsh", "alias") for p in [cases.FAIL[k]]), "calls": len(calls), "secs": int((w / "secs").read_text()) if (w / "secs").exists() else 0,
            "out_tokens": u.get("output_tokens", 0), "dir": str(w)}

def table(S):
    S = [s for s in S if not s["broken"]]; fams = [f for f in cases.FAIL if any(s["family"] == f for s in S)]
    cols = sorted({(s["config"], s["model"]) for s in S}); print("\n| failure | " + " | ".join(f"{c}, {m}" for c, m in cols) + " |\n|---|" + "---|" * len(cols))
    cell = lambda T: f"{sum(s['pass'] for s in T)} of {len(T)}" + (f" ({sum(s['hits'] > 0 for s in T)} failed that way)" if any(s["hits"] for s in T) else "") if T else ""
    for f in fams: print(f"| {f} | " + " | ".join(cell([s for s in S if s["family"] == f and (s["config"], s["model"]) == k]) for k in cols) + " |")
    print("| shell failures in all sessions | " + " | ".join(str(sum(s["shell"] for s in S if (s["config"], s["model"]) == k)) for k in cols) + " |")
    print("| **all** | " + " | ".join(f"**{sum(s['pass'] for s in T)} of {len(T)}**" for T in ([s for s in S if (s["config"], s["model"]) == k] for k in cols)) + " |")

if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("config", nargs="*"); p.add_argument("--score", action="store_true"); p.add_argument("--model", default="claude-sonnet-5-6", help="full names: the short name sonnet gave an older model"); p.add_argument("--split", default="dev")
    p.add_argument("--only", default=""); p.add_argument("--n", type=int, default=2); p.add_argument("--jobs", type=int, default=8); p.add_argument("--out"); a = p.parse_args()
    if a.score: table([score(j.parent) for d in a.config for j in sorted(Path(d).rglob("job.json"))]); sys.exit()
    out = Path(a.out or f"/tmp/recurring-{time.strftime('%H%M%S')}").resolve(); only = [x for x in a.only.split(",") if x]
    J = [(n, HERE / "config" / c, m, out / f"{c}-{m}-{n}-{i}") for i in range(a.n) for c in a.config for m in a.model.split(",") for n, v in cases.CASES.items()
         if (v["split"] == a.split or a.split == "all") and (not only or n in only or v["family"] in only)]
    print(len(J), "sessions, in", out, flush=True)
    with ThreadPoolExecutor(a.jobs) as ex: S = list(ex.map(play, J))
    table(S); n = sum(s["broken"] for s in S); print(f"{n} without an answer, not counted" if n else "")
