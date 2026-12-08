import json
import os
import sys
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

BASE = "https://api.api.sh/flashscore/v1"
KEY = os.environ.get("APISH_KEY")
PDC_MATCH_ID = "hWF1pNGt"  # Luke Littler v Christian Kist, 11 Dec 2026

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
    print("TEST: PDC match score/detail endpoint")
    print(f"Requesting match_id={PDC_MATCH_ID} (Luke Littler v Christian Kist).")
    data = get("match", {"match_id": PDC_MATCH_ID})

    home = data.get("home_team") or {}
    away = data.get("away_team") or {}
    tournament = data.get("tournament") or {}

    result = {
        "tournament": tournament.get("name"),
        "home": home.get("name"),
        "away": away.get("name"),
        "start_time_utc": data.get("start_time"),
        "status": data.get("status"),
        "stage": data.get("stage"),
        "home_score": data.get("home_score"),
        "away_score": data.get("away_score"),
        "score_by_period": data.get("parts"),
        "winner": data.get("winner"),
        "match_id": data.get("id"),
        "credits_used": data.get("credits_used"),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))

    required = ["status", "home_score", "away_score", "parts"]
    missing = [field for field in required if field not in data]
    if missing:
        print(f"RESULT: Match endpoint did not return expected score fields: {missing}")
        sys.exit(2)

    print("\nRESULT: Match detail endpoint returns the fields needed to track match status and scores.")
    if data.get("status") == "scheduled":
        print("NOTE: The match has not started yet; scores/winner are correctly empty. A live/final score update cannot be verified until play begins.")
    elif data.get("status") in ("live", "finished"):
        print("RESULT: A live or finished match score is present for inspection.")

if __name__ == "__main__":
    main()
