"""Fail closed before comparing incomplete or different evaluation runs."""

from __future__ import annotations

import math
import statistics
from typing import Any

from evalcore import models

from arete_evals.validation import canonical_sha256


class ComparisonIntegrityError(ValueError):
    """The measurement cannot support an evaluation verdict."""


def _case_identity(case: models.Case) -> str:
    return canonical_sha256(case.model_dump(mode="json"))


def validate_comparison_inputs(
    baseline: models.RunResult,
    candidate: models.RunResult,
    *,
    cases: list[models.Case],
    suite_hash: str,
    dataset_hash: str,
    n_samples: int,
    variants: tuple[str, str],
    thresholds: dict[str, Any],
) -> None:
    """Verify actual case/sample coverage and content against the frozen input.

    Comparison policy and aggregation stay in the upstream engine. An invalid
    measurement is not a regression, improvement, or releasable verdict.
    """
    identities = {case.id: _case_identity(case) for case in cases}
    if (
        not identities
        or len(identities) != len(cases)
        or n_samples < 1
        or any(not case_id.strip() for case_id in identities)
    ):
        raise ComparisonIntegrityError(
            "Comparison requires unique nonempty frozen cases and samples"
        )
    required = {rule["metric"] for rule in thresholds.get("guardrails", [])}
    if thresholds.get("win_metric"):
        required.add(thresholds["win_metric"])
    expected = {
        (case_id, sample) for case_id in identities for sample in range(n_samples)
    }
    for run, variant in zip((baseline, candidate), variants, strict=True):
        card = run.scorecard
        if (
            card.suite_hash != suite_hash
            or card.dataset_hash != dataset_hash
            or card.variant.name != variant
            or card.n_cases != len(cases)
            or card.n_samples != n_samples
        ):
            raise ComparisonIntegrityError(
                "Comparison run provenance or declared coverage mismatch"
            )
        seen: set[tuple[str, int]] = set()
        for result in run.results:
            key = (result.case.id, result.sample_idx)
            if key not in expected or key in seen or result.variant_name != variant:
                raise ComparisonIntegrityError(
                    "Comparison has duplicate or unexpected case/sample"
                )
            seen.add(key)
            if _case_identity(result.case) != identities[result.case.id]:
                raise ComparisonIntegrityError("Comparison case definition changed")
            if result.output.error is not None:
                raise ComparisonIntegrityError(
                    "Comparison contains errored outputs; rerun required"
                )
        if seen != expected:
            raise ComparisonIntegrityError(
                "Comparison has incomplete case/sample coverage"
            )
        for name in required:
            metric = card.metrics.get(name)
            if (
                metric is None
                or metric.value is None
                or not math.isfinite(metric.value)
            ):
                raise ComparisonIntegrityError(
                    "Comparison required metric missing or nonfinite"
                )
            if metric.kind == "mean":
                if metric.n != len(expected):
                    raise ComparisonIntegrityError(
                        "Comparison required metric has incomplete coverage"
                    )
                values = []
                for result in run.results:
                    scores = [
                        score.value for score in result.scores if score.metric == name
                    ]
                    if (
                        len(scores) != 1
                        or scores[0] is None
                        or not math.isfinite(scores[0])
                    ):
                        raise ComparisonIntegrityError(
                            "Comparison required metric has missing, duplicate "
                            "or invalid case scores"
                        )
                    values.append(scores[0])
                if not math.isclose(
                    statistics.fmean(values), metric.value, rel_tol=1e-9, abs_tol=1e-12
                ):
                    raise ComparisonIntegrityError(
                        "Comparison required metric disagrees with case scores"
                    )
