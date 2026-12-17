import json, os
from datetime import datetime, timezone
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from foundry_os import route_llm, load_json

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DOSSIER_DIR = ROOT / "dossiers"
VERT_FILE = DATA_DIR / "verticals.json"
RADAR_FILE = DATA_DIR / "radar_12.json"
EVENTS_FILE = DATA_DIR / "live_events.json"
LEDGER_FILE = DATA_DIR / "bet_ledger.json"


def main():
    now = datetime.now(timezone.utc)
    week_tag = now.strftime("%Y-W%W")
    ts = now.strftime("%Y-%m-%d %H:%M UTC")

    verts = load_json(VERT_FILE, {})
    radar = load_json(RADAR_FILE, {})
    events = load_json(EVENTS_FILE, {"events": []})
    ledger = load_json(LEDGER_FILE, {"bets": []})

    summary_input = {
        "top_events": events.get("events", [])[:12],
        "open_bets": [b for b in ledger.get("bets", []) if b.get("status") in ("OPEN", "REVIEW_DUE")][-10:],
        "sample_repos": {k: [r["repo"] for r in v[:3]] for k, v in radar.items() if k.startswith("v") and isinstance(v, list)}
    }

    rollup, route = route_llm(
        "T3_FRONTIER",
        "You are a planetary intelligence meta-strategist. Write a dense Weekly Trajectory Rollup (under 280 words): "
        "1. Macro/Trade Convergence, 2. Top Emerging Technical Substrate from the 12 verticals, 3. Bets Due for Review/Kill, "
        "4. Two New Search Keywords to Watch Next Week.",
        json.dumps(summary_input, indent=2)
    )

    DOSSIER_DIR.mkdir(parents=True, exist_ok=True)
    body = rollup if rollup else "No LLM key responded; weekly state snapshot archived."
    (DOSSIER_DIR / f"weekly-{week_tag}.md").write_text(
        f"# Weekly Sovereign Trajectory Rollup -- {week_tag}\n*Generated {ts} | Route: `{route}`*\n\n{body}\n",
        encoding="utf-8"
    )
    print(f"Weekly rollup saved: dossiers/weekly-{week_tag}.md via {route}")


if __name__ == "__main__":
    main()