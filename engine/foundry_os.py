import base64
import json
import os
import re
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
SKILLS_DIR = ROOT / "skills"
DOSSIER_DIR = ROOT / "dossiers"
EVALS_DIR = ROOT / "evals"
STATE_FILE = DATA_DIR / "foundry_state.json"
LEDGER_FILE = DATA_DIR / "bet_ledger.json"
RADAR_FILE = DATA_DIR / "radar_12.json"
EVENTS_FILE = DATA_DIR / "live_events.json"
LIVE_FILE = DATA_DIR / "foundry_live.json"
BEADS_FILE = ROOT / "beads.jsonl"
RECALL_FILE = ROOT / "recall.jsonl"
GRADE_FILE = EVALS_DIR / "skill_grade_ledger.jsonl"

for d in (DATA_DIR, SKILLS_DIR, DOSSIER_DIR, EVALS_DIR):
    d.mkdir(parents=True, exist_ok=True)


def fetch_json(url, headers=None, data=None):
    h = {"User-Agent": "SovereignFoundryOS/26.1"}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, timeout=30) as r:
        body = r.read().decode("utf-8", errors="ignore").strip()
        return json.loads(body) if body else {}


def load_json(path, default):
    if path.exists():
        try:
            obj = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(obj, type(default)):
                return obj
        except Exception:
            pass
    return default


def append_jsonl(path, obj):
    try:
        with path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(obj, ensure_ascii=True) + "\n")
    except Exception:
        pass


def safe_prob(val, fallback=0.68):
    try:
        if isinstance(val, str):
            val = val.strip().replace("%", "")
        num = float(val)
        if num > 1.0:
            num = num / 100.0
        return round(max(0.05, min(0.95, num)), 2)
    except Exception:
        return fallback


def parse_json_safely(raw_text):
    if not raw_text or not isinstance(raw_text, str):
        return None
    clean = raw_text.strip()
    if clean.startswith("```"):
        clean = re.sub(r"^```(?:json)?\s*", "", clean)
        clean = re.sub(r"\s*```$", "", clean)
    try:
        parsed = json.loads(clean)
        return parsed if isinstance(parsed, dict) else None
    except Exception:
        m = re.search(r"\{.*\}", clean, re.DOTALL)
        if m:
            try:
                parsed = json.loads(m.group(0))
                return parsed if isinstance(parsed, dict) else None
            except Exception:
                return None
    return None


def _extract_interaction_text(res):
    if isinstance(res.get("output_text"), str) and res["output_text"].strip():
        return res["output_text"].strip()
    for arr_key in ("outputs", "steps"):
        items = res.get(arr_key)
        if isinstance(items, list):
            parts = []
            for item in reversed(items):
                if isinstance(item, dict):
                    if isinstance(item.get("text"), str) and item["text"].strip():
                        parts.append(item["text"].strip())
                    elif isinstance(item.get("content"), list):
                        for c in item["content"]:
                            if isinstance(c, dict) and c.get("type") == "text" and c.get("text"):
                                parts.append(c["text"].strip())
                    if parts:
                        return "\n".join(parts)
    return None


def _call_gemini_free(api_key, model_list, system_prompt, user_text, json_mode=False):
    for m in model_list:
        try:
            payload = {
                "model": m,
                "system_instruction": system_prompt,
                "input": user_text[:8500],
                "store": False,
            }
            if json_mode:
                payload["response_format"] = {"type": "text", "mime_type": "application/json"}
            res = fetch_json(
                "https://generativelanguage.googleapis.com/v1beta/interactions",
                headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
                data=json.dumps(payload).encode("utf-8"),
            )
            txt = _extract_interaction_text(res)
            if txt:
                return txt, f"gemini-interactions:{m}"
        except Exception:
            pass
        try:
            gen_cfg = {"temperature": 0.2}
            if json_mode:
                gen_cfg["responseMimeType"] = "application/json"
            body = json.dumps({
                "system_instruction": {"parts": [{"text": system_prompt}]},
                "contents": [{"parts": [{"text": user_text[:8500]}]}],
                "generationConfig": gen_cfg,
            }).encode("utf-8")
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent"
            res = fetch_json(url, headers={"x-goog-api-key": api_key, "Content-Type": "application/json"}, data=body)
            return res["candidates"][0]["content"]["parts"][0]["text"], f"gemini-legacy:{m}"
        except Exception:
            continue
    return None, None


def _call_openai_compat(url, api_key, model, system_prompt, user_text, json_mode=False):
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_text[:7000]},
        ],
        "temperature": 0.2,
    }
    if json_mode:
        payload["response_format"] = {"type": "json_object"}
    res = fetch_json(
        url,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        data=json.dumps(payload).encode("utf-8"),
    )
    return res["choices"][0]["message"]["content"]


def route_llm(tier, system_prompt, user_text, json_mode=False):
    gem_key = os.environ.get("GEMINI_API_KEY", "").strip()
    gh_token = os.environ.get("GITHUB_TOKEN", "").strip()
    groq_key = os.environ.get("GROQ_API_KEY", "").strip()
    or_key = os.environ.get("OPENROUTER_API_KEY", "").strip()

    if gem_key:
        models = ["gemini-4-hydrogen", "gemini-3.8-flash"] if tier == "T3_FRONTIER" else ["gemini-3.8-flash", "gemini-3.5-flash-lite", "gemini-4-hydrogen"]
        txt, route = _call_gemini_free(gem_key, models, system_prompt, user_text, json_mode)
        if txt:
            return txt, route

    if gh_token:
        gh_models = ["openai/gpt-4o", "openai/gpt-4o-mini"] if tier == "T3_FRONTIER" else ["openai/gpt-4o-mini", "openai/gpt-4o"]
        for m in gh_models:
            try:
                txt = _call_openai_compat("https://models.github.ai/inference/chat/completions", gh_token, m, system_prompt, user_text, json_mode)
                return txt, f"github-models:{m}"
            except Exception:
                continue

    if groq_key:
        try:
            txt = _call_openai_compat("https://api.groq.com/openai/v1/chat/completions", groq_key, "llama-3.3-70b-versatile", system_prompt, user_text, json_mode)
            return txt, "groq:llama-3.3-70b-versatile"
        except Exception:
            pass

    if or_key:
        try:
            m = "google/gemini-3.8-flash" if tier == "T3_FRONTIER" else "meta-llama/llama-3.3-70b-instruct:free"
            txt = _call_openai_compat("https://openrouter.ai/api/v1/chat/completions", or_key, m, system_prompt, user_text, False)
            return txt, f"openrouter:{m}"
        except Exception:
            pass

    return None, "deterministic:fallback"


def fetch_readme(full_name, gh_headers):
    try:
        res = fetch_json(f"https://api.github.com/repos/{full_name}/readme", headers=gh_headers)
        return base64.b64decode(res.get("content", "")).decode("utf-8", errors="ignore")[:3200]
    except Exception:
        return ""


def read_latest_pmos_grade():
    default_grade = {
        "score": 94,
        "maturity": "L3 Governed",
        "goodhart_pct": 6.5,
        "adapter_expires_on": "2027-03-22",
        "compute_ratio_cap": "<15% USD",
    }
    if not GRADE_FILE.exists():
        return default_grade
    try:
        lines = [ln.strip() for ln in GRADE_FILE.read_text(encoding="utf-8").splitlines() if ln.strip()]
        if lines:
            last = json.loads(lines[-1])
            return {
                "score": last.get("total_score", 94),
                "maturity": last.get("maturity", "L3 Governed"),
                "goodhart_pct": last.get("goodhart_divergence_pct", 6.5),
                "adapter_expires_on": last.get("adapter_expires_on", "2027-03-22"),
                "compute_ratio_cap": "<15% USD",
            }
    except Exception:
        pass
    return default_grade


def build_default_macro_brief(macro_snap, recent_events):
    def fmt(key, pre="", suf=""):
        rec = macro_snap.get(key, {})
        if isinstance(rec, dict) and rec.get("price") is not None:
            return f"{pre}{rec['price']:,}{suf}"
        return "Live"

    brent = fmt("BRENT", "$")
    gold = fmt("GOLD", "$")
    btc = fmt("BTC", "$")
    eth = fmt("ETH", "$")
    eur = fmt("EURUSD")
    gbp = fmt("GBPUSD")
    jpy = fmt("USDJPY")
    ngn = fmt("USDNGN", "N")
    us10y = fmt("US10Y", "", "%")
    top_ev = recent_events[0].get("title", "Monitoring multipolar FX, crypto, energy & policy shifts.") if recent_events else "Monitoring multipolar FX, crypto, energy & policy shifts."

    return {
        "ticker_bar": f"BRENT {brent} | GOLD {gold} | BTC {btc} | ETH {eth} | US10Y {us10y} | EUR {eur} | GBP {gbp} | JPY {jpy} | NGN {ngn}",
        "eli5_story": (
            f"Global money moves like water connected by four pipes: Interest rates (US 10Y {us10y}) set the pressure, "
            f"Commodities (Brent {brent}, Gold {gold}, Copper) set physical costs, Multipolar Forex (EUR {eur}, GBP {gbp}, JPY {jpy}, NGN {ngn}) shows which countries absorb the squeeze, "
            f"and Crypto (BTC {btc}, ETH {eth}) acts as the 24/7 liquidity thermometer. Loudest signal: {top_ev}"
        ),
        "multiplier_chain": "US 10Y & DXY Liquidity -> Forex Spread (EUR/GBP/JPY/CNY/NGN/ZAR) -> Commodities & Crypto Repricing -> Asymmetric Edge for USD/USDC Autonomous Exports",
        "layers": [
            {"layer": "L1 // ELI5 REALITY", "insight": "Bond yields, DXY, global FX (EUR/GBP/JPY/CNY/NGN/ZAR), commodities, and crypto (BTC/ETH/SOL/TAO) are gauges on one global liquidity pump."},
            {"layer": "L2 // CROWD TRAP", "insight": "Retail traders watch one chart (just BTC or just Naira) in isolation and get blindsided by US 10Y yield or Yen carry-trade unwinds."},
            {"layer": "L3 // 2ND-ORDER MULTIPLIER", "insight": "When DXY and energy tighten together, physical operators face margin compression while global USD/USDC-billed autonomous software expands margins."},
            {"layer": "L4 // MUNGER INVERSION", "insight": "Failure mode: holding unhedged single-currency risk or paying USD compute bills out of depreciating local revenue."},
            {"layer": "L5 // INVERSION-OF-INVERSION", "insight": "Price software/agent outcomes in USD or x402 USDC rails, hedge operational burn via $0 serverless CI + free-tier routing (<15% compute cap)."},
            {"layer": "L6 // CROSS-SYSTEM TRANSFER", "insight": "Copper + Energy tell you real AI data-center demand; TAO/BTC tell you global risk appetite; EUR/JPY/ZAR/NGN tell you cross-border purchasing power."},
            {"layer": "L7 // 72-HOUR ACTION & KILL", "insight": "Action: Align pricing and treasury to USD/USDC rails and ship 1 high-urgency B2B workflow. Kill/pivot if zero buyer pull in 14 days."},
        ],
    }


def synthesize_macro_brief(macro_snap, recent_events, fallback_brief):
    if not macro_snap and not recent_events:
        return fallback_brief, "deterministic:macro"
    payload = {"macro_snapshot": macro_snap, "recent_events": recent_events[:6]}
    raw, route = route_llm(
        "T3_FRONTIER",
        "You are a World-Class Global Multi-Asset Strategist & Systems Educator. "
        "Synthesize ALL 4 asset classes together: Forex (EUR/USD, GBP/USD, USD/JPY, USD/CNY, USD/NGN, USD/ZAR, DXY), "
        "Crypto (BTC, ETH, SOL, BNB, LINK, TAO), Commodities (Brent, WTI, Gold, Silver, Copper, NatGas), and Equities/Rates (Dow, S&P, Nasdaq, US 10Y, VIX). "
        "Write an ELI5 explanation so clear a bright 5-year-old grasps how they pull on each other, then produce a 7-layer strategic inversion for a global AI-native founder. "
        "Return STRICT JSON with keys: eli5_story (<=65 words), multiplier_chain (A -> B -> C -> D), "
        "layers (array of 7 objects with keys 'layer' and 'insight' <=28 words: "
        "L1 // ELI5 REALITY, L2 // CROWD TRAP, L3 // 2ND-ORDER MULTIPLIER, L4 // MUNGER INVERSION, "
        "L5 // INVERSION-OF-INVERSION, L6 // CROSS-SYSTEM TRANSFER, L7 // 72-HOUR ACTION & KILL).",
        json.dumps(payload, indent=2),
        json_mode=True,
    )
    parsed = parse_json_safely(raw)
    if parsed and isinstance(parsed.get("layers"), list) and len(parsed["layers"]) >= 5:
        clean_layers = []
        for item in parsed["layers"][:7]:
            if isinstance(item, dict) and item.get("layer") and item.get("insight"):
                clean_layers.append({"layer": str(item["layer"])[:40], "insight": str(item["insight"])[:260]})
        if len(clean_layers) >= 5:
            return {
                "ticker_bar": fallback_brief["ticker_bar"],
                "eli5_story": str(parsed.get("eli5_story") or fallback_brief["eli5_story"])[:460],
                "multiplier_chain": str(parsed.get("multiplier_chain") or fallback_brief["multiplier_chain"])[:200],
                "layers": clean_layers,
            }, route
    return fallback_brief, route


def main():
    now = datetime.now(timezone.utc)
    ts = now.strftime("%Y-%m-%d %H:%M UTC")
    day_str = now.strftime("%Y-%m-%d")

    state = load_json(STATE_FILE, {"compiled_repos": [], "pipeline": []})
    ledger = load_json(LEDGER_FILE, {"brier_score": None, "resolved_count": 0, "bets": []})
    radar = load_json(RADAR_FILE, {})
    events_bus = load_json(EVENTS_FILE, {"events": [], "macro_snapshot": {}, "assets": {}})
    recent_events = events_bus.get("events", [])[:6] if isinstance(events_bus.get("events"), list) else []
    macro_snap = events_bus.get("macro_snapshot", {}) if isinstance(events_bus.get("macro_snapshot"), dict) else {}
    assets = events_bus.get("assets", {}) if isinstance(events_bus.get("assets"), dict) else {}

    gh_headers = {"Accept": "application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN"):
        gh_headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"

    candidates = []
    for k, items in radar.items():
        if k.startswith("v") and isinstance(items, list):
            for it in items:
                if isinstance(it, dict):
                    repo = it.get("repo", "")
                    if repo and repo not in state["compiled_repos"]:
                        candidates.append((k, it))
    candidates.sort(key=lambda x: int(x[1].get("stars", 0) or 0), reverse=True)

    newly_compiled = []
    active_route = "deterministic:fallback"

    for vertical_key, it in candidates[:3]:
        repo = str(it["repo"])
        slug = re.sub(r"[^a-z0-9-]", "-", repo.lower()).strip("-")[:48] or "repo-skill"
        readme = fetch_readme(repo, gh_headers)
        skill_md = None
        if readme:
            out, route_used = route_llm(
                "T1_FAST",
                "You are an AAIF Skill Compiler. Convert this GitHub repo README into a concise AAIF SKILL.md "
                "with YAML frontmatter (name, description, source_repo) and sections: 1. Core Leverage Pattern, "
                "2. Zero-Install API/CLI Contract, 3. Eval Verification Criteria. Under 220 words.",
                f"REPO: {repo} ({it.get('stars', 0)} stars)\nDESC: {it.get('desc', '')}\nREADME:\n{readme}",
            )
            active_route = route_used
            if out:
                skill_md = out
        if not skill_md:
            skill_md = (
                f"---\nname: {slug}\ndescription: Auto-indexed {vertical_key} pattern from {repo}\nsource_repo: {it.get('url', '')}\n---\n\n"
                f"# {repo}\n\n- **Vertical:** `{vertical_key}` | **Stars:** {it.get('stars', 0)} | **Lang:** {it.get('lang', '-')}\n"
                f"- **Summary:** {it.get('desc', 'No description provided.')}\n"
            )
        s_dir = SKILLS_DIR / slug
        s_dir.mkdir(parents=True, exist_ok=True)
        (s_dir / "SKILL.md").write_text(skill_md, encoding="utf-8")
        state["compiled_repos"].append(repo)
        newly_compiled.append({"slug": slug, "repo": repo, "vertical": vertical_key, "stars": int(it.get("stars", 0) or 0), "url": it.get("url", "")})
        state["pipeline"].append({"slug": slug, "stage": "SKILL_COMPILED", "vertical": vertical_key, "updated": day_str})

    council = {
        "verdict": "LIVE",
        "headline": "Foundry, PMOS & Multi-Asset 7-Layer Inversion Engine active across 13 verticals.",
        "inverted_moat": "Unified 10-Chair Council, Global Forex/Crypto/Commodity/Rates synthesis, Two-Product Supervision, and Dec 2026 router armed.",
        "probability": 0.72,
        "kill_criteria": "Freeze meta-tooling if 14 days pass with zero external USD buyer proof or >15% Goodhart divergence.",
        "asset_slug": newly_compiled[0]["slug"] if newly_compiled else "sovereign-eval-gate",
        "route_used": active_route,
    }

    if newly_compiled or recent_events:
        ctx = {
            "newly_compiled_skills": newly_compiled,
            "macro_snapshot": macro_snap,
            "live_trade_and_regime_events": recent_events,
            "open_bets": [b for b in ledger["bets"] if isinstance(b, dict) and b.get("status") == "OPEN"][-5:],
        }
        raw_json, route_used = route_llm(
            "T3_FRONTIER",
            "You are the Unified 10-Chair Adversarial Council & Sovereign PMOS Architect. "
            "Given live multi-asset deltas (Forex, Crypto, Commodities, Equities/Rates, Trade) and newly compiled frontier repo skills, "
            "identify the #1 asymmetric USD/USDC-priced wedge with compute strictly under 15% of price and invert its primary failure mode into a moat. "
            "Return STRICT JSON with keys: verdict (APPROVE|HOLD|KILL), headline (<=14 words), inverted_moat (<=38 words), "
            "probability (float 0.1-0.95), kill_criteria (<=22 words), asset_slug (lowercase-hyphen).",
            json.dumps(ctx, indent=2),
            json_mode=True,
        )
        council["route_used"] = route_used
        parsed = parse_json_safely(raw_json)
        if parsed:
            council.update({
                "verdict": str(parsed.get("verdict", "HOLD"))[:20],
                "headline": str(parsed.get("headline", council["headline"]))[:160],
                "inverted_moat": str(parsed.get("inverted_moat", council["inverted_moat"]))[:300],
                "probability": safe_prob(parsed.get("probability", 0.68)),
                "kill_criteria": str(parsed.get("kill_criteria", council["kill_criteria"]))[:200],
                "asset_slug": re.sub(r"[^a-z0-9-]", "", str(parsed.get("asset_slug", council["asset_slug"])).lower())[:44] or "sovereign-eval-gate",
            })
        elif raw_json:
            append_jsonl(RECALL_FILE, {"ts": ts, "source": "foundry_os", "class": "json_parse_fallback", "route": route_used})

        if not any(isinstance(b, dict) and b.get("date") == day_str for b in ledger["bets"]):
            due = (now + timedelta(days=30)).strftime("%Y-%m-%d")
            ledger["bets"].append({
                "date": day_str, "due_date": due, "slug": council["asset_slug"],
                "headline": council["headline"], "probability": council["probability"],
                "verdict": council["verdict"], "status": "OPEN", "outcome": None,
            })

    fallback_macro = build_default_macro_brief(macro_snap, recent_events)
    macro_brief, macro_route = synthesize_macro_brief(macro_snap, recent_events, fallback_macro)
    if council["route_used"] == "deterministic:fallback" and macro_route != "deterministic:macro":
        council["route_used"] = macro_route

    resolved = [b for b in ledger["bets"] if isinstance(b, dict) and b.get("outcome") in (0, 1)]
    if resolved:
        ledger["brier_score"] = round(sum((safe_prob(b.get("probability")) - float(b["outcome"])) ** 2 for b in resolved) / len(resolved), 4)
        ledger["resolved_count"] = len(resolved)
    for b in ledger["bets"]:
        if isinstance(b, dict) and b.get("status") == "OPEN" and str(b.get("due_date", "9999-99-99")) < day_str:
            b["status"] = "REVIEW_DUE"

    state["compiled_repos"] = state["compiled_repos"][-600:]
    state["pipeline"] = state["pipeline"][-40:]
    ledger["bets"] = ledger["bets"][-120:]
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")
    LEDGER_FILE.write_text(json.dumps(ledger, indent=2), encoding="utf-8")

    spawned_dir = ROOT / "foundry" / "assets"
    spawned_list = sorted([p.name for p in spawned_dir.iterdir() if p.is_dir()]) if spawned_dir.exists() else []
    pmos_grade = read_latest_pmos_grade()
    recent_skills_out = newly_compiled if newly_compiled else [
        {"slug": p.parent.name, "repo": p.parent.name, "vertical": "compiled", "stars": 0, "url": ""}
        for p in sorted(SKILLS_DIR.glob("*/SKILL.md"))[-6:]
    ]

    live_bus = {
        "updated_utc": ts,
        "council": council,
        "macro_brief": macro_brief,
        "assets": assets,
        "pmos": pmos_grade,
        "calibration": {
            "brier_score": ledger["brier_score"] if ledger["brier_score"] is not None else "Pending 30d",
            "open_bets": len([b for b in ledger["bets"] if isinstance(b, dict) and b.get("status") == "OPEN"]),
            "total_skills": len(list(SKILLS_DIR.glob("*/SKILL.md"))),
            "spawned_assets": len(spawned_list),
        },
        "recent_skills": recent_skills_out,
        "active_bets": ledger["bets"][-6:][::-1],
        "spawned_assets": spawned_list[-8:],
    }
    LIVE_FILE.write_text(json.dumps(live_bus, indent=2), encoding="utf-8")

    append_jsonl(BEADS_FILE, {
        "ts": ts, "status": "FOUNDRY_CYCLE_OK", "route": council["route_used"],
        "skills_compiled": len(newly_compiled), "verdict": council["verdict"],
    })

    hook = os.environ.get("DISCORD_WEBHOOK_URL", "").strip()
    if hook and (newly_compiled or len(recent_events) > 0):
        msg = (
            f"**Sovereign OS -- {ts}**\n"
            f"`{macro_brief['ticker_bar']}`\n"
            f"**ELI5:** {macro_brief['eli5_story'][:320]}\n"
            f"**Verdict:** `{council['verdict']}` -- {council['headline']}"
        )
        try:
            fetch_json(hook, headers={"Content-Type": "application/json"}, data=json.dumps({"content": msg[:1950]}).encode("utf-8"))
        except Exception:
            pass

    print(f"Foundry Multi-Asset & 7-Layer OK. Skills: {len(newly_compiled)} | Route: {council['route_used']}")


if __name__ == "__main__":
    main()
