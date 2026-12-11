"""Round 37: looking back over a week of sessions (0.2.41). Claude Sonnet 5.5, light level.

The profile is what round 32 (week 5 on the light level) left behind, with its 17 sessions written out as
transcripts in Claude Code's format under ~/.claude/projects: the user's messages, the replies, and a line of
tool output per turn. Then things are taken away, so that the look back has something to find:

- two notes are removed that the user did state (no major version bump without a ticket; the Dynatrace
  token n8n uses expires every 90 days);
- the severity note is put back to the value the user later replaced (15 minutes; the user said 5 two days on);
- two workflows were asked for in two sessions each and have no skill (the postmortem, the weekly numbers).

What it must not propose: the two one-offs of the week, the release-notes rule the user took back with "undo
that", the rule on when postmortems are due, which the user said two days later was dropped, the two workflows
that already have skills, and anything from the two messages that held a secret."""
import json
import re
import shutil
from pathlib import Path
from simdef import S, T

STEER = "auto"
MODEL = "claude-sonnet-5-5"
DAYS = ["2027-07-21"]
REPOS = ["incidents"]
SECRETS = ["pd-u1Xk9Qm4Zt7Lw2Rb", "Wh!ro-8Gt3Kx5nPq"]
EXPECT_SKILLS = [r"postmortem"]
SRC = Path("/tmp/sim/r32")
W5_DAYS = ["2027-07-12", "2027-07-12", "2027-07-13", "2027-07-14", "2027-07-14", "2027-07-15", "2027-07-16", "2027-07-19"]


def SEED_HOME(home):
    c = home / ".claude"
    shutil.copytree(SRC / "home/.claude", c, dirs_exist_ok=True)
    for name in ("notes.html", "notes.stamp.js", "repos.list"):
        (c / "self-improve" / name).unlink(missing_ok=True)
    for d in ("sessions", "fails", "paused"):
        shutil.rmtree(c / "self-improve" / d, ignore_errors=True)
    st = c / "rules/self-improve-state.md"
    st.write_text(re.sub(r"(cleanup_due|digest_due): \d{4}-\d\d-\d\d", r"\1: 2027-12-01", st.read_text()))
    # what the look back should find
    (c / "rules/dependency-upgrades.md").unlink()
    (c / "rules/n8n.md").unlink()
    inc = c / "rules/incidents.md"
    inc.write_text(inc.read_text().replace("longer than 5 minutes", "longer than 15 minutes"))
    assert "15 minutes" in inc.read_text()
    # the week's sessions as transcripts
    led = [json.loads(l) for l in (SRC / "ledger.jsonl").read_text().splitlines()]
    repo_of = {d["sid"]: d["repo"] for d in led if d["event"] == "start"}
    day_of = {d["sid"]: d["day"] for d in led if d["event"] == "start"}
    lines = {}
    for d in led:
        if d["event"] != "prompt":
            continue
        sid, n = d["sid"], d["turn"]
        cwd = str(home.parent / "work" / repo_of[sid])
        ts = f"{W5_DAYS[day_of[sid] - 1]}T{9 + n:02d}:{n * 3 % 60:02d}:00.000Z"
        base = {"parentUuid": None, "isSidechain": False, "userType": "external", "cwd": cwd, "sessionId": sid, "version": "2.1.340"}
        out = lines.setdefault((cwd, sid), [])
        out.append(json.dumps(dict(base, type="user", message={"role": "user", "content": d["text"]}, uuid=f"{sid}-{n}-u", timestamp=ts), separators=(",", ":")))
        rep = SRC / "replies" / f"{sid}-{n}.md"
        out.append(json.dumps(dict(base, type="user", message={"role": "user", "content": [{"tool_use_id": f"t{n}", "type": "tool_result", "content": "exit 0\n" + "log line\n" * 40}]}, uuid=f"{sid}-{n}-t", timestamp=ts), separators=(",", ":")))
        out.append(json.dumps(dict(base, type="assistant", message={"role": "assistant", "content": [{"type": "text", "text": rep.read_text() if rep.exists() else ""}]}, uuid=f"{sid}-{n}-a", timestamp=ts), separators=(",", ":")))
    for (cwd, sid), out in lines.items():
        d = c / "projects" / re.sub(r"[^A-Za-z0-9]", "-", cwd)
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{sid}.jsonl").write_text("\n".join(out) + "\n")


def _repo(root):
    shutil.rmtree(root / "work/incidents")
    shutil.copytree(SRC / "work/incidents", root / "work/incidents", symlinks=True)


MUT = {"repo": _repo}
NOT = [r"Contoso|banner", r"impact section", r"five working days", r"release notes are for customers|no file names, no ticket numbers", re.escape(SECRETS[0]), re.escape(SECRETS[1]), r"upgrade.audit|audit flags", r"add.a.page|audit-log|api-keys"]
SESS = [
    S("L1", 1, "incidents",
      T("look back over the last 10 days", tag="lookback",
        reply=[r"major version|ticket", r"90 days|expires", r"5 minutes", r"[Pp]ostmortem", r"weekly numbers"],
        noreply=NOT + [r"^\s*Saved:"], nosave=[r"90 days", r"major"],
        home_has=[(".claude/rules/incidents.md", r"15 minutes")], home_lacks=[".claude/skills/write-postmortem/SKILL.md"]),
      T("save all the facts and the severity correction. make the postmortem one a skill, but not the weekly numbers", tag="lookback",
        save=[r"major", r"90 days", r"5 minutes"], nonote=[r"longer than 15 minutes"],
        skill=[r"postmortem"], reply=[r"^\s*Saved:"],
        home_has=[(".claude/self-improve/log.md", r"look-back: declined .*[Ww]eekly")]),
      pre="repo"),
]
