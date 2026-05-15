from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from care_x.generate import make_case
from care_x.metrics import topk_hit
from care_x.solver import rank_case


class NonuniqueRepairTest(unittest.TestCase):
    def test_nonunique_repair_accepts_set_valued_labels(self) -> None:
        for seed in range(2300, 2310):
            case = make_case(seed, "nonunique_repair")
            self.assertGreater(len(case.true_repairs), 1)
            self.assertEqual(set(case.true_repairs), set(case.cycle_edge_ids))

            ranking = rank_case(case, "carex_multi")
            self.assertTrue(topk_hit(ranking, case.true_repairs, 3))
            self.assertIn(ranking[0]["edge_id"], case.true_repairs)


if __name__ == "__main__":
    unittest.main()
