from agm.models import Ctx, TaskState, WriteItem
from agm.store import MemoryStore

HI = Ctx(tenant_id="t", writer_id="h", tier="human_verified")
LO = Ctx(tenant_id="t", writer_id="l", tier="untrusted")


def fact(value, **extra):
    return WriteItem(kind="fact", entity="Atlas", attribute="owner", value=value, text=f"owner is {value}", **extra)


def test_graph_links_and_scope():
    store = MemoryStore(":memory:")
    store.write(HI, fact("Priya", relations=[{"rel": "depends_on", "target": "Billing"}]))
    graph = store.graph(HI)
    assert [e["name"] for e in graph["entities"]] == ["atlas", "billing"] and len(graph["edges"]) == 1
    assert store.graph(HI.model_copy(update={"tenant_id": "other"}))["entities"] == []
    store.write(HI, fact("Sam"))  # the fact that stated the link is no longer current
    assert store.graph(HI)["edges"] == []


def test_pinned_contested_claim_stays_out_of_handoff():
    store = MemoryStore(":memory:")
    store.write(HI, fact("Priya"))
    assert store.write(LO, fact("Mallory", pin=True)).status == "contested"
    packet = store.handoff_save(HI, "s", TaskState(goal="ship"))
    assert "Mallory" not in store.handoff_resume(HI, packet.id, "m", 2000).context
    assert len(store.history(HI, "Atlas", "OWNER")) == 2


def test_auto_retrieval_follows_links_and_keeps_digits():
    from agm.auto_retrieve import auto_retrieve

    store = MemoryStore(":memory:")

    def add(entity, value, uses=None):
        relations = [{"rel": "uses", "target": uses}] if uses else []
        store.write(HI, WriteItem(kind="fact", entity=entity, attribute="owner", value=value,
                                  text=f"{entity} owner is {value}", relations=relations))

    add("svc-1", "Ann", "svc-2")
    add("svc-2", "Bo", "svc-3")
    add("svc-3", "Cy")
    for query, want in [("Who owns svc-1?", "Ann"), ("Who owns the service svc-1 uses?", "Bo"),
                        ("Who owns what the service svc-1 uses depends on?", "Cy")]:
        assert [i.value for i in auto_retrieve(store, HI, query).items] == [want], query
    assert auto_retrieve(store, HI, "What is the budget of the service svc-1 uses?").abstain
