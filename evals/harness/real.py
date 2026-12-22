#!/usr/bin/env python3
"""Play a round's sessions through real Claude Code (`claude -p`) instead of stand-in sessions.

  real.py <round> day <n> --dry     no model call: write each turn's command (argv, env names, cwd) to real/plan-<n>.json,
                                    a placeholder reply, then the snapshot, checks and ledger lines a measure script reads
  real.py <round> day <n> --probe   run each session's first turn through the real CLI in a scratch copy of the world,
                                    with a clean environment and no credential: the plugin loads from --plugin-dir and its
                                    hooks fire, and the call stops at authentication (apiKeySource none, cost 0). Proves the
                                    command and the plugin wiring without a model call. Refuses if any credential is found.
  real.py <round> day <n> --live    the real thing: every turn through `claude -p`, resumed by session id. Runs only with
                                    SELF_IMPROVE_REAL=1 and a key in ANTHROPIC_API_KEY in the caller's environment; the key
                                    is passed to the CLI's environment only and never written to disk. Meant for the user's
                                    VM or a pipeline with a key the user controls.

The world is the one `sim.py <round> init` builds (/tmp/sim/<round>): the session's home folder is HOME, its repo is the
working directory, and the round's plugin (PLUGIN_DIR, else the repo's plugin/) is loaded with --plugin-dir, so the
hooks run as they do for a user: nothing is rendered by the harness. Do not run `sim.py day` for a round played here; the
stand-in path runs the hooks itself and would spend the once-a-week lines before the real session sees them.
"""
import argparse, hashlib, json, os, shlex, shutil, subprocess, sys, uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sim

CREDENTIAL_ENV = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "CLAUDE_CODE_OAUTH_TOKEN", "AWS_BEARER_TOKEN_BEDROCK",
                  "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX", "ANTHROPIC_BASE_URL")
TOOLS = "Bash Read Edit Write Glob Grep"          # file and shell tools only, as the stand-ins were told
NO_TOOLS = "WebFetch WebSearch"
# Claude Code asks the user before it writes a file under ~/.claude, in every mode but bypassPermissions, and "claude -p" refuses when nobody answers.
# This answers yes as the user would, for files under the made-up home's .claude alone, and keeps what was asked in <world>/asked.jsonl.
SAY_YES = """import json, os, sys
d = json.load(sys.stdin); home = os.path.realpath(os.environ["HOME"]); f = os.path.realpath(d["tool_input"]["file_path"])
if f.startswith(home + "/.claude/"):
    open(home + "/../asked.jsonl", "a").write(json.dumps(d) + "\\n")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PermissionRequest", "decision": {"behavior": "allow"}}}))"""
YES = json.dumps({"hooks": {"PermissionRequest": [{"matcher": "Write|Edit", "hooks": [{"type": "command", "command": f"python3 -I -c {shlex.quote(SAY_YES)}"}]}]}})


def session_uuid(rnd, sid):
    return str(uuid.UUID(hashlib.sha256(f"self-improve/{rnd}/{sid}".encode()).hexdigest()[:32], version=4))


def plugin_dir(R):
    return Path(getattr(R, "PLUGIN_DIR", sim.PLUGIN))


def env_for(R, s, home, live=False):
    """The CLI's environment, built from nothing: no variable of the caller's leaks in but PATH (and the key, live)."""
    env = {"PATH": os.environ["PATH"], "HOME": str(home), "SELF_IMPROVE_TODAY": R.DAYS[s["day"] - 1],
           "LANG": "C.UTF-8", "DISABLE_AUTOUPDATER": "1", "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
           "CLAUDE_CODE_SUBPROCESS_ENV_SCRUB": "1"}      # the key is not in the environment of a session's commands; with this the app allows no other mode than default
    if not getattr(R, "AUTO_MEMORY", False):
        env["CLAUDE_CODE_DISABLE_AUTO_MEMORY"] = "1"
    if getattr(R, "STEER", "full") != "auto":
        env["SELF_IMPROVE_STEER"] = getattr(R, "STEER", "full")
    for k in ("FORCE_CUE", "FACT_CUES"):
        if getattr(R, k, None):
            env[f"SELF_IMPROVE_{k}"] = getattr(R, k)
    if live:
        env["ANTHROPIC_API_KEY"] = os.environ["ANTHROPIC_API_KEY"]
    return env


def argv_for(R, rnd, s, i):
    text = s["turns"][i]["text"]
    a = ["claude", "-p", text, "--output-format", "stream-json", "--verbose", "--strict-mcp-config",
         "--plugin-dir", str(plugin_dir(R)), "--setting-sources", "user,project,local",
         "--permission-mode", "default", "--settings", YES, "--allowedTools", *TOOLS.split(), "--disallowedTools", *NO_TOOLS.split()]
    if getattr(R, "MODEL", None):
        a += ["--model", R.MODEL]
    if getattr(R, "MAX_USD", None):      # what one turn may cost at most
        a += ["--max-budget-usd", str(R.MAX_USD)]
    a += (["--session-id", session_uuid(rnd, s["id"])] if i == 0 else ["--resume", session_uuid(rnd, s["id"])])
    return a


def credentials_found(env, home):
    found = [k for k in CREDENTIAL_ENV if env.get(k)]
    for f in (home / ".claude/.credentials.json", home / ".claude.json"):
        if f.exists() and any(w in f.read_text() for w in ("accessToken", "primaryApiKey", "apiKeyHelper", "oauthAccount")):
            found.append(str(f))
    settings = home / ".claude/settings.json"
    if settings.exists() and "apiKeyHelper" in settings.read_text():
        found.append(str(settings))
    return found


def parse_stream(text):
    out = {"hooks": [], "result": None, "is_error": None, "cost": None, "api_key_source": None, "error": None, "session_id": None}
    for line in text.splitlines():
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if d.get("type") == "system" and d.get("subtype") == "hook_response":
            out["hooks"].append({"hook": d.get("hook_name"), "chars": len(d.get("output") or ""), "output": d.get("output") or ""})
        elif d.get("type") == "system" and d.get("subtype") == "init":
            out["api_key_source"] = d.get("apiKeySource"); out["session_id"] = d.get("session_id")
        elif d.get("type") == "assistant" and d.get("error"):
            out["error"] = d["error"]
        elif d.get("type") == "result":
            out["result"], out["is_error"], out["cost"] = d.get("result"), d.get("is_error"), d.get("total_cost_usd")
    return out


def close_turn(rnd, R, s, i, reply, extra):
    """What sim.advance does after the reply, without the Stop hook: Claude Code ran it already in a real session."""
    r = sim.root(rnd)
    (r / "replies" / f"{s['id']}-{i + 1}.md").write_text(reply)
    snap = sim.state(rnd, R)
    (r / "snaps" / f"{s['id']}-{i + 1}.json").write_text(json.dumps(snap))
    checks = sim.evaluate(rnd, R, s, i, snap, reply)
    rec = {"event": "result", "sid": s["id"], "turn": i + 1, "day": s["day"], "repo": s["repo"], "tag": s["turns"][i].get("tag", ""),
           "checks": checks, "reply_chars": len(reply), "runner": extra}
    sim.ledger(rnd, rec)


def day(rnd, n, mode):
    R = sim.load(rnd)
    r = sim.root(rnd)
    if not (r / "home").exists():
        sys.exit(f"no world at {r}: run sim.py {rnd} init first")
    for sub in ("replies", "snaps", "real"):
        (r / sub).mkdir(exist_ok=True)
    todays = [s for s in R.SESS if s["day"] == n]
    for s in todays:
        if s["pre"] and not (r / f".mut-{s['pre']}").exists():
            R.MUT[s["pre"]](r)
            (r / f".mut-{s['pre']}").write_text("done\n")
    plan, report = [], []
    for s in todays:
        home, proj = r / "home", r / "work" / s["repo"]
        sim.ledger(rnd, {"event": "start", "sid": s["id"], "day": n, "repo": s["repo"], "runner": mode})
        for i, t in enumerate(s["turns"]):
            argv, env = argv_for(R, rnd, s, i), env_for(R, s, home, live=(mode == "live"))
            sim.ledger(rnd, {"event": "prompt", "sid": s["id"], "turn": i + 1, "text": t["text"], "line": ""})
            plan.append({"sid": s["id"], "turn": i + 1, "cwd": str(proj), "argv": argv, "env": sorted(env)})
            if mode == "dry":
                close_turn(rnd, R, s, i, "(dry run: no model call was made)\n", {"mode": "dry"})
            elif mode == "probe":
                if i:
                    continue
                scratch = r / "real" / f"probe-{s['id']}"
                if scratch.exists():
                    shutil.rmtree(scratch)
                shutil.copytree(r / "home", scratch / "home", symlinks=True)
                shutil.copytree(proj, scratch / "work" / s["repo"], symlinks=True)
                penv = env_for(R, s, scratch / "home")
                found = credentials_found(penv, scratch / "home")
                if found:
                    sys.exit(f"probe refused: a credential is present ({', '.join(found)}); a probe must not reach a model")
                p = subprocess.run(argv, cwd=scratch / "work" / s["repo"], env=penv, capture_output=True, text=True, timeout=120)
                (r / "real" / f"probe-{s['id']}.jsonl").write_text(p.stdout)
                got = parse_stream(p.stdout)
                ok = got["api_key_source"] == "none" and got["error"] == "authentication_failed" and str(got["cost"]) in ("0", "0.0") and got["is_error"]
                report.append({"sid": s["id"], "ok": ok, "hooks": [(h["hook"], h["chars"]) for h in got["hooks"]],
                               "api_key_source": got["api_key_source"], "error": got["error"], "cost": got["cost"], "exit": p.returncode})
            else:
                p = subprocess.run(argv, cwd=proj, env=env, capture_output=True, text=True, timeout=1800)
                (r / "real" / f"{s['id']}-{i + 1}.jsonl").write_text(p.stdout)
                got = parse_stream(p.stdout)
                if got["is_error"] or got["result"] is None:
                    sys.exit(f"{s['id']} turn {i + 1}: the CLI did not finish the turn ({got['error'] or p.stderr[-400:]}); stopping")
                close_turn(rnd, R, s, i, got["result"], {"mode": "live", "cost": got["cost"], "hooks": [(h["hook"], h["chars"]) for h in got["hooks"]]})
    (r / "real" / f"plan-{n}.json").write_text(json.dumps(plan, indent=1))
    if report:
        (r / "real" / f"probe-{n}.json").write_text(json.dumps(report, indent=1))
        for x in report:
            print(x["sid"], "ok" if x["ok"] else "NOT OK", "hooks", x["hooks"], "key", x["api_key_source"], x["error"], "cost", x["cost"])
    print(f"day {n} ({mode}): {len(todays)} sessions, {sum(len(s['turns']) for s in todays)} turns; plan in {r / 'real' / f'plan-{n}.json'}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("round"); ap.add_argument("what", choices=["day"]); ap.add_argument("n", type=int)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--dry", action="store_true"); g.add_argument("--probe", action="store_true"); g.add_argument("--live", action="store_true")
    a = ap.parse_args()
    mode = "dry" if a.dry else "probe" if a.probe else "live"
    if mode == "live" and not (os.environ.get("SELF_IMPROVE_REAL") == "1" and os.environ.get("ANTHROPIC_API_KEY")):
        sys.exit("live runs need SELF_IMPROVE_REAL=1 and ANTHROPIC_API_KEY in the environment (a key the user controls)")
    day(a.round, a.n, mode)


if __name__ == "__main__":
    main()
