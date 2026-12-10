---
title: Carte des sujets
sidebar_position: 2
---

# Carte des sujets

Le panorama du parcours : un sujet par jour, puis une note de 0 à 3 pour décider où creuser. Chaque sujet traité renvoie vers sa fiche.

Panorama : 18 sujets en 18 jours (16 nov. → 9 déc. 2026). Les sujets déjà connus (bases LLM, RAG) sont fusionnés en journées de révision.
Diagnostic (10-11 déc.) : noter chaque sujet de 0 à 3, puis choisir l'ordre des 4 approfondissements. Les décisions du cas voyage sont consignées dans les [ADR du portfolio](../portfolio/index.md).

**Échelle :** 0 = inconnu · 1 = notions · 2 = je sais l'expliquer · 3 = je sais le concevoir et le défendre

| #  | Date  | Sujet | Note (0-3) | Fiches |
|----|-------|-------|:----------:|----------------------|
| 1 | 16/11 | Bases LLM : tokens, contexte, coût, tool calling, structured outputs *(révision)* |  | [Structured outputs](../fondamentaux/structured-outputs.md) · [Slots avec preuves](../fondamentaux/slots-avec-preuves.md) · [Extraction puis rédaction](../fondamentaux/extraction-puis-redaction.md) |
| 2 | 17/11 | Boucle d'agent : ReAct, plan-and-execute |  | [Agent loop et harness](../fondamentaux/agent-loop-et-harness.md) |
| 3 | 18/11 | Context engineering et mémoire + RAG et pgvector *(révision)* |  | [Context engineering et RAG](../fondamentaux/rag-context-engineering.md) |
| 4 | 19/11 | Agent vs workflow vs automatisation déterministe |  | [Agent ou workflow](../fondamentaux/agent-ou-workflow.md) |
| 5 | 20/11 | Patterns : router, supervisor, orchestrator-workers |  | [Patterns multi-agent](../fondamentaux/patterns-multi-agent.md) |
| 6 | 23/11 | State graphs et checkpoints |  | [State graphs et LangGraph](../fondamentaux/state-graphs-langgraph.md) · [Le LLM propose, le code décide](../fondamentaux/llm-propose-code-decide.md) |
| 7 | 24/11 | Human-in-the-loop et approvals |  | [Guardrails et escalade](../securite-identite/guardrails-et-escalade.md) · [Pré-consultation : sécurité et escalade](../cas-usage-pre-consultation/securite.md) |
| 8 | 25/11 | Multi-agent : utile ou hype ? |  | [Patterns multi-agent](../fondamentaux/patterns-multi-agent.md) · [Sessions et subagents](../fondamentaux/sessions-et-subagents.md) |
| 9 | 26/11 | MCP : clients, serveurs, outils |  | [Interfaces agent-ready](../protocoles/interfaces-agent-ready.md) · [Intégration d'un MCP server](../protocoles/integration-mcp-server.md) · [PoC MCP server voyage](../portfolio/poc-travel-mcp-server.md) |
| 10 | 27/11 | Sécurité et autorisation MCP |  | [Sécurité et autorisation MCP](../securite-identite/mcp-authorization.md) · [mTLS](../securite-identite/mtls.md) |
| 11 | 30/11 | A2A et interopérabilité entre agents |  | [A2A](../protocoles/a2a.md) |
| 12 | 01/12 | Durable execution avec Temporal |  | [Exécution durable avec Temporal](../integration/execution-durable-temporal.md) · [ADR-004](../portfolio/adr-004-orchestration-durable.md) |
| 13 | 02/12 | Agents avec Kafka et intégration legacy |  | [Agents et Kafka](../integration/agents-kafka.md) |
| 14 | 03/12 | Evals : jeux de test, LLM-as-judge |  | [Evals et LLM-as-judge](../fiabilite-evals/evals-llm-as-judge.md) · [DST](../fiabilite-evals/deterministic-simulation-testing.md) · [Evals par personas simulés](../fiabilite-evals/evals-personas-simules.md) |
| 15 | 04/12 | Observabilité : traces, coût, latence |  | [OpenTelemetry](../fiabilite-evals/opentelemetry.md) · [Observabilité des agents](../fiabilite-evals/observabilite-agents.md) · [Du pilote à la production](../veille/agents-pilote-production.md) |
| 16 | 07/12 | Prompt injection et exfiltration de données |  | [Prompt injection et exfiltration](../securite-identite/prompt-injection.md) · [Threat model voyage](../portfolio/threat-model-voyage.md) · [Guardrails et escalade](../securite-identite/guardrails-et-escalade.md) |
| 17 | 08/12 | Identité des agents : OAuth2, permissions déléguées |  | [Identité des agents et délégation](../securite-identite/identite-agents-delegation.md) · [mTLS](../securite-identite/mtls.md) |
| 18 | 09/12 | Gouvernance, audit et multi-tenancy |  | [Gouvernance, audit et multi-tenancy](../securite-identite/gouvernance-audit-multitenancy.md) |

## Approfondissements prévus

1. Discovery Agent fonctionnel (→ 17/01/2027)
2. Evals et observabilité (→ 14/02/2027)
3. MCP, Kafka et agents de spécification (→ 14/03/2027)
4. Temporal, sécurité et gouvernance (→ 11/04/2027)
