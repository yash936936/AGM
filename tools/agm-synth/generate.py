"""Seeded synthetic dataset for AGM. Everything is invented. Usage:
    python generate.py --services 100 --noise 500 --seed 1 --out data.json
"""
import argparse
import json
import random

A = ["amber", "birch", "cobalt", "delta", "ember", "fjord", "garnet", "harbor", "indigo", "juniper",
     "kestrel", "lumen", "maple", "nimbus", "onyx", "pebble", "quartz", "raven", "sable", "tundra"]
B = ["ledger", "relay", "gateway", "indexer", "mailer", "scheduler", "search", "vault", "queue", "portal"]
PEOPLE = ["Asha", "Bilal", "Chen", "Devi", "Elena", "Farid", "Grace", "Hiro", "Ines", "Jonas", "Kavya", "Liam"]
CHOICES = {
    "owner": PEOPLE,
    "runtime": ["Python", "Go", "Rust", "Java", "Node"],
    "database": ["Postgres", "SQLite", "Redis", "MongoDB"],
    "region": ["Mumbai", "Frankfurt", "Virginia", "Singapore"],
    "release_day": ["Monday", "Tuesday", "Wednesday", "Thursday"],
}
TEXT = {
    "owner": "{v} owns the {e} service",
    "runtime": "The {e} service is written in {v}",
    "database": "{e} stores its data in {v}",
    "region": "{e} is deployed in {v}",
    "release_day": "{e} ships every {v}",
}
ASK = {  # [keyword-like, natural, natural]
    "owner": ["{e} owner", "who is in charge of {e}?", "who should I talk to about {e}?"],
    "runtime": ["{e} runtime", "what is {e} written in?", "which language does {e} use?"],
    "database": ["{e} database", "where does {e} keep its data?", "what db is behind {e}?"],
    "region": ["{e} region", "where is {e} hosted?", "which location does {e} run from?"],
    "release_day": ["{e} release day", "when does {e} ship?", "what day do we deploy {e}?"],
}
UNRELATED = ["fix this typo please", "thanks, that works", "how do I write a for loop", "explain recursion",
             "make the button blue", "why is my regex greedy", "summarise this email", "what is 17 * 23"]
NOISE = ["Standup moved because of the holiday", "Reviewed a ticket about login retries",
         "Discussed a flaky test with the team", "Cleaned up old branches", "Demo went fine, no action"]


def build(services: int, noise: int, seed: int) -> dict:
    r = random.Random(seed)
    pool = [f"{a}-{b}" for a in A for b in B]
    pool += [f"{n}-{c}" for n in pool for c in ("core", "edge", "lite", "pro")]  # 1,000 names
    if services > len(pool):
        raise SystemExit(f"--services must be at most {len(pool)}")
    names = r.sample(pool, services)
    facts, questions, current = [], [], {}
    for i, e in enumerate(names):
        for attr, values in CHOICES.items():
            v = r.choice(values)
            f = {"kind": "fact", "entity": e, "attribute": attr, "value": v,
                 "text": TEXT[attr].format(e=e, v=v), "valid_from": "2026-01-01T00:00:00Z"}
            if attr == "owner" and i:
                dep = names[r.randrange(i)]
                f["relations"] = [{"rel": "depends_on", "target": dep}]
                current[(e, "depends_on")] = dep
            facts.append(f)
            current[(e, attr)] = v
    updates = []
    for e in r.sample(names, max(1, services // 5)):
        old = current[(e, "owner")]
        new = r.choice([p for p in PEOPLE if p != old])
        updates.append({"kind": "fact", "entity": e, "attribute": "owner", "value": new,
                        "text": f"{new} now owns the {e} service", "valid_from": "2026-06-01T00:00:00Z"})
        current[(e, "owner")] = new
        questions.append({"cat": "updated", "q": f"who owns {e}?", "want": new, "not": old})
        questions.append({"cat": "as_of", "q": f"{e} owner", "want": old, "not": new,
                          "as_of": "2026-03-01T00:00:00Z"})
    episodes = [{"kind": "episode", "text": f"{r.choice(NOISE)} ({r.choice(names)}, note {i})"}
                for i in range(noise)]
    for e in r.sample(names, min(30, services)):
        attr = r.choice(list(CHOICES))
        for i, template in enumerate(ASK[attr]):
            questions.append({"cat": "keyword" if i == 0 else "natural", "q": template.format(e=e),
                              "want": current[(e, attr)]})
    with_dep = [e for e in names if (e, "depends_on") in current]
    for e in r.sample(with_dep, min(20, len(with_dep))):
        d = current[(e, "depends_on")]
        questions.append({"cat": "one_hop", "q": f"who owns the dependency of {e}?", "want": current[(d, "owner")]})
    for e in r.sample(names, min(15, services)):
        questions.append({"cat": "unanswerable", "q": f"what is the {e} monthly budget?", "want": None})
    unused = [n for n in pool if n not in names] or ["zulu-nothing"]
    for _ in range(10):
        questions.append({"cat": "unanswerable", "q": f"who owns {r.choice(unused)}?", "want": None})
    questions += [{"cat": "unrelated", "q": q, "want": None} for q in UNRELATED]
    return {"seed": seed, "facts": facts, "updates": updates, "episodes": episodes, "questions": questions}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--services", type=int, default=100)
    p.add_argument("--noise", type=int, default=500)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--out", default="data.json")
    a = p.parse_args()
    data = build(a.services, a.noise, a.seed)
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1)
    print({k: len(v) for k, v in data.items() if isinstance(v, list)})
