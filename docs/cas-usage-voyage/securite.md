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

[![Diagramme dynamique C4 de la délégation d'identité. Éléments : Voyageur (personne), Identity provider (système externe), Assistant IA (container agent), STS, le Security Token Service (container), et, dans la plateforme de voyage, le Tool « book » (container) et Bookings, le system of record (stockage). Relations : 1. le voyageur se connecte et consent auprès de l'identity provider (OIDC) ; 2. l'identity provider délivre à l'assistant un delegated token (audience : assistant ; scopes trips.read et trips.book) ; 3. l'assistant échange ce token auprès du STS (token exchange, RFC 8693) ; 4. le STS émet pour le Tool « book » un token short-lived (audience : tool « book », scope trips.book, quelques minutes) ; 5. le Tool « book » demande au voyageur une confirmation out-of-band, hors du modèle (CIBA) ; 6. le Tool « book » réserve dans Bookings](/img/schemas/voyage-delegation.drawio.svg)](pathname:///img/schemas/voyage-delegation.drawio.svg)

*Diagramme dynamique C4 : un token plus étroit à chaque hop ; aucun agent ne reçoit le token complet du voyageur.*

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
