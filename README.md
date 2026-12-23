# arete-evals

<!-- arete:package_version=0.2.0 -->
<!-- arete:engine_version=0.2.0 -->

**Versioned evaluation suites, target adapters, deterministic graders, and the
evidence bundles produced by running them.**

`arete-evals` is a consumer of the independently maintained
[`evalcore`](https://pypi.org/project/evalcore/) engine. It does not implement a
second suite harness. The read-only project audit is independent of suite execution. This repository owns the cases, expected outcomes, adapters,
graders, replay fixtures, run manifests, triage, and public evidence.

**Status · Offline replay available.** In a ten-case baseline, every response passed schema validation and just three passed the full contract. The examples deliberately include bad responses to test the graders. [Compare both sets of recorded results](runs/public/structured-response-integrity-v1-replay/report.md).

## Start here: evaluate recorded results from any project

The structured-response example is the portable starting point. It needs only
the public checkout and the documented Python dependencies, not a Context
Hygiene checkout, private Arete infrastructure, credentials, or a live model.
The example measures whether the grader detects known fixture defects, not
whether a deployed model improved. For your own project, define the expected
response contract and compare independently recorded baseline and candidate
results. Keep the cases, expected outcomes, and evidence under version control.

## Run the replay from a checkout

Use Git and Python 3.11 or newer. The initial installation needs access to the
public package index; the replay itself does not need network or model access.

```bash
git clone https://github.com/AreteDriver/arete-evals.git
cd arete-evals
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .

arete-evals validate suites/structured-response-integrity.yaml
bundle=$(arete-evals run \
  --suite suites/structured-response-integrity.yaml \
  --mode replay \
  --require-pass \
  --out runs/private)
cat "$bundle/report.md"
python -c 'import json,sys; from pathlib import Path; m=json.loads((Path(sys.argv[1])/"manifest.json").read_text()); print(m["verdict"]); assert m["verdict"] == "pass"' "$bundle"
```

`run --require-pass` exits nonzero unless the comparison verdict is `pass`.
The evidence bundle is retained even when the verdict fails. Without this flag,
`run` reports successful evidence generation, not acceptance. Read the report
and manifest in either mode. Each run creates a new bundle; previous evidence
remains unchanged.

The canonical offline replay seeds known regressions into the baseline and
expects the candidate to satisfy every contract:

| Variant | Contract pass rate | JSON-leak gate |
|---|---:|---:|
| Baseline adversarial fixtures | 0.30 | 0.70 |
| Candidate fixtures | 1.00 | 1.00 |

See the review-gated, hashes-only
[public replay report](runs/public/structured-response-integrity-v1-replay/report.md)
and its [manifest](runs/public/structured-response-integrity-v1-replay/manifest.json).

### Bring your own recorded responses

The [two-case starter example](examples/recorded-responses/) uses synthetic
shipment-status responses. It has no live endpoint or provider configuration:

```bash
arete-evals validate examples/recorded-responses/suite.yaml
arete-evals run --suite examples/recorded-responses/suite.yaml --mode replay --require-pass --out runs/private
```

Copy the example directory, edit the two case definitions and their baseline and
candidate response records, and replay again. Keep matching case IDs and use
explicitly synthetic or authorized recorded data. Inspect the printed bundle's
report and verdict; the starter should improve from 1/2 to 2/2 contract passes.
This verifies the recorded response contract, not shipment accuracy or a live
model. A failing candidate should remain visible as a failed verdict.

### Compare coding clients and models

The [cross-client replay example](examples/cross-client-replay/) shows how to
grade manually recorded responses from different clients with a frozen reference
and the same deterministic contract. The bundled variants are synthetic; no
live Claude Code, Codex, Copilot, or provider qualification is implied.

## Project verification (candidate features)

Audience: maintainers and agents needing bounded acceptance evidence. Success:
reproducible checks, explicit unknowns, no claim stronger than its artifacts.
Canonical repository: `AreteDriver/arete-evals`, branch `main`. Owner: AreteDriver.
For version-specific limits, see [baseline](docs/BASELINE.md) and [STATUS](STATUS.md).

```bash
arete-evals project audit .
arete-evals project audit . --format json
```

The deterministic subset returns PASS WITH CONDITIONS when its gates pass;
full certification and human scoring remain UNKNOWN. It does not execute manifest
commands or tests. See [audit contract](docs/PROJECT_AUDIT.md),
[manifest](PROJECT_MANIFEST.yaml), [architecture](ARCHITECTURE.md), and
[agent guide](AGENTS.md). No orchestration, model routing or worker execution.

## Work receipts (candidate features)

Finalize a schema-validated work record, verify its artifact bytes, and render a
human-readable account with `arete-evals receipt finalize`, `verify`, and `render`.
Unknown telemetry stays null. Integrity is separate from work acceptance and human
approval. The fixed acceptance script emits its own receipt. See
[Work Receipts](docs/WORK_RECEIPTS.md) for the contract, commands and trust limits.

Try the [offline post-check evidence example](case-studies/post-check-evidence/)
to see why missing, stale, or unhealthy evidence holds a result.

## What this demonstrates

- Designing versioned cases whose expected outcomes are executable rather
  than descriptive metadata.
- Separating replay from live target invocation through a narrow adapter
  contract.
- Using parsed-object checks for deterministic invariants before introducing
  an LLM judge.
- Testing metric detection power with known-good and known-bad fixtures,
  including whitespace, escaping, ordinary prose, Unicode, missing details,
  and fallback decisions.
- Retaining complete private evidence while publishing only explicitly
  reviewed derivatives.

## Current status and limitations

The v1 suite is installable, validates from a clean checkout, and reproduces
offline. It has not yet produced a new canonical run against a configured
public-project target. The committed replay proves the suite and graders can
detect seeded failures; it does not prove behavior, reliability, or scale in a
deployed system.

The historical BenchGoblins run remains a case study, not canonical v1
evidence. Its retained outputs are truncated and lack the provenance required
by the current run contract. See [Project Status](STATUS.md) and
[Methodology](METHODOLOGY.md).

## Architecture

```text
Versioned cases + expected outcomes
              │
              ▼
      Target adapter contract
        ├── replay fixtures
        └── live public-project target
              │
              ▼
       Structured output object
              │
      ┌───────┴────────┐
      ▼                ▼
Deterministic       PLANNED
graders             calibrated judges
      └───────┬────────┘
              ▼
 Immutable run bundle
 manifest + outputs + scores
              │
              ▼
 comparison, triage, public report
```

## Repository layout

```text
arete_evals/   consumer adapters, deterministic graders, bundle tooling
suites/        executable evalcore suite configurations
datasets/      versioned cases and expected outcomes
fixtures/      offline baseline/candidate replay data
schemas/       treatment and run-manifest contracts
runs/public/   review-gated public derivatives; full private runs are ignored
case-studies/  historical suite definitions and analysis
results/       historical run records retained with explicit limitations
tools/         local triage UI
tests/         deterministic, adapter, integration, and artifact tests
```

## Canonical suite

[`structured-response-integrity@v1`](suites/structured-response-integrity.yaml)
evaluates one failure family: a structured AI response must keep `decision`,
`rationale`, and optional `details` separate instead of serializing raw data
inside prose.

The grader emits:

- `schema_valid`
- `decision_valid`
- `rationale_valid`
- `no_serialized_json_leak`
- `details_valid`
- `contract_pass`

A metric not yet run against public-project output is a hypothesis, not a
guardrail. The historical check for a leaked `recommendations` key passed its
tests but also matched ordinary prose; the public-project run and failure
review exposed that measurement error.

Case-specific requirements such as recommendation counts and decision patterns
come from each versioned case's `expected` object.

The second canonical replay suite,
[`deep-analysis-finding-quality@v2`](suites/context-hygiene-deep-analysis.yaml),
records the historical Context Hygiene case study. The
[published package](https://pypi.org/project/context-hygiene/) is a reference,
not proof of equivalence to every source revision. The frozen replay does not
require the original project's repository. A full live comparison remains
unqualified and is optional to the portable replay workflow. It compares that project's deterministic fast analysis with its
Anthropic-backed deep analysis on eight frozen staleness, contradiction,
deadweight, and compression cases. Four positive cases require exact findings;
four clean and adversarial near-misses penalize over-reporting. The grader emits
per-category and aggregate precision, recall, and F1. Both arms use the same
target revision; the treatment under test is analysis mode, not a code revision.

## Live target contract

The `public_project_http` adapter sends:

```json
{
  "case_id": "stable-case-id",
  "input": {"query": "..."},
  "variant": {"model": "exact-model-id", "treatment": {"...": "..."}}
}
```

The endpoint returns either the structured response directly or
`{"response": {...}}`. Before a live run, commit exact model and prompt
identifiers into the suite variants, then provide the target URL through the
environment:

```bash
export ARETE_EVAL_TARGET_URL=https://public-project.example/eval
export ARETE_EVAL_TARGET_TOKEN=...  # only when the endpoint requires it

arete-evals run \
  --suite suites/structured-response-integrity.yaml \
  --mode http \
  --revision <public-project-commit-sha> \
  --out runs/private
```

Live runs reject missing target revisions and placeholder model identifiers.
Credential values are never written to run records.

### Historical Context Hygiene target (optional)

This separately scoped research reproduction requires the exact source revision
being evaluated. If that revision is unavailable, use the frozen replay and
report the live comparison as not reproduced. Do not substitute a package
release without establishing equivalence. Where the exact revision is available,
point the suite at the separately installed executable:

```bash
export CONTEXT_HYGIENE_EXECUTABLE=/path/to/pinned/bin/ctx-hygiene
export ANTHROPIC_API_KEY=...          # candidate arm only
export CONTEXT_HYGIENE_LICENSE=...    # candidate arm only

arete-evals run \
  --suite suites/context-hygiene-deep-analysis.yaml \
  --mode target \
  --revision <context-hygiene-commit-sha> \
  --out runs/private
```

The adapter writes each case and non-secret provider configuration to an
isolated temporary directory. The frozen candidate configuration allows zero
provider retries and at most 1,024 output tokens per request. Four analyzer
passes × eight cases × three samples bounds the candidate arm at 96 provider
requests and 98,304 output tokens, before input tokens. Use a provider-side
budget limit because the repository does not compute currency cost.

## Evidence and publication

Private bundles are non-overwritable directories containing full baseline and
candidate runs, per-case scores, a comparison, a report, and a manifest with
checksums and treatment fingerprints.

Public export is a separate, human-attributed step. It excludes model output by
default:

```bash
arete-evals publish runs/private/<bundle-id> \
  --reviewed-by <reviewer-id> \
  --out runs/public
```

Use `--include-outputs` only after reviewing every response for public release.

## Historical case study

The original `benchgoblins-ask` run exposed a false-positive metric: a regex
intended to find a leaked JSON key matched the ordinary English word
“recommendations.” The corrected historical check and triage record remain
useful evidence of eval repair, but the stored 500-character prefixes cannot
establish false-negative performance.

- [Historical suite](case-studies/benchgoblins-ask/suite-v0.yaml)
- [Run record](results/benchgoblins-ask-6ea664d3.json)
- [Triage](results/benchgoblins-ask-6ea664d3.triage.md)

## Development

```bash
python scripts/validate_repo.py
python -m unittest discover -s tests -v
ruff format --check arete_evals tests scripts
ruff check arete_evals tests scripts
```

See [ROADMAP.md](ROADMAP.md) for the remaining live-evidence gate and deferred
treatment experiment.
