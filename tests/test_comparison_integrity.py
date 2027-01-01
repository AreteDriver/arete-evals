from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import evalcore

from arete_evals import plugin as plugin  # noqa: F401
from arete_evals.bundles import create_bundle

ROOT = Path(__file__).resolve().parent.parent
SUITE = ROOT / "suites" / "structured-response-integrity.yaml"


class ComparisonIntegrityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        suite = evalcore.load_suite(SUITE)
        cls.baseline = evalcore.run_suite_sync(suite, "baseline", mode="replay")
        cls.candidate = evalcore.run_suite_sync(suite, "candidate", mode="replay")

    def assert_rejected(self, mutate, reason: str) -> None:
        candidate = self.candidate.model_copy(deep=True)
        mutate(candidate)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with (
                patch(
                    "arete_evals.bundles.evalcore.run_suite_sync",
                    side_effect=[self.baseline, candidate],
                ),
                self.assertRaisesRegex(ValueError, reason),
            ):
                create_bundle(suite_path=SUITE, output_root=root, bundle_id="bad")
            self.assertFalse((root / "bad").exists())

    def test_changed_case(self) -> None:
        self.assert_rejected(
            lambda r: r.results[0].case.input.update({"changed": True}),
            "definition changed",
        )

    def test_missing_case(self) -> None:
        self.assert_rejected(lambda r: r.results.pop(), "incomplete case/sample")

    def test_duplicate_candidate_case(self) -> None:
        self.assert_rejected(lambda r: r.results.append(r.results[0]), "duplicate")

    def test_empty_results(self) -> None:
        self.assert_rejected(lambda r: r.results.clear(), "incomplete")

    def test_errored_output(self) -> None:
        self.assert_rejected(
            lambda r: setattr(r.results[0].output, "error", "fixture error"),
            "errored outputs",
        )

    def test_wrong_dataset_hash(self) -> None:
        self.assert_rejected(
            lambda r: setattr(r.scorecard, "dataset_hash", "0" * 64), "provenance"
        )

    def test_missing_required_metric(self) -> None:
        self.assert_rejected(
            lambda r: r.scorecard.metrics.pop("contract_pass"),
            "required metric missing",
        )

    def test_partial_metric_denominator(self) -> None:
        self.assert_rejected(
            lambda r: setattr(r.scorecard.metrics["no_serialized_json_leak"], "n", 1),
            "metric has incomplete coverage",
        )

    def test_nonfinite_required_metric(self) -> None:
        self.assert_rejected(
            lambda r: setattr(
                r.scorecard.metrics["contract_pass"], "value", float("nan")
            ),
            "nonfinite",
        )

    def test_balanced_omission_and_duplicate_score_rejected(self) -> None:
        def mutate(run):
            first, second = run.results[:2]
            score = next(s for s in first.scores if s.metric == "contract_pass")
            first.scores.append(score)
            second.scores = [s for s in second.scores if s.metric != "contract_pass"]

        self.assert_rejected(mutate, "missing, duplicate or invalid case scores")

    def test_scorecard_must_match_case_scores(self) -> None:
        self.assert_rejected(
            lambda r: setattr(r.scorecard.metrics["contract_pass"], "value", 0.9),
            "disagrees with case scores",
        )

    def test_reordered_case_results_preserve_comparability(self) -> None:
        candidate = self.candidate.model_copy(deep=True)
        candidate.results.reverse()
        with tempfile.TemporaryDirectory() as directory:
            with patch(
                "arete_evals.bundles.evalcore.run_suite_sync",
                side_effect=[self.baseline, candidate],
            ):
                bundle = create_bundle(
                    suite_path=SUITE, output_root=Path(directory), bundle_id="ok"
                )
            self.assertTrue((bundle / "comparison.json").is_file())
