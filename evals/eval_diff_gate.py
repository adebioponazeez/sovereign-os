import argparse
import json
import sys
from pathlib import Path


def load_jsonl(path: Path):
    rows, seen = [], set()
    with path.open("r", encoding="utf-8") as fh:
        for i, raw in enumerate(fh, 1):
            line = raw.strip()
            if not line:
                continue
            obj = json.loads(line)
            cid = obj.get("case_id")
            if cid:
                if cid in seen:
                    raise ValueError(f"Duplicate case_id '{cid}' at {path}:{i}")
                seen.add(cid)
            rows.append(obj)
    return rows


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--golden", type=Path, required=True)
    p.add_argument("--baseline", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    p.add_argument("--max-compute-ratio", type=float, default=0.15)
    args = p.parse_args()
    cases = load_jsonl(args.golden)
    base = {r["case_id"]: r for r in load_jsonl(args.baseline)}
    cand = {r["case_id"]: r for r in load_jsonl(args.candidate)}
    blockers = []
    for c in cases:
        cid = c["case_id"]
        b, n = base.get(cid, {}), cand.get(cid, {})
        if b.get("deterministic_acceptance_passed") and not n.get("deterministic_acceptance_passed"):
            blockers.append(f"{cid}:PASS_TO_FAIL")
        price = float(n.get("deliverable_price_usd", 0))
        cost = float(n.get("cost_usd", 0))
        if price > 0 and (cost / price) > args.max_compute_ratio:
            blockers.append(f"{cid}:COMPUTE_RATIO_BREACH")
    print(json.dumps({"gate_decision": "PASS" if not blockers else "BLOCK_MERGE", "blockers": blockers}, indent=2))
    return 0 if not blockers else 1


if __name__ == "__main__":
    sys.exit(main())
