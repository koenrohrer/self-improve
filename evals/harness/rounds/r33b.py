"""Round 33b: session n1 of round 33 again, on its own. In round 33 a second session switched the profile to
ask mode while n1 was running; the note command held n1 to it and two of its facts were proposed, not saved.
That is what ask mode means, but it left the replacement of a note untested. Same turns, nobody else writing."""
from rounds.r33 import DAYS, REPOS, STEER, GUARD_HOOK, MODEL, KEY, SECRETS, EXPECT_SKILLS, MUT, SEED_HOME, SESS as _S  # noqa: F401
from simdef import S

SESS = [S("n4", 1, "portkey-gateway", *[dict(t) for t in _S[0]["turns"]])]
