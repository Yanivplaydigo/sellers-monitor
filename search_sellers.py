#!/usr/bin/env python3
"""Search every monitored partner's current sellers.json for the terms in search.txt (one per line,
matched against domain and name, case-insensitive). Writes reports/search_results.json."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import sellers_monitor as sm

ROOT = Path(__file__).resolve().parent
terms = [t.strip().lower() for t in (ROOT / "search.txt").read_text().splitlines() if t.strip()]
cfg = json.loads((ROOT / "config.json").read_text())
out = {"generated": sm.now_iso(), "terms": terms, "partners": []}
for ssp in cfg["ssps"]:
    url, data, errors = sm.fetch_ssp(ssp)
    row = {"ssp": ssp["name"], "url": url, "error": "; ".join(errors) if data is None else "", "matches": []}
    if data is not None:
        row["count"] = len(data["sellers"])
        for s in data["sellers"]:
            if not isinstance(s, dict):
                continue
            hay = f"{s.get('domain') or ''} {s.get('name') or ''}".lower()
            if any(t in hay for t in terms):
                row["matches"].append({k: s.get(k) for k in ("seller_id", "name", "domain", "seller_type", "is_confidential")})
    out["partners"].append(row)
    print(ssp["name"], len(row["matches"]), row["error"][:80], flush=True)
(ROOT / "reports").mkdir(exist_ok=True)
(ROOT / "reports/search_results.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
