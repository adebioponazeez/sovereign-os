import json
import os
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
STATE_FILE = DATA_DIR / "pulse_state.json"
EVENTS_FILE = DATA_DIR / "live_events.json"
DATA_DIR.mkdir(parents=True, exist_ok=True)


def fetch_json(url, timeout=18):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 SovereignPulse/26.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", errors="ignore"))


def fetch_yahoo_quote(symbol):
    encoded = urllib.parse.quote(symbol, safe="")
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{encoded}?interval=1d&range=5d"
    data = fetch_json(url, timeout=15)
    meta = data["chart"]["result"][0]["meta"]
    price = float(meta.get("regularMarketPrice") or 0)
    prev = float(meta.get("chartPreviousClose") or meta.get("previousClose") or price or 1)
    pct = round(((price - prev) / prev) * 100, 2) if prev else 0.0
    return {"price": round(price, 4 if price < 10 else 2), "pct": pct}


def main():
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    state = {"fx": {}, "pm": {}, "rules": [], "markets": {}, "macro": {}, "assets": {}}
    if STATE_FILE.exists():
        try:
            loaded = json.loads(STATE_FILE.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                state.update(loaded)
        except Exception:
            pass

    existing = {"events": []}
    if EVENTS_FILE.exists():
        try:
            loaded_ev = json.loads(EVENTS_FILE.read_text(encoding="utf-8"))
            if isinstance(loaded_ev, dict):
                existing = loaded_ev
        except Exception:
            pass

    new_events = []
    macro_snap = state.get("macro", {}) if isinstance(state.get("macro"), dict) else {}
    assets = {
        "forex": [],
        "crypto": [],
        "commodities": [],
        "equities_rates": [],
    }

    # 1. Commodities & Energy (Brent, WTI, Gold, Silver, Copper, NatGas)
    commodities_cfg = [
        ("BRENT", "BZ=F", "Brent Crude", "$", 2.0, "https://www.tradingview.com/symbols/TVC-UKOIL/"),
        ("WTI", "CL=F", "WTI Crude", "$", 2.0, "https://www.tradingview.com/symbols/TVC-USOIL/"),
        ("GOLD", "GC=F", "Gold Futures", "$", 1.5, "https://www.tradingview.com/symbols/TVC-GOLD/"),
        ("SILVER", "SI=F", "Silver", "$", 2.5, "https://www.tradingview.com/symbols/TVC-SILVER/"),
        ("COPPER", "HG=F", "Copper (AI Grid)", "$", 2.2, "https://www.tradingview.com/symbols/COMEX-HG1!/"),
        ("NATGAS", "NG=F", "Natural Gas", "$", 3.5, "https://www.tradingview.com/symbols/NYMEX-NG1!/"),
    ]
    for code, sym, name, prefix, thresh, link in commodities_cfg:
        try:
            q = fetch_yahoo_quote(sym)
            if q["price"] > 0:
                prev_rec = macro_snap.get(code, {})
                prev_p = prev_rec.get("price") if isinstance(prev_rec, dict) else None
                macro_snap[code] = q
                assets["commodities"].append({
                    "code": code, "name": name,
                    "display": f"{prefix}{q['price']:,.2f}",
                    "pct": q["pct"], "url": link,
                })
                if prev_p and abs((q["price"] - prev_p) / prev_p) * 100 >= thresh:
                    new_events.append({
                        "type": "COMMODITY_SHOCK", "time": ts,
                        "title": f"{name} moved to {prefix}{q['price']:,.2f} ({q['pct']:+.2f}%)",
                        "url": link,
                    })
        except Exception:
            pass

    # 2. Global Equities, Volatility & Rates (Dow, S&P 500, Nasdaq 100, US 10Y Yield, VIX, DXY)
    equities_cfg = [
        ("DOW", "^DJI", "Dow Jones", "", 1.2, "https://www.tradingview.com/symbols/DJ-DJI/"),
        ("SP500", "^GSPC", "S&P 500", "", 1.2, "https://www.tradingview.com/symbols/SPX/"),
        ("NDX", "^NDX", "Nasdaq 100", "", 1.5, "https://www.tradingview.com/symbols/NASDAQ-NDX/"),
        ("US10Y", "^TNX", "US 10Y Yield", "%", 2.5, "https://www.tradingview.com/symbols/TVC-US10Y/"),
        ("VIX", "^VIX", "VIX Fear Index", "", 8.0, "https://www.tradingview.com/symbols/TVC-VIX/"),
        ("DXY", "DX-Y.NYB", "US Dollar (DXY)", "", 0.7, "https://www.tradingview.com/symbols/TVC-DXY/"),
    ]
    for code, sym, name, unit, thresh, link in equities_cfg:
        try:
            q = fetch_yahoo_quote(sym)
            if q["price"] > 0:
                prev_rec = macro_snap.get(code, {})
                prev_p = prev_rec.get("price") if isinstance(prev_rec, dict) else None
                macro_snap[code] = q
                disp = f"{q['price']:.2f}%" if unit == "%" else f"{q['price']:,.2f}"
                assets["equities_rates"].append({
                    "code": code, "name": name, "display": disp,
                    "pct": q["pct"], "url": link,
                })
                if prev_p and abs((q["price"] - prev_p) / prev_p) * 100 >= thresh:
                    new_events.append({
                        "type": "EQUITY_RATE_SHIFT", "time": ts,
                        "title": f"{name} shifted to {disp} ({q['pct']:+.2f}%)",
                        "url": link,
                    })
        except Exception:
            pass

    # 3. Multipolar Global & African Forex (USD vs NGN, EUR, GBP, JPY, CNY, CHF, ZAR, KES, GHS)
    try:
        fx = fetch_json("https://open.er-api.com/v6/latest/USD")["rates"]
        fx_pairs = [
            ("USD/NGN", "NGN", "Nigeria Naira", 1.2, False),
            ("EUR/USD", "EUR", "Euro", 0.9, True),
            ("GBP/USD", "GBP", "British Pound", 0.9, True),
            ("USD/JPY", "JPY", "Japanese Yen", 1.0, False),
            ("USD/CNY", "CNY", "Chinese Yuan", 0.8, False),
            ("USD/CHF", "CHF", "Swiss Franc", 0.9, False),
            ("USD/ZAR", "ZAR", "S. Africa Rand", 1.2, False),
            ("USD/KES", "KES", "Kenya Shilling", 1.2, False),
            ("USD/GHS", "GHS", "Ghana Cedi", 1.5, False),
        ]
        for pair, cur, label, thresh, invert in fx_pairs:
            if cur in fx and float(fx[cur]) > 0:
                raw_val = float(fx[cur])
                val = round(1.0 / raw_val, 4) if invert else round(raw_val, 2)
                prev = state["fx"].get(pair)
                pct = round(((val - prev) / prev) * 100, 2) if prev else 0.0
                disp = f"{val:.4f}" if invert else f"{val:,.2f}"
                assets["forex"].append({
                    "code": pair, "name": label, "display": disp,
                    "pct": pct, "url": f"https://www.tradingview.com/symbols/{pair.replace('/', '')}/",
                })
                macro_snap[pair.replace("/", "")] = {"price": val, "pct": pct}
                if prev and abs(pct) >= thresh:
                    new_events.append({
                        "type": "FOREX_MOVE", "time": ts,
                        "title": f"{pair} ({label}) shifted to {disp} ({pct:+.2f}%)",
                        "url": f"https://www.tradingview.com/symbols/{pair.replace('/', '')}/",
                    })
                state["fx"][pair] = val
    except Exception:
        pass

    # 4. Crypto & AI-Token Complex (BTC, ETH, SOL, BNB, LINK, TAO)
    try:
        cg = fetch_json(
            "https://api.coingecko.com/api/v3/simple/price"
            "?ids=bitcoin,ethereum,solana,binancecoin,chainlink,bittensor"
            "&vs_currencies=usd&include_24hr_change=true"
        )
        crypto_cfg = [
            ("BTC", "bitcoin", "Bitcoin", 2.5),
            ("ETH", "ethereum", "Ethereum", 3.0),
            ("SOL", "solana", "Solana", 4.0),
            ("BNB", "binancecoin", "BNB", 3.5),
            ("LINK", "chainlink", "Chainlink", 4.0),
            ("TAO", "bittensor", "Bittensor (AI)", 5.0),
        ]
        for code, cid, name, thresh in crypto_cfg:
            if cid in cg and "usd" in cg[cid]:
                p = float(cg[cid]["usd"])
                chg = round(float(cg[cid].get("usd_24hr_change", 0) or 0), 2)
                prev_p = state["markets"].get(code)
                disp = f"${p:,.0f}" if p >= 1000 else f"${p:,.2f}"
                assets["crypto"].append({
                    "code": code, "name": name, "display": disp,
                    "pct": chg, "url": f"https://www.tradingview.com/symbols/{code}USD/",
                })
                macro_snap[code] = {"price": round(p, 2), "pct": chg}
                if prev_p and abs((p - prev_p) / prev_p) * 100 >= thresh:
                    new_events.append({
                        "type": "CRYPTO_SHOCK", "time": ts,
                        "title": f"{code} ({name}) moved to {disp} (24h {chg:+.2f}%)",
                        "url": f"https://www.tradingview.com/symbols/{code}USD/",
                    })
                state["markets"][code] = p
    except Exception:
        pass

    # 5. Trade, Commerce & Energy Policy Rules (US Federal Register)
    try:
        fr = fetch_json(
            "https://www.federalregister.gov/api/v1/documents.json?per_page=8"
            "&conditions[type][]=RULE"
            "&conditions[agencies][]=international-trade-administration"
            "&conditions[agencies][]=energy-department"
            "&conditions[agencies][]=commerce-department"
        )
        for doc in fr.get("results", []):
            num = doc.get("document_number")
            if num and num not in state["rules"]:
                ag = doc["agencies"][0]["name"] if doc.get("agencies") else "Trade/Policy"
                new_events.append({
                    "type": "TRADE_POLICY", "time": ts,
                    "title": f"[{ag}] {doc.get('title', '')[:110]}",
                    "url": doc.get("html_url", ""),
                })
                state["rules"].append(num)
    except Exception:
        pass

    # 6. Polymarket Real-Money Regime Odds (>= 4.0% shift)
    try:
        pm = fetch_json("https://gamma-api.polymarket.com/markets?active=true&closed=false&limit=10&order=volume24hr&ascending=false")
        for m in pm:
            slug, q_txt = m.get("slug", ""), m.get("question", "")
            raw_prices = m.get("outcomePrices", "[]")
            prices = json.loads(raw_prices) if isinstance(raw_prices, str) else raw_prices
            if not prices or not slug:
                continue
            yes_pct = round(float(prices[0]) * 100, 1)
            prev = state["pm"].get(slug)
            if prev is not None and abs(yes_pct - prev) >= 4.0:
                delta = round(yes_pct - prev, 1)
                new_events.append({
                    "type": "ODDS_SHOCK", "time": ts,
                    "title": f"{q_txt[:95]} -> {yes_pct}% ({delta:+.1f}%)",
                    "url": f"https://polymarket.com/event/{slug}",
                })
            state["pm"][slug] = yes_pct
    except Exception:
        pass

    state["rules"] = state["rules"][-300:]
    state["macro"] = macro_snap
    state["assets"] = assets
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")

    merged = (new_events + existing.get("events", []))[:30]
    EVENTS_FILE.write_text(json.dumps({
        "updated_utc": ts,
        "shock_count": len(new_events),
        "macro_snapshot": macro_snap,
        "assets": assets,
        "events": merged,
    }, indent=2), encoding="utf-8")

    gh_out = os.environ.get("GITHUB_OUTPUT")
    shock_flag = "true" if len(new_events) > 0 else "false"
    if gh_out:
        with open(gh_out, "a", encoding="utf-8") as f:
            f.write(f"shock_detected={shock_flag}\n")
            f.write(f"event_count={len(new_events)}\n")

    total_tracked = sum(len(v) for v in assets.values())
    print(f"Multi-Asset Pulse OK ({ts}) | Tracked: {total_tracked} | New shocks: {len(new_events)} | Trigger: {shock_flag}")


if __name__ == "__main__":
    main()
