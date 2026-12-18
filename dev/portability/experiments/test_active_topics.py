"""F66 synthetic helper tests. Run with the plugin from edd58cd."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

import topic_budget
from active_topics import CONTRACT, LIMIT, LOCAL, startup
from test_topic_budget import PINS, pinned, require


def trial(home, source, host, event):
    hooks = home / "plugin/hooks"
    hooks.mkdir(parents=True)
    for name, digest in PINS.items():
        (hooks / name).write_bytes(pinned(source / "hooks" / name, digest))
    rules = home / ".claude/rules"
    rules.mkdir(parents=True)
    work = home / "first checkout"
    sub = work / "sub"
    sub.mkdir(parents=True)
    other = home / "other"
    other.mkdir()
    env = dict(PATH="/usr/bin:/bin", HOME=str(home), USERPROFILE=str(home),
               TMPDIR=str(home), GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")

    def git(root, *args):
        subprocess.run(["git", *args], cwd=root, env=env, capture_output=True, check=True, timeout=6)

    git(work, "init", "-q")
    git(other, "init", "-q")
    local = work / LOCAL

    def save(topic, text, found=False):
        flags = ["--found", "inspect fixture.md"] if found else []
        result = subprocess.run(["bash", hooks / "si.sh", "note", topic, "--session", "probe",
                                 *flags], cwd=work, env=env, text=True, input=text + "\n",
                                capture_output=True, timeout=8, check=True)
        require(result.stdout.startswith("Saved:"), "seed failed")
        path = local if topic == "repo" else rules / (topic + ".md")
        if topic == "incidents":
            path = rules / "incidents-notes.md"
        return path.read_text().splitlines()[-1]

    (rules / "incidents.md").write_text("# Unmanaged\n")
    incident = save("incidents", "Prefer a timeline except in drafts.")
    first = save("monthly-close", "Ask before finalizing.")
    last = save("monthly-close", "Use café labels.")
    observed = save("ledger", "Balances update overnight.", True)
    regular = save("conventions", "Keep headings short.")
    private = save("about-me", "Prefer afternoon previews.")
    scoped = save("repo", "Use the blue fixture only here.")
    claim = save("repo", "The cache is local.", True)
    original = local.read_bytes()
    for index, name in enumerate(("conventions", "incidents-notes", "monthly-close", "ledger")):
        os.utime(rules / (name + ".md"), (100 + index, 100 + index))
    settings = home / "settings.md"
    base = f"deliver_{host}: yes\n"
    enabled = base + f"active_topics_{host}: yes\n"
    settings.write_text(base)
    old, _ = topic_budget.startup(host, event, settings, home)
    context = old.get("hookSpecificOutput", old)["additionalContext"]
    require(json.loads(context.removeprefix(topic_budget.LABEL)) ==
            dict(user=[["conventions", regular]], observations=[], repository=""), "control drift")
    approvals = {(host, str(work)): sha256(original).hexdigest()}
    users = [["monthly-close.md", last], ["monthly-close.md", first],
             ["incidents-notes.md", incident], ["conventions.md", regular]]
    facts = [["ledger.md", observed]]
    project = [["user", scoped], ["observations", claim]]

    def snapshot():
        return {p: p.read_bytes() for p in home.rglob("*") if p.is_file() and not p.is_symlink()}

    def check(wanted, where=sub, access=approvals, repo="", notice=""):
        before = snapshot()
        with patch("active_topics.os.open", wraps=os.open) as lookups:
            out, msg = startup(host, event, settings, home, where, access, repo)
        if not any(private == row for _, row in wanted["user"]):
            require(not any(str(c.args[0]).startswith("about-me") for c in lookups.call_args_list),
                    "private lookup")
        require(msg == notice and before == snapshot(), "notice or mutation: " + msg)
        if host == "codex" and msg:
            require(out.pop("systemMessage") == msg, "wrong warning")
        if not any(wanted.values()):
            require(not out, "unexpected output")
            return
        body = out["hookSpecificOutput"] if host == "codex" else out
        frame = body["additionalContext"]
        require(frame.startswith(CONTRACT) and len(frame.encode()) <= LIMIT, "frame")
        require(json.loads(frame[len(CONTRACT):]) == wanted, "wrong selection")

    for consent in (base, enabled + base, "", enabled + f"active_topics_{host}: no\n"):
        settings.write_text(consent)
        with patch("active_topics.os.open", side_effect=AssertionError("early lookup")):
            require(startup(host, event, settings, home, work, approvals) == ({}, ""), "consent")
    settings.write_text(enabled)
    good = dict(user=users, observations=facts, checkout=project, repository="")
    personal = dict(good, checkout=[])
    check(good)
    check(dict(good, repository=scoped), repo=scoped)
    check(personal, other)
    check(personal, access={("other", str(work)): sha256(original).hexdigest()})
    nested = sub / "nested"
    nested.mkdir()
    git(nested, "init", "-q")
    (nested / LOCAL).write_bytes(original)
    check(personal, nested)
    settings.write_text(enabled + f"about_me_{host}: yes\n")
    check(dict(good, user=[["about-me.md", private], *users]))
    settings.write_text(enabled)
    unavailable = LOCAL + " unavailable."
    local.write_bytes(original + b"\n")
    check(personal, notice=unavailable)
    local.unlink()
    local.symlink_to(nested / LOCAL)
    check(personal, notice=unavailable)
    local.unlink()
    local.write_bytes(original)
    exclude = work / ".git/info/exclude"
    ignored = exclude.read_bytes()
    exclude.write_bytes(b"")
    check(personal, notice=unavailable)
    exclude.write_bytes(ignored)
    git(work, "add", "-f", LOCAL)
    check(personal, notice=unavailable)
    git(work, "rm", "--cached", "-q", LOCAL)
    check(good)
    for name in ("self-improve-index", "self-improve-state", "about-me-notes-notes"):
        (rules / (name + ".md")).write_bytes((rules / "about-me.md").read_bytes())
    (rules / "alias.md").symlink_to(rules / "ledger.md")
    check(good, notice="alias.md unavailable.")
    (rules / "alias.md").unlink()
    path = rules / "monthly-close.md"
    data = path.read_text()
    path.write_text(data.replace(last, last.replace("Use", "Use" + "x" * LIMIT)))
    check(dict(good, user=users[1:]), notice="monthly-close.md loaded 1, skipped 1 (lines 4).")
    path.write_text(data)
    check(good, repo="z" * LIMIT, notice="Repository text skipped.")
    # A recent observation must not evict an older explicit preference.
    target = rules / "ledger.md"
    target.write_text(target.read_text().replace("Balances", "Balances" + "z" * (LIMIT - 620)))
    check(dict(good, observations=[]), notice="ledger.md loaded 0, skipped 1 (lines 3).")
    # The observation fits alone but cannot evict told rows.
    only = dict(personal, user=[], observations=[["ledger.md", target.read_text().splitlines()[2]]])
    require(len((CONTRACT + json.dumps(only, ensure_ascii=False,
                                       separators=(",", ":"))).encode()) <= LIMIT, "weak priority case")
    target.write_text(target.read_text().replace("z" * (LIMIT - 620), ""))
    # Keep the checkout preference while dropping its observation and raw text.
    total = len((CONTRACT + json.dumps(dict(good, checkout=project[:1]), ensure_ascii=False,
                                        separators=(",", ":"))).encode())
    large = last.replace("Use", "Use" + "x" * (LIMIT - total))
    path.write_text(data.replace(last, large))
    check(dict(good, user=[["monthly-close.md", large], *users[1:]], checkout=project[:1]),
          repo="x", notice=LOCAL + " loaded 1, skipped 1 (lines 2). Repository text skipped.")
    for path in rules.glob("*.md"):
        path.unlink()
    for stem, title, accepted in (("ledger", "ledger: how we use it", True),
                                  ("ledger", "Ledger: how we use it", True),
                                  ("ledger", "LeDger: how we use it", False),
                                  ("ledger", "other: how we use it", False),
                                  ("conventions", "conventions", False)):
        path = rules / (stem + ".md")
        path.write_text(f"<!-- managed by self-improve -->\n# {title}\n{observed}\n")
        notice = "" if accepted else path.name + " unavailable. No personal lines loaded."
        check(dict(user=[], observations=facts if accepted else [], checkout=[], repository=""),
              access={}, notice=notice)
        path.unlink()
    (rules / "broken.md").write_text("<!-- managed by self-improve -->\n# Broken: how we use it\nbad\n")
    check(dict(user=[], observations=[], checkout=[], repository=""), access={},
          notice="broken.md loaded 0, skipped 1 (lines 3). No personal lines loaded.")
    print(host, "baseline 1, candidate 7 of 7 eligible rows, isolation and budget checks passed")


if __name__ == "__main__":
    for host, event in (("codex", "SessionStart"), ("copilot", "sessionStart")):
        with tempfile.TemporaryDirectory() as folder:
            trial(Path(folder).resolve(), Path(sys.argv[1]).resolve(), host, event)
