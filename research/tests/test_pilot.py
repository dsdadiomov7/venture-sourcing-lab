import copy
import json
import tempfile
import unittest
from pathlib import Path

from venture_sourcing.pilot import load_pilot, summarize_pilot, latest_round_records, assert_model_ready
from venture_sourcing.pilot_report import build_pilot
from venture_sourcing.annotation import make_packet, agreement_report, validated_labels, validate_packet_origin

ROOT = Path(__file__).resolve().parents[1]


class PilotTests(unittest.TestCase):
    def setUp(self):
        self.data = load_pilot(ROOT / "data/pilot/announcements.json")

    def test_real_manifest_counts_and_blank_ground_truth(self):
        stats = summarize_pilot(self.data)
        self.assertEqual(stats["announcements"], 50)
        self.assertEqual(stats["companies"], 48)
        self.assertEqual(stats["round_families"], 48)
        self.assertEqual(stats["human_labeled_records"], 0)
        self.assertIsNone(stats["model_metrics"])
        self.assertEqual(sum(stats["sector_counts"].values()), 50)
        self.assertEqual(sum(stats["publication_month_counts"].values()), 50)

    def test_round_update_not_added_to_previous_amount(self):
        rows = latest_round_records(self.data["records"])
        epicore = [r for r in rows if r["company"] == "Epicore Biosystems"]
        self.assertEqual(len(epicore), 1)
        self.assertEqual(epicore[0]["amount_millions"], 32)
        self.assertEqual(len([r for r in rows if r["company"] == "Nest Health"]), 1)

    def test_amount_denominators_exclude_noncomparables(self):
        stats = summarize_pilot(self.data)
        for rid in ("P010", "P014", "P015", "P020", "P024", "P027", "P039", "P042", "P047"):
            self.assertIn(rid, stats["excluded_from_amount_statistics"])
        self.assertEqual(sum(stats["amount_histogram"].values()), stats["comparable_usd_rounds"])
        self.assertEqual(stats["missing_amount"], 3)
        self.assertEqual(stats["unknown_currency_with_amount"], 1)

    def test_generated_paraphrases_cannot_be_model_corpus(self):
        with self.assertRaisesRegex(ValueError, "Original permitted"):
            assert_model_ready(self.data)

    def test_loader_rejects_duplicate_and_nonfinite_amount(self):
        for change in ("duplicate", "amount"):
            data = copy.deepcopy(self.data)
            if change == "duplicate":
                data["records"].append(data["records"][0])
            else:
                data["records"][0]["amount_millions"] = float("nan")
            with tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / "bad.json"
                path.write_text(json.dumps(data))
                with self.assertRaises(ValueError):
                    load_pilot(path)

    def test_reviewer_blinding_and_stable_ids(self):
        a, b = make_packet(self.data, "R1"), make_packet(self.data, "R2")
        self.assertEqual(len(a["records"]), 48)
        self.assertNotEqual([r["record_id"] for r in a["records"]], [r["record_id"] for r in b["records"]])
        self.assertEqual({r["record_id"] for r in a["records"]}, {r["record_id"] for r in b["records"]})
        for r in a["records"]:
            for prohibited in ("summary", "sector", "baseline_score", "baseline_label"):
                self.assertNotIn(prohibited, r)
            self.assertIsNone(r["relevance_label"])
        self.assertEqual(make_packet(self.data, "R1"), a)
        self.assertEqual(len(next(r for r in a["records"] if r["record_id"] == "P006")["related_sources"]), 1)

    def test_build_outputs_and_json_embedding(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            stats = build_pilot(ROOT, path)
            report = (path / "pilot_report.html").read_text()
            self.assertIn(stats["source_sha256"], report)
            self.assertIn("not original article text", report)
            reviewer = (path / "reviewer_R1.html").read_text()
            self.assertNotIn("__PACKET_JSON__", reviewer)
            self.assertIn("does not upload or automatically save", reviewer)
            self.assertNotIn('"summary":', reviewer)

    def test_manifest_validation_prevents_shrinking_denominator(self):
        packet = make_packet(self.data, "R1")
        validate_packet_origin(packet, self.data)
        packet["records"].pop()
        with self.assertRaisesRegex(ValueError, "complete source manifest"):
            validate_packet_origin(packet, self.data)


class AgreementTests(unittest.TestCase):
    def setUp(self):
        data = load_pilot(ROOT / "data/pilot/announcements.json")
        self.a, self.b = make_packet(data, "R1"), make_packet(data, "R2")

    def fill(self, packet, rid, label):
        row = next(r for r in packet["records"] if r["record_id"] == rid)
        row.update(source_verified=True, relevance_label=label, evidence="Synthetic test evidence only",
                   rationale="Synthetic unit-test fixture", review_status="complete", reviewed_at="2026-09-24T00:00:00Z")
        row["dimension_scores"] = {d: 2 for d in row["dimension_scores"]}

    def test_blank_packets_produce_no_fabricated_metrics(self):
        report = agreement_report(self.a, self.b)
        self.assertEqual(report["paired_complete"], 0)
        self.assertIsNone(report["percent_agreement"])
        self.assertIsNone(report["linear_weighted_cohens_kappa"])
        self.assertFalse(report["ready_for_rubric_freeze_review"])

    def test_known_weighted_agreement_and_disagreement_queue(self):
        for rid, left, right in (("P001", "low", "low"), ("P003", "medium", "high"), ("P004", "high", "high")):
            self.fill(self.a, rid, left)
            self.fill(self.b, rid, right)
        report = agreement_report(self.a, self.b)
        self.assertAlmostEqual(report["percent_agreement"], 200 / 3)
        self.assertAlmostEqual(report["linear_weighted_cohens_kappa"], 2 / 3)
        self.assertEqual([q["record_id"] for q in report["adjudication_queue"]], ["P003"])
        self.assertEqual(len(report["unpaired_or_incomplete_ids"]), 45)

    def test_same_reviewer_and_version_mismatch_rejected(self):
        with self.assertRaisesRegex(ValueError, "different IDs"):
            agreement_report(self.a, self.a)
        self.b["rubric_version"] = "changed"
        with self.assertRaisesRegex(ValueError, "rubric_version"):
            agreement_report(self.a, self.b)

    def test_constant_agreement_has_undefined_kappa(self):
        self.fill(self.a, "P001", "high")
        self.fill(self.b, "P001", "high")
        result = agreement_report(self.a, self.b)
        self.assertEqual(result["percent_agreement"], 100)
        self.assertIsNone(result["linear_weighted_cohens_kappa"])

    def test_missing_evidence_rejected(self):
        self.fill(self.a, "P001", "high")
        next(r for r in self.a["records"] if r["record_id"] == "P001")["evidence"] = ""
        with self.assertRaisesRegex(ValueError, "Evidence"):
            validated_labels(self.a)

    def test_insufficient_evidence_is_not_a_label(self):
        self.a["records"][0].update(review_status="insufficient_evidence", relevance_label="low")
        with self.assertRaisesRegex(ValueError, "must not have"):
            validated_labels(self.a)


if __name__ == "__main__":
    unittest.main()
