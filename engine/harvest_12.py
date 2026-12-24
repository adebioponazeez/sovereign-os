import csv
import html
import json
import os
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

TOKEN = os.environ.get("GITHUB_TOKEN", "").strip()
PAGES_PER_VERTICAL = 5 if TOKEN else 1

cfg = json.loads((DATA_DIR / "verticals.json").read_text(encoding="utf-8"))
lookback = int(cfg.get("lookback_days", 180))
CUTOFF = datetime.fromtimestamp(time.time() - lookback * 86400, tz=timezone.utc).strftime("%Y-%m-%d")

headers = {"Accept": "application/vnd.github+json", "User-Agent": "SovereignHarvester/26.1"}
if TOKEN:
    headers["Authorization"] = f"Bearer {TOKEN}"

bus = {"updated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")}
all_rows, seen = [], set()

for v in cfg.get("verticals", []):
    key, label, base_q = v["key"], v["label"], v["query"]
    query = f"{base_q} pushed:>{CUTOFF}"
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
                    "pushed": it["pushed_at"][:10],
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
sot_html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Sovereign Master SOT (13 Verticals)</title>
<link href="https://api.fontshare.com/v2/css?f[]=zodiak@400&f[]=satoshi@400,500&display=swap" rel="stylesheet">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>body{{background:#02040a;color:#f3f6fb;font:14px 'Satoshi',system-ui,sans-serif;margin:28px}}h2{{font:300 2rem 'Zodiak',Georgia,serif;color:#f3f6fb;margin-bottom:14px}}input{{width:100%;padding:12px 16px;background:rgba(14,22,40,.75);color:#fff;border:1px solid rgba(144,188,255,.22);border-radius:10px;margin-bottom:16px;font:14px 'Satoshi',sans-serif}}table{{width:100%;border-collapse:collapse}}th,td{{padding:10px;border-bottom:1px solid rgba(140,182,255,.10);text-align:left}}th{{color:#d4af6a;font:500 11px 'IBM Plex Mono',monospace;letter-spacing:.12em;text-transform:uppercase}}a{{color:#f3f6fb;text-decoration:none}}a:hover{{color:#9bc2ff}}</style></head>
<body><h2>Sovereign Master SOT ({len(all_rows)} Live Repos &middot; Updated {bus["updated_utc"]})</h2>
<input id="q" placeholder="Filter across all 13 verticals by keyword, language, or repo..." oninput="const v=this.value.toLowerCase();document.querySelectorAll('tbody tr').forEach(r=>r.style.display=r.textContent.toLowerCase().includes(v)?'':'none')">
<table><thead><tr><th>Vertical</th><th>Repo</th><th>Stars</th><th>Lang</th><th>Description</th><th>Last Push</th></tr></thead><tbody>{trs}</tbody></table></body></html>"""
(ROOT / "sovereign_master_sot.html").write_text(sot_html, encoding="utf-8")
print(f"Harvested {len(all_rows)} repos across {len(cfg.get('verticals', []))} verticals.")
