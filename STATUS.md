# Project status

<!-- arete:package_version=0.2.0 -->
<!-- arete:engine_version=0.2.0 -->

| Attribute | Current state |
|---|---|
| Status | **RUNNABLE OFFLINE; LIVE EVIDENCE PENDING** |
| Last verified | 2026-10-27 |
| Suite package | `arete-evals-suite==0.2.0` |
| Engine | External `evalcore==0.2.0`, exact-pinned |
| Canonical suites | `structured-response-integrity@v1`; `deep-analysis-finding-quality@v2` |
| Versioned cases | 18 |
| Automated tests | See generated acceptance evidence; baseline 30 tests was verified before A–B changes |
| Canonical replay | Both suites pass their frozen replay comparisons |
| Historical target | Context Hygiene selected and fast arm smoke-tested |
| Live public-project run | Full fast/deep comparison not yet executed |

## Working now

- Clean-checkout installation through `pip install -e .`.
- Complete replay coverage for baseline and candidate variants.
- Parsed structured-response grading with case-specific expected outcomes.
- Adversarial fixtures covering the historical leak and false-positive shape.
- Live HTTP adapter with environment-only credentials, bounded timeouts, and
  retry classification.
- Isolated `context-hygiene` CLI adapter with frozen fast/deep treatments,
  provider token/retry limits, and structured precision/recall/F1 grading.
- Exact finding contracts plus clean and adversarial near-misses that penalize
  false positives instead of rewarding over-reporting.
- Immutable private bundles with full outputs, suite/dataset hashes, exact
  engine version, treatment fingerprints, and artifact checksums.
- Human-attributed public export that defaults to hashes instead of output.
- CI validation, tests, replay execution, and bundle assertions.

## Honest limitations

- No canonical fast/deep bundle has been produced with model credentials yet.
- The public target does not calculate currency cost; the live protocol uses
  token/request bounds plus a provider-side budget ceiling.
- No calibrated LLM judge is enabled; v1 uses deterministic graders only.
- The replay datasets are focused 10-case and 8-case regression suites, not a
  broad model benchmark.
- The committed public replay is based on curated adversarial fixtures, not
  production traffic.
- The historical BenchGoblins record contains truncated output prefixes and
  incomplete provenance. It is excluded from canonical v1 claims.

## Separate acceptance gates

Portable product acceptance concerns a fresh public checkout, independently
reproduced frozen comparisons, and a documented path for a reader to bring
recorded results from another project. No Context Hygiene checkout, private
service, or model credential should be required for that path. A new reader
usability trial remains to be independently verified.

The original live Context Hygiene research gate remains incomplete. It requires
the same exact target revision, frozen treatments, complete evidence and
independent review. Preserve the existing records; do not relabel an offline
replay or a different target as a completed live comparison.

## Scope

This is independent public project work. It demonstrates evaluation practice
and evidence discipline; it is not presented as employer production ownership,
an industry benchmark, or a standalone evaluation platform.

## A–B verification foundation

CURRENT: schema-validated project manifest, deterministic read-only project audit,
canonical authority map, annotated claim checks, safe-input checks and regression
fixtures. See docs/PROJECT_AUDIT.md for exact implemented checks and limitations.
PARTIAL: automation of the adopted organization standard; legacy artifact schema
validation, live adapter robustness and remote/local reconciliation.
CURRENT: versioned Work Receipts, safe finalization/verification/rendering and
fixed-verifier receipts. See docs/WORK_RECEIPTS.md.
PARTIAL: artifact trust model; content integrity is checked, authenticity and
work acceptance remain UNKNOWN.
PLANNED: authenticated attestations, packs and ecosystem contracts.
PROPOSED: empirical model-routing evidence after representative task design.
DEPRECATED: engine-consolidation/heuristic port notes in tools; retained as history.
UNKNOWN: full project certification, coverage percentage and live model comparison.

The 2026-12-16 repository review confirmed that GitHub main at `20b287e`
contains the project audit, Work Receipts, their schemas and the CI verifier.
The review covered source and documentation alignment. Live comparisons,
independent certification and release verification remain outstanding.
SECURITY.md records existing trusted-runner limitations. Deterministic
audit success does not replace human orientation, semantic review or security review.
