---
title: Exigences non fonctionnelles
sidebar_label: Exigences non fonctionnelles
sidebar_position: 5
description: "Exigences non fonctionnelles de l'assistant de voyage IA : SLO, look-to-book, retries sûrs, coût des tokens, traçabilité et qualité en production."
---

# Exigences non fonctionnelles

Les exigences non fonctionnelles de l'assistant de voyage IA couvrent un parcours à la fois conversationnel et transactionnel.

:::tip En bref
- Des SLO adaptés à un parcours conversationnel et transactionnel.
- Quotas, cache et budgets de requêtes pour tenir le look-to-book.
- Savoir quels appels peuvent être réessayés sans risque.
- Mesurer la qualité de l'agent en production, pas seulement sa disponibilité.
:::

## Les exigences

- SLO pour un parcours à la fois conversationnel et transactionnel.
- Quotas, cache et budgets de requêtes pour tenir le look-to-book.
- Pannes d'un modèle, d'un outil ou d'un service : quels appels peut-on réessayer sans risque ?
- Coût des tokens et des tool calls, choix des modèles par tâche.
- Traçabilité d'une requête à travers l'agent, l'API gateway et les services.
- Qualité fonctionnelle de l'agent en production : eval sets, taux de parcours aboutis, part d'intervention humaine.

## Voir aussi

- [Vue d'ensemble du cas d'usage](./index.md)
- [Architecture C4](./architecture.md)
- [Booking saga](./booking-saga.md)
- [Sécurité et délégation](./securite.md)
- [Deterministic simulation testing](../fiabilite-evals/deterministic-simulation-testing.md)
- [A2A](../protocoles/a2a.md)
- [mTLS](../securite-identite/mtls.md)
