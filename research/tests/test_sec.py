"""Synthetic edge cases plus invariants on the separately identified real SEC pilot."""
import csv
import hashlib
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from venture_sourcing.sec import (
    REQUIRED, amount, flag, date_value, normalized_name, ingest_archive,
    attach_amendment_links, name_evidence, compare_amounts, match_pilot,
)

ROOT = Path(__file__).resolve().parents[1]
A = "0000000001-25-000001"
B = "0000000001-25-000002"


def fixture_row(accession=A, previous=None):
    return {
        "record_id": accession + ":1", "accession": accession, "cik": "0000000001",
        "issuer_name": "Example Health, Inc.", "previous_names": [],
        "previous_accession": previous, "is_amendment": bool(previous),
        "filing_date": "2025-02-01", "pooled_fund_excluded": False,
        "amount_sold": amount("12000000"), "equity": True, "debt": None,
        "business_combination": False,
    }


def fixture_announcement():
    return {"id": "SYNTHETIC-1", "company": "Example Health", "date": "2025-02-04",
            "currency": "USD", "amount_millions": 12, "amount_basis": "round"}


class SecTests(unittest.TestCase):
    def test_amount_semantics(self):
        self.assertEqual(amount("0")["usd"], "0")
        self.assertEqual(amount("$1,250.50")["usd"], "1250.50")
        self.assertEqual(amount("")["status"], "missing")
        self.assertEqual(amount("Indefinite")["status"], "indefinite")
        for value in ("NaN", "Infinity", "-1", "not a number"):
            self.assertEqual(amount(value)["status"], "invalid")

    def test_dates_and_flags(self):
        self.assertEqual(date_value("31-MAR-2025"), "2025-03-31")
        self.assertEqual(date_value("31-MAR-25"), "2025-03-31")
        self.assertIsNone(date_value("2025-02-30"))
        self.assertIsNone(flag(""))
        self.assertTrue(flag("YES"))
        self.assertFalse(flag("false"))
        with self.assertRaises(ValueError):
            flag("unknown")

    def test_names_keep_identity_words(self):
        self.assertEqual(normalized_name("Example Health, Inc."), "example health")
        self.assertNotEqual(normalized_name("Example Health"), normalized_name("Example Systems"))
        self.assertEqual(name_evidence("Example Health", fixture_row())["name_rule"], "normalized_exact_name")
        self.assertIsNone(name_evidence("", fixture_row()))
        self.assertIsNone(name_evidence("Kin", {**fixture_row(), "issuer_name": "King"}))
        row = {**fixture_row(), "previous_names": ["Old Brand LLC"]}
        self.assertEqual(name_evidence("Old Brand", row)["matched_name"], "Old Brand LLC")

    def test_link_explicit_amendment_without_summing(self):
        rows = [fixture_row(), fixture_row(B, A)]
        rows[1]["amount_sold"] = amount("15000000")
        attach_amendment_links(rows)
        self.assertEqual(rows[1]["offering_chain_id"], A)
        self.assertEqual(rows[1]["amount_sold"]["usd"], "15000000")
        self.assertEqual(rows[0]["amount_sold"]["usd"], "12000000")
        # A different offering by the same company must remain separate.
        separate = fixture_row(B)
        attach_amendment_links([rows[0], separate])
        self.assertEqual(separate["offering_chain_id"], B)

    def test_missing_previous_and_cycle(self):
        row = fixture_row(B, A)
        attach_amendment_links([row])
        self.assertEqual(row["amendment_chain_status"], "predecessor_outside_loaded_data")
        with self.assertRaisesRegex(ValueError, "Cyclic"):
            attach_amendment_links([fixture_row(A, B), fixture_row(B, A)])

    def test_amount_comparison_never_confirms_round(self):
        a, r = fixture_announcement(), fixture_row()
        result = compare_amounts(a, r)
        self.assertEqual(result["status"], "provisional_equal")
        self.assertIn("entity_and_round_unconfirmed", result["reasons"])
        for key, value in (("currency", "EUR"), ("amount_basis", "mixed_debt_equity"), ("amount_millions", None)):
            self.assertEqual(compare_amounts({**a, key: value}, r)["status"], "not_compared")
        self.assertEqual(compare_amounts(a, {**r, "debt": True})["status"], "not_compared")
        self.assertEqual(compare_amounts(a, {**r, "amount_sold": amount("0")})["difference_usd"], "-12000000")

    def test_funds_excluded_and_coverage_denominator_preserved(self):
        pilot = {"records": [fixture_announcement(), {**fixture_announcement(), "id": "SYNTHETIC-2", "company": "No Match"}]}
        result = match_pilot(pilot, [fixture_row()])
        self.assertEqual(len(result["coverage"]), 2)
        self.assertEqual(result["summary"]["companies_with_candidates"], 1)
        self.assertEqual(result["summary"]["confirmed_entity_matches"], 0)
        self.assertIsNone(result["summary"]["model_metrics"])
        excluded = match_pilot(pilot, [{**fixture_row(), "pooled_fund_excluded": True}])
        self.assertFalse(excluded["candidates"])

    def test_timing_is_flag_not_silent_exclusion(self):
        result = match_pilot({"records": [fixture_announcement()]}, [{**fixture_row(), "filing_date": "2025-12-01"}])
        self.assertEqual(result["candidates"][0]["timing_flag"], "outside_180_days")
        self.assertEqual(result["candidates"][0]["amount_comparison"]["status"], "not_compared")

    def test_fuzzy_candidate_does_not_compare_funding(self):
        row = {**fixture_row(), "issuer_name": "Example Health Systems, Inc."}
        result = match_pilot({"records": [fixture_announcement()]}, [row])
        self.assertEqual(result["candidates"][0]["amount_comparison"]["status"], "not_compared")

    def make_archive(self, path, missing_column=False, duplicate=False, fund=False):
        data = {
            "FORMDSUBMISSION": [{"ACCESSIONNUMBER": A, "FILING_DATE": "01-FEB-2025", "SUBMISSIONTYPE": "D"}],
            "ISSUERS": [{"ACCESSIONNUMBER": A, "ISSUER_SEQ_KEY": "1", "CIK": "1",
                         "ENTITYNAME": "Example Health, Inc.", "IS_PRIMARYISSUER_FLAG": "YES"}],
            "OFFERING": [{"ACCESSIONNUMBER": A, "ISAMENDMENT": "false", "SALE_DATE": "2025-01-30",
                          "TOTALOFFERINGAMOUNT": "Indefinite", "TOTALAMOUNTSOLD": "0",
                          "ISEQUITYTYPE": "true", "ISPOOLEDINVESTMENTFUNDTYPE": "true" if fund else "",
                          "INDUSTRYGROUPTYPE": "Other Health Care"}],
        }
        if duplicate:
            data["FORMDSUBMISSION"] *= 2
        with zipfile.ZipFile(path, "w") as archive:
            for name, rows in data.items():
                columns = sorted(REQUIRED[name])
                if missing_column and name == "ISSUERS":
                    columns.remove("CIK")
                buffer = io.StringIO()
                writer = csv.DictWriter(buffer, fieldnames=columns, delimiter="\t", extrasaction="ignore")
                writer.writeheader()
                writer.writerows(rows)
                archive.writestr("nested/" + name + ".tsv", buffer.getvalue())

    def test_bulk_join_provenance_and_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.zip"
            self.make_archive(path, fund=True)
            rows, metadata = ingest_archive(path, "2025q1")
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["cik"], "0000000001")
            self.assertEqual(rows[0]["amount_sold"]["usd"], "0")
            self.assertTrue(rows[0]["pooled_fund_excluded"])
            self.assertEqual(len(metadata["archive_sha256"]), 64)
            self.assertNotIn("STREET1", rows[0]["raw_source_fields"]["issuer"])
            self.assertIn(A + "-index.html", rows[0]["filing_url"])

    def test_bad_schema_and_duplicate_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.zip"
            for kwargs in ({"missing_column": True}, {"duplicate": True}):
                self.make_archive(path, **kwargs)
                with self.assertRaises(ValueError):
                    ingest_archive(path, "2025q1")

    def test_checked_in_real_pilot_invariants(self):
        path = ROOT / "data/sec/pilot_matches.json"
        if not path.exists():
            self.skipTest("Real SEC pilot not built")
        data = json.loads(path.read_text())
        self.assertEqual(data["scope"], ["2025q1", "2025q2", "2025q3", "2025q4"])
        self.assertEqual(len(data["coverage"]), 50)
        self.assertEqual(data["summary"]["pilot_companies"], 48)
        self.assertFalse(data["model_input_eligible"])
        self.assertEqual(data["pilot_sha256"], hashlib.sha256((ROOT / "data/pilot/announcements.json").read_bytes()).hexdigest())
        filings = {r["record_id"]: r for r in data["filings"]}
        for c in data["candidates"]:
            self.assertIn(c["sec_record_id"], filings)
            self.assertFalse(filings[c["sec_record_id"]]["pooled_fund_excluded"])
            self.assertEqual(c["same_round_status"], "unconfirmed")
        pilot = json.loads((ROOT / "data/pilot/announcements.json").read_text())
        rebuilt = match_pilot(pilot, list(filings.values()))
        identity = lambda c: (c["announcement_id"], c["sec_record_id"], c["name_rule"])
        self.assertEqual(sorted(map(identity, rebuilt["candidates"])), sorted(map(identity, data["candidates"])))


if __name__ == "__main__":
    unittest.main()
