"""Synthetic accuracy and latency check for the default (auto) retrieval path, including link following."""
import random, statistics, sys, time
from agm.auto_retrieve import auto_retrieve
from agm.models import Ctx, WriteItem
from agm.store import MemoryStore

CTX = Ctx(tenant_id="t", writer_id="w", tier="human_verified")

def run(n: int, probes: int = 30) -> None:
    store, rng = MemoryStore(":memory:"), random.Random(7)
    for i in range(n):
        for attr, value in (("owner", f"person{i}"), ("database", f"db{i}")):
            rel = [{"rel": "uses", "target": f"svc-{i + 1}"}] if attr == "owner" and i + 1 < n else []
            store.write(CTX, WriteItem(kind="fact", entity=f"svc-{i}", attribute=attr, value=value,
                                       text=f"svc-{i} {attr} is {value}", relations=rel))
    ids = rng.sample(range(n - 2), probes)
    cases = {
        "direct": [(f"Who owns svc-{i}?", f"person{i}") for i in ids],
        "one hop": [(f"Who owns the service svc-{i} uses?", f"person{i + 1}") for i in ids],
        "two hops": [(f"Who owns what the service svc-{i} uses depends on?", f"person{i + 2}") for i in ids],
        "other wording": [(f"svc-{i} relies on which service, and who owns it?", f"person{i + 1}") for i in ids],
        "never stored": [(f"What is the budget of svc-{i}?", None) for i in ids],
    }
    times = []
    for name, rows in cases.items():
        right = 0
        for query, want in rows:
            start = time.perf_counter()
            result = auto_retrieve(store, CTX, query, k=5)
            times.append((time.perf_counter() - start) * 1000)
            right += result.abstain if want is None else bool(result.items) and result.items[0].value == want
        print(f"  {name:13s} {right}/{len(rows)}")
    times.sort()
    print(f"  median {statistics.median(times):.1f} ms, p95 {times[int(len(times) * .95)]:.1f} ms")

if __name__ == "__main__":
    for size in [int(a) for a in sys.argv[1:]] or [100, 1000]:
        print(f"{size} entities, {size * 2} facts")
        run(size)
