import json, os, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
STATE_FILE = DATA_DIR / "pulse_state.json"
EVENTS_FILE = DATA_DIR / "live_events.json"
DATA_DIR.mkdir(parents=True, exist_ok=True)


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "SovereignEventPulse/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8", errors="ignore"))


def main():
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    state = json.loads(STATE_FILE.read_text(encoding="utf-8")) if STATE_FILE.exists() else {"fx": {}, "pm": {}, "rules": [], "markets": {}}
    existing = json.loads(EVENTS_FILE.read_text(encoding="utf-8")) if EVENTS_FILE.exists() else {"events": []}
    new_events = []

    # 1. Trade, Commerce & Energy Policy Rules (US Federal Register)
    try:
        fr = fetch_json("https://www.federalregister.gov/api/v1/documents.json?per_page=8&conditions[type][]=RULE&conditions[agencies][]=international-trade-administration&conditions[agencies][]=energy-department&conditions[agencies][]=commerce-department")
        for doc in fr.get("results", []):
            num = doc.get("document_number")
            if num and num not in state["rules"]:
                ag = doc["agencies"][0]["name"] if doc.get("agencies") else "Trade/Policy"
                new_events.append({"type": "TRADE_POLICY", "time": ts, "title": f"[{ag}] {doc.get('title','')[:110]}", "url": doc.get("html_url", "")})
                state["rules"].append(num)
    except Exception:
        pass

    # 2. Polymarket Real-Money Regime Shifts (>= 4.0% move since last 30m check)
    try:
        pm = fetch_json("https://gamma-api.polymarket.com/markets?active=true&closed=false&limit=10&order=volume24hr&ascending=false")
        for m in pm:
            slug, q = m.get("slug", ""), m.get("question", "")
            prices = json.loads(m.get("outcomePrices", "[]")) if isinstance(m.get("outcomePrices"), str) else m.get("outcomePrices", [])
            if not prices or not slug:
                continue
            yes_pct = round(float(prices[0]) * 100, 1)
            prev = state["pm"].get(slug)
            if prev is not None and abs(yes_pct - prev) >= 4.0:
                delta = round(yes_pct - prev, 1)
                new_events.append({"type": "ODDS_SHOCK", "time": ts, "title": f"{q[:95]} -> {yes_pct}% ({delta:+.1f}%)", "url": f"https://polymarket.com/event/{slug}"})
            state["pm"][slug] = yes_pct
    except Exception:
        pass

    # 3. Multipolar FX Shocks (>= 1.2% move in USD/NGN, EUR, GBP, JPY, CNY)
    try:
        fx = fetch_json("https://open.er-api.com/v6/latest/USD")["rates"]
        for cur in ("NGN", "EUR", "GBP", "JPY", "CNY"):
            if cur in fx:
                val = round(float(fx[cur]), 2)
                prev = state["fx"].get(cur)
                if prev and abs((val - prev) / prev) * 100 >= 1.2:
                    pct = round(((val - prev) / prev) * 100, 2)
                    new_events.append({"type": "FX_MOVE", "time": ts, "title": f"USD/{cur} shifted to {val} ({pct:+.2f}%)", "url": "https://www.tradingview.com/chart/"})
                state["fx"][cur] = val
    except Exception:
        pass

    # 4. Macro Hard-Asset / Risk Moves (BTC, Gold >= 3.0% 24h move)
    try:
        cg = fetch_json("https://api.coingecko.com/api/v3/simple/price?ids=bitcoin,pax-gold&vs_currencies=usd&include_24hr_change=true")
        for asset, key in (("BTC", "bitcoin"), ("GOLD", "pax-gold")):
            p = cg[key]["usd"]
            chg = round(cg[key].get("usd_24h_change", 0), 2)
            prev_p = state["markets"].get(asset)
            if prev_p and abs((p - prev_p) / prev_p) * 100 >= 2.5:
                new_events.append({"type": "MARKET_SHOCK", "time": ts, "title": f"{asset} moved to ${p:,.0f} (24h {chg:+.2f}%)", "url": "https://term.gloom.sh"})
            state["markets"][asset] = p
    except Exception:
        pass

    state["rules"] = state["rules"][-300:]
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")

    merged = (new_events + existing.get("events", []))[:25]
    EVENTS_FILE.write_text(json.dumps({"updated_utc": ts, "shock_count": len(new_events), "events": merged}, indent=2), encoding="utf-8")

    # Emit GitHub Actions output so Job 2 triggers ONLY when real events occurred
    gh_out = os.environ.get("GITHUB_OUTPUT")
    shock_flag = "true" if len(new_events) > 0 else "false"
    if gh_out:
        with open(gh_out, "a", encoding="utf-8") as f:
            f.write(f"shock_detected={shock_flag}\n")
            f.write(f"event_count={len(new_events)}\n")

    print(f"Pulse checked at {ts} | New events: {len(new_events)} | Trigger foundry: {shock_flag}")


if __name__ == "__main__":
    main()