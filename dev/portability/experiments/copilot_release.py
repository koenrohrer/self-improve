"""F55 offline control. Supply the plugin directory from 0b67a35."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

PINS = {
    ".claude-plugin/plugin.json": "0e75bd8707c572c930bfcc3cee0b71230096fc29",
    "hooks/hooks.json": "5f60b3feae59836b45bd4d9301fb54b210c71db2",
    "hooks/si.sh": "2578092c44305815e896ee9cf61756ef043b200b",
    "hooks/secret-guard.sh": "71b5a45ab4f2fbd65b862b025656bd5f5447f180",
    "context/standing-rules.md": "653d76e9fe2b2551d395ae4ab98ad056fddfb2b4",
    "context/standing-rules-full.md": "fa534bec3512c8b75d9461c53dfd59e74818bc2d",
}


def check(ok, label):
    if not ok:
        raise RuntimeError(label)


def stage(source, root):
    for name, expected in PINS.items():
        data = (source / name).read_bytes()
        blob = f"blob {len(data)}\0".encode() + data
        check(hashlib.sha1(blob).hexdigest() == expected, "wrong snapshot " + name)
        dest = root / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
    return json.loads((root / "hooks/hooks.json").read_bytes())["hooks"]


def classify(raw):
    if not raw.strip():
        return "empty"
    try:
        obj = json.loads(raw)
    except ValueError:
        return "text"
    if obj.get("permissionDecision") == "deny":
        return "top-deny"
    if obj.get("hookSpecificOutput", {}).get("permissionDecision") == "deny":
        return "nested-deny"
    if obj.get("additionalContext"):
        return "context"
    return "other-json"


def trial(source, base, resolved):
    home, repo, root = base / "home", base / "repo", base / "plugin copy"
    home.mkdir()
    repo.mkdir()
    hooks = stage(source, root)
    env = dict(PATH="/usr/bin:/bin", HOME=str(home), USERPROFILE=str(home),
               TMPDIR=str(base), GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1",
               CLAUDE_PLUGIN_ROOT=str(root if resolved else base / "missing"))
    subprocess.run(["git", "init", "-q"], cwd=repo, env=env, check=True)
    def snapshot():
        return {p.relative_to(repo): p.read_bytes() if p.is_file() else None
                for p in repo.rglob("*")}

    baseline = snapshot()
    token = ("gh" + "p_" + "Qz79" * 9).encode()

    def invoke(event, entry, **fields):
        payload = dict(hook_event_name=event, session_id="fixture55", cwd=str(repo),
                       timestamp="2026-12-16T00:00:00Z", **fields)
        result = subprocess.run(["bash", "-c", entry["command"]], cwd=repo, env=env,
                                input=json.dumps(payload).encode(), capture_output=True,
                                timeout=entry["timeout"])
        check(token not in result.stdout + result.stderr, "echo")
        for path in base.rglob("*"):
            if path.is_file() and not path.is_symlink():
                check(token not in path.read_bytes(), "persistence")
        check(snapshot() == baseline, "workspace changed")
        shape = classify(result.stdout)
        print(event, fields.get("tool_name", ""), result.returncode, shape,
              "stderr" if result.stderr else "quiet")
        check(bool(result.stderr) != resolved, "unexpected diagnostics")
        return result.returncode, shape

    print("resolved" if resolved else "missing")
    rules, start = hooks["SessionStart"][0]["hooks"]
    check(invoke("SessionStart", rules, source="startup") ==
          ((0, "text") if resolved else (1, "empty")), "rules")
    status, shape = invoke("SessionStart", start, source="startup")
    check(status == 0 and shape == ("text" if resolved else "empty"), "startup")
    state = home / ".claude/rules/self-improve-state.md"
    check(state.is_file() == resolved, "state")
    prompt = hooks["UserPromptSubmit"][0]["hooks"][0]
    check(invoke("UserPromptSubmit", prompt, prompt="List files") == (0, "text"), "prompt")
    check(not (state.parent / "fixture.md").exists(), "unexpected fixture")
    for tool in ("Write", "Edit"):
        guard, = [h for group in hooks["PreToolUse"] if group["matcher"] == tool
                  for h in group["hooks"] if "/rules/" in h["if"]]
        for sensitive in (False, True):
            value = token.decode() if sensitive else "Prefer blue"
            args = dict(content=value) if tool == "Write" else dict(old_string="red", new_string=value)
            args["file_path"] = str(state.parent / "fixture.md")
            actual = invoke("PreToolUse", guard, tool_name=tool, tool_input=args)
            check(not (state.parent / "fixture.md").exists(), "tool executed")
            check(actual == (0, "nested-deny" if sensitive and resolved else "empty"), tool)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plugin", type=Path)
    source = parser.parse_args().plugin
    for resolved in (True, False):
        with tempfile.TemporaryDirectory() as folder:
            trial(source, Path(folder), resolved)
