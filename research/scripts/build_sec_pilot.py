"""Import explicitly provided SEC quarterly ZIPs; no network or implicit downloads."""
import argparse
import hashlib
import json
from pathlib import Path

from venture_sourcing.sec import ingest_archive, attach_amendment_links, match_pilot

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", action="append", required=True, metavar="YYYYqN=/path/to.zip")
    parser.add_argument("--pilot", type=Path, default=ROOT / "data/pilot/announcements.json")
    parser.add_argument("--output", type=Path, default=ROOT / "data/sec")
    args = parser.parse_args()
    all_rows, archives, quarters, ids = [], [], set(), set()
    for value in args.archive:
        quarter, path = value.split("=", 1)
        if quarter in quarters:
            parser.error("Each quarter may be supplied only once")
        quarters.add(quarter)
        rows, provenance = ingest_archive(Path(path), quarter)
        for row in rows:
            if row["record_id"] in ids:
                raise ValueError("Overlapping archives: duplicate issuer record")
            ids.add(row["record_id"])
        all_rows.extend(rows)
        archives.append(provenance)
    attach_amendment_links(all_rows)
    pilot = json.loads(args.pilot.read_text())
    result = match_pilot(pilot, all_rows)
    result["summary"].update({
        "loaded_submissions": sum(a["submission_rows"] for a in archives),
        "loaded_live_issuer_rows": len(all_rows),
        "pooled_fund_issuer_rows_excluded": sum(r["pooled_fund_excluded"] for r in all_rows),
    })
    selected_ids = {r["sec_record_id"] for r in result["candidates"]}
    selected = sorted((r for r in all_rows if r["record_id"] in selected_ids), key=lambda r: r["record_id"])
    result.update({
        "dataset_id": "sec-form-d-pilot-v0.3", "scope": sorted(quarters),
        "pilot_sha256": hashlib.sha256(args.pilot.read_bytes()).hexdigest(),
        "archives": sorted(archives, key=lambda a: a["quarter"]), "filings": selected,
        "collection_method": "Official SEC quarterly bulk ZIP download; local TSV join; selected business fields only",
        "human_verification_status": "pending", "model_input_eligible": False,
        "limitations": [
            "No name candidate is not evidence of no filing or no funding.",
            "Legal names and brands may differ; short or generic names can produce false positives.",
            "Only supplied quarters are searched; amounts and dates may relate to different rounds.",
            "Amendments are retained and explicitly linked, never summed.",
            "Issuer-reported data is not SEC verification; amount sold need not be final cash proceeds.",
            "This is a source-linkage pilot, not a labeled NLP corpus or model evaluation.",
        ],
    })
    args.output.mkdir(parents=True, exist_ok=True)
    output = args.output / "pilot_matches.json"
    output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    # A plain review table, not an automatically merged or ranked company dataset.
    lines = ["# SEC Form D pilot review", "", "Scope: " + ", ".join(result["scope"]), "",
             "All matches below are name-based candidates. Entity and funding-round identity require human review.", "",
             f"{result['summary']['companies_with_candidates']} of {result['summary']['pilot_companies']} pilot companies have candidates; "
             f"{result['summary']['candidate_filings']} distinct candidate filings. Confirmed matches: 0.", "",
             f"Only {result['summary']['companies_with_exact_name_candidates']} companies have exact normalized-name candidates. Broad candidates include lookalikes, not confirmed coverage.", "",
             "| Company | Pilot ID | Filing | SEC issuer | Matched current/previous name | Filed | Rule | SEC sold (USD) |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    by_id = {r["record_id"]: r for r in selected}
    def cell(value):
        return str(value or "—").replace("|", "\\|").replace("\n", " ")
    for candidate in result["candidates"]:
        r = by_id[candidate["sec_record_id"]]
        values = [candidate["company"], candidate["announcement_id"],
                  f"[{r['accession']}]({r['filing_url']})", r["issuer_name"], candidate["matched_name"], r["filing_date"],
                  candidate["name_rule"], r["amount_sold"]["usd"]]
        lines.append("| " + " | ".join(cell(v) for v in values) + " |")
    lines += ["", "## No name candidate in loaded scope", "",
              ", ".join(sorted({r["company"] for r in result["coverage"] if not r["candidate_count"]})),
              "", "## Limitations", "", *["- " + s for s in result["limitations"]], "",
              "The JSON contains exact raw business fields, archive hashes, amendment links, timing flags and provisional amount comparisons.", ""]
    (args.output / "review.md").write_text("\n".join(lines))
    print(json.dumps(result["summary"], indent=2))


if __name__ == "__main__":
    main()
