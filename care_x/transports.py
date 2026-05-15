from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


Vector = tuple[int, ...]


def v_add(a: Vector, b: Vector) -> Vector:
    return tuple(x + y for x, y in zip(a, b))


def v_sub(a: Vector, b: Vector) -> Vector:
    return tuple(x - y for x, y in zip(a, b))


def v_neg(a: Vector) -> Vector:
    return tuple(-x for x in a)


def v_scale(a: Vector, k: int) -> Vector:
    return tuple(k * x for x in a)


def v_zero(dim: int) -> Vector:
    return tuple(0 for _ in range(dim))


def l1_norm(a: Vector) -> int:
    return sum(abs(x) for x in a)


def vector_to_list(v: Vector) -> list[int]:
    return list(v)


def vector_from_iter(row: Iterable[int]) -> Vector:
    return tuple(int(x) for x in row)


@dataclass(frozen=True)
class EdgeTransport:
    edge_id: str
    source: int
    target: int
    offset: Vector
    semantic_defect: bool = False
    in_main_cycle: bool = False

    def apply(self, value: Vector) -> Vector:
        return v_add(value, self.offset)

    def to_dict(self) -> dict[str, object]:
        return {
            "edge_id": self.edge_id,
            "source": self.source,
            "target": self.target,
            "offset": vector_to_list(self.offset),
            "semantic_defect": self.semantic_defect,
            "in_main_cycle": self.in_main_cycle,
        }


@dataclass(frozen=True)
class ProjectGraph:
    case_id: str
    seed: int
    fixture: str
    node_count: int
    dim: int
    potentials: tuple[Vector, ...]
    edges: tuple[EdgeTransport, ...]
    cycle_edge_ids: tuple[str, ...]
    true_repairs: tuple[str, ...]
    no_repair_expected: bool = False
    source_seed: int | None = None
    notes: str = ""

    def edge_by_id(self, edge_id: str) -> EdgeTransport:
        for edge in self.edges:
            if edge.edge_id == edge_id:
                return edge
        raise KeyError(edge_id)

    def cycle_edges(self) -> list[EdgeTransport]:
        return [self.edge_by_id(edge_id) for edge_id in self.cycle_edge_ids]

    def cycle_holonomy(self) -> Vector:
        value = v_zero(self.dim)
        for edge in self.cycle_edges():
            value = edge.apply(value)
        return value

    def semantic_defect_edges(self) -> tuple[str, ...]:
        return tuple(edge.edge_id for edge in self.edges if edge.semantic_defect)

    def edge_residual(self, edge_id: str) -> Vector:
        edge = self.edge_by_id(edge_id)
        expected = v_sub(self.potentials[edge.target], self.potentials[edge.source])
        return v_sub(edge.offset, expected)

    def edge_residual_l1(self, edge_id: str) -> int:
        return l1_norm(self.edge_residual(edge_id))

    def to_dict(self) -> dict[str, object]:
        return {
            "case_id": self.case_id,
            "seed": self.seed,
            "fixture": self.fixture,
            "node_count": self.node_count,
            "dim": self.dim,
            "potentials": [vector_to_list(row) for row in self.potentials],
            "edges": [edge.to_dict() for edge in self.edges],
            "cycle_edge_ids": list(self.cycle_edge_ids),
            "true_repairs": list(self.true_repairs),
            "no_repair_expected": self.no_repair_expected,
            "source_seed": self.source_seed,
            "cycle_holonomy": vector_to_list(self.cycle_holonomy()),
            "cycle_holonomy_l1": l1_norm(self.cycle_holonomy()),
            "semantic_defect_edges": list(self.semantic_defect_edges()),
            "notes": self.notes,
        }

    def to_constructor(self) -> dict[str, object]:
        return {
            "case_id": self.case_id,
            "seed": self.seed,
            "fixture": self.fixture,
            "node_count": self.node_count,
            "dim": self.dim,
            "potentials": self.potentials,
            "edges": self.edges,
            "cycle_edge_ids": self.cycle_edge_ids,
            "true_repairs": self.true_repairs,
            "no_repair_expected": self.no_repair_expected,
            "source_seed": self.source_seed,
            "notes": self.notes,
        }


def apply_gauge(graph: ProjectGraph, gauges: tuple[Vector, ...], case_id: str, fixture: str) -> ProjectGraph:
    edges: list[EdgeTransport] = []
    for edge in graph.edges:
        offset = v_add(v_sub(gauges[edge.target], gauges[edge.source]), edge.offset)
        edges.append(
            EdgeTransport(
                edge.edge_id,
                edge.source,
                edge.target,
                offset,
                semantic_defect=edge.semantic_defect,
                in_main_cycle=edge.in_main_cycle,
            )
        )
    potentials = tuple(v_add(potential, gauges[index]) for index, potential in enumerate(graph.potentials))
    return ProjectGraph(
        case_id=case_id,
        seed=graph.seed,
        fixture=fixture,
        node_count=graph.node_count,
        dim=graph.dim,
        potentials=potentials,
        edges=tuple(edges),
        cycle_edge_ids=graph.cycle_edge_ids,
        true_repairs=graph.true_repairs,
        no_repair_expected=graph.no_repair_expected,
        source_seed=graph.seed,
        notes="Gauge-refactor version of the planted-defect case; holonomy should be invariant.",
    )
