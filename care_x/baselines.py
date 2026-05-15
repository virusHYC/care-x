from __future__ import annotations

import random

from .oracles import weak_test_only_signal
from .repairs import RepairCandidate, post_patch_cycle_defect
from .transports import ProjectGraph, l1_norm


def curvature_score(graph: ProjectGraph, candidate: RepairCandidate) -> float:
    if candidate.kind == "no_repair":
        return 1.0 if l1_norm(graph.cycle_holonomy()) == 0 and not graph.semantic_defect_edges() else 0.0
    if not graph.edge_by_id(candidate.edge_id).in_main_cycle:
        return 0.0
    before = l1_norm(graph.cycle_holonomy())
    after = post_patch_cycle_defect(graph, candidate)
    return float(max(0, before - after))


def edge_change_score(graph: ProjectGraph, candidate: RepairCandidate) -> float:
    if candidate.kind == "no_repair":
        return 0.5 if graph.no_repair_expected else 0.0
    edge = graph.edge_by_id(candidate.edge_id)
    return 1.0 / (1.0 + edge.source)


def random_score(graph: ProjectGraph, candidate: RepairCandidate) -> float:
    return random.Random(f"{graph.seed}:{candidate.candidate_id}").random()


def baseline_score(method: str, graph: ProjectGraph, candidate: RepairCandidate) -> float:
    if method == "curvature_only":
        return curvature_score(graph, candidate)
    if method == "test_only":
        return weak_test_only_signal(graph, candidate)
    if method == "edge_change":
        return edge_change_score(graph, candidate)
    if method == "random":
        return random_score(graph, candidate)
    raise ValueError(method)
