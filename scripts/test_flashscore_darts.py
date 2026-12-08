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
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        print(f"API error {exc.code} on /{endpoint}: {body[:500]}")
        raise
    except (URLError, TimeoutError) as exc:
        print(f"Connection error on /{endpoint}: {exc}")
        raise

def records(data):
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        for key in ("matches", "data", "results", "events"):
            value = data.get(key)
            if isinstance(value, list):
                return value
    return []

def team_name(value):
    return value.get("name", "") if isinstance(value, dict) else str(value or "")

def main():
    print("TEST: Arthur Allston v Mitchell Lawrie (MODUS Super Series)")
    print("Requesting all darts matches for 2026-12-08.")
    data = get("matches", {"sport": "darts", "date": "2026-12-08"})
    items = records(data)
    print(f"Returned match records: {len(items)}")

    found = None
    for match in items:
        home = match.get("home_team") or match.get("home") or {}
        away = match.get("away_team") or match.get("away") or {}
        home_name, away_name = team_name(home), team_name(away)
        if ("allston" in home_name.lower() and "lawrie" in away_name.lower()) or ("lawrie" in home_name.lower() and "allston" in away_name.lower()):
            found = match
            break

    if not found:
        print("RESULT: Allston-Lawrie was not found in today's darts feed.")
        print("Sample response keys:", list(data.keys()) if isinstance(data, dict) else type(data).__name__)
        print(json.dumps(data, ensure_ascii=False)[:5000])
        sys.exit(2)

    home = found.get("home_team") or found.get("home") or {}
    away = found.get("away_team") or found.get("away") or {}
    tournament = found.get("tournament") or {}
    result = {
        "tournament": team_name(tournament) if isinstance(tournament, dict) else tournament,
        "home": team_name(home),
        "away": team_name(away),
        "start_time": found.get("start_time"),
        "status": found.get("status"),
        "stage": found.get("stage"),
        "home_score": found.get("home_score"),
        "away_score": found.get("away_score"),
        "parts": found.get("parts"),
        "winner": found.get("winner"),
        "match_id": found.get("id") or found.get("match_id"),
        "credits_used": data.get("credits_used") if isinstance(data, dict) else None,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result["status"] in ("live", "finished"):
        print("RESULT: Live/finished status and score data are being returned.")
    else:
        print("RESULT: Fixture is visible, but live scoring is not yet verified. Run this test again once the match is underway.")

if __name__ == "__main__":
    main()
