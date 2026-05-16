# CARE-X

**CARE-X** is a research prototype and synthetic benchmark for **Coherence-Aware Repair Evaluation**.

The simple problem is this:

> Large systems fail because local fixes do not automatically compose.

In a large codebase, service graph, proof graph, or AI-assisted project, a patch can look correct locally while creating a distant global inconsistency. CARE-X studies this failure mode as a graph problem: local components are nodes, compatibility promises are edges, and global failures often appear on cycles.

CARE-X is not yet a production program analyzer. The current repository contains Stage 1: a controlled synthetic benchmark for typed project graphs with planted repair labels, adversarial traps, baselines, saved seeds, tests, figures, and a short report.

## Why This Matters

Modern software is increasingly maintained by teams, automation, and AI coding agents. More patches will be proposed faster. That makes one old problem sharper: local checks, local tests, and local reviews may miss global incoherence.

CARE-X asks:

> Can we evaluate repair methods by whether they preserve global project coherence, not only by whether they pass local checks?

## The Mathematical Core

The smallest model is a cycle:

```text
a -> b -> c -> a
```

![Cycle defect](docs/diagrams/cycle_defect.svg)

Each edge transports information from one local component to the next. If the transports are coherent, going around the cycle returns to where we started. In an additive toy model:

```text
x_ab + x_bc + x_ca = 0
```

If instead:

```text
x_ab + x_bc + x_ca != 0
```

then the cycle has a global defect. CARE-X asks which edge, node, or local repair candidate most plausibly explains that defect.

## What CARE-X Takes As Input

CARE-X operates on a **typed project graph**:

- nodes: files, services, modules, schemas, proof units, or other project components;
- edges: compatibility promises between components;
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

## Current Evidence

Stage 1 passes on controlled synthetic typed project graphs.

| Method | Top-3 recall | MRR | No-repair FPR |
|---|---:|---:|---:|
| CARE-X multi-signal | 1.00 | 1.00 | 0.00 |
| Curvature-only | 0.62 | 0.54 | 0.00 |
| Test-only | 0.66 | 0.58 | 0.00 |
| Edge-change | 0.22 | 0.23 | 1.00 |
| Random | 0.38 | 0.35 | 1.00 |

This result is synthetic-only. It shows that the benchmark idea is executable and that the traps are testable. It does not show that CARE-X works on arbitrary real repositories.

## Quickstart

```powershell
python scripts\run_fixtures.py
python scripts\run_benchmark.py
python -m unittest discover -s tests -v
```

For environments without LaTeX:

```powershell
python scripts\run_benchmark.py --skip-report
```

The benchmark writes:

- `fixtures/*.json`
- `results/summary.csv`
- `results/summary.json`
- `results/case_rows.json`
- `results/saved_seeds.json`
- `figures/*.svg`
- `report/carex_stage1_report.pdf`

## What This Does Not Claim

CARE-X does not yet:

- accept arbitrary source-code repositories as raw input;
- extract typed project graphs from real systems;
- prove that real-world bugs can be localized by cycle defects alone;
- claim new sheaf or gauge theory.

The next research risk is extraction. If useful typed project graphs cannot be extracted from real domains, CARE-X remains a synthetic benchmark.

## How To Collaborate

The most useful collaborations are concrete:

- build graph extractors for OpenAPI/protobuf, TypeScript monorepos, Lean projects, or service contracts;
- provide real patch histories where local fixes created global failures;
- propose stronger baselines and adversarial fixtures;
- connect CARE-X to AI coding-agent review workflows;
- audit the mathematics: what is genuinely sheaf/gauge structure, and what is useful engineering language?

See:

- `docs/position_note.md`
- `docs/examples.md`
- `docs/collaboration.md`
- `paper/carex_position_note.pdf`

## Repository Layout

```text
care_x/       benchmark package
scripts/      fixture and benchmark runners
tests/        unittest gate checks
results/      current machine-readable Stage 1 outputs
figures/      current SVG diagnostic plots
report/       current short benchmark report and readback
docs/         position note, examples, limitations, roadmap
paper/        LaTeX/PDF position note
```

## License

MIT.
