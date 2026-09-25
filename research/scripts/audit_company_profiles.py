"""Audit the product enrichment data without modifying the model corpus."""
import json
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]


def audit():
    data = json.loads((ROOT / "data/enrichment/company_profiles.json").read_text())
    pilot = json.loads((ROOT / "data/pilot/announcements.json").read_text())
    records = {r["id"]: r for r in pilot["records"]}
    sources = data["sources"]
    profiles = data["profiles"]
    errors = []
    for p in profiles:
        if not p["pilotRecordIds"] or any(records.get(i, {}).get("company") != p["name"] for i in p["pilotRecordIds"]):
            errors.append(f"Invalid pilot join: {p['name']}")
        refs = [p["featuredRound"]["sourceId"]]
        for row in p["founders"] + p["investors"]:
            if not row["sourceIds"]:
                errors.append(f"Missing evidence: {row['name']}")
            refs.extend(row["sourceIds"])
        if any(ref not in sources for ref in refs):
            errors.append(f"Unresolved evidence: {p['name']}")
        for investor in p["investors"]:
            if investor["type"] != "Angel investor" and not investor["website"]:
                errors.append(f"Missing organization link: {investor['name']}")
            if investor["website"] and urlparse(investor["website"]).scheme != "https":
                errors.append(f"Unsafe link: {investor['name']}")
            if investor["ownershipPercent"] is not None or investor["currentHoldingStatus"] != "unconfirmed":
                errors.append(f"Unsupported ownership claim: {investor['name']}")
        if p["fundraisingStatus"] != "unknown":
            errors.append(f"Current fundraising requires new evidence: {p['name']}")
    if data["modelInputEligible"]:
        errors.append("Post-cutoff product enrichment must not enter model corpus")
    if len({p['slug'] for p in profiles}) != len(profiles):
        errors.append("Duplicate company slugs")
    for key, source in sources.items():
        if urlparse(source["url"]).scheme != "https" or not source["checkedDate"]:
            errors.append(f"Invalid source: {key}")
    result = {
        "pilot_companies": len({r["company"] for r in records.values()}),
        "profiled_companies": len(profiles),
        "founder_bios": sum(len(p["founders"]) for p in profiles),
        "named_investor_relationships": sum(len(p["investors"]) for p in profiles),
        "organization_links": sum(bool(i["website"]) for p in profiles for i in p["investors"]),
        "sources": len(sources),
        "sources_without_established_publication_date": sum(s["publishedDate"] is None for s in sources.values()),
        "human_verified_profiles": 0,
        "verified_cap_tables": 0,
        "errors": errors,
    }
    print(json.dumps(result, indent=2))
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(audit())
