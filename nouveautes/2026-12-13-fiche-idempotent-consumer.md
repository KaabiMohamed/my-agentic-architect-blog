---
title: "Nouvelle fiche : idempotent consumer"
authors: mohamed
tags: [conception, integration]
---

Une nouvelle fiche rejoint les [Fiches patterns](/docs/fiches-patterns) : l'[idempotent consumer](/docs/fiches-patterns/idempotent-consumer).

<!-- truncate -->

Avec une livraison *at-least-once*, le doublon est le contrat, pas une anomalie. La fiche montre comment le consommateur écrit la trace du message et son effet dans la même transaction, pour que la redelivery n'ait aucun effet. Elle complète la fiche [idempotency key](/docs/fiches-patterns/idempotency-key), qui traite le même problème côté API.
