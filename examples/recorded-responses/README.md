# Your first recorded-response evaluation

This tiny synthetic example uses the existing structured-response grader, without a live endpoint or provider configuration. Install Evals using the repository README, then run the example in replay mode as shown there.

- `dataset/cases/` holds two questions and their contract expectations.
- `recorded.yaml` holds the baseline and candidate response objects keyed by case ID.
- `suite.yaml` links the cases, records and existing grader.

Expected contract pass rate: baseline 1/2, candidate 2/2. Check the generated report and `manifest.json` verdict. Try replacing the corrected candidate for `ready` with the recorded baseline: the verdict becomes `fail`; `run --require-pass` exits nonzero while preserving the evidence bundle. Without the flag, the ordinary evidence-generation exit status remains successful. This is a deliberately seeded example, not a claim about any model or real shipment.

Copy the directory and adapt the case questions, expectations and response records. Keep case IDs aligned. The example is exclusively for replay; it has no live target.
