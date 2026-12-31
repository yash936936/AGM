from agm import MemoryStore
from agm.auto_retrieve import auto_retrieve
from agm.models import Ctx, WriteItem

CTX = Ctx(tenant_id="t", writer_id="w", tier="trusted_agent")


def make():
    store = MemoryStore(":memory:")
    for e, a, v in [("Atlas", "owner", "Priya"), ("Atlas", "language", "Python")]:
        store.write(CTX, WriteItem(kind="fact", entity=e, attribute=a, value=v, text=f"{e} {a} is {v}"))
    return store


def test_small_store_is_flat_and_answers_paraphrase():
    result = auto_retrieve(make(), CTX, "what is Atlas written in")
    assert [i.value for i in result.items] == ["Python"] and not result.route.expand_used


def test_guesses_never_reach_the_caller_but_fields_are_named():
    result = auto_retrieve(make(), CTX, "what is the Atlas budget")
    assert result.abstain and not result.items
    assert "language, owner" in result.abstain_reason and "Priya" not in result.abstain_reason


def test_near_spelling_counts_as_a_match():
    assert auto_retrieve(make(), CTX, "Atlas langauge").items[0].value == "Python"


def test_large_store_switches_to_graph(monkeypatch):
    monkeypatch.setenv("AGM_GRAPH_THRESHOLD", "1")
    result = auto_retrieve(make(), CTX, "who owns Atlas")
    assert result.route.expand_used and result.items[0].value == "Priya"
