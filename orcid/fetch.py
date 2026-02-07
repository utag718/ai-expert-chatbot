import requests
import json
import time
from pathlib import Path

# Base ORCID API URL
ORCID_API_BASE = "https://pub.orcid.org/v3.0"

# Headers required by ORCID
HEADERS = {
    "Accept": "application/json"
}

# Keywords to seed expert search (can be expanded later)
ENGINEERING_KEYWORDS = [
    "biomedical engineering",
    "mechanical engineering",
    "chemical engineering",
    "physics",
    "energy systems",
    "automation",
    "medical devices",
    "desulfurization",
    "power generation"
]

# Output file
DATA_DIR = Path("data")
OUTPUT_FILE = DATA_DIR / "raw_orcid_profiles.json"

# Ensure data directory exists
DATA_DIR.mkdir(exist_ok=True)


def search_orcid_ids(keyword, rows=50):
    """
    Search ORCID for researchers matching a keyword.
    Returns a list of ORCID IDs.
    """
    query = f'keyword:"{keyword}"'
    params = {
        "q": query,
        "rows": rows
    }

    response = requests.get(
        f"{ORCID_API_BASE}/search/",
        headers=HEADERS,
        params=params
    )

    response.raise_for_status()
    results = response.json()

    orcid_ids = []
    for item in results.get("result", []):
        orcid_id = item.get("orcid-identifier", {}).get("path")
        if orcid_id:
            orcid_ids.append(orcid_id)

    return orcid_ids


def fetch_full_profile(orcid_id):
    """
    Fetch full public ORCID profile for a given ORCID ID.
    """
    response = requests.get(
        f"{ORCID_API_BASE}/{orcid_id}",
        headers=HEADERS
    )

    if response.status_code != 200:
        return None

    return response.json()


def fetch_expert_profiles():
    """
    Main function to fetch expert profiles from ORCID.
    """
    all_profiles = {}
    seen_orcids = set()

    for keyword in ENGINEERING_KEYWORDS:
        print(f"🔍 Searching ORCID for keyword: {keyword}")
        try:
            orcid_ids = search_orcid_ids(keyword)
        except Exception as e:
            print(f"❌ Error searching keyword '{keyword}': {e}")
            continue

        for orcid_id in orcid_ids:
            if orcid_id in seen_orcids:
                continue

            print(f"📄 Fetching profile: {orcid_id}")
            profile = fetch_full_profile(orcid_id)

            if profile:
                all_profiles[orcid_id] = profile
                seen_orcids.add(orcid_id)

            # Be polite to ORCID servers
            time.sleep(0.2)

    return all_profiles


if __name__ == "__main__":
    profiles = fetch_expert_profiles()

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(profiles, f, indent=2)

    print(f"\n✅ Fetched {len(profiles)} expert profiles")
    print(f"📁 Saved to {OUTPUT_FILE}")
