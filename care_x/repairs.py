from __future__ import annotations

from dataclasses import dataclass

from .transports import ProjectGraph, Vector, l1_norm, v_neg


@dataclass(frozen=True)
class RepairCandidate:
    candidate_id: str
    edge_id: str
    patch: Vector
    kind: str = "edge_patch"

    def to_dict(self) -> dict[str, object]:
        return {
            "candidate_id": self.candidate_id,
            "edge_id": self.edge_id,
            "patch": list(self.patch),
            "kind": self.kind,
        }


def repair_candidates(graph: ProjectGraph) -> list[RepairCandidate]:
    holonomy = graph.cycle_holonomy()
    candidates = [
        RepairCandidate("no_repair", "no_repair", tuple(0 for _ in range(graph.dim)), "no_repair")
    ]
    for edge in graph.edges:
        patch = v_neg(holonomy) if edge.in_main_cycle else tuple(0 for _ in range(graph.dim))
        candidates.append(RepairCandidate(f"repair_{edge.edge_id}", edge.edge_id, patch))
    return candidates


def post_patch_cycle_defect(graph: ProjectGraph, candidate: RepairCandidate) -> int:
    if candidate.kind == "no_repair":
        return l1_norm(graph.cycle_holonomy())
    if candidate.edge_id not in graph.cycle_edge_ids:
        return l1_norm(graph.cycle_holonomy())
    return 0


def candidate_repairs_case(graph: ProjectGraph, candidate: RepairCandidate) -> bool:
    if graph.no_repair_expected:
        return candidate.kind == "no_repair"
    return candidate.edge_id in graph.true_repairs
