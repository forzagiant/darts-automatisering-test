# Flashscore darts automation test

This repository is a technical test only. It does not contain a website, database, or poule logic.

## Goal
Verify whether API.SH can find the PDC World Darts Championship and return live darts matches from Flashscore.

## Free allowance
API.SH currently advertises 1,000 free credits per account per month. Each API request costs 1 credit. This allowance and endpoint availability can change. A manual test uses only two requests.

## Setup
1. Create a free account at https://api.sh/ and create an API key.
2. In this GitHub repository, open **Settings → Secrets and variables → Actions**.
3. Add a repository secret named `APISH_KEY` with the API key as its value. Never put the key in a source file or commit.
4. Open **Actions → Flashscore darts API test → Run workflow**.

The workflow performs:
- a tournament search for `PDC World Championship` in darts;
- a live darts feed request;
- a compact report showing whether the PDC tournament appears and which darts matches are live.

A successful API response alone does not prove that the correct PDC tournament is covered. We need to inspect the results before deciding whether to build on this source.
