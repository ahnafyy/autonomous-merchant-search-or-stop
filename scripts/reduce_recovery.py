"""Reduce the sixth retrieval pilot to timing and classification evidence only."""

import hashlib
import json
import sys
from pathlib import Path

from autonomous_shopping_optimizer.identity_audit import split_pilot
from autonomous_shopping_optimizer.variant_evidence import digest

SOURCE = "ec646cdfe5a6280c471a04f88c9681210108803da82abc2c7eba2e1f42b135a2"


def reduce_archive(source: Path, target: Path):
    raw = (source / "summary.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE:
        raise ValueError("unexpected source summary")
    before = split_pilot(source)
    summary = json.loads(raw)
    plan = summary["plan"]
    if plan != json.loads(Path("research/pilots/books-06.json").read_text()):
        raise ValueError("plan mismatch")
    # Ordinals are linkable to the public plan. Keep operational measures only.
    stores = {s: str(i) for i, s in enumerate(plan["domains"], 1)}
    summary["plan"] = {
        "id": plan["id"],
        "domains": list(stores.values()),
        "editions": [{"isbn": e["isbn"]} for e in plan["editions"]],
    }
    summary["source_summary_sha256"] = SOURCE
    for c in summary["calls"]:
        c["domain"] = stores[c["domain"]]
    packets = json.loads((source / "identities.json").read_bytes())
    quotes = json.loads((source / "quotes.json").read_bytes())
    ids, outcomes = [], []
    for i, (packet, quote) in enumerate(zip(packets, quotes, strict=True)):
        identity = {
            "ordinal": i,
            "domain": stores[packet["domain"]],
            "isbn": packet["isbn"],
            "flags": {"binding_agrees": packet["flags"]["binding_agrees"]},
            "facts": {k: packet["facts"][k] for k in ("explicit_new", "explicit_single")},
        }
        token = digest(identity)
        ids.append(dict(identity, packet_id=token))
        outcomes.append(
            {
                "packet_id": token,
                "observed_at": quote["observed_at"],
                "candidate": quote["candidate"],
            }
        )
    target.mkdir(parents=True, exist_ok=False)
    for key, rows in (("identities", ids), ("quotes", outcomes)):
        payload = (json.dumps(rows, indent=2, sort_keys=True) + "\n").encode()
        summary[key + "_sha256"] = hashlib.sha256(payload).hexdigest()
        (target / (key + ".json")).write_bytes(payload)
    (target / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    if before != split_pilot(target):
        raise ValueError("reduced measurements differ")


if __name__ == "__main__":
    reduce_archive(Path(sys.argv[1]), Path(sys.argv[2]))
