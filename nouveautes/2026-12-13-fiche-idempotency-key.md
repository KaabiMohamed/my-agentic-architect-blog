---
title: "Nouvelle fiche : idempotency key"
authors: mohamed
tags: [conception, fiabilite]
---

Une nouvelle fiche rejoint les [Fiches patterns](/docs/fiches-patterns) : l'[idempotency key](/docs/fiches-patterns/idempotency-key).

<!-- truncate -->

Après un timeout, le résultat d'une écriture est inconnu, pas négatif. La fiche montre comment une clé fournie par l'appelant permet de rejouer sans payer ni réserver deux fois, quels pièges la rendent inutile (une nouvelle clé à chaque essai, une clé posée après l'effet), et pourquoi, avec un agent, la clé doit venir du harness et non du modèle.
