import unittest

from venture_sourcing.normalize import normalize_company_name, normalize_date, normalize_stage, parse_amount_usd


class NormalizeTests(unittest.TestCase):
    def test_company_suffix_removed(self):
        self.assertEqual(normalize_company_name("Nova Benefits, Inc."), "nova benefits")

    def test_amount_suffixes(self):
        self.assertEqual(parse_amount_usd("$6.5 million"), 6_500_000)
        self.assertEqual(parse_amount_usd("18m"), 18_000_000)

    def test_stage_and_date_normalization(self):
        self.assertEqual(normalize_stage("Series A round"), "series a")
        self.assertEqual(normalize_stage("Pre Seed"), "pre-seed")
        self.assertEqual(normalize_date("March 5, 2026"), "2026-03-05")


if __name__ == "__main__":
    unittest.main()
