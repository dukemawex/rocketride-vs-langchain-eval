# Pre-Registered Methodology

*Committed before running any measurement, to prevent metric-gaming.*

## Principle
The most natural metric is usually the most gameable. This eval fixes **what** is measured and **how each side is implemented** in advance, and reports results honestly regardless of who wins.

## Task suite (identical for both frameworks)
1. **T1 — single transform pipeline:** input → 3 chained LLM/transform steps → structured output.
2. **T2 — stateful write:** pipeline that persists a record to SQLite mid-run.
3. **T3 — fan-out:** run K independent branches and aggregate.
4. **T4 — concurrent writers:** N pipelines writing to shared state simultaneously.

## Metrics & how measured
- **Code volume:** non-blank lines and characters of the *minimal correct* implementation of each task, both sides. Report the code inline.
- **Latency:** 200 warm iterations per task; report p50/p95. Measured in-process for LangChain; for RocketRide Cloud, end-to-end incl. network (noted separately — not compared to in-process as if equal).
- **Concurrency correctness (T4):** run 5 reps × N=16 writers; count errors and silently-lost rows. Test BOTH the default idiom AND the corrected idiom (per-call connection) for each framework.
- **Fan-out (T3):** wall-clock with K=8 branches; report whether branches truly overlap.
- **Cost:** provider $ per 1k calls at listed rates.

## Fair-implementation rules
- Each side written idiomatically by its own best practice — no strawmen.
- No framework-specific tuning that the other isn't allowed.
- In-process vs cloud latency reported side-by-side but **explicitly labeled** as different execution models, never conflated.
- Environment (CPU, OS, versions) recorded with every result.

## Success/failure of a claim
A vendor claim is "supported" only if it holds under this neutral harness with fair implementations. Overstated claims (e.g. failure severity) are reported with the measured magnitude, not the vendor's framing.

## Environment
Recorded per-run in `results/env.json` (CPU, cores, OS, Python, framework versions, engine version).
