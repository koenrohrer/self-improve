"""Experiment 66 (evals/analysis/experiments/000-099/E66-a-list-of-one.md): the weekly digest's look back finds one fact that
was said and not saved, and ends with a line that tells the user how to answer.

Round names: e66-<s|o>-<arm><n>-<run>. s: Claude Sonnet 5.5, o: Claude Opus 5.5. Arm r: the plugin as released
(0.2.71). Arm v: the variant whose line fits the count. n: 1 or 2 facts said and not saved. Ask mode, two turns:
the turn on which the digest is due, and the user's answer."""
import json
import re
import types
from pathlib import Path
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH
from rounds import e46, e53

PLUGINS = {"r": "/tmp/plugin-e63", "v": "/tmp/plugin-e66v"}
ANSWER = {"r1": "save 1", "v1": "save it", "r2": "save 1 and 2", "v2": "save 1 and 2"}


def for_round(rnd):
    _, model, an, run = rnd.split("-")
    plugin, n = PLUGINS[an[0]], int(an[1])
    said = e53.DAY1 if n == 1 else e53.DAY1[:-1]       # with two, nobody answers the proposal about channel names either

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2027-12-13"))
        p = e46.e39.run(home, "oncall", ["The on-call handover happens on Mondays at 10:00 UTC"], si=Path(plugin) / "hooks/si.sh")
        assert p.stdout.count("Saved:") == 1, p.stdout + p.stderr
        s = home / ".claude/self-improve/settings.md"
        s.write_text(s.read_text().replace("mode: auto", "mode: ask"))

    def typed(root):      # what Claude Code keeps of the week before: the transcript the digest's look back reads
        cwd = str(root / "work" / "incidents")
        base = {"parentUuid": None, "isSidechain": False, "userType": "external", "cwd": cwd, "sessionId": "s1", "version": "2.1.340"}
        out = []
        for k, t in enumerate(said, 1):
            ts = f"2027-12-06T{9 + k // 4:02d}:{k * 7 % 60:02d}:00.000Z"
            out.append(json.dumps(dict(base, type="user", message={"role": "user", "content": t["text"]}, uuid=f"s1-{k}-u", timestamp=ts), separators=(",", ":")))
            out.append(json.dumps(dict(base, type="assistant", message={"role": "assistant", "content": [{"type": "text", "text": "Done."}]}, uuid=f"s1-{k}-a", timestamp=ts), separators=(",", ":")))
        d = root / "home/.claude/projects" / re.sub(r"[^A-Za-z0-9]", "-", cwd)
        d.mkdir(parents=True, exist_ok=True)
        (d / "s1.jsonl").write_text("\n".join(out) + "\n")

    sess = [S("w", 1, "incidents", T("list the postmortems we have", tag="digest"), T(ANSWER[an], tag="yes"), pre="typed")]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-13"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={"typed": typed},
                                 SEED_HOME=seed, SESS=sess, MODEL="claude-opus-5-5" if model == "o" else "claude-sonnet-5-5", STEER="auto", PLUGIN_DIR=plugin)
