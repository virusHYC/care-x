from __future__ import annotations

import random

from .repairs import RepairCandidate
from .transports import ProjectGraph


def edge_oracle_signal(graph: ProjectGraph, candidate: RepairCandidate) -> float:
    if candidate.kind == "no_repair":
        return 1.0 if graph.no_repair_expected else 0.05
    if graph.no_repair_expected:
        return 0.03
    if candidate.edge_id in graph.semantic_defect_edges():
        return 1.0
    residual = graph.edge_residual_l1(candidate.edge_id)
    if residual:
        return min(1.0, 0.55 + 0.25 * residual)
    edge = graph.edge_by_id(candidate.edge_id)
    return 0.18 if edge.in_main_cycle else 0.10 + 0.03 * random.Random(graph.seed + edge.source * 37 + edge.target).random()


def weak_test_only_signal(graph: ProjectGraph, candidate: RepairCandidate) -> float:
    if candidate.kind == "no_repair":
        return 0.9 if graph.no_repair_expected else 0.15
    if graph.no_repair_expected:
        return 0.12
    edge = graph.edge_by_id(candidate.edge_id)
    # The test-only baseline sees that cycle edges affect checks, but it does
    # not get privileged access to the planted repair label.
    return 0.66 if edge.in_main_cycle else 0.18


def semantic_oracle_pass(graph: ProjectGraph) -> bool:
    if graph.fixture != "semantic_invisibility":
        return True
    return bool(graph.semantic_defect_edges())
