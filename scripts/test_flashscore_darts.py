import json
import os
import sys
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

BASE = "https://api.api.sh/flashscore/v1"
KEY = os.environ.get("APISH_KEY")
PDC_TEMPLATE_ID = "KGO4pUqO"

if not KEY:
    print("ERROR: GitHub Actions secret APISH_KEY is missing.")
    sys.exit(1)

def get(endpoint, params):
    url = f"{BASE}/{endpoint}?{urlencode(params)}"
    req = Request(url, headers={"x-api-key": KEY, "accept": "application/json"})
    try:
        with urlopen(req, timeout=60) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        print(f"API error {exc.code} on /{endpoint}: {body[:500]}")
        raise
    except (URLError, TimeoutError) as exc:
        print(f"Connection error on /{endpoint}: {exc}")
        raise

def main():
    print("TEST: PDC World Championship fixtures")
    print(f"Using Flashscore tournament/template ID: {PDC_TEMPLATE_ID}")
    print("Requesting darts matches for day=3 (three days ahead), status=scheduled.")

    data = get("matches", {
        "sport": "darts",
        "tournament_id": PDC_TEMPLATE_ID,
        "day": 3,
        "status": "scheduled",
    })

    matches = data.get("matches", [])
    print(f"API returned {len(matches)} scheduled match(es).")

    for match in matches:
        tournament = match.get("tournament") or {}
        home = match.get("home_team") or {}
        away = match.get("away_team") or {}
        print(json.dumps({
            "tournament": tournament.get("name"),
            "home": home.get("name"),
            "away": away.get("name"),
            "start_time_utc": match.get("start_time"),
            "status": match.get("status"),
            "round": match.get("round"),
            "match_id": match.get("id"),
            "url": match.get("url"),
        }, ensure_ascii=False))

    print("\nCREDIT USAGE")
    print(json.dumps({
        "matches_credits": data.get("credits_used"),
        "count": len(matches),
        "requested_day_offset": data.get("day"),
        "applied_filters": data.get("applied_filters"),
    }, ensure_ascii=False))

    if matches:
        print("\nRESULT: PDC fixture data is coming through. Check names and times above.")
    else:
        print("\nRESULT: No scheduled matches returned for this date/filter. This does not yet prove the tournament is unsupported; the season/stage ID may be needed or the fixtures may not be published in this date window.")

if __name__ == "__main__":
    main()
