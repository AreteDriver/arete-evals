"""Offline example: the runner, not the proposer, owns acceptance evidence."""
from dataclasses import dataclass, replace
from hashlib import sha256
from uuid import uuid4

BEFORE = b'{"enabled": false}'
AFTER = b'{"enabled": true}'


@dataclass(frozen=True)
class Receipt:
    run: str
    digest: str
    result: str


def check(run: str, artifact: bytes) -> Receipt:
    """Synthetic check with no processes, credentials, or network."""
    return Receipt(run, sha256(artifact).hexdigest(), "healthy" if artifact == AFTER else "unhealthy")


def decide(run: str, artifact: bytes, receipt: Receipt | None) -> str:
    """Accept only a receipt from this trusted checker for this exact artifact."""
    if receipt is None:
        return "hold: missing post-check"
    if receipt.run != run:
        return "hold: wrong run"
    if receipt.digest != sha256(artifact).hexdigest():
        return "hold: wrong artifact"
    if receipt.result != "healthy":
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
        "unhealthy despite matching evidence": decide(run, AFTER, replace(fresh, result="unhealthy")),
    }


if __name__ == "__main__":
    for case, decision in demo().items():
        print(f"{case}: {decision}")
