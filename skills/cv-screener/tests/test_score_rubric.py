import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import score_rubric as rubric  # noqa: E402


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"


class ArithmeticTests(unittest.TestCase):
    def test_largest_remainder_sums_to_the_bucket(self) -> None:
        points = rubric.allocate_points(60, 7)
        self.assertEqual(points, [9, 9, 9, 9, 8, 8, 8])
        self.assertEqual(sum(points), 60)

    def test_partial_rounds_half_up(self) -> None:
        self.assertEqual(rubric.partial_points(5), 3)
        self.assertEqual(rubric.partial_points(9), 5)
        self.assertEqual(rubric.partial_points(15), 8)
        self.assertEqual(rubric.round_half_up(Decimal("2.5")), 3)

    def test_experience_partial_uses_the_spec_scale(self) -> None:
        spec, scores = rubric.scores_from_files(EXAMPLES / "spec.json", EXAMPLES / "scorecard.csv")
        jordan = next(item for item in scores if item.name == "Jordan Demo")
        experience = next(line for line in jordan.lines if line.requirement_id == "exp")
        self.assertEqual(experience.points, 12)
        self.assertEqual(spec["experience"]["points"]["partial"], 12)


class DemoTests(unittest.TestCase):
    def test_demo_scores_and_quotes(self) -> None:
        spec, scores = rubric.scores_from_files(EXAMPLES / "spec.json", EXAMPLES / "scorecard.csv")
        by_name = {item.name: item for item in scores}
        self.assertEqual(by_name["Alex Demo"].total, 98)
        self.assertTrue(by_name["Alex Demo"].shortlisted)
        self.assertEqual(by_name["Jordan Demo"].total, 36)
        self.assertFalse(by_name["Jordan Demo"].shortlisted)
        self.assertEqual(by_name["Jordan Demo"].blocked, ["m1"])
        self.assertEqual(by_name["Sam Rivera"].total, 47)
        self.assertFalse(by_name["Sam Rivera"].shortlisted)
        report = rubric.render_report(spec, scores)
        saved = (EXAMPLES / "rubric-check.md").read_text(encoding="utf-8")
        self.assertEqual(saved, report)
        shortlist = (EXAMPLES / "shortlist.md").read_text(encoding="utf-8")
        for name, score in (("Alex Demo", 98), ("Jordan Demo", 36), ("Sam Rivera", 47)):
            self.assertIn(f"{name} — {score}/100", shortlist)
        for item in spec["must_haves"] + spec["nice_to_haves"]:
            self.assertIn(item["text"], (EXAMPLES / "job-spec.md").read_text(encoding="utf-8"))

    def test_quote_must_appear_in_the_cv(self) -> None:
        spec = rubric.load_json(EXAMPLES / "spec.json")
        rows = rubric.load_scorecard(EXAMPLES / "scorecard.csv")
        rows[0]["evidence"] = "This sentence is not on the CV."
        with self.assertRaises(rubric.RubricError):
            rubric.score_rows(spec, rows, EXAMPLES)


class RuleTests(unittest.TestCase):
    def test_missing_must_have_blocks_a_high_score(self) -> None:
        spec = {
            "threshold": 0,
            "weights": {"must": 60, "experience": 25, "nice": 15},
            "experience": {
                "id": "exp",
                "text": "Experience",
                "points": {"full": 25, "partial": 12, "missing": 0},
            },
            "must_haves": [{"id": "m1", "text": "Must"}],
            "nice_to_haves": [{"id": "n1", "text": "Nice"}],
        }
        with tempfile.TemporaryDirectory() as directory:
            cv = Path(directory) / "cv.md"
            cv.write_text("Has the nice skill.\n", encoding="utf-8")
            rows = [
                {
                    "candidate_id": "a",
                    "candidate_name": "Alex Demo",
                    "requirement_id": "m1",
                    "result": "missing",
                    "evidence": "",
                    "cv_file": "cv.md",
                },
                {
                    "candidate_id": "a",
                    "candidate_name": "Alex Demo",
                    "requirement_id": "exp",
                    "result": "full",
                    "evidence": "Has the nice skill.",
                    "cv_file": "cv.md",
                },
                {
                    "candidate_id": "a",
                    "candidate_name": "Alex Demo",
                    "requirement_id": "n1",
                    "result": "full",
                    "evidence": "Has the nice skill.",
                    "cv_file": "cv.md",
                },
            ]
            [score] = rubric.score_rows(spec, rows, Path(directory))
        self.assertGreater(score.total, 0)
        self.assertFalse(score.shortlisted)

    def test_protected_requirement_is_not_scored(self) -> None:
        spec = {
            "threshold": 70,
            "weights": {"must": 60, "experience": 25, "nice": 15},
            "experience": {
                "id": "exp",
                "text": "Experience",
                "points": {"full": 25, "partial": 12, "missing": 0},
            },
            "must_haves": [
                {"id": "m1", "text": "Real must"},
                {"id": "m2", "text": "Must be a particular nationality", "protected": True},
            ],
            "nice_to_haves": [{"id": "n1", "text": "Nice"}],
        }
        rows = [
            _card("m1", "full", "Evidence."),
            _card("m2", "full", "Evidence."),
            _card("exp", "full", "Evidence."),
            _card("n1", "missing", ""),
        ]
        with self.assertRaises(rubric.RubricError):
            rubric.score_rows(spec, rows, Path("."))
        rows[1]["result"] = "not_scored"
        rows[1]["evidence"] = ""
        [score] = rubric.score_rows(spec, rows, Path("."))
        self.assertIn("Must be a particular nationality", score.not_scored)
        self.assertTrue(all(line.requirement_id != "m2" for line in score.lines))

    def test_ties_sort_by_name(self) -> None:
        spec = {
            "role": "Tie",
            "threshold": 70,
            "weights": {"must": 60, "experience": 25, "nice": 15},
            "experience": {
                "id": "exp",
                "text": "Experience",
                "points": {"full": 25, "partial": 12, "missing": 0},
            },
            "must_haves": [{"id": "m1", "text": "Must"}],
            "nice_to_haves": [{"id": "n1", "text": "Nice"}],
        }
        rows = []
        for candidate_id, name in (("b", "Sam Demo"), ("a", "Alex Demo")):
            for requirement_id in ("m1", "exp", "n1"):
                rows.append(
                    {
                        "candidate_id": candidate_id,
                        "candidate_name": name,
                        "requirement_id": requirement_id,
                        "result": "full",
                        "evidence": "Noted.",
                        "cv_file": "",
                    }
                )
        scores = rubric.score_rows(spec, rows, Path("."))
        self.assertEqual([item.name for item in scores], ["Alex Demo", "Sam Demo"])
        self.assertEqual(scores[0].total, scores[1].total)


def _card(requirement_id: str, result: str, evidence: str) -> dict[str, str]:
    return {
        "candidate_id": "a",
        "candidate_name": "Alex Demo",
        "requirement_id": requirement_id,
        "result": result,
        "evidence": evidence,
        "cv_file": "",
    }


if __name__ == "__main__":
    unittest.main()
