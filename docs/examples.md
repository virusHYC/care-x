# Examples And Running Intuitions

CARE-X is motivated by systems where a local update appears valid but a larger compatibility cycle fails.

## Toy Cycle

The smallest model is:

```text
a -> b -> c -> a
```

Each edge carries a transport rule. In an additive scalar model, coherence means:

```text
x_ab + x_bc + x_ca = 0
```

A nonzero sum is a cycle defect. The repair-localization problem is to rank which edge, node, or local state should be changed.

## API / Backend / Frontend Cycle

A practical software cycle is:

```text
API schema -> backend type -> frontend client -> API schema
```

A local patch may update the backend type and pass backend tests, while the generated client or API contract is now inconsistent with the full round trip. CARE-X treats this as a typed project graph rather than as isolated files.

## Knight Capital 2012

Knight Capital is a famous example of an update/deployment interacting with dormant system behavior. The SEC order describes how a new Retail Liquidity Program deployment interacted with old Power Peg code on one of eight servers, leading to millions of orders and a loss of more than $460 million.

CARE-X does not claim it could have prevented this incident. The point is narrower: the incident is a vivid example of local deployment state, legacy behavior, server-level inconsistency, and global system consequences.

Source: https://www.sec.gov/litigation/admin/2013/34-70694.pdf

## Ariane 5 Flight 501

Ariane 5 Flight 501 is a famous software reuse failure. The inquiry report explains that software behavior retained from Ariane 4 operated under Ariane 5 flight conditions, where horizontal velocity values differed enough to trigger failure.

Again, CARE-X does not claim this example is a direct typed-project-graph benchmark. It illustrates the same abstract pattern: local reuse assumptions may fail under a new global trajectory.

Sources:

- https://sma.nasa.gov/LaunchVehicle/ariane5.html
- https://cseweb.ucsd.edu/~goguen/courses/230/ariane5report.pdf

## CARE-X Synthetic Fixtures

Stage 1 contains controlled fixtures:

- `no_repair`: the graph is coherent and the method should avoid false positives.
- `single_edge_defect`: one transport edge is visibly wrong.
- `gauge_refactor`: the representation changes, but the underlying coherence signal should be invariant.
- `semantic_invisibility`: a defect is invisible to curvature-only scoring and requires an oracle signal.
- `nonunique_repair`: several repairs are valid, so the label is set-valued.

These examples are deliberately small. Their purpose is not realism; their purpose is to make failure modes measurable.
