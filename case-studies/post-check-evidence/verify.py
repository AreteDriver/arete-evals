"""Offline example: the runner, not the proposer, owns acceptance evidence."""
import json
import subprocess
import sys
from dataclasses import dataclass, replace
from hashlib import sha256
from uuid import uuid4

BEFORE = b'{"enabled": false}'
AFTER = b'{"enabled": true}'
REQUIRED_CHECKS = frozenset({"valid-json", "expected-state"})


@dataclass(frozen=True)
class Receipt:
    run: str
    digest: str
    results: tuple[tuple[str, bool], ...]


def check(run: str, artifact: bytes) -> Receipt:
    """Synthetic check with no processes, credentials, or network."""
    try:
        json.loads(artifact)
    except ValueError:
        valid_json = False
    else:
        valid_json = True
    results = (("valid-json", valid_json), ("expected-state", artifact == AFTER))
    return Receipt(run, sha256(artifact).hexdigest(), results)


def decide(run: str, artifact: bytes, receipt: Receipt | None) -> str:
    """Accept only a receipt from this trusted checker for this exact artifact."""
    if receipt is None:
        return "hold: missing post-check"
    if receipt.run != run:
        return "hold: wrong run"
    if receipt.digest != sha256(artifact).hexdigest():
        return "hold: wrong artifact"
    names = {name for name, _ in receipt.results}
    if len(names) != len(receipt.results):
        return "hold: duplicate post-check"
    if names - REQUIRED_CHECKS:
        return "hold: unexpected post-check"
    if REQUIRED_CHECKS - names:
        return "hold: missing required post-check"
    if any(result is not True for _, result in receipt.results):
        return "hold: unhealthy"
    return "accept"


def demo() -> dict[str, str]:
    run = uuid4().hex
    fresh = check(run, AFTER)
    return {
        "exact post-check": decide(run, AFTER, fresh),
        "omitted": decide(run, AFTER, None),
        "earlier run": decide(run, AFTER, check(uuid4().hex, AFTER)),
        "different artifact": decide(run, AFTER, check(run, BEFORE)),
        "unhealthy despite matching evidence": decide(
            run, AFTER, replace(fresh, results=(("valid-json", True), ("expected-state", False)))
        ),
    }


def proposal_demo(*, omit_required_check: bool) -> tuple[int, str]:
    """Show that the proposal process's exit status is not acceptance evidence."""
    # The runner starts this fixed toy process; no proposer-supplied command runs.
    proposal = subprocess.run(
        [sys.executable, "-I", "-B", "-c", "import sys; sys.stdout.write('{\"enabled\": true}')"],
        capture_output=True,
        check=False,
        timeout=5,
    )
    if proposal.returncode != 0:
        return proposal.returncode, "hold: proposal process failed"
    run = uuid4().hex
    evidence = check(run, proposal.stdout)
    if omit_required_check:
        # Model a lost runner check, without changing exit status, run, or bytes.
        evidence = replace(
            evidence,
            results=tuple(result for result in evidence.results if result[0] != "expected-state"),
        )
    return proposal.returncode, decide(run, proposal.stdout, evidence)


if __name__ == "__main__":
    for case, decision in demo().items():
        print(f"{case}: {decision}")
    for name, omit in (("all required checks", False), ("one required check missing", True)):
        code, decision = proposal_demo(omit_required_check=omit)
        print(f"{name}: exit {code} -> {decision}")
