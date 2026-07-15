# Workloads

Each framework implements the same four tasks (T1–T4 in METHODOLOGY.md) in its own file:
- `langchain_tasks.py` — LangChain implementations
- `rocketride_tasks.py` — RocketRide implementations

Each exposes: `t1_transform()`, `t2_stateful_write(db, i)`, `t3_fanout(k)`, `t4_concurrent_write(db, i)`.
The harness imports both and runs them through the identical metric suite so neither side gets special treatment.
