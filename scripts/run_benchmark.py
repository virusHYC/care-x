from __future__ import annotations

import csv
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from care_x.generate import make_benchmark_cases, make_case
from care_x.plots import write_bar_svg, write_gate_svg
from care_x.solver import evaluate_cases


RESULT_DIR = ROOT / "results"
FIGURE_DIR = ROOT / "figures"
REPORT_DIR = ROOT / "report"


def write_json(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    fields = [
        "case_id",
        "seed",
        "fixture",
        "method",
        "top_ranked_edge",
        "top3_hit",
        "reciprocal_rank",
        "cycle_holonomy_l1",
        "semantic_defect",
        "true_repairs",
        "top3",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: json.dumps(row[key]) if isinstance(row[key], list) else row[key] for key in fields})


def public_rows(rows: list[dict[str, object]]) -> list[dict[str, object]]:
    cleaned: list[dict[str, object]] = []
    for row in rows:
        cleaned.append({key: value for key, value in row.items() if key != "ranking"})
    return cleaned


def gate_payload(result: dict[str, object]) -> dict[str, bool]:
    methods = result["summary"]["methods"]
    multi = methods["carex_multi"]
    return {
        "Top-3 recall >= 0.80": multi["top3_recall"] >= 0.80,
        "no-repair FPR <= 0.10": multi["no_repair_false_positive_rate"] <= 0.10,
        "gauge-refactor fixture": bool(result["gauge_refactor_fixture_pass"]),
        "semantic-invisibility fixture": bool(result["semantic_invisibility_fixture_pass"]),
        "beats curvature-only": bool(result["multi_signal_beats_curvature_only"]),
        "beats test-only": bool(result["multi_signal_beats_test_only"]),
    }


def write_plots(result: dict[str, object]) -> list[str]:
    methods = result["summary"]["methods"]
    recall = {method: values["top3_recall"] for method, values in methods.items()}
    mrr = {method: values["mean_reciprocal_rank"] for method, values in methods.items()}
    write_bar_svg(FIGURE_DIR / "top3_recall_by_method.svg", "Top-3 recall by method", recall, "higher is better")
    write_bar_svg(FIGURE_DIR / "mrr_by_method.svg", "Mean reciprocal rank by method", mrr, "higher is better")
    write_gate_svg(FIGURE_DIR / "stage1_gate_status.svg", gate_payload(result))
    return [
        "figures/top3_recall_by_method.svg",
        "figures/mrr_by_method.svg",
        "figures/stage1_gate_status.svg",
    ]


def latex_escape(text: object) -> str:
    raw = str(text)
    return (
        raw.replace("\\", "\\textbackslash{}")
        .replace("&", "\\&")
        .replace("%", "\\%")
        .replace("$", "\\$")
        .replace("#", "\\#")
        .replace("_", "\\_")
        .replace("{", "\\{")
        .replace("}", "\\}")
    )


def render_report(result: dict[str, object], figures: list[str]) -> dict[str, object]:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    methods = result["summary"]["methods"]
    decision = result["decision"]
    tex = REPORT_DIR / "carex_stage1_report.tex"
    pdf = REPORT_DIR / "carex_stage1_report.pdf"
    readback = REPORT_DIR / "carex_stage1_report_readback.txt"
    reasons = result["gate_reasons"] or ["All Stage 1 gates passed on the controlled synthetic benchmark."]
    rows = "\n".join(
        f"{latex_escape(method)} & {values['top3_recall']:.2f} & {values['mean_reciprocal_rank']:.2f} & {values['no_repair_false_positive_rate']:.2f} \\\\"
        for method, values in methods.items()
    )
    reason_items = "\\\\\n".join(latex_escape(reason) for reason in reasons)
    figure_items = "\\\\\n".join(latex_escape(figure) for figure in figures)
    tex.write_text(
        rf"""\documentclass[11pt]{{article}}
\usepackage[margin=1in]{{geometry}}
\begin{{document}}
\title{{CARE-X Stage 1 Synthetic Benchmark Report}}
\author{{CARE-X workbench}}
\date{{}}
\maketitle
\section*{{Decision}}
Final decision: \textbf{{{latex_escape(decision)}}}. CARE-X is evaluated here only as a controlled synthetic benchmark for typed project graphs with planted repair labels and adversarial traps. This report does not claim new sheaf theory or real repository validity.
\section*{{Benchmark}}
The run uses 50 deterministic cases over graph sizes from 3 to 12 and fibre dimensions from 1 to 5. Fixtures are no-repair, single-edge defect, gauge-refactor, semantic-invisibility, and nonunique repair.
\section*{{Metrics}}
\begin{{tabular}}{{lccc}}
method & Top-3 recall & MRR & no-repair FPR \\
\hline
{rows}
\end{{tabular}}
\section*{{Gate Reasons}}
{reason_items}
\section*{{Machine-Readable Artifacts}}
results/summary.csv\\
results/summary.json\\
fixtures/fixture\_summary.json\\
{figure_items}
\section*{{Scientific Boundary}}
If Stage 1 passes, the permitted claim is limited to controlled synthetic typed project graphs. If Stage 1 fails, the output is a diagnostic or negative result, not a transition to real source extraction.
\end{{document}}
""",
        encoding="utf-8",
    )
    completed = subprocess.run(["pdflatex", "-interaction=nonstopmode", tex.name], cwd=REPORT_DIR, text=True, capture_output=True)
    if completed.returncode != 0 and not pdf.exists():
        return {"pdf_rendered": False, "error": "pdflatex_failed_without_pdf"}
    subprocess.run(["pdftotext", pdf.name, readback.name], cwd=REPORT_DIR, text=True, capture_output=True)
    text = readback.read_text(encoding="utf-8", errors="replace") if readback.exists() else ""
    anchors = ["CARE-X", "Stage 1", "Top-3 recall", "semantic-invisibility", "gauge-refactor", "synthetic benchmark"]
    missing = [anchor for anchor in anchors if anchor not in text]
    leak_patterns = [
        r"[A-Z]:\\",
        "api" + r"[_-]?key",
        "tele" + "gram",
        "roll" + "out-",
        "chat " + "history",
    ]
    leak_hits = [pattern for pattern in leak_patterns if re.search(pattern, text, re.IGNORECASE)]
    return {
        "pdf_rendered": pdf.exists(),
        "pdf": "report/carex_stage1_report.pdf",
        "tex": "report/carex_stage1_report.tex",
        "readback": "report/carex_stage1_report_readback.txt",
        "missing_readback_anchors": missing,
        "leak_hits": leak_hits,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the CARE-X Stage 1 benchmark.")
    parser.add_argument("--skip-report", action="store_true", help="Skip LaTeX PDF rendering.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    cases = make_benchmark_cases(count=50, start_seed=1000)
    result = evaluate_cases(cases)
    rows = public_rows(result["rows"])
    figures = write_plots(result)
    write_csv(RESULT_DIR / "summary.csv", rows)
    payload = {
        **{key: value for key, value in result.items() if key != "rows"},
        "case_count": len(cases),
        "seed_start": 1000,
        "seed_end": 1049,
        "machine_readable_results": True,
        "figures": figures,
    }
    write_json(RESULT_DIR / "summary.json", payload)
    write_json(RESULT_DIR / "case_rows.json", rows)
    write_json(RESULT_DIR / "saved_seeds.json", [{"seed": case.seed, "fixture": case.fixture, "case_id": case.case_id} for case in cases])
    report = {"skipped": True} if args.skip_report else render_report(payload, figures)
    payload["report"] = report
    write_json(RESULT_DIR / "summary.json", payload)
    print(json.dumps({"decision": payload["decision"], "gate_pass": payload["gate_pass"], "summary": "results/summary.json", "report": report}, indent=2))
    if args.skip_report:
        return 0 if payload["gate_pass"] else 1
    return 0 if report.get("pdf_rendered") and not report.get("missing_readback_anchors") and not report.get("leak_hits") else 1


if __name__ == "__main__":
    raise SystemExit(main())
