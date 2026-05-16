# Collaboration Agenda

CARE-X is ready for collaborators because the Stage 1 synthetic benchmark is executable, but the real research question is still open:

> Can useful typed project graphs be extracted from real engineering domains?

## Researchers

Useful research collaborations:

- applied sheaf theory and graph signal processing: audit the mathematical language and propose better invariants;
- program analysis and automated repair: define stronger baselines and repair-localization metrics;
- software architecture and technical debt: identify realistic local-to-global failure modes;
- empirical software engineering: connect CARE-X to patch histories, regressions, and reopened bugs;
- AI-agent evaluation: test whether global-coherence traps improve coding-agent review.

## Engineers

Useful engineering collaborations:

- implement extractors for OpenAPI/protobuf, TypeScript monorepos, Lean projects, or service contracts;
- design small real-world benchmark cases with known repair labels;
- add adversarial fixtures where local tests pass but global contracts fail;
- integrate CARE-X scoring into patch review or CI as an experimental diagnostic;
- improve explanations so ranked repair candidates are useful to humans.

## What We Need Most

The highest-value next artifact is not another essay. It is one domain extractor plus a small real or semi-real benchmark:

```text
real artifact / patch
        -> typed project graph
        -> CARE-X scoring
        -> ranked repair candidates
        -> comparison with tests/static analysis/baselines
```

Recommended first domains:

1. OpenAPI/protobuf contract graphs.
2. Small TypeScript monorepos.
3. Lean/proof dependency graphs.
4. Microservice compatibility graphs.

## What Would Falsify The Direction

CARE-X should be considered weak or failed if:

- no useful typed project graph can be extracted from real domains;
- simple baselines match or beat CARE-X on fair benchmarks;
- the method produces many false positives on no-repair or refactor cases;
- the explanations are not useful to engineers;
- the synthetic traps do not correspond to real maintenance risks.
