"""Henter søkestatistikk fra Google Search Console og skriver stats/gsc.json."""
import datetime as dt
import json
import os
import sys

from google.oauth2 import service_account
from googleapiclient.discovery import build

HOST = "matte.sandvold.as"
SITES = [s for s in [os.environ.get("GSC_SITE"), "sc-domain:sandvold.as", "https://matte.sandvold.as/"] if s]

creds = service_account.Credentials.from_service_account_info(
    json.loads(os.environ["GSC_SERVICE_ACCOUNT"]),
    scopes=["https://www.googleapis.com/auth/webmasters.readonly"],
)
svc = build("searchconsole", "v1", credentials=creds, cache_discovery=False)

end = dt.date.today() - dt.timedelta(days=3)  # data kommer med 2-3 dagers forsinkelse
start = end - dt.timedelta(days=27)


def query(site, dims, limit=10):
    body = {
        "startDate": start.isoformat(),
        "endDate": end.isoformat(),
        "dimensions": dims,
        "rowLimit": limit,
        "dimensionFilterGroups": [{"filters": [{"dimension": "page", "operator": "contains", "expression": HOST}]}],
    }
    return svc.searchanalytics().query(siteUrl=site, body=body).execute().get("rows", [])


def clean(rows, key):
    return [{key: r["keys"][0], "clicks": r["clicks"], "impressions": r["impressions"],
             "ctr": round(r["ctr"], 4), "position": round(r["position"], 1)} for r in rows]


try:
    tilgjengelige = [e["siteUrl"] for e in svc.sites().list().execute().get("siteEntry", [])]
except Exception as e:
    tilgjengelige = []
    print("Kunne ikke liste eiendommer:", str(e)[:200])
print("Service-kontoen har tilgang til:", tilgjengelige or "ingen eiendommer")
SITES = [t for t in tilgjengelige if "matte.sandvold.as" in t] + [x for x in SITES if x in tilgjengelige]
if not SITES:
    print("Service-kontoen mangler tilgang til matte.sandvold.as i Search Console")
    sys.exit(1)

last_err = None
for site in SITES:
    try:
        daily = query(site, ["date"], 40)
        out = {
            "updated": dt.date.today().isoformat(),
            "from": start.isoformat(),
            "to": end.isoformat(),
            "site": site,
            "clicks": sum(r["clicks"] for r in daily),
            "impressions": sum(r["impressions"] for r in daily),
            "queries": clean(query(site, ["query"], 15), "query"),
            "pages": clean(query(site, ["page"], 10), "page"),
            "daily": [{"date": r["keys"][0], "clicks": r["clicks"], "impressions": r["impressions"]} for r in daily],
        }
        out["ctr"] = round(out["clicks"] / out["impressions"], 4) if out["impressions"] else 0
        tot = sum(r["position"] * r["impressions"] for r in daily)
        out["position"] = round(tot / out["impressions"], 1) if out["impressions"] else None
        os.makedirs("stats", exist_ok=True)
        with open("stats/gsc.json", "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=1)
        print("OK", site, out["clicks"], "klikk", out["impressions"], "visninger")
        sys.exit(0)
    except SystemExit:
        raise
    except Exception as e:  # prøv neste eiendom
        last_err = e
        print("Feilet for", site, "-", str(e)[:200])
print("Ingen eiendom fungerte:", last_err)
sys.exit(1)
