from __future__ import annotations


FIXTURE_DESCRIPTIONS = {
    "no_repair": "flat graph; correct output is no repair",
    "single_edge_defect": "one visible transport defect on the main cycle",
    "gauge_refactor": "gauge-transformed visible defect; ranking should be invariant",
    "semantic_invisibility": "zero holonomy but semantic oracle defect",
    "nonunique_repair": "cycle holonomy can be absorbed by any main-cycle edge",
}


def fixture_description(name: str) -> str:
    return FIXTURE_DESCRIPTIONS[name]
