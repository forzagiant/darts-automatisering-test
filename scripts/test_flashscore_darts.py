import json
import os
import sys
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

BASE = "https://api.api.sh/flashscore/v1"
KEY = os.environ.get("APISH_KEY")

if not KEY:
    print("ERROR: GitHub Actions secret APISH_KEY is missing.")
    sys.exit(1)

def get(endpoint, params):
    url = f"{BASE}/{endpoint}?{urlencode(params)}"
    req = Request(url, headers={"x-api-key": KEY, "accept": "application/json"})
    try:
        with urlopen(req, timeout=60) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        print(f"API error {exc.code} on /{endpoint}: {body[:500]}")
        raise
    except (URLError, TimeoutError) as exc:
        print(f"Connection error on /{endpoint}: {exc}")
        raise
    return payload

def main():
    print("TEST 1/2: search for PDC World Championship (sport=darts)")
    search = get("search", {
        "q": "PDC World Championship",
        "type": "tournaments",
        "sport": "darts",
    })
    results = search.get("results", [])
    relevant = [
        item for item in results
        if "pdc" in item.get("name", "").lower()
        or "world championship" in item.get("name", "").lower()
    ]
    print(f"Search returned {len(results)} result(s); relevant candidates: {len(relevant)}")
    for item in relevant[:10]:
        print(json.dumps({
            "name": item.get("name"),
            "type": item.get("type"),
            "sport": item.get("sport"),
            "id": item.get("id"),
            "url": item.get("url"),
        }, ensure_ascii=False))

    print("\nTEST 2/2: request the current live darts feed")
    live = get("live", {"sport": "darts"})
    matches = live.get("matches", [])
    print(f"Live feed returned {len(matches)} darts match(es)")
    for match in matches:
        tournament = match.get("tournament") or {}
        print(json.dumps({
            "tournament": tournament.get("name"),
            "home": (match.get("home_team") or {}).get("name"),
            "away": (match.get("away_team") or {}).get("name"),
            "score": [match.get("home_score"), match.get("away_score")],
            "status": match.get("status"),
            "stage": match.get("stage"),
            "start_time": match.get("start_time"),
            "match_id": match.get("id"),
            "url": match.get("url"),
        }, ensure_ascii=False))

    print("\nCREDIT USAGE")
    print(json.dumps({
        "search_credits": search.get("credits_used"),
        "live_credits": live.get("credits_used"),
        "total_reported": (search.get("credits_used") or 0) + (live.get("credits_used") or 0),
    }))
    print("\nTEST FINISHED. Check whether the search result includes the PDC World Championship.")
    
if __name__ == "__main__":
    main()
