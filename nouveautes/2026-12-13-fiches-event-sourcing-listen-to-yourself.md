---
title: "Deux nouvelles fiches : event sourcing et listen to yourself"
authors: mohamed
tags: [conception, integration]
---

Deux fiches rejoignent les [Fiches patterns](/docs/fiches-patterns) : l'[event sourcing](/docs/fiches-patterns/event-sourcing) et le pattern [listen to yourself](/docs/fiches-patterns/listen-to-yourself).

<!-- truncate -->

Avec la [transactional outbox](/docs/fiches-patterns/outbox), elles forment un trio : trois façons de changer un état et de le publier sans *dual write*. L'outbox écrit d'abord en base, listen to yourself publie d'abord sur le broker, et l'event sourcing fait du journal d'événements la seule source. Chaque fiche dit ce que le pattern garantit, ce qu'il ne garantit pas, et ce qui change quand un agent est dans la boucle.
