---
title: Vue d'ensemble
sidebar_position: 0
description: Plan de la documentation d'architecture IA agentique d'entreprise.
---

# Vue d'ensemble

Documentation de référence sur l'architecture de systèmes agentiques d'entreprise. Chaque fiche définit un concept, explique son fonctionnement, ses cas d'usage et ses pièges, puis l'applique à trois cas de référence : le [voyage](cas-usage-voyage/index.md), l'[e-commerce](cas-usage-ecommerce/index.md) et la [pré-consultation](cas-usage-pre-consultation/index.md).

| Catégorie | Contenu |
| --- | --- |
| [Glossaire](glossaire.md) | Les termes du site, une définition courte et la fiche qui les détaille. |
| [Fondamentaux des agents](fondamentaux/agent-loop-et-harness.md) | Agent loop et harness, sessions et subagents, agent ou workflow, IA généraliste ou agent dédié, context engineering et RAG, patterns multi-agent. |
| [Conception et méthode](conception/arc42.md) | arc42, modèle C4, TOGAF, ADR, DDD, architecture hexagonale, outbox et idempotence, ateliers de découverte du besoin, rôles d'architecte (entreprise, solution, logiciel). |
| [Protocoles](protocoles/interfaces-agent-ready.md) | Interfaces agent-ready (tool contracts MCP), intégration d'un MCP server, A2A, UCP et ACP (commerce agentique). |
| [Sécurité et identité](securite-identite/mtls.md) | mTLS, identité des agents et token exchange, prompt injection et exfiltration, autorisation MCP, gouvernance, audit et multi-tenancy, guardrails. |
| [Intégration et événements](integration/agents-kafka.md) | Agents dans une architecture Kafka et face aux systèmes existants, exécution durable avec Temporal. |
| [Fiabilité et evals](fiabilite-evals/deterministic-simulation-testing.md) | Deterministic simulation testing, evals par personas simulés, evals et LLM-as-judge, OpenTelemetry, observabilité des agents. |
| [Cas d'usage : voyage](cas-usage-voyage/index.md) | Architecture C4, booking saga, sécurité et délégation, exigences non fonctionnelles. |
| [Cas d'usage : e-commerce](cas-usage-ecommerce/index.md) | Architecture C4, checkout saga, sécurité et contenu non fiable, exigences non fonctionnelles. |
| [Cas d'usage : pré-consultation](cas-usage-pre-consultation/index.md) | Découverte du besoin, architecture et graphe du tour, red flags et escalade, données de santé. |
| [Portfolio](portfolio/index.md) | Livrables d'architecte sur le cas voyage : quatre ADR, un threat model, un PoC Java de MCP server. |
| [Veille](veille/agents-pilote-production.md) | Comptes rendus de podcasts et de talks. |
| [Parcours](parcours/index.md) | Objectif, méthode, carte des sujets, références. |

## Conventions

- **Vocabulaire** : la prose est en français, les termes techniques restent en anglais (harness, token, handshake, root CA…).
- **Schémas** : fichiers `.drawio.svg`, cliquables pour les agrandir et modifiables directement dans draw.io depuis le [dépôt](https://github.com/KaabiMohamed/my-agentic-architect-blog/tree/main/static/img/schemas).
- **Co-écriture** : les fiches sont rédigées par Mohamed Kaabi avec l'aide de l'intelligence artificielle, mention rappelée en bas de chaque fiche.
- **Réserves** : ce qui n'est pas confirmé est signalé dans un encadré « À vérifier ».
- **Suivre les ajouts** : la page [Nouveautés](/nouveautes) et son flux RSS.
