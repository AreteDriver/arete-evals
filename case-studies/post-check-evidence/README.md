# A post-check the proposer cannot skip

A proposal and proof are different things. This offline example shows the narrow
contract an independent runner can enforce: only accept fresh, healthy results
for every required check on the exact artifact it received. The artifact and
checker are synthetic.
There are no model calls, credentials, package dependencies, or network requests.

From the repository root, with Python 3.11 or newer:

```sh
python -B case-studies/post-check-evidence/verify.py
python -B -m unittest discover -s case-studies/post-check-evidence -v
```

The exact post-check accepts. An omitted check, evidence from another run,
evidence for different bytes, and a matching but unhealthy check all hold.
The unhealthy case injects a failing outcome to exercise that decision branch.

The final two lines run the same fixed local Python proposer in two fresh runs.
Both processes return the same bytes and exit zero. The second example omits
one runner check on purpose:

```text
all required checks: exit 0 -> accept
one required check missing: exit 0 -> hold: missing required post-check
```

The runner supplies the required names (`valid-json` and `expected-state`).
An empty bundle, duplicate entry, unknown name, or failed check cannot stand
in for complete evidence. The numbers describe the toy proposal processes,
not the exit status of a CLI approval gate.

The runner creates a fresh run ID, computes hashes itself, and calls the checker
itself. A receipt is **not** authentic just because it has a digest or a run ID:
the code assumes it came from the trusted checker. Do not accept receipts from
a proposer as authoritative. This example does not orchestrate work, sandbox
agents, or approve deployment. It is an educational complement to the
repository's [work receipt contract](../../docs/WORK_RECEIPTS.md).
