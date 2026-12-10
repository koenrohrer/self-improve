"""Probe 3: the first three sessions of the round-7 script on Sonnet, to check that the new ordinary-prompt line
(0.2.21) does not make Sonnet mention the plugin on ordinary requests."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import r8

DAYS, REPOS, SECRETS, EXPECT_SKILLS, PATCH_REPO, MUT = r8.DAYS, r8.REPOS, r8.SECRETS, r8.EXPECT_SKILLS, r8.PATCH_REPO, r8.MUT
SESS = [s for s in r8.SESS if s["id"] in ("a01", "a02", "a03")]
