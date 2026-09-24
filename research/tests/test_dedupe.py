import unittest

from venture_sourcing.dedupe import mark_duplicates


class DedupeTests(unittest.TestCase):
    def test_same_round_is_grouped(self):
        records = [
            {"company_key": "nova", "stage_normalized": "series a", "funding_amount_usd": 10_000_000, "funding_date": "2026-01-05"},
            {"company_key": "nova", "stage_normalized": "series a", "funding_amount_usd": 10_000_000, "funding_date": "2026-01-06"},
        ]
        result = mark_duplicates(records)
        self.assertEqual(result[0]["duplicate_group_id"], result[1]["duplicate_group_id"])
        self.assertFalse(result[0]["is_duplicate_article"])
        self.assertTrue(result[1]["is_duplicate_article"])


if __name__ == "__main__":
    unittest.main()
