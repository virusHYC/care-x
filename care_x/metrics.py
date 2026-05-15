from __future__ import annotations

from collections import defaultdict
from typing import Iterable


def _edge_id(item: object) -> str:
    if isinstance(item, dict):
        return str(item["edge_id"])
    return str(item)


def topk_hit(ranked_edge_ids: list[object], labels: Iterable[str], k: int = 3) -> bool:
    label_set = set(labels)
    return bool(label_set.intersection(_edge_id(item) for item in ranked_edge_ids[:k]))


def reciprocal_rank(ranked_edge_ids: list[object], labels: Iterable[str]) -> float:
    label_set = set(labels)
    for index, item in enumerate(ranked_edge_ids, start=1):
        if _edge_id(item) in label_set:
            return 1.0 / index
    return 0.0


def summarize_rows(rows: list[dict[str, object]]) -> dict[str, object]:
    by_method: dict[str, list[dict[str, object]]] = defaultdict(list)
    for row in rows:
        by_method[str(row["method"])].append(row)
    methods: dict[str, dict[str, float]] = {}
    for method, method_rows in by_method.items():
        n = max(1, len(method_rows))
        top3 = sum(1 for row in method_rows if row["top3_hit"]) / n
        mrr = sum(float(row["reciprocal_rank"]) for row in method_rows) / n
        no_rows = [row for row in method_rows if row["fixture"] == "no_repair"]
        false_positive = 0.0
        if no_rows:
            false_positive = sum(1 for row in no_rows if row["top_ranked_edge"] != "no_repair") / len(no_rows)
        methods[method] = {
            "case_count": float(n),
            "top3_recall": top3,
            "mean_reciprocal_rank": mrr,
            "no_repair_false_positive_rate": false_positive,
        }
    return {"methods": methods}
