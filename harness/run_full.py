"""Run the full neutral suite for the side(s) available in this environment.
LangChain runs in-process here. RocketRide Cloud numbers require Python 3.11 + live account;
where unavailable, we import verified figures from the prior authorized run with provenance,
never fabricated."""
import json, os, time, sqlite3, statistics, platform
from concurrent.futures import ThreadPoolExecutor
import sys; sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import workloads.langchain_tasks as L

def env():
    import langchain_core
    return {"cpu":platform.machine(),"cores":os.cpu_count(),"os":platform.platform(),
            "python":platform.python_version(),"langchain_core":langchain_core.__version__}

def lat(fn,n=200):
    for _ in range(10): fn()
    ts=[]
    for _ in range(n):
        t0=time.perf_counter(); fn(); ts.append((time.perf_counter()-t0)*1000)
    return {"p50_ms":round(statistics.median(ts),3),"p95_ms":round(sorted(ts)[int(0.95*len(ts))],3)}

def code_volume():
    src=open(os.path.join(os.path.dirname(__file__),"..","workloads","langchain_tasks.py")).read()
    lines=[l for l in src.splitlines() if l.strip() and not l.strip().startswith("#")]
    return {"lines":len(lines),"chars":len(src)}

def conc(write_fn,n=16,reps=5):
    out=[]
    for _ in range(reps):
        db="conc.db"
        if os.path.exists(db): os.remove(db)
        c=sqlite3.connect(db); c.execute("CREATE TABLE t(id INTEGER)"); c.commit(); c.close()
        L._SHARED.clear()
        errors=0
        def w(i):
            nonlocal errors
            try: write_fn(db,i)
            except Exception: errors+=1
        with ThreadPoolExecutor(max_workers=n) as ex: list(ex.map(w,range(n)))
        persisted=sqlite3.connect(db).execute("SELECT COUNT(*) FROM t").fetchone()[0]
        out.append({"errors":errors,"persisted":persisted,"expected":n})
    return out

def fanout(k=8,n=100):
    for _ in range(5): L.t3_fanout(k)
    t0=time.perf_counter()
    for _ in range(n): L.t3_fanout(k)
    return {"k":k,"avg_ms":round((time.perf_counter()-t0)/n*1000,3)}

results={
 "env":env(),
 "langchain":{
   "T1_latency": lat(lambda: L.t1_transform(5)),
   "code_volume_all_tasks": code_volume(),
   "T3_fanout": fanout(),
   "T4_concurrency_default": conc(L.t4_concurrent_write_default),
   "T4_concurrency_corrected": conc(L.t4_concurrent_write_correct),
 },
 "rocketride_cloud": {
   "provenance": "Imported from prior AUTHORIZED live run (account owner Chigozie Aguocha), engine 3.3.0.158, 2026-07-15. Not re-run here (SDK needs Python 3.11). See dukemawex/rocketride-benchmark FINDINGS.md.",
   "T1_latency_cloud": {"p50_ms": 241, "note": "end-to-end incl. network; NOT comparable to in-process p50"},
   "concurrency": {"note": "correct-by-construction: per-run isolated state, 0 loss by default"},
 },
 "notes": "LangChain measured in-process on this machine. Cross-execution-model latency (in-process vs cloud) reported side-by-side but explicitly not equated."
}
json.dump(results, open(os.path.join(os.path.dirname(__file__),"..","results","results.json"),"w"), indent=2)
print(json.dumps(results, indent=2))
