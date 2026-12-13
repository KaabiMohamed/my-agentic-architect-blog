---
title: Booking saga
sidebar_label: Booking saga
sidebar_position: 3
description: "Parcours de réservation fiable de l'assistant de voyage IA : repricing, idempotency key, saga et compensation, timeouts, retries et confirmation explicite."
---

# Booking saga

La booking saga est le parcours de réservation fiable de l'assistant de voyage IA : search → pricing → repricing → booking → change → cancel.

:::tip En bref
- Lecture d'abord, saga ensuite.
- Une idempotency key par intention de réservation.
- Repricing avant confirmation : les offres expirent.
- Chaque écriture a sa compensation.
- Un agent conversationnel ne transforme jamais une intention ambiguë en opération irréversible.
:::

## Le parcours

Search → pricing → repricing → booking → change → cancel.

[![Diagramme dynamique C4 de la booking saga, en style séquence. Participants : Voyageur (personne), Agent interface, Search, Pricing, Orchestrator, Booking, Payment et Ticketing (containers). Préparation en lecture seule : 1. l'agent interface cherche les offres auprès de Search ; 2. il tarifie l'offre auprès de Pricing ; 3. il revalide le prix (repricing), car l'offre expire ; 4. Pricing répond si le prix a changé ou si l'offre a expiré, et l'on revient au pricing ; 5. l'agent interface demande au voyageur un consentement explicite, out-of-band ; 6. le voyageur donne son accord à l'orchestrator. Saga d'écritures, chacune avec son idempotency key : 7. l'orchestrator réserve auprès de Booking ; 8. il paie auprès de Payment ; 9. il fait émettre le billet par Ticketing ; 10. il marque le voyage confirmé. Compensations : 11. remboursement auprès de Payment si l'émission échoue ; 12. annulation de la réservation auprès de Booking si le paiement ou l'émission échoue](/img/schemas/voyage-saga-reservation.drawio.svg)](pathname:///img/schemas/voyage-saga-reservation.drawio.svg)

*Diagramme dynamique C4 : lecture d'abord, saga ensuite ; chaque écriture a son idempotency key et sa compensation.*

## Points de conception

- Idempotence et gestion des doublons : une idempotency key par intention de réservation.
- Expiration des offres et repricing avant confirmation.
- Saga et compensation, par exemple si le paiement échoue après la réservation.
- Timeouts, retries, erreurs partielles.
- Confirmation explicite pour toute action engageante, puis audit et traçabilité.

:::caution Règle
Un agent conversationnel ne doit jamais transformer une intention ambiguë en opération irréversible.
:::

## Voir aussi

- [Exécution durable avec Temporal](../integration/execution-durable-temporal.md) : la booking saga écrite en workflow Temporal.
- [ADR-004 : orchestration durable](../portfolio/adr-004-orchestration-durable.md).
- [Vue d'ensemble du cas d'usage](./index.md)
- [Architecture C4](./architecture.md)
- [Sécurité et délégation](./securite.md)
- [Exigences non fonctionnelles](./exigences.md)
- [Deterministic simulation testing](../fiabilite-evals/deterministic-simulation-testing.md)
- [A2A](../protocoles/a2a.md)
- [mTLS](../securite-identite/mtls.md)
