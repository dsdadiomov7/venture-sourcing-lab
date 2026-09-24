"""SEC Form D bulk ingestion and conservative, unconfirmed name-link candidates.

No investment labels, automatic entity merges, or funding totals are produced.
Only three bulk tables are read; personal addresses/signatures are not retained.
"""
from __future__ import annotations

import csv
import hashlib
import io
import re
import unicodedata
import zipfile
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from difflib import SequenceMatcher
from pathlib import Path

SEC_DATA = "https://www.sec.gov/files/structureddata/data/form-d-data-sets/"
REQUIRED = {
    "FORMDSUBMISSION": {"ACCESSIONNUMBER", "FILING_DATE", "SUBMISSIONTYPE"},
    "ISSUERS": {"ACCESSIONNUMBER", "ISSUER_SEQ_KEY", "CIK", "ENTITYNAME", "IS_PRIMARYISSUER_FLAG"},
    "OFFERING": {"ACCESSIONNUMBER", "ISAMENDMENT", "PREVIOUSACCESSIONNUMBER", "SALE_DATE",
                 "TOTALOFFERINGAMOUNT", "TOTALAMOUNTSOLD", "INDUSTRYGROUPTYPE",
                 "ISEQUITYTYPE", "ISDEBTTYPE", "ISPOOLEDINVESTMENTFUNDTYPE"},
}
OFFER_FIELDS = REQUIRED["OFFERING"] | {
    "INVESTMENTFUNDTYPE", "YETTOOCCUR", "TOTALREMAINING", "TOTALNUMBERALREADYINVESTED",
    "ISBUSINESSCOMBINATIONTRANS", "SALESAMTCLARIFICATIONOFRESP", "DESCRIPTIONOFOTHERTYPE",
    "ISOPTIONTOACQUIRETYPE", "ISSECURITYTOBEACQUIREDTYPE", "ISOTHERTYPE",
}
ISSUER_FIELDS = REQUIRED["ISSUERS"] | {"CITY", "STATEORCOUNTRY", "ENTITYTYPE"} | {
    f"{prefix}_PREVIOUSNAME_{n}" for prefix in ("ISSUER", "EDGAR") for n in (1, 2, 3)
}


def flag(value: str) -> bool | None:
    value = value.strip().lower()
    if not value:
        return None
    if value in {"true", "yes", "1"}:
        return True
    if value in {"false", "no", "0"}:
        return False
    raise ValueError(f"Unknown SEC boolean: {value!r}")


def amount(value: str) -> dict:
    """Preserve missing, indefinite and invalid values, including genuine zero."""
    raw = value.strip()
    if not raw:
        return {"raw": raw, "usd": None, "status": "missing"}
    if raw.lower() == "indefinite":
        return {"raw": raw, "usd": None, "status": "indefinite"}
    try:
        number = Decimal(raw.replace(",", "").removeprefix("$"))
        if not number.is_finite() or number < 0:
            raise InvalidOperation
        # Strings preserve exact decimals in JSON; never convert dollars to floats.
        return {"raw": raw, "usd": format(number, "f"), "status": "reported"}
    except InvalidOperation:
        return {"raw": raw, "usd": None, "status": "invalid"}


def date_value(value: str) -> str | None:
    if not value.strip():
        return None
    for fmt in ("%Y-%m-%d", "%d-%b-%Y", "%d-%b-%y"):
        try:
            return datetime.strptime(value.strip(), fmt).date().isoformat()
        except ValueError:
            pass
    return None


def normalized_name(value: str) -> str:
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode().lower()
    parts = re.findall(r"[a-z0-9]+", value.replace("&", " and "))
    # Strip legal suffixes only; 'Health', 'AI' and 'Systems' carry identity.
    while parts and parts[-1] in {"inc", "incorporated", "llc", "ltd", "limited", "corp", "corporation", "plc"}:
        parts.pop()
    return " ".join(parts)


def read_table(archive: zipfile.ZipFile, table: str) -> list[dict]:
    members = [n for n in archive.namelist() if Path(n).name.upper() in {table + ".TSV", table + ".TXT"}]
    if len(members) != 1:
        raise ValueError(f"Expected exactly one {table} table")
    if archive.getinfo(members[0]).file_size > 150_000_000:
        raise ValueError("Bulk table exceeds size limit")
    with archive.open(members[0]) as binary:
        reader = csv.DictReader(io.TextIOWrapper(binary, encoding="utf-8-sig"), delimiter="\t")
        if not REQUIRED[table].issubset(reader.fieldnames or []):
            raise ValueError(f"Missing required columns in {table}")
        rows = []
        for row in reader:
            if None in row or any(v is None for v in row.values()):
                raise ValueError(f"Malformed row in {table}")
            rows.append({k: v.strip() for k, v in row.items()})
        return rows


def unique_index(rows: list[dict]) -> dict:
    result = {}
    for row in rows:
        key = row["ACCESSIONNUMBER"]
        if key in result:
            raise ValueError(f"Duplicate accession in one-to-one table: {key}")
        result[key] = row
    return result


def ingest_archive(path: Path, quarter: str) -> tuple[list[dict], dict]:
    if not re.fullmatch(r"20\d{2}q[1-4]", quarter):
        raise ValueError("Quarter must be YYYYqN")
    with zipfile.ZipFile(path) as archive:
        submissions = unique_index(read_table(archive, "FORMDSUBMISSION"))
        offerings = unique_index(read_table(archive, "OFFERING"))
        issuers = read_table(archive, "ISSUERS")
    rows, seen = [], set()
    for issuer in issuers:
        accession = issuer["ACCESSIONNUMBER"]
        cik = issuer["CIK"]
        if not re.fullmatch(r"\d{10}-\d{2}-\d{6}", accession) or not re.fullmatch(r"\d{1,10}", cik):
            raise ValueError("Invalid accession or CIK")
        key = (accession, issuer["ISSUER_SEQ_KEY"])
        if key in seen:
            raise ValueError("Duplicate issuer row")
        seen.add(key)
        if accession not in submissions or accession not in offerings:
            raise ValueError(f"Unjoinable issuer: {accession}")
        sub, off = submissions[accession], offerings[accession]
        if sub["SUBMISSIONTYPE"] not in {"D", "D/A"} or sub.get("TESTORLIVE", "LIVE") != "LIVE":
            continue
        previous = off["PREVIOUSACCESSIONNUMBER"] or None
        if previous and not re.fullmatch(r"\d{10}-\d{2}-\d{6}", previous):
            raise ValueError("Invalid previous accession")
        industry = off["INDUSTRYGROUPTYPE"]
        fund = (flag(off["ISPOOLEDINVESTMENTFUNDTYPE"]) is True
                or "pooled investment" in industry.lower()
                or bool(off.get("INVESTMENTFUNDTYPE", "")))
        rows.append({
            "record_id": accession + ":" + issuer["ISSUER_SEQ_KEY"],
            "accession": accession, "cik": cik.zfill(10), "issuer_name": issuer["ENTITYNAME"],
            "primary_issuer": flag(issuer["IS_PRIMARYISSUER_FLAG"]),
            "previous_names": sorted({issuer.get(f"{p}_PREVIOUSNAME_{n}", "")
                                      for p in ("ISSUER", "EDGAR") for n in (1, 2, 3)} - {""}),
            "city": issuer.get("CITY"), "state_or_country": issuer.get("STATEORCOUNTRY"),
            "filing_date": date_value(sub["FILING_DATE"]), "form_type": sub["SUBMISSIONTYPE"],
            "first_sale_date": date_value(off["SALE_DATE"]),
            "first_sale_yet_to_occur": flag(off.get("YETTOOCCUR", "")),
            "is_amendment": flag(off["ISAMENDMENT"]), "previous_accession": previous,
            "industry": industry, "pooled_fund_excluded": fund,
            "equity": flag(off["ISEQUITYTYPE"]), "debt": flag(off["ISDEBTTYPE"]),
            "business_combination": flag(off.get("ISBUSINESSCOMBINATIONTRANS", "")),
            "offering_amount": amount(off["TOTALOFFERINGAMOUNT"]),
            "amount_sold": amount(off["TOTALAMOUNTSOLD"]),
            "remaining_amount": amount(off.get("TOTALREMAINING", "")),
            "investor_count_raw": off.get("TOTALNUMBERALREADYINVESTED", ""),
            "source_quarter": quarter,
            "filing_url": f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession.replace('-', '')}/{accession}-index.html",
            "raw_source_fields": {
                "submission": {k: sub[k] for k in sorted(REQUIRED["FORMDSUBMISSION"])},
                "issuer": {k: issuer.get(k, "") for k in sorted(ISSUER_FIELDS)},
                "offering": {k: off.get(k, "") for k in sorted(OFFER_FIELDS)},
            },
        })
    metadata = {
        "quarter": quarter, "source_url": SEC_DATA + quarter + "_d.zip",
        "archive_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "archive_bytes": path.stat().st_size,
        "archive_local_mtime_utc": datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat(),
        "submission_rows": len(submissions), "issuer_rows": len(issuers),
        "offering_rows": len(offerings), "retained_live_issuer_rows": len(rows),
        "pooled_fund_issuer_rows": sum(r["pooled_fund_excluded"] for r in rows),
    }
    return rows, metadata


def attach_amendment_links(rows: list[dict]) -> None:
    """Link only explicit accession references, never all rounds of one company."""
    by_accession = {}
    for row in rows:
        by_accession[row["accession"]] = row
    for row in rows:
        current, visited = row, set()
        while current["previous_accession"]:
            if current["accession"] in visited:
                raise ValueError("Cyclic amendment chain")
            visited.add(current["accession"])
            previous = current["previous_accession"]
            if previous not in by_accession:
                row["amendment_chain_status"] = "predecessor_outside_loaded_data"
                row["offering_chain_id"] = previous
                break
            current = by_accession[previous]
        else:
            row["offering_chain_id"] = current["accession"]
            row["amendment_chain_status"] = (
                "amendment_without_previous_accession" if current["is_amendment"] else "root_present"
            )


def name_evidence(company: str, row: dict) -> dict | None:
    target = normalized_name(company)
    if not target:
        return None
    best = None
    for name in [row["issuer_name"], *row["previous_names"]]:
        candidate = normalized_name(name)
        if not candidate:
            continue
        score = SequenceMatcher(None, target, candidate).ratio()
        if target == candidate:
            rule = "normalized_exact_name"
        elif len(target) >= 5 and len(candidate) >= 5 and score >= 0.88:
            rule = "fuzzy_name_review_only"
        elif min(len(target), len(candidate)) >= 5 and (
            candidate.startswith(target + " ") or target.startswith(candidate + " ")
        ):
            rule = "name_prefix_review_only"
        else:
            continue
        evidence = {"name_rule": rule, "name_similarity": round(score, 4), "matched_name": name}
        if best is None or score > best["name_similarity"]:
            best = evidence
    return best


def compare_amounts(announcement: dict, filing: dict) -> dict:
    """A provisional arithmetic difference is NOT a verified funding discrepancy."""
    reasons = []
    if announcement.get("currency") != "USD":
        reasons.append("announcement_not_known_usd")
    if announcement.get("amount_basis") not in {"round", "round_component", "round_total_update"}:
        reasons.append("announcement_basis_not_comparable")
    if announcement.get("amount_millions") is None:
        reasons.append("announcement_amount_missing")
    if filing["amount_sold"]["usd"] is None:
        reasons.append("sec_amount_sold_not_numeric")
    if filing["equity"] is not True or filing["debt"] is True or filing["business_combination"] is True:
        reasons.append("sec_security_or_transaction_basis_not_comparable")
    if reasons:
        return {"status": "not_compared", "reasons": reasons, "difference_usd": None}
    announced = Decimal(str(announcement["amount_millions"])) * 1_000_000
    difference = Decimal(filing["amount_sold"]["usd"]) - announced
    return {"status": "provisional_equal" if difference == 0 else "provisional_difference",
            "reasons": ["entity_and_round_unconfirmed", "sec_sale_amount_is_as_filed_not_final_close"],
            "difference_usd": format(difference, "f")}


def match_pilot(pilot: dict, rows: list[dict]) -> dict:
    candidates, coverage = [], []
    eligible = [r for r in rows if not r["pooled_fund_excluded"]]
    for announcement in pilot["records"]:
        matches = []
        for row in eligible:
            evidence = name_evidence(announcement["company"], row)
            if evidence is None:
                continue
            days = None
            if row["filing_date"]:
                days = (datetime.fromisoformat(row["filing_date"]) - datetime.fromisoformat(announcement["date"])).days
            comparison = compare_amounts(announcement, row)
            if evidence["name_rule"] != "normalized_exact_name" or days is None or abs(days) > 180:
                comparison = {"status": "not_compared", "difference_usd": None,
                              "reasons": ["name_or_timing_requires_review_before_amount_comparison"]}
            matches.append({
                "announcement_id": announcement["id"], "company": announcement["company"],
                "sec_record_id": row["record_id"], **evidence,
                "filing_minus_announcement_days": days,
                "timing_flag": "outside_180_days" if days is not None and abs(days) > 180 else (
                    "within_180_days_not_round_confirmation" if days is not None else "missing_filing_date"),
                "entity_match_status": "human_review_required", "same_round_status": "unconfirmed",
                "amount_comparison": comparison,
            })
        candidates.extend(matches)
        coverage.append({"announcement_id": announcement["id"], "company": announcement["company"],
                         "candidate_count": len(matches),
                         "status": "candidates_require_review" if matches else "no_name_candidate_in_loaded_scope"})
    return {
        "method": "Legal-suffix-normalized exact, prefix and SequenceMatcher >=0.88; previous names included; no automatic merges",
        "timing_window_days_for_flag_only": 180,
        "coverage": coverage, "candidates": candidates,
        "summary": {"pilot_announcements": len(pilot["records"]),
                    "pilot_companies": len({r["company"] for r in pilot["records"]}),
                    "announcements_with_candidates": sum(r["candidate_count"] > 0 for r in coverage),
                    "companies_with_candidates": len({r["company"] for r in candidates}),
                    "companies_with_exact_name_candidates": len({r["company"] for r in candidates
                                                                if r["name_rule"] == "normalized_exact_name"}),
                    "candidate_pairs": len(candidates),
                    "candidate_filings": len({r["sec_record_id"].split(":")[0] for r in candidates}),
                    "confirmed_entity_matches": 0, "confirmed_round_matches": 0,
                    "name_rule_counts": dict(Counter(r["name_rule"] for r in candidates)),
                    "model_metrics": None},
    }
