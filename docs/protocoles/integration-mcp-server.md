---
title: Intégrer un MCP server aux systèmes existants
sidebar_label: Intégration d'un MCP server
sidebar_position: 2
description: "Architecture d'intégration d'un MCP server entre les agents et les systèmes existants : composants, choix techniques, déroulé d'une écriture, pannes et déploiement."
---

# Intégrer un MCP server aux systèmes existants

Le MCP server est la façade entre les agents et les systèmes existants : il traduit les tool calls en appels aux backends, protège ces backends et orchestre les écritures. Cette fiche décrit comment l'intégration est construite pour les deux cas d'usage, voyage et e-commerce, à partir des tool contracts de la fiche [Interfaces agent-ready](interfaces-agent-ready.md).

:::tip En bref
- Le MCP server n'a **pas de logique métier propre** : les règles restent dans les systèmes existants, il traduit, protège et orchestre.
- **Lectures** : appel direct aux backends via des adapters, avec cache. **Écritures** : toujours via l'orchestrator, en saga.
- L'**idempotency key** est la clé de tout : elle indexe l'idempotency store, l'approval et le workflow Temporal (`workflowId`).
- Le serveur est **sans état** : tout l'état vit dans Postgres et Temporal, ce qui permet de multiplier les instances.
- Le token de l'agent n'est **jamais transmis tel quel** aux backends : il est échangé contre un token court par backend.
:::

## Vue d'ensemble

[![Architecture d'intégration : l'agent appelle le MCP server en Streamable HTTP avec un token validé grâce à l'identity provider ; dans le serveur, transport et sécurité, tool handlers, approval service, idempotency store, search cache, orchestrator Temporal pour les écritures et adapters vers les systèmes existants (agrégateur GDS/NDC, booking et ticketing, search et catalogue, cart service, OMS, PSP)](/img/schemas/integration-mcp-server.drawio.svg)](pathname:///img/schemas/integration-mcp-server.drawio.svg)

*Le MCP server est une anti-corruption layer : les agents voient des capacités métier stables, les backends restent inchangés.*

## Les composants et leurs choix

Les choix suivent la règle du parcours « Java d'abord ». Les valeurs chiffrées (timeouts, durées de vie) sont des points de départ à calibrer en mesure.

| Composant | Rôle | Choix | Pourquoi |
|---|---|---|---|
| **Transport** | Recevoir `tools/list` et `tools/call` | Streamable HTTP | Serveur distant partagé par plusieurs agents et plusieurs clients. Le transport stdio est réservé à un serveur local, lancé par le client. |
| **MCP server** | Exposer les outils | Java, Spring AI (MCP server starter, outils déclarés sur des méthodes) | Java d'abord ; le JSON Schema des outils se dérive des types Java, la validation s'appuie sur Bean Validation. |
| **Sécurité** | Authentifier et autoriser chaque appel | OAuth 2.1, le MCP server est un resource server : validation du token (signature via JWKS, audience, expiration), puis contrôle du scope de l'outil | Un token émis pour un autre service est refusé (audience) ; un assistant peut avoir `trips.read` sans `trips.book`. |
| **Token exchange** | Appeler les backends au nom du voyageur | Échange du token entrant contre un token court par backend (RFC 8693) | Aucun backend ne reçoit le token complet de l'agent ; chaque token est limité à une audience et à un scope. |
| **Tool handlers** | Valider, appliquer les garde-fous, mapper les erreurs | Un handler par outil, catalogue d'erreurs commun (`code`, `retryable`, `hint`) | Le modèle reçoit toujours le même format d'erreur, quel que soit le backend. |
| **Idempotency store** | Mémoriser chaque intention d'écriture | Table Postgres : clé unique, empreinte du payload, statut, résultat, date d'expiration | Transactionnel : la contrainte d'unicité garantit qu'une même clé ne crée qu'une seule intention, même avec plusieurs instances du serveur. |
| **Approval service** | Obtenir l'accord du voyageur ou du client hors du modèle | Demande liée à la clé et à l'empreinte du payload ; notification push, ou CIBA quand l'identity provider le permet ; statuts `PENDING`, `APPROVED`, `DENIED`, `EXPIRED` | L'accord porte sur un payload précis : si le prix ou le panier change, l'approval ne vaut plus. |
| **Orchestrator** | Exécuter les écritures en plusieurs étapes | Temporal, une saga par écriture, `workflowId` = idempotency key | Temporal refuse de démarrer un second workflow avec un `workflowId` déjà en cours : une deuxième garantie contre le double traitement. Les étapes sont reprises après une panne, les compensations sont codées. |
| **Adapters** | Parler à chaque backend | Un adapter par backend : traduction des modèles, timeout, circuit breaker, retries bornés (Resilience4j) | C'est l'anti-corruption layer : un changement d'API backend reste confiné dans un adapter. |
| **Search cache** | Absorber les recherches répétées | Redis, durée de vie courte (60 s pour les offres de vol) | Tenir le look-to-book : chaque recherche d'agent a un coût chez le fournisseur. |
| **Rate limiting** | Protéger les backends | Quotas par client, par agent et par utilisateur, à l'API gateway | Un agent peut boucler ; la limite doit exister hors du modèle. |
| **Observabilité** | Reconstituer qui a fait quoi, au nom de qui | OpenTelemetry : une trace de l'appel MCP au backend ; audit des écritures (agent, utilisateur, empreinte du payload, approval) | Exigence d'audit et de diagnostic ; voir [DST](../fiabilite-evals/deterministic-simulation-testing.md) pour rejouer un échec. |

## Lectures et écritures : deux chemins

| | Lectures (`search_*`, `reprice_offer`) | Écritures (`create_booking`, `place_order`) |
|---|---|---|
| Chemin | Handler → adapter → backend | Handler → idempotency store → approval → orchestrator → adapters |
| État | Aucun (cache seulement) | Idempotency store + workflow Temporal |
| Retry | Par l'adapter, borné | Uniquement avec la même idempotency key |
| Approval | Non | Oui, hors du modèle |

`set_cart_item` est un cas intermédiaire : c'est une écriture, mais réversible et idempotente par construction (quantité absolue). Elle passe directement par l'adapter du cart service, sans orchestrator ni approval.

## Déroulé d'une écriture

Exemple de `create_booking` ; `place_order` suit exactement le même chemin.

**Premier appel, avec la clé K :**

1. Le transport valide le token (signature, audience, expiration) et vérifie le scope `trips.book`.
2. Le handler valide les arguments contre le schéma, puis calcule l'empreinte du payload.
3. L'idempotency store insère K. Si K existe déjà avec une autre empreinte : `IDEMPOTENCY_CONFLICT`. Si K existe avec la même empreinte : on renvoie l'état connu (étape idempotente).
4. Le handler revalide le prix auprès du backend : s'il diffère de `expectedPrice`, `PRICE_CHANGED`.
5. L'approval service crée une demande liée à (K, empreinte) et notifie le voyageur.
6. Réponse : `PENDING_APPROVAL`.

**Second appel, avec la même clé K, après l'approval :**

7. L'idempotency store retrouve K : même empreinte, approval `APPROVED`.
8. L'orchestrator démarre le workflow `workflowId = K`.
9. Si le workflow se termine avant le timeout de l'outil : `CONFIRMED` avec le PNR ou l'`orderId`. Sinon : `IN_PROGRESS`, et l'agent rappelle plus tard avec la même clé pour obtenir l'état réel.

:::note Pourquoi un statut IN_PROGRESS
Une réservation enchaîne plusieurs systèmes et peut dépasser le timeout d'un tool call. Plutôt que de laisser l'agent dans l'incertitude, l'outil rend la main avec un état explicite. Comme l'appel est idempotent, le rappeler avec la même clé ne relance rien : il renvoie l'état courant.
:::

## Correspondance avec les backends

### Voyage

| Outil | Appels aux backends |
|---|---|
| `search_offers` | Shopping auprès de l'agrégateur GDS / NDC, résultats mis en cache |
| `reprice_offer` | Revalidation du prix de l'offre auprès de l'agrégateur |
| `create_booking` | Saga : réservation (PNR) → autorisation du paiement (PSP) → émission du billet → capture du paiement |

| Étape de la saga | Compensation si une étape suivante échoue |
|---|---|
| Réservation (PNR) | Annulation du PNR |
| Autorisation du paiement | Annulation de l'autorisation |
| Émission du billet | Annulation ou remboursement selon les règles tarifaires (fare rules) |

### E-commerce

| Outil | Appels aux backends |
|---|---|
| `search_products` | Index de recherche du catalogue, enrichi du stock |
| `set_cart_item` | Cart service : mise à jour de la ligne, incrément de `cartVersion` |
| `place_order` | Saga : réservation du stock → autorisation du paiement (PSP) → création de la commande (OMS) |

| Étape de la saga | Compensation si une étape suivante échoue |
|---|---|
| Réservation du stock | Libération du stock |
| Autorisation du paiement | Annulation de l'autorisation |
| Création de la commande | Annulation de la commande dans l'OMS |

Dans les deux cas, la capture du paiement intervient au moment où le service est rendu (émission du billet, expédition) : une autorisation se libère sans frais, une capture se rembourse.

## Gestion des pannes

| Situation | Comportement |
|---|---|
| Backend lent sur une lecture | Timeout de l'adapter, un retry, puis `UPSTREAM_TIMEOUT` au modèle |
| Backend en panne | Circuit breaker ouvert : échec immédiat et explicite, pas d'accumulation d'appels |
| Instance du MCP server qui tombe pendant une écriture | Le workflow Temporal continue sur un autre worker ; le prochain appel avec la même clé renvoie l'état réel |
| Échec au milieu de la saga | Compensations des étapes déjà faites, statut final `FAILED` avec un code d'erreur et un hint |
| Approval jamais donnée | Expiration de la demande ; le prochain appel renvoie `APPROVAL_EXPIRED` |
| Rafale d'appels d'un agent | Quotas de la gateway, puis erreur `RATE_LIMITED` retryable après délai |

## Déploiement

- **Serveur sans état** : plusieurs instances derrière l'API gateway ; tout l'état est dans Postgres (idempotency, approvals) et Temporal (workflows).
- **Workers Temporal** déployés avec le serveur ou à part, selon la charge des écritures.
- **Un déploiement par domaine** (un MCP server voyage, un MCP server e-commerce) : catalogues d'outils plus petits, scopes séparés, mises en production indépendantes.
- **Versionnement** : un outil modifié de façon incompatible devient un nouvel outil ; la notification `listChanged` prévient les clients.

## Décisions à formaliser en ADR

- Temporal ou un autre moteur de workflow durable pour les sagas.
- Push applicatif ou CIBA pour l'approval, selon l'identity provider.
- Un MCP server par domaine ou un serveur unique.
- Budgets de timeout par outil, à mesurer sur les backends réels.

## Voir aussi

- [Exécution durable avec Temporal](../integration/execution-durable-temporal.md).
- [Sécurité et autorisation MCP](../securite-identite/mcp-authorization.md).
- [Observabilité des agents](../fiabilite-evals/observabilite-agents.md).
- [Gouvernance, audit et multi-tenancy](../securite-identite/gouvernance-audit-multitenancy.md).
- [ADR-003 : approval hors modèle](../portfolio/adr-003-approval-hors-modele.md) et [PoC MCP server voyage](../portfolio/poc-travel-mcp-server.md).
- [Threat model voyage](../portfolio/threat-model-voyage.md).
- [Interfaces agent-ready](interfaces-agent-ready.md) : les tool contracts et la justification de chaque choix.
- [Booking saga](../cas-usage-voyage/booking-saga.md) et [Sécurité et délégation](../cas-usage-voyage/securite.md)
- [mTLS](../securite-identite/mtls.md) : authentification entre le MCP server et les backends.
- [A2A](a2a.md) : quand déléguer une mission entière plutôt qu'appeler un outil.

## Sources

- Spécification MCP (transports, outils, autorisation) : <https://modelcontextprotocol.io>
- Documentation Spring AI, MCP server : <https://docs.spring.io/spring-ai/reference/>
- Documentation Temporal (workflows, sagas) : <https://docs.temporal.io>
- RFC 8693, OAuth 2.0 Token Exchange : <https://www.rfc-editor.org/rfc/rfc8693>
