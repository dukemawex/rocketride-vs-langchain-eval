"""Neutral head-to-head eval runner (framework-agnostic).
Loads task implementations for each framework from workloads/, runs the pre-registered
metric suite, and writes results to results/. This harness belongs to neither vendor.

Usage: python harness/run_eval.py --suite workloads/ --out results/
"""
from __future__ import annotations
import argparse, json, os, platform, time, sqlite3, statistics, importlib.util
from concurrent.futures import ThreadPoolExecutor

def env_info():
    return {"cpu": platform.machine(), "cores": os.cpu_count(),
            "os": platform.platform(), "python": platform.python_version()}

def time_calls(fn, n=200):
    # warmup
    for _ in range(10): fn()
    ts = []
    for _ in range(n):
        t0 = time.perf_counter(); fn(); ts.append((time.perf_counter()-t0)*1000)
    return {"p50_ms": round(statistics.median(ts), 3),
            "p95_ms": round(sorted(ts)[int(0.95*len(ts))], 3)}

def concurrency_test(write_fn, n_writers=16, reps=5, shared=True):
    """Returns per-rep (errors, rows_persisted) for a shared-state write task."""
    out = []
    for _ in range(reps):
        db = ":memory:" if not shared else "eval_conc.db"
        if shared and os.path.exists(db): os.remove(db)
        sqlite3.connect(db).execute("CREATE TABLE IF NOT EXISTS t(id INTEGER)").connection.commit()
        errors = 0
        def worker(i):
            nonlocal errors
            try: write_fn(db, i)
            except Exception: errors += 1
        with ThreadPoolExecutor(max_workers=n_writers) as ex:
            list(ex.map(worker, range(n_writers)))
        persisted = sqlite3.connect(db).execute("SELECT COUNT(*) FROM t").fetchone()[0]
        out.append({"errors": errors, "persisted": persisted, "expected": n_writers})
    return out

def load_impl(path):
    spec = importlib.util.spec_from_file_location("impl", path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--suite", default="workloads/")
    ap.add_argument("--out", default="results/")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    results = {"env": env_info(), "note": "scaffold — plug framework impls into workloads/"}
    json.dump(results, open(os.path.join(args.out, "env.json"), "w"), indent=2)
    print("Wrote env + scaffold results. Implement workloads/{langchain,rocketride}_tasks.py to run full suite.")

if __name__ == "__main__":
    main()
