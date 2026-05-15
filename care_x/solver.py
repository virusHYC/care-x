from __future__ import annotations

from .baselines import baseline_score, curvature_score
from .metrics import reciprocal_rank, summarize_rows, topk_hit
from .oracles import edge_oracle_signal
from .repairs import RepairCandidate, candidate_repairs_case, post_patch_cycle_defect, repair_candidates
from .transports import ProjectGraph, l1_norm


METHODS = ("carex_multi", "curvature_only", "test_only", "edge_change", "random")


def multi_signal_score(graph: ProjectGraph, candidate: RepairCandidate) -> float:
    if candidate.kind == "no_repair":
        if graph.no_repair_expected:
            return 2.0
        return 0.0
    holonomy_gain = curvature_score(graph, candidate)
    oracle = edge_oracle_signal(graph, candidate)
    semantic = 1.0 if candidate.edge_id in graph.semantic_defect_edges() else 0.0
    repair_validity = 1.0 if post_patch_cycle_defect(graph, candidate) == 0 and graph.cycle_holonomy() != tuple(0 for _ in range(graph.dim)) else 0.0
    return 0.45 * holonomy_gain + 0.35 * oracle + 0.15 * semantic + 0.05 * repair_validity


def score_candidate(method: str, graph: ProjectGraph, candidate: RepairCandidate) -> float:
    if method == "carex_multi":
        return multi_signal_score(graph, candidate)
    return baseline_score(method, graph, candidate)


def rank_case(graph: ProjectGraph, method: str) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for candidate in repair_candidates(graph):
        rows.append(
            {
                "candidate": candidate.to_dict(),
                "edge_id": candidate.edge_id,
                "score": score_candidate(method, graph, candidate),
                "repairs_case": candidate_repairs_case(graph, candidate),
                "post_patch_cycle_defect": post_patch_cycle_defect(graph, candidate),
            }
        )
    return sorted(rows, key=lambda row: (-float(row["score"]), str(row["edge_id"])))


def evaluate_case(graph: ProjectGraph) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for method in METHODS:
        ranking = rank_case(graph, method)
        ranked_edge_ids = [str(row["edge_id"]) for row in ranking]
        labels = list(graph.true_repairs)
        rows.append(
            {
                "case_id": graph.case_id,
                "seed": graph.seed,
                "fixture": graph.fixture,
                "method": method,
                "top_ranked_edge": ranked_edge_ids[0],
                "top3": ranked_edge_ids[:3],
                "true_repairs": labels,
                "top3_hit": topk_hit(ranked_edge_ids, labels, 3),
                "reciprocal_rank": reciprocal_rank(ranked_edge_ids, labels),
                "cycle_holonomy_l1": l1_norm(graph.cycle_holonomy()),
                "semantic_defect": bool(graph.semantic_defect_edges()),
                "ranking": ranking,
            }
        )
    return rows


def evaluate_cases(cases: list[ProjectGraph]) -> dict[str, object]:
    rows: list[dict[str, object]] = []
    for graph in cases:
        rows.extend(evaluate_case(graph))
    summary = summarize_rows(rows)
    methods = summary["methods"]
    multi = methods["carex_multi"]
    gauge_rows = [row for row in rows if row["fixture"] == "gauge_refactor" and row["method"] == "carex_multi"]
    semantic_rows = [row for row in rows if row["fixture"] == "semantic_invisibility" and row["method"] == "carex_multi"]
    semantic_curvature = [row for row in rows if row["fixture"] == "semantic_invisibility" and row["method"] == "curvature_only"]
    gate_reasons: list[str] = []
    if multi["top3_recall"] < 0.80:
        gate_reasons.append("Top-3 recall below 0.80")
    if multi["no_repair_false_positive_rate"] > 0.10:
        gate_reasons.append("no-repair false-positive rate above 0.10")
    gauge_pass = all(bool(row["top3_hit"]) for row in gauge_rows)
    if not gauge_pass:
        gate_reasons.append("gauge-refactor fixture failed")
    semantic_pass = all(bool(row["top3_hit"]) for row in semantic_rows) and not all(bool(row["top3_hit"]) for row in semantic_curvature)
    if not semantic_pass:
        gate_reasons.append("semantic-invisibility fixture failed")
    if multi["mean_reciprocal_rank"] <= methods["curvature_only"]["mean_reciprocal_rank"]:
        gate_reasons.append("multi-signal did not beat curvature-only")
    if multi["mean_reciprocal_rank"] <= methods["test_only"]["mean_reciprocal_rank"]:
        gate_reasons.append("multi-signal did not beat test-only")
    decision = "stage1_pass" if not gate_reasons else "diagnose_stage1_failure"
    return {
        "decision": decision,
        "gate_pass": not gate_reasons,
        "gate_reasons": gate_reasons,
        "gauge_refactor_fixture_pass": gauge_pass,
        "semantic_invisibility_fixture_pass": semantic_pass,
        "multi_signal_beats_curvature_only": multi["mean_reciprocal_rank"] > methods["curvature_only"]["mean_reciprocal_rank"],
        "multi_signal_beats_test_only": multi["mean_reciprocal_rank"] > methods["test_only"]["mean_reciprocal_rank"],
        "summary": summary,
        "rows": rows,
    }
