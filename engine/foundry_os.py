import base64, json, os, re, urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
SKILLS_DIR = ROOT / "skills"
DOSSIER_DIR = ROOT / "dossiers"
STATE_FILE = DATA_DIR / "foundry_state.json"
LEDGER_FILE = DATA_DIR / "bet_ledger.json"
RADAR_FILE = DATA_DIR / "radar_12.json"
LIVE_FILE = DATA_DIR / "foundry_live.json"

for d in (DATA_DIR, SKILLS_DIR, DOSSIER_DIR):
    d.mkdir(parents=True, exist_ok=True)


def fetch_json(url, headers=None, data=None):
    h = {"User-Agent": "SovereignFoundryOS/2026.12"}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8", errors="ignore"))


def load_json(path, default):
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            pass
    return default


def _call_openai_compat(url, api_key, model, system_prompt, user_text, json_mode=False):
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_text[:7000]}
        ],
        "temperature": 0.2
    }
    if json_mode:
        payload["response_format"] = {"type": "json_object"}
    res = fetch_json(
        url,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        data=json.dumps(payload).encode("utf-8")
    )
    return res["choices"][0]["message"]["content"]


# OPTION 10 (DEC 2026): COMPLEXITY-ROUTED ZERO-COST MODEL MESH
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
        # Primary: Dec 2026 Interactions API (/v1beta/interactions)
        try:
            payload = {
                "model": m,
                "system_instruction": system_prompt,
                "input": user_text[:9000],
                "store": False
            }
            if json_mode:
                payload["response_format"] = {"type": "text", "mime_type": "application/json"}
            res = fetch_json(
                "https://generativelanguage.googleapis.com/v1beta/interactions",
                headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
                data=json.dumps(payload).encode("utf-8")
            )
            txt = _extract_interaction_text(res)
            if txt:
                return txt, f"gemini-interactions:{m}"
        except Exception:
            pass

        # Fallback: Legacy generateContent endpoint
        try:
            gen_cfg = {"temperature": 0.2}
            if json_mode:
                gen_cfg["responseMimeType"] = "application/json"
            body = json.dumps({
                "system_instruction": {"parts": [{"text": system_prompt}]},
                "contents": [{"parts": [{"text": user_text[:9000]}]}],
                "generationConfig": gen_cfg
            }).encode("utf-8")
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent"
            res = fetch_json(url, headers={"x-goog-api-key": api_key, "Content-Type": "application/json"}, data=body)
            return res["candidates"][0]["content"]["parts"][0]["text"], f"gemini-legacy:{m}"
        except Exception:
            continue
    return None, None

def route_llm(tier, system_prompt, user_text, json_mode=False):
    gem_key  = os.environ.get("GEMINI_API_KEY", "").strip()
    gh_token = os.environ.get("GITHUB_TOKEN", "").strip()
    groq_key = os.environ.get("GROQ_API_KEY", "").strip()
    or_key   = os.environ.get("OPENROUTER_API_KEY", "").strip()
    hf_token = os.environ.get("HF_TOKEN", "").strip()

    # 1. Google AI Studio Free Project (Interactions API -> gemini-4-hydrogen / 3.8-flash / 3.5-flash-lite)
    if gem_key:
        models = ["gemini-4-hydrogen", "gemini-3.8-flash"] if tier == "T3_FRONTIER" else ["gemini-3.8-flash", "gemini-3.5-flash-lite", "gemini-4-hydrogen"]
        txt, route = _call_gemini_free(gem_key, models, system_prompt, user_text, json_mode)
        if txt:
            return txt, route

    # 2. GitHub Models Free Inference (ZERO extra API key needed inside GitHub Actions via models:read)
    if gh_token:
        gh_models = ["openai/gpt-4o", "openai/gpt-4o-mini"] if tier == "T3_FRONTIER" else ["openai/gpt-4o-mini", "openai/gpt-4o"]
        for m in gh_models:
            try:
                txt = _call_openai_compat("https://models.github.ai/inference/chat/completions", gh_token, m, system_prompt, user_text, json_mode)
                return txt, f"github-models:{m}"
            except Exception:
                continue

    # 3. Groq Free Tier
    if groq_key:
        try:
            txt = _call_openai_compat("https://api.groq.com/openai/v1/chat/completions", groq_key, "llama-3.3-70b-versatile", system_prompt, user_text, json_mode)
            return txt, "groq:llama-3.3-70b-versatile"
        except Exception:
            pass

    # 4. OpenRouter Free Fallback
    if or_key:
        try:
            m = "google/gemini-3.8-flash" if tier == "T3_FRONTIER" else "meta-llama/llama-3.3-70b-instruct:free"
            txt = _call_openai_compat("https://openrouter.ai/api/v1/chat/completions", or_key, m, system_prompt, user_text, False)
            return txt, f"openrouter:{m}"
        except Exception:
            pass

    # 5. Hugging Face Inference Router (requires PRO or prepaid credits as of Nov 2026)
    if hf_token:
        try:
            txt = _call_openai_compat("https://router.huggingface.co/v1/chat/completions", hf_token, "Qwen/Qwen2.5-72B-Instruct", system_prompt, user_text, False)
            return txt, "hf-router:Qwen2.5-72B"
        except Exception:
            pass

    return None, "deterministic:fallback"


def fetch_readme(full_name, gh_headers):
    try:
        res = fetch_json(f"https://api.github.com/repos/{full_name}/readme", headers=gh_headers)
        return base64.b64decode(res.get("content", "")).decode("utf-8", errors="ignore")[:3500]
    except Exception:
        return ""


def main():
    now = datetime.now(timezone.utc)
    ts = now.strftime("%Y-%m-%d %H:%M UTC")
    day_str = now.strftime("%Y-%m-%d")

    state = load_json(STATE_FILE, {"compiled_repos": [], "pipeline": []})
    ledger = load_json(LEDGER_FILE, {"brier_score": None, "resolved_count": 0, "bets": []})
    radar = load_json(RADAR_FILE, {})

    gh_headers = {"Accept": "application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN"):
        gh_headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"

    # OPTION 11: ZERO-INSTALL REPO-TO-SKILL COMPILER
    candidates = []
    for k, items in radar.items():
        if k.startswith("v") and isinstance(items, list):
            for it in items:
                repo = it.get("repo", "")
                if repo and repo not in state["compiled_repos"]:
                    candidates.append((k, it))
    candidates.sort(key=lambda x: x[1].get("stars", 0), reverse=True)

    newly_compiled = []
    active_route = "deterministic:fallback"

    for vertical_key, it in candidates[:3]:
        repo = it["repo"]
        slug = re.sub(r"[^a-z0-9-]", "-", repo.lower()).strip("-")[:48]
        readme = fetch_readme(repo, gh_headers)
        skill_md = None

        if readme:
            out, route_used = route_llm(
                "T1_FAST",
                "You are an AAIF Skill Compiler. Convert this GitHub repo README into a concise AAIF SKILL.md "
                "with YAML frontmatter (name, description, source_repo) and sections: 1. Core Leverage Pattern, "
                "2. Zero-Install API/CLI Contract, 3. Eval Verification Criteria. Under 220 words.",
                f"REPO: {repo} ({it.get('stars',0)} stars)\nDESC: {it.get('desc','')}\nREADME:\n{readme}"
            )
            active_route = route_used
            if out:
                skill_md = out

        if not skill_md:
            skill_md = (
                f"---\nname: {slug}\ndescription: Auto-indexed {vertical_key} pattern from {repo}\nsource_repo: {it.get('url','')}\n---\n\n"
                f"# {repo}\n\n"
                f"- **Vertical:** `{vertical_key}` | **Stars:** {it.get('stars',0)} | **Lang:** {it.get('lang','-')}\n"
                f"- **Summary:** {it.get('desc','No description provided.')}\n"
                f"- **Zero-Install Usage:** Inspect contract via {it.get('url','')}\n"
            )

        s_dir = SKILLS_DIR / slug
        s_dir.mkdir(parents=True, exist_ok=True)
        (s_dir / "SKILL.md").write_text(skill_md, encoding="utf-8")
        state["compiled_repos"].append(repo)
        newly_compiled.append({"slug": slug, "repo": repo, "vertical": vertical_key, "stars": it.get("stars", 0), "url": it.get("url", "")})
        state["pipeline"].append({"slug": slug, "stage": "SKILL_COMPILED", "vertical": vertical_key, "updated": day_str})

    # OPTION 5 + 9 + 10: FRONTIER INVERSION-OF-INVERSION + BRIER LEDGER
    council = {
        "verdict": "LIVE",
        "headline": "Foundry online and monitoring 12 verticals.",
        "inverted_moat": "Self-calibrating ledger + Dec 2026 complexity router + AAIF skill compiler active.",
        "probability": 0.70,
        "kill_criteria": "Archive if zero traction or eval failure after 30 days.",
        "asset_slug": newly_compiled[0]["slug"] if newly_compiled else "sovereign-eval-gate",
        "route_used": active_route
    }

    if newly_compiled:
        raw_json, route_used = route_llm(
            "T3_FRONTIER",
            "You are a 3-Pass Inversion-of-Inversion Foundry Architect operating at the composite rigor of Musk (first-principles physics/deletion), Hassabis (world-models/formal verification), Huang (AI-factory throughput), Amodei/Altman (METR task-horizon autonomy & <60s kill mandates), and Karpathy (minimal Software 3.0 primitives). "
            "From these newly compiled frontier repo skills, pick the #1 asymmetric arbitrage wedge (global USD IP + Africa leapfrog) "
            "and invert its top failure mode into a defensible eval/verification/x402 tollbooth. "
            "Return STRICT JSON with keys: verdict (APPROVE|HOLD|KILL), headline (<=14 words), inverted_moat (<=38 words), "
            "probability (float 0.1-0.95), kill_criteria (<=22 words), asset_slug (lowercase-hyphen).",
            json.dumps({"newly_compiled_skills": newly_compiled, "open_bets": [b for b in ledger["bets"] if b.get("status") == "OPEN"][-5:]}, indent=2),
            json_mode=True
        )
        council["route_used"] = route_used
        if raw_json:
            try:
                clean = raw_json.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
                parsed = json.loads(clean)
                council.update({
                    "verdict": parsed.get("verdict", "HOLD"),
                    "headline": parsed.get("headline", council["headline"]),
                    "inverted_moat": parsed.get("inverted_moat", council["inverted_moat"]),
                    "probability": round(float(parsed.get("probability", 0.65)), 2),
                    "kill_criteria": parsed.get("kill_criteria", council["kill_criteria"]),
                    "asset_slug": re.sub(r"[^a-z0-9-]", "", parsed.get("asset_slug", council["asset_slug"]).lower())[:44]
                })
            except Exception:
                pass

        if not any(b.get("date") == day_str for b in ledger["bets"]):
            due = (now + timedelta(days=30)).strftime("%Y-%m-%d")
            ledger["bets"].append({
                "date": day_str, "due_date": due, "slug": council["asset_slug"],
                "headline": council["headline"], "probability": council["probability"],
                "verdict": council["verdict"], "status": "OPEN", "outcome": None
            })
            (DOSSIER_DIR / f"foundry-{day_str}.md").write_text(
                f"# Option 9-12 Foundry Dossier -- {day_str}\n*Synced {ts} | Route: `{council['route_used']}`*\n\n"
                f"- **Verdict:** `{council['verdict']}` (Confidence: **{int(council['probability']*100)}%**)\n"
                f"- **Thesis:** {council['headline']}\n"
                f"- **Inverted Moat:** {council['inverted_moat']}\n"
                f"- **30-Day Kill Criteria ({due}):** {council['kill_criteria']}\n"
                f"- **Spawn Slug:** `{council['asset_slug']}`\n",
                encoding="utf-8"
            )

    resolved = [b for b in ledger["bets"] if b.get("outcome") in (0, 1)]
    if resolved:
        ledger["brier_score"] = round(sum((float(b["probability"]) - float(b["outcome"])) ** 2 for b in resolved) / len(resolved), 4)
        ledger["resolved_count"] = len(resolved)
    for b in ledger["bets"]:
        if b.get("status") == "OPEN" and b.get("due_date", "9999-99-99") < day_str:
            b["status"] = "REVIEW_DUE"

    state["compiled_repos"] = state["compiled_repos"][-600:]
    state["pipeline"] = state["pipeline"][-40:]
    ledger["bets"] = ledger["bets"][-120:]
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")
    LEDGER_FILE.write_text(json.dumps(ledger, indent=2), encoding="utf-8")

    spawned_list = sorted([p.name for p in (ROOT / "foundry" / "assets").iterdir() if p.is_dir()]) if (ROOT / "foundry" / "assets").exists() else []
    live_bus = {
        "updated_utc": ts,
        "council": council,
        "calibration": {
            "brier_score": ledger["brier_score"] if ledger["brier_score"] is not None else "Pending 30d",
            "open_bets": len([b for b in ledger["bets"] if b.get("status") == "OPEN"]),
            "total_skills": len(list(SKILLS_DIR.glob("*/SKILL.md"))),
            "spawned_assets": len(spawned_list)
        },
        "recent_skills": newly_compiled if newly_compiled else [{"slug": p.parent.name, "repo": p.parent.name, "vertical": "compiled", "stars": 0, "url": ""} for p in sorted(SKILLS_DIR.glob("*/SKILL.md"))[-6:]],
        "active_bets": ledger["bets"][-6:][::-1],
        "spawned_assets": spawned_list[-8:]
    }
    LIVE_FILE.write_text(json.dumps(live_bus, indent=2), encoding="utf-8")

    hook = os.environ.get("DISCORD_WEBHOOK_URL", "").strip()
    if hook and newly_compiled:
        msg = (
            f"**Sovereign Foundry (Dec 2026) -- {ts}**\n"
            f"Verdict: `{council['verdict']}` ({int(council['probability']*100)}%) -- **{council['headline']}**\n"
            f"Inverted Moat: {council['inverted_moat']}\n"
            f"Skills Compiled: `{', '.join(x['slug'] for x in newly_compiled)}` | Route: `{council['route_used']}`"
        )
        try:
            fetch_json(hook, headers={"Content-Type": "application/json"}, data=json.dumps({"content": msg[:1950]}).encode("utf-8"))
        except Exception:
            pass

    print(f"Foundry cycle complete. Skills: {len(newly_compiled)} | Route: {council['route_used']}")


if __name__ == "__main__":
    main()