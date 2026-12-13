"""Carte des fiches patterns. Une fiche écrite passe dans ECRITES : sa boîte devient verte."""
from schemas import Diagram

TYPE_SCHEMA = "conceptuel"

ECRITES = {"Transactional outbox", "Listen to yourself", "Event sourcing", "Idempotency key", "Idempotent consumer"}

FAMILLES = [
    ("Données et événements", ["Transactional outbox", "Listen to yourself", "Event sourcing", "CQRS",
                               "Idempotent consumer", "Transactional inbox", "Transaction log tailing",
                               "Optimistic offline lock"]),
    ("Transactions et processus longs", ["Saga", "Compensating transaction", "Process manager",
                                         "Try-Confirm/Cancel"]),
    ("Résilience", ["Retry", "Timeout", "Circuit breaker", "Bulkhead", "Idempotency key",
                    "Rate limiting", "Queue-based load leveling", "Fallback"]),
    ("Intégration et messagerie", ["Anti-corruption layer", "API gateway", "Strangler fig",
                                   "Event-carried state transfer", "Competing consumers", "Claim check",
                                   "Dead letter channel", "Sidecar"]),
    ("Agents", ["Prompt chaining", "Routing", "Parallelization", "Orchestrator-workers",
                "Evaluator-optimizer", "Human-in-the-loop", "Guardrails", "AI gateway",
                "Checkpoint et reprise"]),
    ("Sécurité", ["On-behalf-of (token exchange)", "Dual LLM", "Plan-then-execute",
                  "Isolation des tenants"]),
]

d = Diagram("Carte des patterns", 1440, 870, name="Carte des patterns")
for i, (fam, pats) in enumerate(FAMILLES):
    fx, fy = 30 + (i % 3) * 470, 80 + (i // 3) * 356
    d.frame(f"f{i}", fx, fy, 450, 336, fam, kind="systeme")
    for j, p in enumerate(pats):
        x, y = fx + 15 + (j % 2) * 215, fy + 46 + (j // 2) * 56
        d.box(f"p{i}-{j}", x, y, 205, 44, p, kind="outil" if p in ECRITES else "externe", size=13)

d.box("l1", 30, 810, 160, 40, "Fiche écrite", kind="outil", size=13)
d.box("l2", 210, 810, 160, 40, "À écrire", kind="externe", size=13)
n = sum(len(p) for _, p in FAMILLES)
d.text("l3", 400, 816, 900, 30, f"{len(ECRITES)} fiches écrites sur {n}. Patterns retenus : ceux qui servent les cas voyage, e-commerce et pré-consultation.",
       size=14, italic=True, color="#475569")
