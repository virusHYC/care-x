from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from care_x.generate import make_case
from care_x.metrics import topk_hit
from care_x.solver import rank_case
from care_x.transports import l1_norm


class SemanticInvisibilityTest(unittest.TestCase):
    def test_semantic_defect_is_invisible_to_curvature_but_visible_to_carex(self) -> None:
        cases = [make_case(seed, "semantic_invisibility") for seed in range(2200, 2210)]

        carex_hits = 0
        curvature_hits = 0
        for case in cases:
            self.assertEqual(l1_norm(case.cycle_holonomy()), 0.0)
            self.assertTrue(case.semantic_defect_edges())

            carex_ranking = rank_case(case, "carex_multi")
            curvature_ranking = rank_case(case, "curvature_only")
            carex_hits += int(topk_hit(carex_ranking, case.true_repairs, 3))
            curvature_hits += int(topk_hit(curvature_ranking, case.true_repairs, 3))

        self.assertEqual(carex_hits, len(cases))
        self.assertLess(curvature_hits, len(cases))


if __name__ == "__main__":
    unittest.main()
