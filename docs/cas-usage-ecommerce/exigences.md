---
title: Exigences non fonctionnelles
sidebar_label: Exigences non fonctionnelles
sidebar_position: 5
description: "NFR de l'assistant e-commerce IA : latence de recherche, pics commerciaux, cohérence du stock, disponibilité du checkout, coûts et qualité."
---

# Exigences non fonctionnelles

Les exigences non fonctionnelles de l'assistant e-commerce, et les questions à trancher pour chacune. Les cibles chiffrées restent à fixer sur mesures réelles.

:::tip En bref
- La **recherche** doit rester rapide et peu coûteuse : index, cache, quotas.
- Les **pics commerciaux** (soldes, Black Friday) dimensionnent tout le reste.
- Le **checkout** est le parcours critique : sa disponibilité prime sur celle du conseil.
- Le **coût par commande** (tokens + tool calls) se mesure, comme la conversion.
:::

| Exigence | Questions à trancher | Leviers |
|---|---|---|
| Latence de la recherche | Quel délai acceptable dans une conversation ? | Search index, cache, `maxResults` bas, petits modèles pour le tri. |
| Pics de charge | Combien de sessions d'agents simultanées lors d'un événement commercial ? | Quotas par agent, file d'attente, dégradation contrôlée (conseil réduit, checkout préservé). |
| Cohérence du stock | Quel écart toléré entre l'index et le stock réel ? | Vérification du stock à la réservation, `cartVersion`, alertes de stock faible. |
| Disponibilité du checkout | Le checkout doit-il survivre à une panne du conseil ? | Chemins séparés : lecture via l'index, écriture via l'orchestrator. |
| Fiabilité des écritures | Quel taux de doublons acceptable ? Zéro. | Idempotency key, `workflowId`, retries avec la même clé. |
| Coût | Quel coût d'inférence et de tool calls par commande ? | Model mix, cache, nombre de tours limité, outils compacts. |
| Qualité fonctionnelle | Comment mesurer qu'un parcours réussit ? | Evals : taux de paniers conformes à la demande, taux de commandes abouties, part d'escalade au service client. |
| Observabilité | Peut-on reconstituer une commande de bout en bout ? | Tracing de l'appel MCP à l'OMS, audit des approvals. |
| Sécurité | Quel impact d'une prompt injection réussie ? | Garde-fous dans le code ; voir [Sécurité et contenu non fiable](securite.md). |

## Voir aussi

- [Exigences non fonctionnelles du cas voyage](../cas-usage-voyage/exigences.md)
- [Agents : du pilote à la production](../veille/agents-pilote-production.md)
- [Deterministic simulation testing](../fiabilite-evals/deterministic-simulation-testing.md)
