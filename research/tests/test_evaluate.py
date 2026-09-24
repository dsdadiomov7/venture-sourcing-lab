import unittest

from venture_sourcing.evaluate import ndcg_at_k, precision_at_k, recall_at_k


class EvaluationTests(unittest.TestCase):
    def test_ranking_metrics(self):
        labels = ["high", "medium", "low", "high"]
        self.assertEqual(precision_at_k(labels, 2), 0.5)
        self.assertEqual(recall_at_k(labels, 2), 0.5)
        self.assertGreater(ndcg_at_k(labels, 4), 0)
        self.assertLessEqual(ndcg_at_k(labels, 4), 1)


if __name__ == "__main__":
    unittest.main()
