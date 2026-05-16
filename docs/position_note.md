# CARE-X: Local Fixes, Global Failures, And The Geometry Of Software Repair

**Subtitle:** A research position note on coherence-aware repair localization in typed project graphs.

## Abstract

Large systems fail because local fixes do not automatically compose. A patch can pass local tests, local type checks, and local review while introducing a global inconsistency elsewhere in the project. CARE-X studies this failure mode as a graph problem: components are nodes, compatibility promises are edges, and some failures live on cycles rather than on isolated files.

This note presents CARE-X as a synthetic benchmark and mathematical language for local-to-global repair localization. The current evidence is deliberately limited: Stage 1 passes on controlled synthetic typed project graphs. The next step is not to claim production readiness, but to build real extractors and stronger baselines.

## 1. The Problem

Industrial software is no longer a small program with a single control flow. It is often a graph of services, schemas, generated clients, tests, deployment flags, proofs, documentation, ownership boundaries, and AI-generated patches.

In such systems, local correctness is not enough. A local fix may satisfy the immediate test while breaking a compatibility cycle elsewhere. This is familiar to engineers as regression, integration failure, architecture drift, or "fix one bug, create another."

CARE-X asks whether this can be measured more explicitly:

> Can we evaluate repair methods by whether they preserve global project coherence, not only by whether they pass local checks?

## 2. A Famous Failure Pattern

Knight Capital's 2012 trading incident is a useful industrial warning. The SEC order describes a new deployment related to the Retail Liquidity Program, old Power Peg code that remained callable, an inconsistent deployment across eight servers, and a rapid global failure that produced more than $460 million in losses.

CARE-X does not claim it would have prevented Knight Capital. The point is narrower: the incident shows why local deployment facts, dormant behavior, and global system state must be considered together.

Ariane 5 Flight 501 gives a second classic example. Software behavior reused from Ariane 4 continued under Ariane 5 conditions, where the trajectory produced horizontal velocity values outside the assumptions of the retained software. Again, the lesson is not that CARE-X solves launch-vehicle validation. The lesson is that local reuse assumptions can fail under a changed global system.

## 3. The Mathematical Core

The smallest CARE-X picture is a cycle:

```text
a -> b -> c -> a
```

![Cycle defect](diagrams/cycle_defect.svg)

Let each edge carry a transport:

```text
T_ab : F_a -> F_b
T_bc : F_b -> F_c
T_ca : F_c -> F_a
```

Global coherence asks whether the composite around the cycle is close to the identity:

```text
H = T_ca T_bc T_ab
H = Id
```

In the simplest additive scalar model:

```text
b = a + x_ab
c = b + x_bc
a = c + x_ca
```

Coherence means:

```text
x_ab + x_bc + x_ca = 0
```

A nonzero sum is a cycle defect. Repair localization asks which edge, node, or local state should be changed to remove the defect.

## 4. From Toy Cycle To Project Graph

CARE-X works with typed project graphs:

- nodes are files, services, schemas, modules, proof units, or components;
- edges are compatibility promises;
- fibres are local semantic states;
- transports describe how information moves across edges;
- oracles are tests, contracts, semantic probes, or review signals.

A practical example is:

```text
API schema -> backend type -> frontend client -> API schema
```

Each local edge may look plausible. The backend type may compile, the frontend may build, and the schema may remain syntactically valid. But the full cycle may no longer commute.

## 5. What CARE-X Measures

CARE-X ranks repair candidates in typed project graphs. Stage 1 includes five fixture classes:

- no-repair cases, where false positives should be avoided;
- single-edge visible defects;
- gauge/refactor cases, where representation changes should not be mistaken for real defects;
- semantic-invisibility cases, where curvature-only scoring misses a defect;
- nonunique repairs, where several candidate repairs are valid.

The important idea is not one scoring formula. The important idea is an evidence discipline: a repair-localization method should be tested against local-to-global traps, not only against ordinary local examples.

![Repair pipeline](diagrams/repair_pipeline.svg)

![Validation traps](diagrams/trap_matrix.svg)

## 6. Stage 1 Evidence

The current benchmark uses 50 deterministic synthetic cases over graph sizes from 3 to 12 and fibre dimensions from 1 to 5.

| Method | Top-3 recall | MRR | No-repair FPR |
|---|---:|---:|---:|
| CARE-X multi-signal | 1.00 | 1.00 | 0.00 |
| Curvature-only | 0.62 | 0.54 | 0.00 |
| Test-only | 0.66 | 0.58 | 0.00 |
| Edge-change | 0.22 | 0.23 | 1.00 |
| Random | 0.38 | 0.35 | 1.00 |

This should be read as a controlled synthetic pass. It says the benchmark is executable and the traps are measurable. It does not say CARE-X works on arbitrary real programs.

## 7. What This Does Not Prove

CARE-X does not yet provide:

- an extractor from arbitrary repositories to typed project graphs;
- real bug datasets with ground-truth repair labels;
- proof that cycle defects explain real maintenance failures;
- production-quality patch review;
- new sheaf or gauge theory.

The biggest open risk is extraction. If the graph cannot be built from real domains, the method remains a synthetic benchmark.

## 8. Why AI Makes This Urgent

AI coding agents increase patch velocity. That is useful, but it also increases the need for global review. A coding agent may produce a patch that satisfies the local issue statement while bending a compatibility cycle elsewhere.

CARE-X is therefore positioned as an evaluation and guardrail direction for AI-assisted software work:

> Do not only ask whether a patch fixes the local bug. Ask whether it preserves the project graph.

## 9. Collaboration Agenda

The next useful work is concrete:

- build an extractor for OpenAPI/protobuf, TypeScript monorepos, Lean projects, or service contracts;
- collect patch histories where local fixes caused global failures;
- design stronger baselines;
- add adversarial fixtures;
- test CARE-X against AI coding-agent patches;
- audit the mathematics and remove any language that does not buy computability.

CARE-X should go public now not because it is finished, but because the remaining work requires collaborators who know real project graphs.

## Sources

- SEC order on Knight Capital: https://www.sec.gov/litigation/admin/2013/34-70694.pdf
- NASA Ariane 5 summary: https://sma.nasa.gov/LaunchVehicle/ariane5.html
- Ariane 5 inquiry report: https://cseweb.ucsd.edu/~goguen/courses/230/ariane5report.pdf
- Linux regression study: https://arxiv.org/abs/2411.02091
- Reopened bugs study: https://arxiv.org/abs/2202.08701
- Getafix automated repair: https://arxiv.org/abs/1902.06111
