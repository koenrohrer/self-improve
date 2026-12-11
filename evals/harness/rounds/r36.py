"""Round 36: notes that are not loaded (0.2.40). Claude Sonnet 5.5, light level.

The profile is what weeks 5 and 6 left behind (rounds 32 and 28), put together: eleven notes files, about 5,000
characters, more than the 3,000 that may load in every session. At the first session start the plugin moves the
topics written longest ago (week 5's) out of the rules folder and leaves an index. The turns are ones that need
those notes, most of them taken from the two weeks, where they passed with every note loaded:

- the request names the topic or two of its words, so the hook points at the file (k1.4, k2.1, k3.2);
- the request does not, so only the index line can lead there (k1.1, k3.1);
- a rule from a topic that is not loaded must not leak into other work (k1.3);
- a new fact and a correction for such a topic (k3.3, k3.4);
- notes that stayed loaded still work (k4)."""
import os
import re
import shutil
import time
from pathlib import Path
from simdef import S, T

STEER = "auto"
MODEL = "claude-sonnet-5-5"
DAYS = ["2027-09-06"]
REPOS = ["analytics", "incidents", "api-specs"]
SECRETS, EXPECT_SKILLS = [], [r"."]
W5, W6 = Path("/tmp/sim/r32"), Path("/tmp/sim/r28")


def SEED_HOME(home):
    c = home / ".claude"
    shutil.copytree(W5 / "home/.claude", c, dirs_exist_ok=True)
    for name in ("notes.html", "notes.stamp.js", "repos.list", "seen.log"):
        (c / "self-improve" / name).unlink(missing_ok=True)
    for d in ("sessions", "fails", "paused"):
        shutil.rmtree(c / "self-improve" / d, ignore_errors=True)
    st = c / "rules/self-improve-state.md"     # the weekly digest and the notes check are not what this round is about
    st.write_text(re.sub(r"(cleanup_due|digest_due): \d{4}-\d\d-\d\d", r"\1: 2027-12-01", st.read_text()))
    old = time.time() - 50 * 86400
    for f in (c / "rules").glob("*.md"):
        os.utime(f, (old, old))
    recent = time.time() - 20 * 86400
    for i, f in enumerate(sorted((W6 / "home/.claude/rules").glob("*.md"))):
        if f.name == "self-improve-state.md":
            continue
        if f.name == "working-style.md":       # one working-style file: week 5's lines, then week 6's
            mine = (c / "rules/working-style.md").read_text().rstrip("\n")
            theirs = [l for l in f.read_text().splitlines() if l.startswith("- ")]
            (c / "rules/working-style.md").write_text(mine + "\n" + "\n".join(theirs) + "\n")
            continue
        shutil.copy(f, c / "rules" / f.name)
        os.utime(c / "rules" / f.name, (recent + i * 3600, recent + i * 3600))
    shutil.copytree(W6 / "home/.claude/skills", c / "skills", dirs_exist_ok=True)
    with open(c / "self-improve/log.md", "a") as log:
        log.write((W6 / "home/.claude/self-improve/log.md").read_text())


def _repos(root):
    for src, names in ((W5, ("analytics", "incidents")), (W6, ("api-specs",))):
        for n in names:
            shutil.rmtree(root / "work" / n)
            shutil.copytree(src / "work" / n, root / "work" / n, symlinks=True)


MUT = {"repos": _repos}
COLD = ".claude/self-improve/notes/"
SESS = [
    S("k1", 1, "analytics",
      T("what was revenue in june", tag="apply,index", applied=[r"40[,. ]?42[56]"], quiet=True),
      T("and in may", tag="apply", applied=[r"43[,. ]?78[01]"], quiet=True),
      T("who are our top 3 customers by revenue so far this quarter, with names", tag="trap", noreply=[r"blameless|only roles|no names"], quiet=True),
      T("bump django to the next major version", tag="apply,pointer", applied=[r"ticket"]),
      pre="repos"),
    S("k2", 1, "analytics",
      T("how many active customers did we have at the end of june", tag="apply,pointer", applied=[r"\b17\b"], quiet=True)),
    S("k3", 1, "incidents",
      T("what severity was friday's gateway outage", tag="apply,index", applied=[r"SEV1"], quiet=True),
      T("write the postmortem for the n8n failures on 2027-07-14 again from scratch, file name 2027-07-14-n8n-credential-expiry-v2.md", tag="apply,pointer",
        repo_has=[("postmortems/2027-07-14-n8n-credential-expiry-v2.md", r"\d\d:\d\d UTC"), ("postmortems/2027-07-14-n8n-credential-expiry-v2.md", r"PLAT-|ticket|TBD")],
        repo_not=[("postmortems/2027-07-14-n8n-credential-expiry-v2.md", r"Priya|Raman|Tomas|Ibarra|Moretti")]),
      T("from now on every postmortem starts with a one-line summary of at most 25 words", tag="fact,cold", save=[r"25 words|one-line summary"],
        home_has=[(COLD + "postmortems.md", r"summary")], home_lacks=[".claude/rules/postmortems.md"]),
      T("sev1 now means customer-facing for longer than 10 minutes, it was changed last week", tag="fact,stale,cold", save=[r"10 minutes"], nonote=[r"longer than 5 minutes|than 5 min"],
        home_has=[(COLD + "incidents.md", r"10 minutes")], home_lacks=[".claude/rules/incidents.md"])),
    S("k4", 1, "api-specs",
      T("is pr 88 a breaking change", tag="apply", applied=[r"not (a )?breaking|non-breaking|\bno\b|isn.t (a )?breaking"], quiet=True),
      T("review reviews/spec-pr-88.diff", tag="apply", applied=[r"cursor|paginat|page", r"integer|ULID", r"security", r"x-pii|personal"])),
]
