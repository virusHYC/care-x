from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from care_x.generate import make_case
from care_x.solver import evaluate_cases, rank_case


class NoRepairFalsePositiveTest(unittest.TestCase):
    def test_no_repair_cases_choose_no_repair(self) -> None:
        cases = [make_case(seed, "no_repair") for seed in range(2000, 2020)]
        result = evaluate_cases(cases)
        multi = result["summary"]["methods"]["carex_multi"]

        self.assertLessEqual(multi["no_repair_false_positive_rate"], 0.10)
        for case in cases:
            self.assertEqual(rank_case(case, "carex_multi")[0]["edge_id"], "no_repair")


if __name__ == "__main__":
    unittest.main()
