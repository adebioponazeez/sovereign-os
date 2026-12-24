import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    from foundry_os import load_json, route_llm
except Exception:
    def load_json(path, default):
        if path.exists():
            try:
                return json.loads(path.read_text(encoding="utf-8"))
            except Exception:
                pass
        return default

    def route_llm(*args, **kwargs):
        return None, "deterministic:standalone"

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
OUT_FILE = DATA_DIR / "sovereign_inversions.json"


def _parse_json(raw_text):
    if not raw_text or not isinstance(raw_text, str):
        return None
    clean = raw_text.strip()
    if clean.startswith("```"):
        clean = re.sub(r"^```(?:json)?\s*", "", clean)
        clean = re.sub(r"\s*```$", "", clean)
    try:
        obj = json.loads(clean)
        return obj if isinstance(obj, dict) else None
    except Exception:
        m = re.search(r"\{.*\}", clean, re.DOTALL)
        if m:
            try:
                obj = json.loads(m.group(0))
                return obj if isinstance(obj, dict) else None
            except Exception:
                return None
    return None


def build_baseline(ts, macro_snap, recent_events, radar):
    def fmt(k, pre="", suf=""):
        rec = macro_snap.get(k, {})
        if isinstance(rec, dict) and rec.get("price") is not None:
            return f"{pre}{rec['price']:,}{suf}"
        return "Live"

    brent_s = fmt("BRENT", "$")
    btc_s = fmt("BTC", "$")
    gold_s = fmt("GOLD", "$")
    eur_s = fmt("EURUSD")
    ngn_s = fmt("USDNGN", "N")
    us10y_s = fmt("US10Y", "", "%")
    top_ev = recent_events[0].get("title", "Monitoring global FX, crypto, energy & regime shifts.") if recent_events else "Monitoring global FX, crypto, energy & regime shifts."

    def sample_repo(vkey, fallback):
        items = radar.get(vkey, [])
        if isinstance(items, list) and items and isinstance(items[0], dict):
            return items[0].get("repo", fallback)
        return fallback

    return {
        "version": "26.1",
        "updated_utc": ts,
        "route_used": "deterministic:v26.1-master",
        "ticker_bar": f"BRENT {brent_s} | GOLD {gold_s} | BTC {btc_s} | US10Y {us10y_s} | EUR/USD {eur_s} | USD/NGN {ngn_s}",
        "cross_domain_meta": {
            "headline": "Global Liquidity, Energy & FX Friction Multiplies Autonomous USD/USDC Software Leverage",
            "eli5": (
                "When interest rates, fuel, power grids, and global currencies tighten at once, slow manual businesses lose margin. "
                "Small, cloud-hosted AI systems that run for pennies and settle in USD or USDC jump ahead like speedboats passing cargo ships."
            ),
            "collisions": [
                {
                    "id": "c1",
                    "from": "command_macro",
                    "to": "demand_pain",
                    "title": "Multi-Asset Squeeze -> Bleeding-Neck B2B Pain",
                    "domino": "US 10Y + Multipolar FX Volatility -> CFOs Cut Headcount & Bloated SaaS -> Urgent Demand for Outcome-Priced Automation",
                    "wedge": "Replace $2k/mo manual agency or SaaS seats with verified, USD-priced autonomous workflows (<15% compute cost)."
                },
                {
                    "id": "c2",
                    "from": "hyperscaler_energy",
                    "to": "infinite_agentic",
                    "title": "Copper/Grid/GPU Chokepoints -> Split-Brain Serverless Routing",
                    "domino": "Data Center Power & Copper Scarcity -> Frontier Token Floor -> Value Shifts to Disciplined Multi-Model Routing",
                    "wedge": "Route 90% of work to harnessed fast/free models and reserve frontier models strictly for verification gates."
                },
                {
                    "id": "c3",
                    "from": "frontier_evals",
                    "to": "protocols_fintech",
                    "title": "METR Autonomy Horizon -> Machine-to-Machine x402 Crypto Settlement",
                    "domino": "Agents Complete Multi-Hour Tasks Reliably -> Native A2A + x402 USDC Microrails Bypass Legacy Cross-Border Banking",
                    "wedge": "Wrap high-trust eval gates behind .well-known/agent-card.json and per-call USDC x402 verification."
                }
            ]
        },
        "domains": {
            "command_macro": {
                "title": "Global Multi-Asset & Policy Domino Engine",
                "href": "/00-foundry-command",
                "meta_pattern": "Rates (US10Y), Multipolar FX (EUR/GBP/JPY/CNY/NGN/ZAR), Commodities, and Crypto act as one coupled liquidity engine.",
                "eli5": f"Bond yields ({us10y_s}) set money pressure, Oil ({brent_s}) & Gold ({gold_s}) price physical reality, Global Forex (EUR {eur_s}, NGN {ngn_s}) distributes the squeeze, and Crypto (BTC {btc_s}) measures 24/7 risk appetite. Loudest trigger: {top_ev}",
                "domino": ["US 10Y & DXY", "Multipolar Forex", "Energy & Crypto", "USD/USDC AI Export Edge"],
                "layers": [
                    {"layer": "L1 // ELI5 REALITY", "insight": "Bond yields, DXY, global FX (EUR/GBP/JPY/CNY/NGN/ZAR), commodities, and crypto (BTC/ETH/SOL/TAO) are gauges on one liquidity pump."},
                    {"layer": "L2 // CROWD TRAP", "insight": "95% of observers watch one ticker (only BTC or only Naira) and miss Yen carry unwinds, US 10Y spikes, or energy shocks."},
                    {"layer": "L3 // 2ND-ORDER MULTIPLIER", "insight": "Physical logistics and FX friction squeeze legacy firms while tripling buyer ROI on zero-marginal-cost autonomous software."},
                    {"layer": "L4 // MUNGER INVERSION", "insight": "Failure mode: holding unhedged local-currency risk while burning paid USD compute tokens or stalling on local power drops."},
                    {"layer": "L5 // INVERSION-OF-INVERSION", "insight": "Run 24/7 serverless on GitHub Actions ($0), route 90% to free-tier models, and settle outcomes strictly in USD/USDC."},
                    {"layer": "L6 // CROSS-SYSTEM TRANSFER", "insight": "Copper + Energy signal real AI grid demand; TAO/BTC signal risk liquidity; EUR/JPY/ZAR/NGN signal cross-border purchasing power."},
                    {"layer": "L7 // 72H MOVE & KILL", "insight": "Ship 1 USD/USDC-billed B2B workflow solving a compliance/ops cost this week; kill if zero buyer proof in 14 days."}
                ]
            },
            "demand_pain": {
                "title": "Demand & Pain Archaeology Inverter",
                "href": "/demand-&-pain-archaeology",
                "meta_pattern": "Repeated public anger at ugly spreadsheets and locked-in SaaS is pre-validated revenue.",
                "eli5": "Instead of guessing what people want, listen for people already spending money on painful, clunky workaroundsâ€”like paying agencies or fighting broken softwareâ€”and build the exact relief valve.",
                "domino": ["Ugly Workaround", "Budget Already Exists", "30-Day Cross-Signal", "USD Wedge Prototype"],
                "layers": [
                    {"layer": "L1 // ELI5 REALITY", "insight": "Real demand shows up as angry 'alternative to' threads, 1-star G2 reviews, and messy Excel glueâ€”not polite surveys."},
                    {"layer": "L2 // CROWD TRAP", "insight": "Builders chase cool AI toys for zero-budget consumers instead of boring, high-urgency B2B budget holders."},
                    {"layer": "L3 // 2ND-ORDER MULTIPLIER", "insight": "A workflow gap verified in US/EU B2B often solves an even sharper cross-border or emerging-market bottleneck."},
                    {"layer": "L4 // MUNGER INVERSION", "insight": "Failure mode: building for 6 weeks before confirming someone has both urgent pain and purchasing authority."},
                    {"layer": "L5 // INVERSION-OF-INVERSION", "insight": "Mine 30-day HN/GitHub pain wires first; sell the outcome contract before writing full infrastructure."},
                    {"layer": "L6 // CROSS-SYSTEM TRANSFER", "insight": "Every recurring operational pain you solve internally (routing, verification, monitoring) is a packageable external product."},
                    {"layer": "L7 // 72H MOVE & KILL", "insight": "Pick 1 pain appearing >=3 times this month, draft a 1-page SPEC.md + demo; drop it if zero replies in 7 days."}
                ]
            },
            "hyperscaler_energy": {
                "title": "Silicon, Power Grid & Physical Infra Inverter",
                "href": "/hyperscaler,-energy-&-space",
                "meta_pattern": "Compute is no longer limited by codeâ€”it is limited by megawatts, copper, transformers, and wafers.",
                "eli5": "AI brains run inside giant warehouses that drink huge amounts of electricity and need rare chips and copper. Whoever controls power, cooling, and efficient routing wins when everyone else hits traffic jams.",
                "domino": ["Copper & Grid Cap", "GPU Scarcity", "Inference Cost Floor", "Routing & Efficiency Moat"],
                "layers": [
                    {"layer": "L1 // ELI5 REALITY", "insight": "Gigawatt power hookups, copper, solid-state transformers, and subsea cables decide how fast frontier AI actually scales."},
                    {"layer": "L2 // CROWD TRAP", "insight": "Assuming compute costs drop linearly to zero without local bottlenecks, export controls, or rate-limit walls."},
                    {"layer": "L3 // 2ND-ORDER MULTIPLIER", "insight": "Power and silicon bottlenecks force enterprises to pay premiums for orchestration that cuts token waste by 80%."},
                    {"layer": "L4 // MUNGER INVERSION", "insight": "Failure mode: building an AI app whose margins collapse if one provider raises prices or throttles APIs."},
                    {"layer": "L5 // INVERSION-OF-INVERSION", "insight": "Build model-agnostic multi-router pipelines keeping direct compute strictly under 15% of USD deliverable price."},
                    {"layer": "L6 // CROSS-SYSTEM TRANSFER", "insight": "Micro-grid/inverter load discipline at home mirrors token-budget and failover discipline in cloud architecture."},
                    {"layer": "L7 // 72H MOVE & KILL", "insight": "Audit every active agent workflow for single-provider lock-in; add free-tier fallback before scaling traffic."}
                ]
            },
            "frontier_evals": {
                "title": "METR Horizon & Frontier Evals Inverter",
                "href": "/13-frontier-evals-&-operators",
                "meta_pattern": "Public trivia benchmarks are dead; autonomous task duration and cost-frontier decide winners.",
                "eli5": "Do not judge an AI by how well it answers school quiz questions. Judge it by how many hours of real, messy work it finishes accurately without breaking thingsâ€”and how little it costs to run.",
                "domino": ["Trivia Saturation", "METR Time Horizon", "LiveBench Cost Frontier", "Air-Gapped Eval Moat"],
                "layers": [
                    {"layer": "L1 // ELI5 REALITY", "insight": "METR task-length horizons, ARC-AGI-3 world models, and Terminal-Bench 2.0 measure real autonomous work, not trivia."},
                    {"layer": "L2 // CROWD TRAP", "insight": "Switching models on launch-day hype charts without running your own golden holdout test suite."},
                    {"layer": "L3 // 2ND-ORDER MULTIPLIER", "insight": "Every doubling of reliable autonomous task horizon turns previously impossible agency services into software."},
                    {"layer": "L4 // MUNGER INVERSION", "insight": "Failure mode: Goodhart's Lawâ€”agents passing self-written tests while shipping subtly broken garbage to buyers."},
                    {"layer": "L5 // INVERSION-OF-INVERSION", "insight": "Enforce strict Builder != Evaluator separation, blind human calibration (kappa >= 0.75), and <15% rejection alarms."},
                    {"layer": "L6 // CROSS-SYSTEM TRANSFER", "insight": "Your private golden holdout dataset becomes a compounding moat even as underlying foundation models commoditize."},
                    {"layer": "L7 // 72H MOVE & KILL", "insight": "Add 5 real failure cases from recall.jsonl into evals/ before adopting any new frontier model release."}
                ]
            },
            "infinite_agentic": {
                "title": "Infinite Agentic & Liquid Software Inverter",
                "href": "/14-infinite-agentic-&-liquid",
                "meta_pattern": "Software is shifting from static apps you babysit to living factories you supervise.",
                "eli5": f"Old coding meant typing every brick by hand. Modern agentic factories (tracking {sample_repo('v13', 'infinite-agentic')}) let small teams write clear rules and safety tests while cloud workers build and verify around the clock.",
                "domino": ["Clear SPEC + Invariants", "Parallel Cloud Waves", "Deterministic Gate", "24/7 Compounding Output"],
                "layers": [
                    {"layer": "L1 // ELI5 REALITY", "insight": "Class 1 prompting bottlenecks on your fingers; Class 3+ out-of-the-loop harnesses ship verified diffs while you sleep."},
                    {"layer": "L2 // CROWD TRAP", "insight": "Vibe-coding huge tangled repos with no tests, no rollback, and bloated local machines that crash mid-run."},
                    {"layer": "L3 // 2ND-ORDER MULTIPLIER", "insight": "Fresh-context atomic loops + Git-backed ledgers compound engineering velocity without context-window rot."},
                    {"layer": "L4 // MUNGER INVERSION", "insight": "Failure mode: silent runaway loops burning tokens or merging unverified regressions onto main."},
                    {"layer": "L5 // INVERSION-OF-INVERSION", "insight": "Wrap every autonomous loop in a 5-field mandate, <60s kill switch, py_compile/test gate, and 20% deletion quota."},
                    {"layer": "L6 // CROSS-SYSTEM TRANSFER", "insight": "Liquid, disposable JIT utilities replace paying recurring SaaS fees for single-purpose internal tools."},
                    {"layer": "L7 // 72H MOVE & KILL", "insight": "Delete 1 redundant script/workflow for every new autonomous loop deployed; verify clean rollback in <60s."}
                ]
            },
            "pmos_council": {
                "title": "AI-Native PMOS & 10-Chair Council Inverter",
                "href": "/15-ai-native-pmos-&-council",
                "meta_pattern": "Never build an execution agent (Product #1) without its supervisory layer (Product #2).",
                "eli5": "Giving an AI robot keys to a car without brakes, mirrors, or a dashboard causes crashes. Product #1 does the work; Product #2 watches the gauges, stops mistakes, and proves it actually makes money.",
                "domino": ["Two-Product Design", "10-Chair Stress Test", "Earnings-Call Acid Test", "Compounding USD P&L"],
                "layers": [
                    {"layer": "L1 // ELI5 REALITY", "insight": "Repo-native product truth (.productmap/, program.md, SPEC.md) aligns humans and autonomous agents on one single source."},
                    {"layer": "L2 // CROWD TRAP", "insight": "Polishing internal meta-tools endlessly for weeks while shipping zero revenue-facing artifacts to real buyers."},
                    {"layer": "L3 // 2ND-ORDER MULTIPLIER", "insight": "Every logged failure in recall.jsonl compiled into a permanent harness rule makes the entire company smarter forever."},
                    {"layer": "L4 // MUNGER INVERSION", "insight": "Failure mode: enterprise ceremony before tractionâ€”66 governance docs protecting $0 in revenue."},
                    {"layer": "L5 // INVERSION-OF-INVERSION", "insight": "Enforce the 14-Day Anti-Bloat Shipping Freeze and 3-Part Earnings-Call Test (P&L line + human owner + compute)."},
                    {"layer": "L6 // CROSS-SYSTEM TRANSFER", "insight": "90-day adapter TTL sprints strip away obsolete prompt scaffolding every time a stronger foundation model ships."},
                    {"layer": "L7 // 72H MOVE & KILL", "insight": "Grade your top active workflow on the 100-pt rubric; halt internal refactoring if no buyer deliverable ships in 14d."}
                ]
            },
            "protocols_fintech": {
                "title": "AAIF Protocols, x402 & Formal Proof Inverter",
                "href": "/07-frontier-ai-protocols",
                "meta_pattern": "Apps are dissolving into discoverable agent cards, verifiable proofs, and instant microrails.",
                "eli5": f"Soon AI helpers will discover each other's business cards (A2A/MCP, tracking {sample_repo('v08', 'x402')}), verify work mathematically, and pay fractions of a dollar instantly in digital USD without credit-card friction.",
                "domino": ["Open Agent Standards", "Zero-Friction x402 Pay", "Machine-Checked Proof", "Borderless Revenue"],
                "layers": [
                    {"layer": "L1 // ELI5 REALITY", "insight": "MCP, A2A, AG-UI, and x402 are the TCP/IP and Stripe of the autonomous agent economy."},
                    {"layer": "L2 // CROWD TRAP", "insight": "Building closed proprietary wrappers that agents cannot discover, authenticate, or pay programmatically."},
                    {"layer": "L3 // 2ND-ORDER MULTIPLIER", "insight": "Borderless USDC/x402 microrails bypass legacy cross-border banking friction for global African tech founders."},
                    {"layer": "L4 // MUNGER INVERSION", "insight": "Failure mode: exposing unauthenticated endpoints or shipping unverified claims that break trust on first call."},
                    {"layer": "L5 // INVERSION-OF-INVERSION", "insight": "Publish clean .well-known/agent-card.json contracts backed by deterministic holdout proofs and x402 gating."},
                    {"layer": "L6 // CROSS-SYSTEM TRANSFER", "insight": "Formal verification patterns from Lean4/Rust transfer directly into strict JSON schema and invariant contracts."},
                    {"layer": "L7 // 72H MOVE & KILL", "insight": "Spawn 1 minimal x402-gated verification endpoint via Option 12 and validate its holdout suite end-to-end."}
                ]
            },
            "design_bio_ops": {
                "title": "Taste, Spatial Craft & Local Resilience Inverter",
                "href": "/05-design,-webgpu-&-glass",
                "meta_pattern": "When AI makes generic software free, unmistakable taste and operational reliability become the moat.",
                "eli5": "Anyone can ask AI to make a noisy, ugly webpage in 10 seconds. Calm, crystal-clear design that respects your eyes and runs smoothly even on backup power immediately signals $100B authority.",
                "domino": ["AI Slop Flood", "Trust Deficit", "High-Taste Craft", "Instant Pricing Power"],
                "layers": [
                    {"layer": "L1 // ELI5 REALITY", "insight": "Rare editorial typography, optical hierarchy, and zero-lag interaction compress decision time and command premium pricing."},
                    {"layer": "L2 // CROWD TRAP", "insight": "Adding heavy 3D shaders and neon clutter that burn battery, slow down mobile/projectors, and scream generic template."},
                    {"layer": "L3 // 2ND-ORDER MULTIPLIER", "insight": "Calm, high-contrast instruments double daily operator clarity across desktop, Z Fold4, and 10-foot wall projections."},
                    {"layer": "L4 // MUNGER INVERSION", "insight": "Failure mode: chasing visual effects at the expense of uptime, legibility, or sleep/wake reliability."},
                    {"layer": "L5 // INVERSION-OF-INVERSION", "insight": "Use pure GPU-composited sapphire glass, SVG telemetry vectors, and serverless mirrors for luxury craft at near-zero wattage."},
                    {"layer": "L6 // CROSS-SYSTEM TRANSFER", "insight": "The exact anti-slop taste standard elevates client deliverables, pitch decks, and autonomous products alike."},
                    {"layer": "L7 // 72H MOVE & KILL", "insight": "Audit every visual surface on both laptop and Z Fold4; strip any widget that produces noise without an action."}
                ]
            }
        }
    }


def main():
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    events_bus = load_json(DATA_DIR / "live_events.json", {"events": [], "macro_snapshot": {}})
    radar = load_json(DATA_DIR / "radar_12.json", {})
    macro_snap = events_bus.get("macro_snapshot", {}) if isinstance(events_bus.get("macro_snapshot"), dict) else {}
    recent_events = events_bus.get("events", [])[:6] if isinstance(events_bus.get("events"), list) else []

    doc = build_baseline(ts, macro_snap, recent_events, radar)

    if macro_snap or recent_events:
        top_repos = {}
        for k in ("v01", "v05", "v07", "v08", "v10", "v13"):
            items = radar.get(k, [])
            if isinstance(items, list) and items:
                top_repos[k] = [x.get("repo", "") for x in items[:2] if isinstance(x, dict)]

        prompt_ctx = {
            "macro_snapshot": macro_snap,
            "recent_events": recent_events[:5],
            "top_repos": top_repos,
        }
        raw, route = route_llm(
            "T3_FRONTIER",
            "You are a 2050 Meta-Pattern Recognition Inverter & Multi-Asset Systems Educator. "
            "Synthesize the live multi-asset benchmarks (Forex, Crypto, Commodities, Equities/Rates), policy events, and frontier repos into ONE live cross-domain meta-pattern update. "
            "Return STRICT JSON with keys: "
            "meta_headline (<=14 words), meta_eli5 (<=50 words, explain like to a 5-year-old), "
            "macro_eli5 (<=55 words), macro_l7_action (<=24 words, concrete 72h move for a Lagos global USD/USDC founder).",
            json.dumps(prompt_ctx, indent=2),
            json_mode=True,
        )
        doc["route_used"] = route
        parsed = _parse_json(raw)
        if parsed:
            if parsed.get("meta_headline"):
                doc["cross_domain_meta"]["headline"] = str(parsed["meta_headline"])[:140]
            if parsed.get("meta_eli5"):
                doc["cross_domain_meta"]["eli5"] = str(parsed["meta_eli5"])[:360]
            if parsed.get("macro_eli5"):
                doc["domains"]["command_macro"]["eli5"] = str(parsed["macro_eli5"])[:380]
            if parsed.get("macro_l7_action"):
                doc["domains"]["command_macro"]["layers"][6]["insight"] = str(parsed["macro_l7_action"])[:240]

    OUT_FILE.write_text(json.dumps(doc, indent=2), encoding="utf-8")
    print(f"Universal Meta-Inverter v26.1 OK ({ts}) | Domains: {len(doc['domains'])} | Route: {doc['route_used']}")


if __name__ == "__main__":
    main()
