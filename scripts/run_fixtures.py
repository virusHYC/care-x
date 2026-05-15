from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from care_x.generate import make_benchmark_cases


FIXTURE_DIR = ROOT / "fixtures"


def main() -> int:
    FIXTURE_DIR.mkdir(parents=True, exist_ok=True)
    cases = make_benchmark_cases(count=50, start_seed=1000)
    summary: dict[str, int] = {}
    for case in cases:
        path = FIXTURE_DIR / f"{case.case_id}.json"
        path.write_text(json.dumps(case.to_dict(), indent=2), encoding="utf-8")
        summary[case.fixture] = summary.get(case.fixture, 0) + 1
    out = {
        "case_count": len(cases),
        "seed_start": 1000,
        "seed_end": 1000 + len(cases) - 1,
        "fixture_counts": summary,
        "fixture_dir": "fixtures",
    }
    (FIXTURE_DIR / "fixture_summary.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
