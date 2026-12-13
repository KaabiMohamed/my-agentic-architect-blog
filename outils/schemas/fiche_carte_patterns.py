"""Carte des fiches patterns. Une fiche écrite passe dans ECRITES : sa boîte devient verte."""
from schemas import Diagram

ECRITES = {"Transactional outbox", "Listen to yourself", "Event sourcing"}

FAMILLES = [
    ("Cohérence et publication", ["Transactional outbox", "Listen to yourself", "Event sourcing", "CQRS",
                                  "Idempotent consumer", "Inbox", "Change data capture", "Verrou optimiste"]),
    ("Transactions et processus longs", ["Saga", "Orchestration ou chorégraphie", "Exécution durable",
                                         "Idempotency key", "Réservation provisoire"]),
    ("Résilience", ["Retry avec backoff", "Timeout", "Circuit breaker", "Bulkhead",
                    "Dead letter queue", "Rate limiting et quotas", "Backpressure", "Fallback"]),
    ("Intégration et legacy", ["Anti-corruption layer", "API gateway", "Strangler fig",
                               "Event-carried state", "Competing consumers", "Claim check", "Sidecar"]),
    ("Agents", ["LLM propose, code décide", "Human-in-the-loop", "Router", "Orchestrateur-workers",
                "Evaluator-optimizer", "Guardrails", "Model gateway", "Checkpoint et reprise"]),
    ("Sécurité", ["Token exchange", "Dual LLM", "Isolation par tenant"]),
]

d = Diagram("Carte des patterns", 1440, 760, name="Carte des patterns")
for i, (fam, pats) in enumerate(FAMILLES):
    fx, fy = 30 + (i % 3) * 470, 80 + (i // 3) * 300
    d.frame(f"f{i}", fx, fy, 450, 280, fam, kind="systeme")
    for j, p in enumerate(pats):
        x, y = fx + 15 + (j % 2) * 215, fy + 46 + (j // 2) * 56
        d.box(f"p{i}-{j}", x, y, 205, 44, p, kind="outil" if p in ECRITES else "externe", size=13)

d.box("l1", 30, 700, 160, 40, "Fiche écrite", kind="outil", size=13)
d.box("l2", 210, 700, 160, 40, "À écrire", kind="externe", size=13)
n = sum(len(p) for _, p in FAMILLES)
d.text("l3", 400, 706, 900, 30, f"{len(ECRITES)} fiches écrites sur {n}. Patterns retenus : ceux qui servent les cas voyage, e-commerce et pré-consultation.",
       size=14, italic=True, color="#475569")
