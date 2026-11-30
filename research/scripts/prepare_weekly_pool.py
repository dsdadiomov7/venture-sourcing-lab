"""Prepare a weekly ranking pool from sourced customer, product and workflow descriptions."""

import argparse
import json
import shutil
import re
import tempfile
from pathlib import Path


def pattern(terms):
    return re.compile(r"\b(?:" + terms + r")\b", re.I)


CARE = pattern(
    r"health\s?care|digital health|health\s?tech|medtech|hospitals?|clinics?|clinical|clinicians?|"
    r"physicians?|patients?|medical|diagnostic(?:s| imaging)?|sonographers?|oncolog\w*|"
    r"therapeutics?|pharma(?:ceutical)?s?|biopharma\w*|drug (?:safety|discovery|development)|"
    r"biologic medicines|patholog\w*|defibrillators?|ultrasound|physiological|health monitoring"
)
DIRECT_BUYER = pattern(
    r"insurers?|reinsurers?|insurance (?:carriers?|brokers?|teams?|agenc(?:y|ies))|"
    r"(?:benefits?|benefit plan) (?:brokers?|administrators?|teams?|consultants?)|"
    r"health plans?|third.party administrators?|employee benefits?|employers?|pay[eo]rs?"
)
WORKFLOW = pattern(
    r"underwriting|claims adjudication|claims? (?:triage|automation)|policy administration|"
    r"(?:insurance|benefits?) (?:enroll?ment|administration|verification)|eligibility (?:and benefits|verification)|"
    r"verif(?:y|ies|ying) (?:benefits?|eligibility)|prior authori[sz]ations?|return.to.work|disability (?:claims?|management)|"
    r"(?:absence|leave) management|(?:employer|employee|group) benefits?"
)
CONTEXT = pattern(r"insurance|broker(?:age)?s?|pay[eo]rs?|carriers?|reimbursement|claims?|coverage")
NEGATED = re.compile(r"\b(?:no|not|without|excluding|except|never|lack(?:s|ing)?|do(?:es)?n.t)\b", re.I)
MISSING = re.compile(r"^(?:unknown|n/?a|none|not (?:separately )?(?:verified|available|specified|disclosed|identified)|insufficient evidence)[.!]?$", re.I)


def field(row, key):
    value = row.get(key) or ""
    return "" if MISSING.fullmatch(value.strip()) else value.strip()


def affirmative(regex, text):
    # A negative clause can name an otherwise protected buyer or activity.
    for clause in re.split(r"[.;\n]|\bbut\b", text, flags=re.I):
        if not NEGATED.search(clause):
            match = regex.search(clause)
            if match:
                return match.group()
    return ""


def route(row):
    customer, product, workflow, market = (field(row, k) for k in ("customer", "product", "workflow", "market"))
    evidence = " ".join((customer, product, workflow, market))
    if not product and not workflow:
        return "verify", "Product or workflow evidence is missing."
    clinical = CARE.search(" ".join((customer, product, market)))
    if not clinical:
        if not customer and not market:
            return "verify", "Buyer or market evidence is missing."
        return "keep", "No healthcare signal in the supplied description."
    buyer_scope = re.split(r"\b(?:submitting|billing|seeking payment from|submitting claims to|that bill|who bill)\b", customer, flags=re.I)[0]
    buyer = affirmative(DIRECT_BUYER, buyer_scope)
    if buyer:
        return "keep", f"Buyer identified in customer evidence ({buyer})."
    activity = affirmative(WORKFLOW, ". ".join((product, workflow)))
    if activity:
        return "keep", f"Potentially shared insurance or benefits workflow ({activity})."
    if (not customer or CONTEXT.search(evidence) or DIRECT_BUYER.search(evidence)
            or re.search(r"\b(?:including|such as|across sectors)\b", customer, re.I)):
        return "verify", "Check who buys or uses the product and whether the insurance connection is operational."
    return "defer", f"Healthcare evidence ({clinical.group()}) without a documented insurance or benefits buyer or workflow."


def prepare(records):
    if not isinstance(records, list):
        raise ValueError("Expected a JSON list of enriched company records")
    result = {"ranking_pool": [], "verify": [], "defer": [], "decisions": []}
    for row in records:
        if not isinstance(row, dict) or not (row.get("name") or row.get("company")):
            raise ValueError("Every record needs a company name")
        status, reason = route(row)
        result["ranking_pool" if status == "keep" else status].append(row)
        result["decisions"].append({"company": row.get("name") or row["company"], "website": row.get("website"), "route": status, "reason": reason})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path, help="A new weekly batch directory")
    args = parser.parse_args()
    result = prepare(json.loads(args.input.read_text(encoding="utf-8")))
    if args.output.exists():
        parser.error("Choose a new batch directory to preserve previous results.")
    temp = Path(tempfile.mkdtemp(dir=args.output.parent))
    try:
        # The frozen-input file is directly consumable by the existing weekly rankers.
        for name, data in [("frozen-inputs", result.pop("ranking_pool")), ("screening-audit", result)]:
            (temp / f"{name}.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        temp.rename(args.output)
    finally:
        if temp.exists():
            shutil.rmtree(temp)


if __name__ == "__main__":
    main()
