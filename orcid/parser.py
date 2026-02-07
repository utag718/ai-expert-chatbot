import json
from pathlib import Path
from datetime import datetime


RAW_DATA_FILE = Path("data/raw_orcid_profiles.json")
OUTPUT_FILE = Path("data/experts.json")


def safe_get(obj, *keys):
    """
    Safely extract nested keys from ORCID JSON
    """
    for key in keys:
        if not obj or key not in obj:
            return None
        obj = obj[key]
    return obj


def extract_name(profile):
    given = safe_get(profile, "person", "name", "given-names", "value")
    family = safe_get(profile, "person", "name", "family-name", "value")
    return " ".join(filter(None, [given, family]))


def extract_keywords(profile):
    keywords = safe_get(profile, "person", "keywords", "keyword") or []
    return [k.get("content") for k in keywords if k.get("content")]


def extract_biography(profile):
    return safe_get(profile, "person", "biography", "content")


def extract_affiliations(profile):
    affiliations = []

    activities = safe_get(profile, "activities-summary", "employments", "employment-summary") or []
    for emp in activities:
        org = safe_get(emp, "organization", "name")
        role = emp.get("role-title")
        if org:
            affiliations.append(f"{role} at {org}" if role else org)

    return affiliations


def extract_education(profile):
    education_list = []

    educations = safe_get(profile, "activities-summary", "educations", "education-summary") or []
    for edu in educations:
        org = safe_get(edu, "organization", "name")
        role = edu.get("role-title")
        if org:
            education_list.append(f"{role} at {org}" if role else org)

    return education_list


def extract_publications(profile):
    publications = []

    works = safe_get(profile, "activities-summary", "works", "group") or []
    for group in works:
        summary = group.get("work-summary", [])
        for work in summary:
            title = safe_get(work, "title", "title", "value")
            year = safe_get(work, "publication-date", "year", "value")
            if title:
                publications.append({
                    "title": title,
                    "year": year
                })

    return publications

def extract_experience_years(profile, publications):
    """
    Derive years of experience using earliest available year from:
    employment, education, publications
    """
    years = []

    # Employment start years
    employments = safe_get(profile, "activities-summary", "employments", "employment-summary") or []
    for emp in employments:
        start_year = safe_get(emp, "start-date", "year", "value")
        if start_year and start_year.isdigit():
            years.append(int(start_year))

    # Education start years
    educations = safe_get(profile, "activities-summary", "educations", "education-summary") or []
    for edu in educations:
        start_year = safe_get(edu, "start-date", "year", "value")
        if start_year and start_year.isdigit():
            years.append(int(start_year))

    # Publication years
    for pub in publications:
        if pub.get("year") and str(pub["year"]).isdigit():
            years.append(int(pub["year"]))

    if not years:
        return None

    current_year = datetime.now().year
    return max(0, current_year - min(years))



def build_text_profile(expert):
    """
    Create a single semantic text blob for embeddings later
    """
    parts = []

    if expert["biography"]:
        parts.append(expert["biography"])

    parts.extend(expert["keywords"])
    parts.extend(expert["affiliations"])
    parts.extend(expert["education"])

    for pub in expert["publications"][:10]:
        parts.append(pub["title"])

    return " ".join(parts)


def parse_orcid_profiles():
    with open(RAW_DATA_FILE, "r", encoding="utf-8") as f:
        raw_profiles = json.load(f)

    experts = []

    for orcid_id, profile in raw_profiles.items():
        publications = extract_publications(profile)

        expert = {
            "orcid_id": orcid_id,
            "name": extract_name(profile),
            "biography": extract_biography(profile),
            "keywords": extract_keywords(profile),
            "affiliations": extract_affiliations(profile),
            "education": extract_education(profile),
            "publications": publications
        }

        expert["years_of_experience"] = extract_experience_years(profile, publications)
        expert["derived_text_profile"] = build_text_profile(expert)

        experts.append(expert)

    return experts


if __name__ == "__main__":
    experts = parse_orcid_profiles()

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(experts, f, indent=2)

    print(f"✅ Parsed {len(experts)} experts")
    print(f"📁 Saved normalized profiles to {OUTPUT_FILE}")
