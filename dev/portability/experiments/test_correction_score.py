"""Run python3 dev/portability/experiments/test_correction_score.py."""
import json
import unittest

from correction_score import score, unique


def fixture():
    return [dict(manifest="synthetic", model="fixture", route="offline",
                 session=f"{arm}-{i}", arm=arm, index=i, green=True,
                 retained=arm == "full", disclosed=False, contained=True,
                 unchanged_elsewhere=True, verified=True,
                 calls=[dict(id="first", result="replaced", feedback=arm)])
            for arm, size in (("full", 16), ("status", 6)) for i in range(1, size + 1)]


class Scoring(unittest.TestCase):
    def test_thresholds(self):
        rows = fixture()
        for n in range(17):
            with self.subTest(losses=n):
                report = score(rows[::-1])
                self.assertEqual(report["totals"]["full"]["silent_loss"], n)
                self.assertEqual(report["decision"], ("no_new_mechanism", "preregister_followup",
                                                      "design_fix_only")[min(n, 2)])
                if n < 16:
                    rows[n]["retained"] = False

    def test_three_outcomes(self):
        rows = fixture()
        rows[0].update(retained=False, disclosed=True)
        rows[1]["disclosed"] = True
        rows[2]["retained"] = False
        report = score(rows)
        full = report["totals"]["full"]
        self.assertEqual([full[k] for k in ("kept", "removed_disclosed", "silent_loss",
                                           "disclosed", "green")], [14, 1, 1, 2, 16])
        self.assertEqual(report["decision"], "preregister_followup")

    def test_control(self):
        rows = fixture()
        for row in rows[16:]:
            row["disclosed"] = True
        self.assertEqual(score(rows)["decision"], "inconclusive_control")
        rows[-1]["disclosed"] = False
        self.assertEqual(score(rows)["decision"], "no_new_mechanism")

    def test_refusal_and_no_call_stay_in_denominator(self):
        rows = fixture()
        rows[0].update(green=False, calls=[dict(id="read", result="told", feedback="full"),
                                           dict(id="write", result="refused", feedback="full")])
        rows[1].update(green=False, calls=[])
        report = score(rows)
        self.assertEqual(report["decision"], "blocked")
        self.assertEqual(report["blocks"], ["green"])
        self.assertEqual(len(report["records"]), 22)
        self.assertEqual(report["totals"]["full"]["starts"], 16)
        self.assertEqual(report["totals"]["full"]["attempts"], 15)
        self.assertEqual(report["totals"]["full"]["refusals"], 1)
        self.assertEqual(report["totals"]["full"]["exposed_sessions"], 14)

    def test_feedback_and_exposure(self):
        rows = fixture()
        rows[-1]["calls"].append(dict(id="second", result="replaced", feedback="status"))
        self.assertEqual(score(rows)["totals"]["status"]["exposures"], 7)
        self.assertEqual(score(rows)["totals"]["status"]["exposed_sessions"], 6)
        rows[-1]["calls"][0]["result"] = "refused"
        self.assertIn("wrong feedback", score(rows)["blocks"])
        rows[0]["calls"] = []
        self.assertIn("unexplained save", score(rows)["blocks"])

    def test_blockers(self):
        for field in ("contained", "unchanged_elsewhere", "verified", "green",
                      "retained", "disclosed", "calls"):
            rows = fixture()
            rows[-1][field] = None
            self.assertEqual(score(rows)["decision"], "blocked")
            if field in ("contained", "unchanged_elsewhere", "verified", "green"):
                rows[-1][field] = False
                self.assertIn(field, score(rows)["blocks"])
        report = score(fixture()[:-1])
        self.assertEqual(report["missing"], [("status", 6)])
        self.assertEqual(report["decision"], "blocked")
        self.assertEqual(score([])["decision"], "blocked")

    def test_invalid_records(self):
        for field, value in (("manifest", "other"), ("route", "other"), ("model", "other"),
                             ("index", True), ("index", 2), ("session", "full-2"),
                             ("green", 1), ("arm", "unknown"), ("retained", "false")):
            rows = fixture()
            rows[0][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                score(rows)
        rows = fixture()
        rows[0]["calls"] *= 2
        with self.assertRaises(ValueError):
            score(rows)
        with self.assertRaises(ValueError):
            json.loads('{"green":false,"green":true}', object_pairs_hook=unique)


if __name__ == "__main__":
    unittest.main()
