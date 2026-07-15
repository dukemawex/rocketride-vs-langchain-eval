# RocketRide vs LangChain — Independent Evaluation

**Author:** Emmanuel Effiom Duke ([duker.me](https://duker.me) · [github.com/dukemawex](https://github.com/dukemawex))

An **independent, from-scratch** benchmark of [RocketRide](https://cloud.rocketride.ai) vs [LangChain](https://github.com/langchain-ai/langchain) for building stateful LLM/data pipelines. This repo does **not** use RocketRide's benchmark harness — it is a neutral head-to-head with a pre-registered methodology, so results are reproducible and not tuned to either framework's pitch.

## Why a separate repo
The vendor benchmark ships with all results pre-filled in RocketRide's favor. This eval was written independently to test the *same claims they make* on a *neutral harness I control*, reporting honest results either way.

## Related repos
- **Official RocketRide benchmark (upstream):** https://github.com/rocketride-org/rocketride-benchmark
- **My fork with reproduced + extended findings:** https://github.com/dukemawex/rocketride-benchmark
- **This independent eval:** you are here.

## What it measures (covers every claim the vendor makes, plus fair-play dimensions)
| Dimension | Metric | Why |
|---|---|---|
| Code volume | lines & chars per equivalent pipeline | the vendor's headline claim |
| Concurrency correctness | rows lost / errors under N concurrent writers, default vs corrected idiom | their safety claim |
| Single-request latency | p50 / p95, in-process **and** cloud | the dimension they omit |
| Fan-out overlap | wall-clock for parallel branches | their own admitted weak spot |
| Cost per call | $ / 1k calls | practical deployment cost |

## Methodology (pre-registered — see METHODOLOGY.md)
Metrics, workloads, and "fair implementation" rules were fixed **before** running, to avoid metric-gaming. Both frameworks implement the same task suite idiomatically; all code is shown so reviewers can judge fairness.

## Run
```bash
pip install -r requirements.txt
python harness/run_eval.py --suite workloads/ --out results/
```

## Status
Scaffold + pre-registered methodology committed. Live numbers pending (RocketRide Cloud run uses authorized account; LangChain runs locally).

## License
MIT © 2026 Emmanuel Duke
