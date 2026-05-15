from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from care_x.generate import make_case
from care_x.metrics import topk_hit
from care_x.solver import rank_case
from care_x.transports import v_sub, l1_norm


class GaugeInvarianceTest(unittest.TestCase):
    def test_gauge_refactor_preserves_holonomy_and_repair_rank(self) -> None:
        for seed in range(2100, 2110):
            original = make_case(seed, "single_edge_defect")
            refactored = make_case(seed, "gauge_refactor")

            self.assertEqual(refactored.fixture, "gauge_refactor")
            self.assertEqual(original.true_repairs, refactored.true_repairs)
            self.assertAlmostEqual(l1_norm(v_sub(original.cycle_holonomy(), refactored.cycle_holonomy())), 0.0)

            ranking = rank_case(refactored, "carex_multi")
            self.assertTrue(topk_hit(ranking, refactored.true_repairs, 3))


if __name__ == "__main__":
    unittest.main()
