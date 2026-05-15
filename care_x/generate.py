from __future__ import annotations

import random

from .transports import EdgeTransport, ProjectGraph, Vector, apply_gauge, v_add, v_sub


FIXTURES = (
    "no_repair",
    "single_edge_defect",
    "gauge_refactor",
    "semantic_invisibility",
    "nonunique_repair",
)


def rand_vector(rng: random.Random, dim: int, lo: int = -3, hi: int = 3) -> Vector:
    return tuple(rng.randint(lo, hi) for _ in range(dim))


def defect_vector(seed: int, dim: int) -> Vector:
    axis = seed % dim
    sign = 1 if (seed // max(dim, 1)) % 2 == 0 else -1
    return tuple(sign if index == axis else 0 for index in range(dim))


def base_graph(seed: int, fixture: str) -> ProjectGraph:
    rng = random.Random(seed)
    node_count = 3 + seed % 10
    dim = 1 + (seed // 10) % 5
    potentials = tuple(rand_vector(rng, dim) for _ in range(node_count))
    cycle_edges: list[str] = []
    edges: list[EdgeTransport] = []
    for source in range(node_count):
        target = (source + 1) % node_count
        edge_id = f"e{source:02d}_{target:02d}"
        offset = v_sub(potentials[target], potentials[source])
        edges.append(EdgeTransport(edge_id, source, target, offset, in_main_cycle=True))
        cycle_edges.append(edge_id)
    for source in range(node_count):
        target = (source + 2) % node_count
        if target == source:
            continue
        edge_id = f"c{source:02d}_{target:02d}"
        offset = v_sub(potentials[target], potentials[source])
        edges.append(EdgeTransport(edge_id, source, target, offset, in_main_cycle=False))
    return ProjectGraph(
        case_id=f"{fixture}_{seed}",
        seed=seed,
        fixture=fixture,
        node_count=node_count,
        dim=dim,
        potentials=potentials,
        edges=tuple(edges),
        cycle_edge_ids=tuple(cycle_edges),
        true_repairs=tuple(),
    )


def make_case(seed: int, fixture: str) -> ProjectGraph:
    if fixture not in FIXTURES:
        raise ValueError(f"unknown fixture: {fixture}")
    graph = base_graph(seed, fixture)
    defect_index = seed % len(graph.cycle_edge_ids)
    defect_edge_id = graph.cycle_edge_ids[defect_index]
    delta = defect_vector(seed, graph.dim)
    edges: list[EdgeTransport] = []
    true_repairs: tuple[str, ...] = (defect_edge_id,)
    no_repair_expected = False
    notes = ""

    if fixture == "no_repair":
        true_repairs = ("no_repair",)
        no_repair_expected = True
        notes = "Flat graph; a correct method should prefer no repair."
        return ProjectGraph(**{**graph.to_constructor(), "true_repairs": true_repairs, "no_repair_expected": True, "notes": notes})

    if fixture == "semantic_invisibility":
        for edge in graph.edges:
            edges.append(
                EdgeTransport(
                    edge.edge_id,
                    edge.source,
                    edge.target,
                    edge.offset,
                    semantic_defect=edge.edge_id == defect_edge_id,
                    in_main_cycle=edge.in_main_cycle,
                )
            )
        notes = "Semantic defect with zero transport holonomy; curvature-only should fail."
    else:
        for edge in graph.edges:
            offset = v_add(edge.offset, delta) if edge.edge_id == defect_edge_id else edge.offset
            edges.append(
                EdgeTransport(
                    edge.edge_id,
                    edge.source,
                    edge.target,
                    offset,
                    semantic_defect=False,
                    in_main_cycle=edge.in_main_cycle,
                )
            )
        notes = "Single visible transport defect planted on one cycle edge."

    if fixture == "nonunique_repair":
        true_repairs = tuple(graph.cycle_edge_ids)
        notes = "Any one main-cycle edge can absorb the holonomy; labels are set-valued."

    candidate = ProjectGraph(
        case_id=f"{fixture}_{seed}",
        seed=seed,
        fixture=fixture,
        node_count=graph.node_count,
        dim=graph.dim,
        potentials=graph.potentials,
        edges=tuple(edges),
        cycle_edge_ids=graph.cycle_edge_ids,
        true_repairs=true_repairs,
        no_repair_expected=no_repair_expected,
        source_seed=seed,
        notes=notes,
    )

    if fixture == "gauge_refactor":
        gauges = tuple(rand_vector(random.Random(seed + 100_000 + index), graph.dim, -2, 2) for index in range(graph.node_count))
        return apply_gauge(candidate, gauges, f"{fixture}_{seed}", fixture)
    return candidate


def make_benchmark_cases(count: int = 50, start_seed: int = 1000) -> list[ProjectGraph]:
    cases: list[ProjectGraph] = []
    for index in range(count):
        fixture = FIXTURES[index % len(FIXTURES)]
        cases.append(make_case(start_seed + index, fixture))
    return cases
