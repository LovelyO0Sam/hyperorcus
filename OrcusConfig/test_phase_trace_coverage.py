"""Regression fixtures for missing and multi-frame phase samples."""
import unittest
from test_phase_trace import trace


class TraceCoverageTests(unittest.TestCase):
    def test_sparse_single_edge_cannot_claim_one_to_one_phase(self):
        x = trace([125*i for i in range(11)], [20])['motion_before_spi']
        self.assertEqual(x['eligible_intervals'], 10)
        self.assertEqual(x['covered_fraction'], .1)
        self.assertEqual(x['single_fraction'], .1)
        self.assertEqual(x['edge_count_histogram'], {'0': 9, '1': 1})
        self.assertNotIn('concentration', x)
        self.assertNotIn('phase_us', x)

    def test_two_edges_per_period_preserve_multiplicity_and_phase(self):
        x = trace([125*i for i in range(11)],
                  [20 + 62.5*i for i in range(20)])['motion_before_spi']
        self.assertEqual(x['multiple'], 10)
        self.assertEqual(x['edge_count_histogram'], {'2': 10})
        self.assertEqual(x['covered_fraction'], 1.0)
        self.assertNotIn('concentration', x)
        s = x['phase_by_count']['2']
        self.assertEqual(s['windows'], 10)
        self.assertEqual([v['phase_us'] for v in s['ordinal_phases']], [105.0, 42.5])
        self.assertEqual(s['harmonic_phase']['concentration'], 1.0)
        self.assertAlmostEqual(s['harmonic_phase']['phase_us'], 42.5)

    def test_missing_refs_not_treated_as_full_coverage(self):
        x = trace([0,125,375,500], [25,400])['motion_before_spi']
        self.assertEqual(x['eligible_intervals'], 2)
        self.assertEqual(x['reference_fraction'], 2/3)
        self.assertEqual(x['covered_fraction'], 1.0)
        self.assertNotIn('concentration', x)

    def test_all_missing_not_evidence(self):
        # Source edges are present, but only outside the complete references.
        x = trace([0,125,250], [300])['motion_before_spi']
        self.assertEqual(x['covered_fraction'], 0)
        self.assertEqual(x['edge_count_histogram'], {'0': 2})
        self.assertEqual(x['phase_by_count'], {})
        self.assertNotIn('concentration', x)


if __name__ == '__main__':
    unittest.main()
