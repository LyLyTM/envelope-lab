import unittest
from fractions import Fraction
from envelope.core import *


class TestEnvelope(unittest.TestCase):
    def test_shrink(self):
        self.assertEqual(shrink_factor(100000, 40, 500, 6), Fraction(3, 4000))
        self.assertEqual(envelope_cells(100000, 40), 4_000_000)
        self.assertEqual(envelope_cells(500, 6), 3000)

    def test_budgets(self):
        self.assertEqual(extraction_record_budget(100000, 1000), 1000)
        self.assertEqual(extraction_record_budget(500, 1000), 500)
        # answer-only budget is multiplied by records per answer
        self.assertEqual(extraction_answer_budget(100000, 100, 1000), 100000)
        self.assertEqual(extraction_answer_budget(100000, 10, 1000), 10000)

    def test_windows(self):
        self.assertEqual(windows_to_extract(100000, 1000), 100)
        self.assertEqual(windows_to_extract(100001, 1000), 101)
        self.assertIsNone(windows_to_extract(10, 0))

    def test_purpose_union(self):
        dist, mean_union, mean_one = purpose_union_census(4, 2)
        self.assertEqual(sum(dist.values()), 256)
        self.assertEqual(mean_one, Fraction(2))
        self.assertGreater(mean_union, mean_one)
        # one purpose: union is the purpose itself
        dist1, mu1, mo1 = purpose_union_census(4, 1)
        self.assertEqual(mu1, mo1)

    def test_field_release(self):
        self.assertEqual(field_release_census(10, 3, 2), Fraction(0))
        self.assertEqual(field_release_census(10, 3, 3), Fraction(1, 120))
        self.assertEqual(field_release_census(10, 3, 10), Fraction(1))

    def test_hidden_determined(self):
        frac, total = hidden_determined_census(2, 2)
        self.assertEqual(total, 9)
        self.assertEqual(frac, Fraction(4, 9))

    def test_gf2_rank(self):
        self.assertEqual(gf2_rank([1, 2, 3]), 2)
        self.assertEqual(gf2_rank([1, 2, 4]), 3)
        self.assertEqual(gf2_rank([0]), 0)

    def test_parity_census(self):
        # fewer queries than bits can never determine all bits
        frac, _ = parity_query_census(4, 3)
        self.assertEqual(frac, Fraction(0))
        frac4, total4 = parity_query_census(4, 4)
        self.assertGreater(frac4, 0)
        self.assertLess(frac4, 1)

    def test_differencing(self):
        frac, total, diff1 = differencing_census(4)
        self.assertEqual(total, 105)
        self.assertGreater(diff1, 0)

    def test_collusion(self):
        dist, mean = collusion_union_census(8, 3, 2)
        self.assertGreater(mean, 3)
        self.assertLessEqual(max(dist), 6)
        dist1, mean1 = collusion_union_census(8, 3, 1)
        self.assertEqual(mean1, Fraction(3))

    def test_balls(self):
        self.assertEqual(max(ball_sizes(12, graph_edges("complete", 12), 1)), 12)
        self.assertEqual(max(ball_sizes(12, graph_edges("star", 12), 2)), 12)
        path1 = ball_sizes(12, graph_edges("path", 12), 1)
        self.assertEqual(max(path1), 3)
        self.assertEqual(min(path1), 2)

    def test_false_accept(self):
        self.assertEqual(false_accept_probability(Fraction(0), 100), 0)
        self.assertEqual(false_accept_probability(Fraction(1, 2), 2), Fraction(3, 4))

    def test_captured_value(self):
        self.assertEqual(captured_value_fraction(10, 5), Fraction(1, 4))
        with self.assertRaises(ValueError):
            captured_value_fraction(7, 5)

    def test_isolating_pairs_matches_census(self):
        for n in (4, 5, 6):
            _, _, diff1 = differencing_census(n)
            self.assertEqual(diff1, isolating_pairs(n))

    def test_mean_hidden_candidates(self):
        self.assertEqual(mean_hidden_candidates(3, 2), Fraction(4, 3))
        self.assertEqual(mean_hidden_candidates(3, 3), Fraction(12, 7))

    def test_purpose_guess(self):
        self.assertEqual(purpose_guess_success(20, 1), Fraction(1, 20))
        self.assertEqual(purpose_guess_success(20, 25), Fraction(1))


if __name__ == "__main__":
    unittest.main()
