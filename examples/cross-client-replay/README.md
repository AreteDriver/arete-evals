# Compare recorded results across clients

Evals is independent of the model and the application that produced an answer.
The engine compares two named variants at a time; one frozen reference can be
reused across many comparisons. This is a **synthetic offline demonstration**,
not a benchmark of Claude Code, Codex, GitHub Copilot, or any model.

## Try the same grader with three recorded variants

Install the public checkout as described in the root README. From its root:

```bash
arete-evals validate examples/cross-client-replay/suite.yaml
arete-evals run --suite examples/cross-client-replay/suite.yaml --mode replay --baseline reference --candidate synthetic_a --require-pass --out runs/private
arete-evals run --suite examples/cross-client-replay/suite.yaml --mode replay --baseline reference --candidate synthetic_b --require-pass --out runs/private
arete-evals run --suite examples/cross-client-replay/suite.yaml --mode replay --baseline reference --candidate synthetic_c --require-pass --out runs/private
```

Inspect each printed bundle's report, score rows and manifest. A should pass both
cases. B has a well-formed but incorrect decision on one case, while C returns
prose instead of JSON on one case. B and C should fail with exit status 1; both
retain evidence. This demonstrates deterministic detection of two distinct
failure types, not which model is better.

## Bring real recorded outputs without a provider adapter

1. Copy this directory to a private workspace. Freeze the case queries,
   expected results, rubric, reference, prompt version and dataset version.
2. In each chosen client (Claude Code, Codex, Copilot, or another assistant), use
   the exact `input.query` text from each case in a fresh session. This small
   example needs no code execution, web searches, file access, or tools.
3. Preserve the exact assistant answer as text in each case's `response`
   field, without repairing formatting, filling gaps, or paraphrasing.
   Never copy credentials, private prompts, or unrelated conversation history.
4. Name each captured variant in `suite.yaml` and `recorded.yaml`. Keep all
   case IDs and variant names consistent. Remove synthetic variants from the
   actual comparison. Keep the fixed reference as a reference, not a model.
5. Record provenance in each variant's treatment config (see below) and set
   the model identifier to the exact displayed model, or `unknown` if hidden.
   Use the identical prompt version across actual client variants.
6. Run each named variant against the same reference using the documented
   `--baseline` and `--candidate` flags. Compare contract pass rates with
   identical cases. Do not pool results across different prompts or versions.

Example metadata (illustrative, not a tested client):

```yaml
model: unknown
prompt_version: common-parcel-v1
treatment:
  id: example-client-capture
  version: '1'
  kind: baseline
  config:
    provenance: manual_capture
    client: example-client
    client_version: unknown
    capture_utc: null
    tool_access: none
    session_context: fresh
```

Use the actual client version, exact model identifier if visible, timestamp,
session settings, and whether tools were available; record unknowns honestly.
Provider and client are distinct: a comparison of two clients may change model,
system instructions, and runtime together.

The replay measures only the declared response contract and expected decision.
Rationale accuracy needs human review; the length check alone does not prove it.
One sample per case is a smoke test, not a statistically reliable ranking.
Log original elapsed time and human review effort separately when observed;
replay duration is not live inference time. Do not invent or infer token usage,
cost, or reliability. Keep original recordings private and review any export.

**Qualification:** offline synthetic reference/variants only. Claude Code,
Codex, Copilot, local models and other named clients have not been independently
qualified by this example. Add a verified real capture before claiming support.
