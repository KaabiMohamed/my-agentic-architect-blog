---
title: Vue d'ensemble
sidebar_position: 0
description: Plan de la documentation d'architecture IA agentique d'entreprise.
---

# Vue d'ensemble

Documentation de référence sur l'architecture de systèmes agentiques d'entreprise. Chaque fiche définit un concept, explique son fonctionnement, ses cas d'usage et ses pièges, puis l'applique à trois cas de référence : le [voyage](cas-usage-voyage/index.md), l'[e-commerce](cas-usage-ecommerce/index.md) et la [pré-consultation](cas-usage-pre-consultation/index.md).

| Catégorie | Contenu |
| --- | --- |
| [Fondamentaux des agents](fondamentaux/agent-loop-et-harness.md) | Agent loop et harness, sessions et subagents, agent ou workflow, IA généraliste ou agent dédié. |
| [Protocoles](protocoles/interfaces-agent-ready.md) | Interfaces agent-ready (tool contracts MCP), intégration d'un MCP server, A2A. |
| [Sécurité et identité](securite-identite/mtls.md) | mTLS, CA, rotation des certificats. |
| [Fiabilité et evals](fiabilite-evals/deterministic-simulation-testing.md) | Deterministic simulation testing appliqué aux agents. |
| [Articles de fond](articles-de-fond/togaf.md) | Articles longs sur les cadres d'architecture : TOGAF, modèle C4, arc42. |
| [Cas d'usage : voyage](cas-usage-voyage/index.md) | Architecture C4, booking saga, sécurité et délégation, exigences non fonctionnelles. |
| [Cas d'usage : e-commerce](cas-usage-ecommerce/index.md) | Architecture C4, checkout saga, sécurité et contenu non fiable, exigences non fonctionnelles. |
| [Cas d'usage : pré-consultation](cas-usage-pre-consultation/index.md) | Découverte du besoin, architecture et graphe du tour, red flags et escalade, données de santé. |
| [Veille](veille/agents-pilote-production.md) | Comptes rendus de podcasts et de talks. |
| [Parcours](parcours/index.md) | Objectif, méthode, carte des sujets, références. |

## Conventions

- **Vocabulaire** : la prose est en français, les termes techniques restent en anglais (harness, token, handshake, root CA…).
- **Schémas** : fichiers `.drawio.svg`, cliquables pour les agrandir et modifiables directement dans draw.io depuis le [dépôt](https://github.com/KaabiMohamed/my-agentic-architect-blog/tree/main/static/img/schemas).
- **Réserves** : ce qui n'est pas confirmé est signalé dans un encadré « À vérifier ».
