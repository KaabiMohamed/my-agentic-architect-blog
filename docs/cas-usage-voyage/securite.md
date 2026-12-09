---
title: Sécurité et délégation
sidebar_label: Sécurité et délégation
sidebar_position: 4
description: "Sécurité des agents externes de l'assistant de voyage IA : identités distinctes, token exchange, scopes par outil, consentement hors du modèle."
---

# Sécurité et délégation

La sécurité des agents externes repose sur des identités distinctes et une autorisation qui se restreint à chaque hop, de l'assistant jusqu'à la plateforme de voyage.

:::tip En bref
- Trois identités distinctes : l'assistant, l'application cliente, le voyageur.
- Un token plus étroit à chaque hop : aucun agent ne reçoit le token complet du voyageur.
- Consentement et confirmation hors du modèle pour le paiement et la réservation.
- Tout contenu venant du voyageur, d'un document ou d'un outil est une donnée, jamais une instruction.
:::

## Sécurité des agents externes

- Distinguer l'identité de l'assistant, celle de l'application cliente et celle du voyageur.
- Propager l'autorisation de bout en bout : OAuth2/OIDC, token exchange, scopes par outil, least privilege.
- Consentement et confirmation hors du modèle pour le paiement et la réservation.
- Prompt injection : tout contenu venant du voyageur, d'un document ou d'un outil est une donnée, jamais une instruction.
- Données personnelles et paiement : minimisation, isolation, secrets.

## Délégation d'identité

[![Délégation d'identité : le voyageur consent auprès de l'identity provider, l'assistant reçoit un delegated token, l'échange par token exchange auprès du Security Token Service contre un short-lived token restreint à l'outil « book », et la plateforme demande une confirmation explicite hors du modèle](/img/schemas/voyage-delegation.drawio.svg)](pathname:///img/schemas/voyage-delegation.drawio.svg)

*Un token plus étroit à chaque hop : aucun agent ne reçoit le token complet du voyageur.*

## Voir aussi

- [Threat model voyage](../portfolio/threat-model-voyage.md).
- [Identité des agents et délégation](../securite-identite/identite-agents-delegation.md).
- [Prompt injection et exfiltration](../securite-identite/prompt-injection.md).
- [Sécurité et autorisation MCP](../securite-identite/mcp-authorization.md).
- [Vue d'ensemble du cas d'usage](./index.md)
- [Architecture C4](./architecture.md)
- [Booking saga](./booking-saga.md)
- [Exigences non fonctionnelles](./exigences.md)
- [mTLS](../securite-identite/mtls.md)
- [A2A](../protocoles/a2a.md)
- [Deterministic simulation testing](../fiabilite-evals/deterministic-simulation-testing.md)
