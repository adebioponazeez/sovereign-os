import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from foundry_os import load_json, route_llm

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DOSSIER_DIR = ROOT / "dossiers"


def main():
    now = datetime.now(timezone.utc)
    week_tag = now.strftime("%Y-W%W")
    ts = now.strftime("%Y-%m-%d %H:%M UTC")

    radar = load_json(DATA_DIR / "radar_12.json", {})
    events = load_json(DATA_DIR / "live_events.json", {"events": []})
    ledger = load_json(DATA_DIR / "bet_ledger.json", {"bets": []})

    summary_input = {
        "top_events": events.get("events", [])[:12],
        "open_bets": [b for b in ledger.get("bets", []) if isinstance(b, dict) and b.get("status") in ("OPEN", "REVIEW_DUE")][-10:],
        "sample_repos": {k: [r["repo"] for r in v[:3] if isinstance(r, dict)] for k, v in radar.items() if k.startswith("v") and isinstance(v, list)},
    }

    rollup, route = route_llm(
        "T3_FRONTIER",
        "You are a planetary intelligence meta-strategist. Write a dense Weekly Trajectory Rollup (under 280 words): "
        "1. Multi-Asset Macro/Trade Convergence, 2. Top Emerging Substrate across the 13 verticals, 3. Bets Due for Review/Kill, "
        "4. Two New Search Keywords to Watch Next Week.",
        json.dumps(summary_input, indent=2),
    )

    DOSSIER_DIR.mkdir(parents=True, exist_ok=True)
    body = rollup if rollup else "No LLM key responded; weekly state snapshot archived."
    (DOSSIER_DIR / f"weekly-{week_tag}.md").write_text(
        f"# Weekly Sovereign Trajectory Rollup -- {week_tag}\n*Generated {ts} | Route: `{route}`*\n\n{body}\n",
        encoding="utf-8",
    )
    print(f"Weekly rollup saved: dossiers/weekly-{week_tag}.md via {route}")


if __name__ == "__main__":
    main()
