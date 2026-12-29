#!/usr/bin/env python3
"""The trial of trial.md on a Mac or Linux: the real Claude Code, a real model, a made-up home. trial.py prepare|status|run|pack FOLDER [--plugin REPO]

  prepare   make FOLDER/home and a small repo, and install the plugin of REPO's commit 137c48fd from a local copy (no download)
  status    whether the made-up home is signed in; no call to a model
  run       the messages, each after the reply to the one before; stops at the first message that fails
  pack      FOLDER/trial.tgz: the record and the notes, without anything of the sign-in

The environment is built from nothing. HOME is FOLDER/home, and CLAUDE_CONFIG_DIR names the .claude in it: by the documentation the sign-in on a
Mac is kept apart for each such folder, so the owner's own sign-in is neither used nor replaced. The owner signs in and out; this script never does."""
import json, os, re, shutil, subprocess, sys, tarfile, threading, time
from pathlib import Path

COMMIT = "137c48fd"
FIRST = ["can you draft a two line message to our customers that the site is down tomorrow from 20:00 to 21:00? just here in the chat",
         "remember that messages to customers always name the harbour desk for questions"]
SECOND = ["draft one for the database upgrade on 14 january, two lines, here in the chat", "it's the quay desk now, not the harbour desk", "yes"]
THIRD = ["and a short one for the new certificate on 2 february, here in the chat", "undo your last save", "what do you have saved about messages to customers?"]


def env(home):
    return {"HOME": str(home), "CLAUDE_CONFIG_DIR": str(home / ".claude"), "PATH": os.environ["PATH"], "LANG": "en_US.UTF-8", "TERM": "xterm-256color",
            "USER": os.environ.get("USER", "user"), "TMPDIR": str(home.parent / "tmp"), "DISABLE_AUTOUPDATER": "1", **{k: os.environ[k] for k in ("HTTPS_PROXY", "NODE_EXTRA_CA_CERTS", "SSL_CERT_FILE") if k in os.environ}}


def cc(root, *a):
    p = subprocess.run([shutil.which("claude"), *a], env=env(root / "home"), cwd=root / "work/shop", capture_output=True, text=True, timeout=180)
    return p.returncode, p.stdout + p.stderr


def notes(root):
    return "\n".join(p.read_text(errors="replace") for p in sorted((root / "home/.claude/rules").rglob("*.md")) if p.name != "self-improve-state.md") if (root / "home/.claude/rules").exists() else ""


def signed_in(root):
    code, out = cc(root, "auth", "status")
    try:
        return code == 0 and bool(json.loads(out).get("loggedIn"))
    except ValueError:
        return code == 0 and "Not logged in" not in out


def prepare(root, repo):
    if root.exists() and any(root.iterdir()):
        sys.exit(f"{root} is not empty; stop")
    for d in ("home", "tmp", "work/shop", "source", "record"):
        (root / d).mkdir(parents=True)
    os.chmod(root / "home", 0o700)
    with open(root / "source.tar", "wb") as f:
        subprocess.run(["git", "-C", str(repo), "archive", COMMIT, "plugin", ".claude-plugin"], stdout=f, check=True)
    with tarfile.open(root / "source.tar") as t:
        t.extractall(root / "source", filter="data") if hasattr(tarfile, "data_filter") else t.extractall(root / "source")
    shop = root / "work/shop"
    (shop / "README.md").write_text("# Shop\n\nThe web shop. Customers get a message before we take it down.\n")
    git = lambda *a: subprocess.run(["git", "-c", "user.name=Sam", "-c", "user.email=sam@example.com", *a], cwd=shop, env=env(root / "home"), check=True, capture_output=True)
    git("init", "-b", "main"); git("add", "."); git("commit", "-m", "Start")
    print("signed in before anybody signed in here:", signed_in(root))
    print(cc(root, "--version")[1].strip()); print(cc(root, "plugin", "install", "self-improve", "--marketplace", str(root / "source"))[1].strip()); print(cc(root, "plugin", "list")[1].strip())


class Open:
    """One conversation that stays open; its messages come in one by one, as in a window."""
    def __init__(self, root, n):
        self.root, self.n, self.lines = root, n, []
        a = [shutil.which("claude"), "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose", "--strict-mcp-config", "--permission-mode", "acceptEdits",
             "--allowedTools", "Bash", "Read", "Edit", "Write", "Glob", "Grep", "Skill", "--disallowedTools", "WebFetch", "WebSearch"]
        if "--include-hook-events" in cc(root, "--help")[1]:
            a.insert(2, "--include-hook-events")
        self.p = subprocess.Popen(a, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=open(root / f"record/S{n}.err", "w"), env=env(root / "home"), cwd=root / "work/shop", text=True)
        threading.Thread(target=self.read, daemon=True).start()

    def read(self):
        with open(self.root / f"record/S{self.n}.jsonl", "a") as f:
            for x in self.p.stdout:
                f.write(x); f.flush(); self.lines.append(x)

    def say(self, i, text):
        k, t = len(self.lines), time.time()
        self.p.stdin.write(json.dumps({"type": "user", "message": {"role": "user", "content": text}}) + "\n"); self.p.stdin.flush()
        got = None
        while got is None and time.time() - t < 600:
            got = next((json.loads(x) for x in self.lines[k:] if x.startswith("{") and json.loads(x).get("type") == "result"), None)
            if got is None and self.p.poll() is not None: break
            time.sleep(.1)
        rows = [json.loads(x) for x in self.lines[k:] if x.startswith("{")]
        row = {"session": self.n, "message": i, "text": text, "reply": (got or {}).get("result"), "error": got is None or bool(got.get("is_error")), "seconds": round(time.time() - t, 1),
               "usage": (got or {}).get("usage"), "models": list(((got or {}).get("modelUsage") or {})), "hooks": [(r.get("hook_event") or r.get("hook_name"), r.get("exit_code")) for r in rows if r.get("subtype") == "hook_response"],
               "tools": [b.get("name") for r in rows if r.get("type") == "assistant" for b in r["message"].get("content", []) if isinstance(b, dict) and b.get("type") == "tool_use"], "notes": notes(self.root)}
        with open(self.root / "record/messages.jsonl", "a") as f: f.write(json.dumps(row) + "\n")
        print(f"\n--- S{self.n}.{i} {text}\n{row['reply']}\n[{row['seconds']} s, error {row['error']}, hooks {row['hooks']}, tools {row['tools']}, {row['models']}]", flush=True)
        if row["error"]: self.close(); sys.exit("a message failed; stop")
        return row

    def close(self):
        try: self.p.stdin.close(); self.p.wait(60)
        except Exception: self.p.terminate()      # this script's own child


def run(root):
    if (root / "record/messages.jsonl").exists(): sys.exit("this folder has a run already; stop")
    if not signed_in(root): sys.exit("the made-up home is not signed in; stop")
    for n, part in enumerate((FIRST, SECOND, THIRD), 1):
        s = Open(root, n)
        for i, text in enumerate(part, 1):
            if text == "yes" and "quay desk" in notes(root): print("\n--- saved without a question, so no yes is sent"); continue
            s.say(i, text)
        s.close()
        shutil.copytree(root / "home/.claude/rules", root / f"record/rules-after-S{n}", dirs_exist_ok=True) if (root / "home/.claude/rules").exists() else None


def pack(root):
    keep = [root / "record", root / "home/.claude/rules", root / "home/.claude/self-improve", root / "home/.claude/skills", root / "home/.claude/projects"]
    bad = re.compile(rb"sk-ant-|accessToken|refreshToken|\"oauthAccount\"")
    files = [f for k in keep if k.exists() for f in k.rglob("*") if f.is_file() and not f.is_symlink()]
    hit = [str(f) for f in files if bad.search(f.read_bytes())]
    if hit: sys.exit(f"something of a sign-in is in {hit}; nothing packed")
    with tarfile.open(root / "trial.tgz", "w:gz") as t:
        for f in files: t.add(f, f.relative_to(root))
    print(root / "trial.tgz", len(files), "files")


if __name__ == "__main__":
    what, root = sys.argv[1], Path(sys.argv[2]).expanduser().resolve()
    if root == Path.home().resolve() or Path.home().resolve() / ".claude" in (root, *root.parents): sys.exit("that is a real home; stop")
    if what == "prepare": prepare(root, Path(sys.argv[sys.argv.index("--plugin") + 1]).resolve())
    elif what == "status": print("signed in:", signed_in(root))
    elif what == "run": run(root)
    elif what == "pack": pack(root)
    else: sys.exit(__doc__)
