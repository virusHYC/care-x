# Roadmap

## Stage 1: Synthetic Typed Project Graphs

Status: passed on the current controlled benchmark.

Required evidence:

- Top-3 recall at least 0.80;
- no-repair false-positive rate at most 0.10;
- gauge/refactor trap passes;
- semantic-invisibility trap passes;
- multi-signal ranking beats curvature-only and test-only baselines.

## Stage 2: First Real Extractor

Goal: choose one tractable real domain and define a graph extractor.

Candidate domains:

1. OpenAPI/protobuf contract graphs.
2. Small TypeScript monorepos.
3. Lean or proof dependency graphs.
4. Microservice compatibility graphs.

Stage 2 should not begin with arbitrary repositories. It should begin where fibres and transports are computable.

## Stage 3: Agent Patch Evaluation

Goal: evaluate whether CARE-X helps review or reject patches proposed by AI coding agents.

Required evidence:

- real or semi-real patch cases;
- ordinary tests/static analysis as baselines;
- false-positive analysis;
- human-readable repair explanations.
