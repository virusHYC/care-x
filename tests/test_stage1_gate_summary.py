from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from care_x.generate import make_benchmark_cases
from care_x.solver import evaluate_cases


class Stage1GateSummaryTest(unittest.TestCase):
    def test_controlled_benchmark_returns_explicit_decision(self) -> None:
        result = evaluate_cases(make_benchmark_cases(count=50, start_seed=1000))
        multi = result["summary"]["methods"]["carex_multi"]

        self.assertIn(result["decision"], {"stage1_pass", "negative_result", "diagnose_stage1_failure"})
        self.assertGreaterEqual(multi["top3_recall"], 0.80)
        self.assertLessEqual(multi["no_repair_false_positive_rate"], 0.10)
        self.assertTrue(result["gauge_refactor_fixture_pass"])
        self.assertTrue(result["semantic_invisibility_fixture_pass"])
        self.assertTrue(result["multi_signal_beats_curvature_only"])
        self.assertTrue(result["multi_signal_beats_test_only"])


if __name__ == "__main__":
    unittest.main()
