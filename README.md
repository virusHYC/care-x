# CARE-X

CARE-X is an early research benchmark for **Coherence-Aware Repair Evaluation** on typed project graphs.

The core question is narrow:

> Can graph/sheaf-style local-to-global diagnostics help localize repairs when local checks pass but a project graph is globally incoherent?

This repository currently contains **Stage 1**: a controlled synthetic benchmark with planted defects, adversarial traps, baselines, saved seeds, machine-readable outputs, tests, figures, and a short report.

## Current Claim

Stage 1 passes on controlled synthetic typed project graphs.

The claim is intentionally limited. CARE-X is not yet a production program analyzer and does not yet accept arbitrary repositories as input. The missing next layer is a domain extractor that turns real artifacts, such as OpenAPI schemas, TypeScript packages, Lean dependency graphs, or service contracts, into typed project graphs.

## What CARE-X Takes As Input

CARE-X operates on a typed project graph:

- nodes: files, services, modules, schemas, proof units, or other project components;
- edges: compatibility promises or transports between components;
- fibres/local states: local semantic objects attached to nodes;
- transports: how local information should translate across edges;
- oracles: tests, contracts, semantic checks, or local evidence signals.

In Stage 1 these graphs are synthetic and generated deterministically from saved seeds.

## What CARE-X Outputs

CARE-X ranks repair candidates and reports benchmark metrics:

- suspected incoherence cycles;
- top repair locations;
- no-repair decisions;
- gauge/refactor trap behavior;
- semantic-invisibility trap behavior;
- baseline comparisons.

## Quickstart

```powershell
python scripts\run_fixtures.py
python scripts\run_benchmark.py
python -m unittest discover -s tests -v
```

Continuous integration may use `python scripts\run_benchmark.py --skip-report` when LaTeX is not installed. That still checks the benchmark gates and machine-readable outputs.

The benchmark writes:

- `fixtures/*.json`
- `results/summary.csv`
- `results/summary.json`
- `results/case_rows.json`
- `results/saved_seeds.json`
- `figures/*.svg`
- `report/carex_stage1_report.pdf`

## Stage 1 Gates

CARE-X Stage 1 passes only if:

- Top-3 recall is at least `0.80`;
- no-repair false-positive rate is at most `0.10`;
- gauge-refactor fixture passes;
- semantic-invisibility fixture passes;
- multi-signal CARE-X beats curvature-only and test-only baselines.

Current checked result:

| Method | Top-3 recall | MRR | No-repair FPR |
|---|---:|---:|---:|
| CARE-X multi-signal | 1.00 | 1.00 | 0.00 |
| Curvature-only | 0.62 | 0.54 | 0.00 |
| Test-only | 0.66 | 0.58 | 0.00 |
| Edge-change | 0.22 | 0.23 | 1.00 |
| Random | 0.38 | 0.35 | 1.00 |

## Scientific Boundary

CARE-X builds on known graph, sheaf, gauge, and repair-localization ideas. The candidate contribution here is not a new theorem of sheaf theory. It is a reproducible benchmark discipline for testing local-to-global repair localization under controlled traps.

Stage 2 should test whether useful typed project graphs can be extracted from a real domain.

Recommended next domains:

1. OpenAPI/protobuf contract graphs.
2. Small TypeScript monorepos.
3. Lean or proof dependency graphs.
4. Microservice compatibility graphs.

## Repository Layout

```text
care_x/       benchmark package
scripts/      fixture and benchmark runners
tests/        unittest gate checks
results/      current machine-readable Stage 1 outputs
figures/      current SVG diagnostic plots
report/       current short PDF report and readback
docs/         concept, limitations, and roadmap
```

## Continuous Integration

See `docs/ci.md` for the intended GitHub Actions checks. The first public push keeps CI as documentation because the publishing token may not have GitHub's `workflow` scope.

## License

MIT.
