from __future__ import annotations

from pathlib import Path


COLORS = {
    "carex_multi": "#2563eb",
    "curvature_only": "#dc2626",
    "test_only": "#16a34a",
    "edge_change": "#d97706",
    "random": "#7c3aed",
}


def write_bar_svg(path: Path, title: str, values: dict[str, float], ylabel: str) -> None:
    width = 900
    height = 520
    left = 110
    base = 410
    chart_h = 290
    bar_w = 100
    gap = 38
    keys = list(values)
    max_value = max(1.0, max(values.values()) if values else 1.0)
    labels = []
    bars = []
    for index, key in enumerate(keys):
        value = values[key]
        x = left + index * (bar_w + gap)
        h = chart_h * value / max_value
        y = base - h
        color = COLORS.get(key, "#334155")
        bars.append(f'<rect x="{x}" y="{y:.1f}" width="{bar_w}" height="{h:.1f}" fill="{color}" opacity="0.86"/>')
        bars.append(f'<text x="{x + bar_w / 2}" y="{y - 10:.1f}" text-anchor="middle" font-family="Arial" font-size="18" fill="#111827">{value:.2f}</text>')
        labels.append(f'<text x="{x + bar_w / 2}" y="448" text-anchor="middle" font-family="Arial" font-size="15" fill="#334155">{key}</text>')
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <rect width="{width}" height="{height}" fill="#f8fafc"/>
  <text x="36" y="46" font-family="Arial" font-size="28" font-weight="700" fill="#111827">{title}</text>
  <text x="36" y="78" font-family="Arial" font-size="16" fill="#475569">{ylabel}</text>
  <line x1="{left - 20}" y1="{base}" x2="{width - 70}" y2="{base}" stroke="#94a3b8" stroke-width="2"/>
  <line x1="{left - 20}" y1="{base}" x2="{left - 20}" y2="{base - chart_h}" stroke="#94a3b8" stroke-width="2"/>
  {''.join(bars)}
  {''.join(labels)}
</svg>
"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(svg, encoding="utf-8")


def write_gate_svg(path: Path, gates: dict[str, bool]) -> None:
    width = 900
    height = 440
    rows = []
    for index, (name, passed) in enumerate(gates.items()):
        y = 105 + index * 58
        color = "#16a34a" if passed else "#dc2626"
        label = "PASS" if passed else "FAIL"
        rows.append(f'<circle cx="70" cy="{y}" r="14" fill="{color}"/>')
        rows.append(f'<text x="100" y="{y + 7}" font-family="Arial" font-size="22" fill="#111827">{name}</text>')
        rows.append(f'<text x="720" y="{y + 7}" font-family="Arial" font-size="20" font-weight="700" fill="{color}">{label}</text>')
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <rect width="{width}" height="{height}" fill="#f8fafc"/>
  <text x="36" y="48" font-family="Arial" font-size="28" font-weight="700" fill="#111827">CARE-X Stage 1 gate status</text>
  {''.join(rows)}
</svg>
"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(svg, encoding="utf-8")
