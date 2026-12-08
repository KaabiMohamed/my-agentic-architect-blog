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

[![Saga de booking : Search, Pricing, Repricing et Traveler consent en lecture seule, puis Book, Pay et Ticketing, avec Cancel booking et Refund en compensation](/img/schemas/voyage-saga-reservation.drawio.svg)](pathname:///img/schemas/voyage-saga-reservation.drawio.svg)

*Lecture d'abord, saga ensuite : chaque écriture a son idempotency key et sa compensation.*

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
