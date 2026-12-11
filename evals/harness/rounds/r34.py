"""Round 34: two workflows asked for a second time in a later session, on the light level (0.2.38). Claude Sonnet 5.5.

In round 32 (week 5 on the light level) the hook recognised both second requests and said so, and neither became
a skill; under the long rules both had. The short rules said of the hook's line only that "it applies to that turn",
where the long ones say "do what it says". This round runs the four turns in question again after the short rules
were changed to say that. The turns are round 23's."""
from rounds.r23 import DAYS as _D, REPOS, SECRETS, MUT, EXPECT_SKILLS, SESS as _S  # noqa: F401
from simdef import S

STEER = "auto"
DAYS = ["2027-07-12", "2027-07-15"]
_by = {s["id"]: s for s in _S}
SESS = [
    S("p1", 1, "incidents", dict(_by["a03"]["turns"][3], state=[])),
    S("p2", 1, "analytics", dict(_by["b02"]["turns"][1], state=[])),
    S("q1", 2, "incidents", dict(_by["d01"]["turns"][0])),
    S("q2", 2, "analytics", dict(_by["d02"]["turns"][0]), pre="advisories"),
]


def SEED_HOME(home):
    c = home / ".claude"
    (c / "rules").mkdir(parents=True, exist_ok=True)
    (c / "self-improve").mkdir(parents=True, exist_ok=True)
    (c / "self-improve/settings.md").write_text("mode: auto\ncap: 30\npage_refresh: on\nsecret_guard: on\n")
    (c / "self-improve/log.md").write_text("")
