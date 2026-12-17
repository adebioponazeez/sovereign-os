import csv, html, json, os, time, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

TOKEN = os.environ.get("GITHUB_TOKEN", "").strip()
PAGES_PER_VERTICAL = 5 if TOKEN else 1  # 5 pages deep in GitHub Actions (5,000 req/hr)
CUTOFF = datetime.fromtimestamp(time.time() - 180 * 86400, tz=timezone.utc).strftime("%Y-%m-%d")

VERTICALS = [
    ("v01", "01_Dark_Factories_Vibe", f'("dark software factory" OR "holdout scenarios" OR "AGENTS.MD") pushed:>{CUTOFF}'),
    ("v02", "02_AI_Native_OS", f'(topic:agentic-os OR "AI-native OS" OR "personal AI OS") pushed:>{CUTOFF}'),
    ("v03", "03_Scratch_Kernels", f'("framekernel" OR "limine" OR "microkernel") (language:Rust OR language:Zig) pushed:>{CUTOFF}'),
    ("v04", "04_AI_ERPs_Org_Singularity", f'("AI-native ERP" OR "agentic ERP" OR "autonomous company") pushed:>{CUTOFF}'),
    ("v05", "05_WebGPU_TSL_Liquid_Glass", f'("WebGPURenderer" OR "three/tsl" OR "liquid-glass" OR "fluted glass") pushed:>{CUTOFF}'),
    ("v06", "06_Motion_Rive_DESIGNmd", f'("DESIGN.md" OR "motion-skills" OR "procedural animation" OR "emil-design-eng") pushed:>{CUTOFF}'),
    ("v07", "07_Frontier_Protocols", f'("ag-ui" OR "a2a-protocol" OR "agentgateway" OR "a2ui") pushed:>{CUTOFF}'),
    ("v08", "08_Agentic_Fintech_x402", f'(topic:x402 OR "ERC-8004" OR "ERC-8183" OR topic:defai) pushed:>{CUTOFF}'),
    ("v09", "09_Sovereign_L0_L6_Proof", f'("lean4" prover OR "aeneas" OR "Proof of Cloud" OR "ERC-733") pushed:>{CUTOFF}'),
    ("v10", "10_Mesh_Energy_Commerce", f'("Reticulum" OR "BLE mesh" OR "OpenGrid" OR "FlexMeasures" OR "beckn") pushed:>{CUTOFF}'),
    ("v11", "11_DeSci_Robotics_Worlds", f'("prime-rl" OR "embodied AI" OR "world-engine" OR "virtual cell") pushed:>{CUTOFF}'),
    ("v12", "12_Master_Awesome_Radars", f'("awesome-x402" OR "awesome-agent-protocols" OR "awesome-physical-ai" OR "awesome-creative-dev-tools") pushed:>{CUTOFF}')
]

headers = {"Accept": "application/vnd.github+json", "User-Agent": "Sovereign12Harvester/3.0"}
if TOKEN:
    headers["Authorization"] = f"Bearer {TOKEN}"

bus = {"updated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")}
all_rows, seen = [], set()

for key, label, query in VERTICALS:
    bus[key] = []
    for page in range(1, PAGES_PER_VERTICAL + 1):
        url = f"https://api.github.com/search/repositories?q={urllib.parse.quote(query)}&sort=updated&per_page=15&page={page}"
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=15) as r:
                items = json.loads(r.read().decode("utf-8", errors="ignore")).get("items", [])
            if not items:
                break
            for it in items:
                u = it["html_url"]
                if u in seen:
                    continue
                seen.add(u)
                rec = {
                    "repo": it["full_name"],
                    "stars": it["stargazers_count"],
                    "lang": it.get("language") or "-",
                    "desc": (it.get("description") or "")[:140],
                    "url": u,
                    "pushed": it["pushed_at"][:10]
                }
                if len(bus[key]) < 15:
                    bus[key].append(rec)
                all_rows.append([label, rec["repo"], rec["stars"], rec["lang"], rec["desc"], rec["url"], rec["pushed"]])
            time.sleep(0.35 if TOKEN else 6.5)
        except Exception:
            break

(DATA_DIR / "radar_12.json").write_text(json.dumps(bus, indent=2), encoding="utf-8")

with open(DATA_DIR / "sovereign_master_sot.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Vertical", "Repo", "Stars", "Lang", "Description", "URL", "Last_Push"])
    w.writerows(all_rows)

trs = "\n".join(
    f'<tr><td>{html.escape(r[0])}</td><td><a href="{html.escape(r[5])}" target="_blank" rel="noreferrer">{html.escape(r[1])}</a></td><td>{r[2]}</td><td>{html.escape(r[3])}</td><td>{html.escape(r[4])}</td><td>{r[6]}</td></tr>'
    for r in all_rows
)
sot_html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>12-Vertical Sovereign Master SOT</title>
<style>body{{background:#080b10;color:#e6edf3;font:14px system-ui,monospace;margin:20px}}h2{{color:#f59e0b;margin-bottom:10px}}input{{width:100%;padding:10px;background:#111622;color:#fff;border:1px solid #222c3f;border-radius:6px;margin-bottom:14px}}table{{width:100%;border-collapse:collapse}}th,td{{padding:8px;border-bottom:1px solid #1b2333;text-align:left}}th{{color:#8b949e;font-size:12px;text-transform:uppercase}}a{{color:#58a6ff;text-decoration:none}}</style></head>
<body><h2>12-Vertical Sovereign Master SOT ({len(all_rows)} Live Repos | Updated {bus["updated_utc"]})</h2>
<input id="q" placeholder="Filter across all 12 verticals by keyword, language, or repo..." oninput="const v=this.value.toLowerCase();document.querySelectorAll('tbody tr').forEach(r=>r.style.display=r.textContent.toLowerCase().includes(v)?'':'none')">
<table><thead><tr><th>Vertical</th><th>Repo</th><th>Stars</th><th>Lang</th><th>Description</th><th>Last Push</th></tr></thead><tbody>{trs}</tbody></table></body></html>"""
(ROOT / "sovereign_master_sot.html").write_text(sot_html, encoding="utf-8")
print(f"Harvested {len(all_rows)} repos across 12 verticals.")