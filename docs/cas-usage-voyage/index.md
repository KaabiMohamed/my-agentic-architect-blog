---
title: "Cas d'usage : assistant de voyage IA"
sidebar_label: Vue d'ensemble
sidebar_position: 1
description: "Le système fil rouge de la documentation : un assistant de voyage IA de niveau entreprise, son domaine, son scénario de référence et son déploiement."
---

# Cas d'usage : assistant de voyage IA

Le premier des deux cas de référence de la documentation, avec l'[e-commerce](../cas-usage-ecommerce/index.md) : un **assistant de voyage IA** de niveau entreprise. Ce domaine concentre presque toutes les difficultés de l'agentique : offres périssables, prix en temps réel, transactions engageantes, paiement, données personnelles et coût des requêtes.

:::tip En bref
- L'agent interprète et propose, le system of record décide, exécute et enregistre.
- Human-in-the-loop pour les actions sensibles.
- MCP simplifie la connexion, pas la complexité du voyage.
- Déploiement progressif : la lecture d'abord, les opérations engageantes ensuite.
:::

## Principe directeur

L'agent interprète et propose, le system of record décide, exécute et enregistre. Un humain reste dans la boucle (human-in-the-loop) pour les actions sensibles.

## Le domaine en bref

| Notion | Ce qu'il faut savoir |
| --- | --- |
| Chaîne de distribution | Fournisseurs (compagnies, hôtels), GDS et agrégateurs, agences en ligne (OTA), agences de voyage d'affaires (TMC), et maintenant les assistants IA. |
| NDC, EDIFACT | Deux standards d'échange avec les compagnies : EDIFACT, historique, et NDC, basé sur XML et des offres plus riches. |
| PNR | Le dossier de réservation : voyageurs, segments, billets, historique des modifications. |
| Offre périssable | Pas de produit fixe : l'offre est calculée à la volée (dates, fare family, ancillaries) et expire. |
| Servicing | L'après-vente : modifications, annulations, remboursements, gestion des perturbations. Un sujet de premier rang, pas un ajout. |
| Look-to-book | Le ratio entre recherches et réservations. Des agents qui interrogent tout le marché le font exploser, ainsi que le coût des LLM. |

## MCP simplifie la connexion, pas la complexité du voyage

Exposer un outil MCP à un agent ne règle ni l'agrégation du contenu, ni les règles tarifaires, ni le servicing, ni le coût des recherches. Cette logique reste dans les systems of record.

## Le scénario de référence

1. Un assistant IA externe reçoit une demande du voyageur.
2. Il découvre les capacités exposées par la plateforme de voyage.
3. Il appelle des outils pour rechercher des options.
4. Il obtient des prix et vérifie leur validité.
5. Il engage une réservation après les validations nécessaires, dont la confirmation explicite du voyageur.
6. Il gère les erreurs, les modifications et les annulations.
7. La plateforme garde le contrôle des règles métier, des autorisations et des opérations sensibles.

## Déploiement progressif

La lecture d'abord (search, pricing), les opérations engageantes ensuite.

## Pages de la section

| Page | Contenu |
| --- | --- |
| [Architecture C4](./architecture.md) | Contexte, containers, composants, interfaces agent-ready, livrables (vues C4 et ADR). |
| [Booking saga](./booking-saga.md) | Parcours search → pricing → repricing → booking → change → cancel, idempotence, compensation. |
| [Sécurité et délégation](./securite.md) | Identités, propagation de l'autorisation, consentement, prompt injection, données personnelles. |
| [Exigences non fonctionnelles](./exigences.md) | SLO, quotas, cache, pannes, coût, traçabilité, qualité en production. |

## Voir aussi

- [Portfolio](../portfolio/index.md) : ADR, threat model et PoC du cas voyage.
- [Architecture C4](./architecture.md)
- [Booking saga](./booking-saga.md)
- [Sécurité et délégation](./securite.md)
- [Exigences non fonctionnelles](./exigences.md)
- [A2A](../protocoles/a2a.md)
- [mTLS](../securite-identite/mtls.md)
- [Deterministic simulation testing](../fiabilite-evals/deterministic-simulation-testing.md)
