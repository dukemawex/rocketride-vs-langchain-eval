"""LangChain implementations of T1–T4. Deterministic transforms stand in for LLM steps so the
benchmark is reproducible and credit-free; the point is to measure the FRAMEWORK's overhead
(composition, state, concurrency), not model quality."""
import sqlite3
from langchain_core.runnables import RunnableLambda, RunnableParallel

def _step(fn): return RunnableLambda(fn)

# T1: 3 chained transform steps
_t1_chain = _step(lambda x: x + 1) | _step(lambda x: x * 2) | _step(lambda x: x - 3)
def t1_transform(x: int = 5) -> int:
    return _t1_chain.invoke(x)

# T2: stateful write mid-pipeline (default idiom: one connection)
def t2_stateful_write(db: str, i: int) -> None:
    conn = sqlite3.connect(db)
    def compute(v): return v * 2
    def persist(v):
        conn.execute("INSERT INTO t(id) VALUES (?)", (v,)); conn.commit(); return v
    chain = _step(compute) | _step(persist)
    chain.invoke(i)
    conn.close()

# T3: fan-out via RunnableParallel (LangChain's parallel primitive)
def t3_fanout(k: int = 8):
    branches = {f"b{j}": _step(lambda x, j=j: x + j) for j in range(k)}
    return RunnableParallel(branches).invoke(10)

# T4a: concurrent write — DEFAULT idiom (shared connection anti-pattern)
_SHARED = {}
def t4_concurrent_write_default(db: str, i: int) -> None:
    if db not in _SHARED:
        _SHARED[db] = sqlite3.connect(db, check_same_thread=False)
    conn = _SHARED[db]
    conn.execute("INSERT INTO t(id) VALUES (?)", (i,)); conn.commit()

# T4b: concurrent write — CORRECTED idiom (per-call connection)
def t4_concurrent_write_correct(db: str, i: int) -> None:
    conn = sqlite3.connect(db)
    conn.execute("INSERT INTO t(id) VALUES (?)", (i,)); conn.commit(); conn.close()
