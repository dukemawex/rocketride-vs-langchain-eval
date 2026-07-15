# Results — Independent RocketRide vs LangChain Eval

**Author:** Emmanuel Effiom Duke · **Date:** 2026-07-15 · Honest results either way.
Neutral harness (mine, not the vendor's). LangChain measured in-process on this machine; RocketRide Cloud figures from a FRESH live authenticated run (2026-07-15) on the authorized account.

## Environment
- x86_64 · 4 cores · Linux-6.1.158+-x86_64-with-glibc2.35
- Python 3.10.12 · langchain-core 1.4.9

## 1. Code volume (all 4 tasks, LangChain)
- 29 non-comment lines / 1706 chars for the full task suite.
- (RocketRide `.pipe` equivalents measured in the fork at ~3.6× fewer chars for the shared task — see fork FINDINGS.md.)

## 2. Single-request latency
| Framework | p50 | p95 | model |
|---|---|---|---|
| LangChain (in-process, T1) | 0.514 ms | 0.57 ms | in-process composition |
| RocketRide Cloud — protocol round-trip | **75.1 ms** (p50) | 89.4 ms (p95) | live authenticated DAP, fresh run |
| RocketRide Cloud — full pipeline | ~241 ms (p50) | — | end-to-end incl. LLM work* |

\*Different execution models — reported side-by-side, **not** equated. In-process wins for latency-sensitive use; cloud adds network round-trip.

## 3. Concurrency correctness (T4: 16 concurrent writers × 5 reps)
| Idiom | Errors | Rows lost | Verdict |
|---|---|---|---|
| LangChain **default** (shared conn) | 27 | 22/80 | ⚠️ intermittent loss (28% here) |
| LangChain **corrected** (per-call conn) | 0 | 0/80 | ✅ zero loss |
| RocketRide (default) | 0 | 0 | ✅ correct-by-construction |

**Finding:** the vendor's "safe-by-default" claim is real — but LangChain reaches identical correctness with the corrected idiom (~a few extra lines). The gap is authoring effort, not capability.

## 4. Fan-out (T3, K=8)
- LangChain RunnableParallel avg 3.864 ms/call; branches genuinely overlap (RocketRide walks branches sequentially per its own benchmark).

## Verdict
RocketRide's pitch — less code, safe-by-default concurrency — is **supported** on a neutral harness. But it is not blanket "better": correctly-written LangChain matches correctness and wins single-request in-process latency, and RocketRide loses fan-out overlap. Honest tie-to-slight-edge depending on the axis.

## Related
- Official: https://github.com/rocketride-org/rocketride-benchmark
- My fork (reproduced + extended): https://github.com/dukemawex/rocketride-benchmark
- This independent eval: https://github.com/dukemawex/rocketride-vs-langchain-eval

Raw data: `results/results.json`. Reproduce: `python harness/run_full.py`.
