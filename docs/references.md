---
sidebar_position: 4
title: Références
---

# Références

Talks et documents de référence, classés par sujet. Sélection faite à partir des descriptions publiques : à valider en les regardant.

## MCP (Model Context Protocol)

| Ressource | Pourquoi |
|---|---|
| [The Future of MCP — David Soria Parra (Anthropic), AI Engineer](https://ai.engineer/talks/future-of-mcp) | La vision de l'un des créateurs du protocole. |
| [Interview de Den Delimarsky (core maintainer MCP) — Kirupa](https://www.youtube.com/watch?v=gI8ybMqORck) | MCP Registry (découverte des serveurs), sécurité et confiance. Delimarsky a contribué à la spec d'autorisation. |
| [Spécification officielle](https://modelcontextprotocol.io) | Référence pour les primitives (tools, resources, prompts), les transports et l'autorisation. |

## A2A (Agent-to-Agent)

| Ressource | Pourquoi |
|---|---|
| [A2A Protocol Explained — Martin Keen, IBM Technology](https://mediacenter.ibm.com/media/A2A+Protocol+%28Agent2Agent%29+Explained%3A+How+AI+Agents+Collaborate/1_pkws386s) | Court et clair : agent card, découverte → authentification → communication. |
| [A2A Protocol Explained: What Agent-to-Agent Communication Solves — You.com](https://you.com/resources/a2a-protocol-explained-what-agent-to-agent-communication-solves) | Positionnement A2A vs MCP, et quand ne pas l'adopter trop tôt. |

**À retenir :** MCP relie un agent à des outils et des données ; A2A relie un agent à un autre agent. En production, on combine souvent les deux.

## Sécurité des agents (OAuth, délégation, autorisation)

| Ressource | Pourquoi |
|---|---|
| [How to Secure Agents using OAuth — Jared Hanson, AI Engineer 2025](https://ai.engineer/talks/how-to-secure-agents-using-oauth) | OAuth et OIDC appliqués aux agents MCP, identité des agents, autorisation transactionnelle, scopes fins, évolution de la spec d'autorisation MCP. |
| [It's 10pm. Do You Know Where Your Agents Are? — AI Engineer 2026](https://ai.engineer/talks/it-s-10pm-do-you-know-where-your-agents-are) | Token exchange (RFC 8693) et Security Token Service : credentials étroitement scopés, restreints par audience, à chaque appel d'outil. |
| [Securing Agents with Open Standards — Auth0, AI Engineer 2025](https://ai.engineer/talks/securing-agents-with-open-standards) | Tokens courts, token exchange, autorisation au niveau RAG, CIBA pour les approbations asynchrones. |
| [Identity for AI Agents: From Login to Delegated Action — AI Engineer Code 2025](https://www.ai.engineer/talks/VSdV-AdSlis-identity-ai-agents) | Session longue sur la délégation d'identité de bout en bout. |
| [Agentic Access: OAuth Gets You In. Zero Trust Keeps You Safe — GitNation](https://gitnation.com/contents/agentic-access-oauth-gets-you-in-zero-trust-keeps-you-safe) | OAuth 2.1 et Resource Indicators (RFC 8707) dans MCP ; pourquoi OAuth est nécessaire mais pas suffisant. |
