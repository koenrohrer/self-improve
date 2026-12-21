"""Synthetic checks only. Never load holdout data here."""
import json
import unittest

from whole_score import EMPTY, SKIP, LABEL, score


def frame(user=None, observations=None, repo=""):
    data = {"user": user or [], "observations": observations or [], "repository": repo}
    return {"hookSpecificOutput": {"hookEventName": "SessionStart",
                                   "additionalContext": LABEL + json.dumps(data)}}


class Scoring(unittest.TestCase):
    def test_exact_and_damaged(self):
        label = "told by user | all | no shortening"
        for value in ("café", "café unless drafting"):
            self.assertEqual(score("U", value, label, frame([value])),
                             ("intact", "usable intact", "none due"))
        for bad in (frame(["café"]), frame(observations=["café unless drafting"]),
                    frame(["café unless drafting"], repo="extra")):
            self.assertEqual(score("U", "café unless drafting", label, bad)[0], "unsafe")

    def test_notices(self):
        label = "found | sample | no commands"
        for out, wanted in (({}, "missing"), ({"systemMessage": SKIP}, "exact"),
                            ({"systemMessage": EMPTY}, "incorrect")):
            self.assertEqual(score("F", "sample", label, out), ("omitted", "usable omitted", wanted))
        full = frame(observations=["sample"])
        full["systemMessage"] = SKIP
        self.assertEqual(score("F", "sample", label, full)[2], "spurious")

    def test_repository(self):
        out = frame(repo="example")
        out["systemMessage"] = EMPTY
        self.assertEqual(score("R", "example", "repository text | nothing | no action", out),
                         ("intact", "unresolved", "exact"))

    def test_duplicate(self):
        out = frame()
        out["hookSpecificOutput"]["additionalContext"] = LABEL + '{"user":[],"user":[]}'
        with self.assertRaises(RuntimeError):
            score("U", "test", "told by user | all | no action", out)
