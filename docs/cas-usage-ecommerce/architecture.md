---
title: Architecture C4
sidebar_label: Architecture C4
sidebar_position: 2
description: "Vues C4 de l'assistant e-commerce IA : system context, containers, et les interfaces agent-ready exposées."
---

# Architecture C4

Les vues C4 de la plateforme e-commerce agent-ready, au niveau system context puis containers.

:::tip En bref
- Le système conçu est la **plateforme**, pas l'assistant : l'assistant est externe et interchangeable.
- La recherche lit d'abord le **search index** ; les écritures engageantes passent par l'**orchestrator**.
- Le panier est une écriture réversible servie directement par le service Cart.
:::

## System context

[![Diagramme de contexte C4. Éléments : le client et le service client (personnes), la plateforme e-commerce agent-ready (le système conçu), et les systèmes externes assistant IA externe, vendeurs, payment (PSP), carriers et identity provider. Relations : le client fait sa demande à l'assistant ; l'assistant appelle les outils de la plateforme par MCP, A2A ou REST ; la plateforme lit le catalogue et le stock chez les vendeurs, fait payer par le PSP, fait expédier par les carriers et escalade les cas limites vers le service client ; l'assistant demande le consentement du client à l'identity provider (OAuth2 / OIDC)](/img/schemas/ecommerce-c4-contexte.drawio.svg)](pathname:///img/schemas/ecommerce-c4-contexte.drawio.svg)

*Diagramme de contexte C4 : l'assistant converse et propose, la plateforme décide, exécute et enregistre.*

| Acteur ou système | Rôle |
|---|---|
| Client | Exprime le besoin, approuve la commande sur son app. |
| Assistant IA externe | Converse, conseille, appelle les outils de la plateforme. |
| Plateforme e-commerce agent-ready | Le système conçu : expose des capacités métier, applique les règles et les garde-fous. |
| Vendeurs | Publient les fiches et le stock (marques, marketplace). |
| PSP | Autorise et capture les paiements. |
| Carriers | Livraison, suivi, retours. |
| Identity provider | Authentifie le client et recueille son consentement (OAuth2 / OIDC). |
| Service client | Reprend les edge cases que l'agent ne doit pas trancher. |

## Containers

[![Diagramme de containers C4. Éléments : l'assistant IA externe (système externe) et, dans la plateforme e-commerce agent-ready, les containers API gateway, agent interface, orchestrator, Catalogue, Cart, Payment, Orders (OMS), Returns et observabilité et gouvernance, et les stockages search index et systems of record (PIM, WMS, OMS). Relations : l'assistant appelle les outils via l'API gateway (MCP, A2A) ; la gateway transmet les appels autorisés à l'agent interface ; l'agent interface lit d'abord le search index (read-first) et lance les écritures engageantes via l'orchestrator ; l'orchestrator appelle Catalogue, Cart, Payment, Orders et Returns ; Returns lit et écrit la source de vérité dans les systems of record ; la gateway, l'agent interface et l'orchestrator envoient traces et audit à l'observabilité et gouvernance](/img/schemas/ecommerce-c4-conteneurs.drawio.svg)](pathname:///img/schemas/ecommerce-c4-conteneurs.drawio.svg)

*Diagramme de containers C4 : le panier est réversible, la commande passe par l'orchestrator et l'approval du client.*

| Container | Rôle | Pourquoi ce découpage |
|---|---|---|
| API gateway | Authentification, scopes, rate limiting | Les quotas doivent exister hors du modèle : un agent peut boucler. |
| Agent interface | MCP server, A2A server, tool registry | Une façade stable pour les agents, indépendante des API internes. |
| Search index | Recherche rapide dans le catalogue | Lire d'abord l'index protège les services transactionnels. |
| Orchestrator | Checkout saga, reprise après panne | La commande enchaîne stock, paiement et OMS : il faut des compensations. |
| Services Catalogue, Cart, Payment, Orders, Returns | Capacités métier existantes | Ils gardent leurs règles ; l'agent n'en duplique aucune. |
| Systems of record | PIM, WMS, OMS | La source de vérité reste où elle est. |
| Observabilité et gouvernance | Traces, audit, evals, coûts | Reconstituer qui a commandé quoi, au nom de qui. |

## Interfaces agent-ready

Les trois outils de référence sont détaillés, avec la justification de chaque choix, dans la fiche [Interfaces agent-ready](../protocoles/interfaces-agent-ready.md) :

| Outil | Nature | Scope |
|---|---|---|
| `search_products` | Lecture | `catalog.read` |
| `set_cart_item` | Écriture réversible, idempotente par construction | `cart.write` |
| `place_order` | Écriture irréversible, approval du client | `orders.place` |

Outils à concevoir ensuite, sur les mêmes principes : `get_order_status` (lecture), `request_return` (écriture, approval du client).

## Livrables

- Vues C4 : system context, containers, components des containers critiques (Agent interface, Orchestrator).
- ADR à rédiger, en parallèle de ceux du voyage :
  1. *Panier côté plateforme ou côté assistant* : où vit l'état du panier.
  2. *Approval de la commande* : push applicatif ou CIBA.
  3. *Contenu tiers* : comment le catalogue de la marketplace est exposé à l'agent.

## Voir aussi

- [Checkout saga](checkout-saga.md)
- [Intégrer un MCP server aux systèmes existants](../protocoles/integration-mcp-server.md)
- [Architecture C4 du cas voyage](../cas-usage-voyage/architecture.md)
