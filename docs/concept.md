# CARE-X Concept

CARE-X studies repair localization on typed project graphs.

A typed project graph has local data at nodes and compatibility transports along edges. A local update may pass local tests while creating a global inconsistency around a cycle. CARE-X turns this local-to-global failure into a benchmark question:

> Given a project graph and observable diagnostic signals, can a method rank the repair locations that restore global coherence?

The Stage 1 benchmark is synthetic so that ground truth is known. It includes no-repair cases, visible planted edge defects, gauge/refactor cases, semantic-invisibility traps, and nonunique repair labels.

The benchmark compares a multi-signal CARE-X ranking against simpler baselines:

- curvature-only;
- test-only;
- edge-change;
- random.

The present result is a controlled synthetic pass, not a real-code claim.
