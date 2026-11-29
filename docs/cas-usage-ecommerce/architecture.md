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

[![C4 niveau 1 : le client parle à un assistant IA externe, qui appelle la plateforme e-commerce par MCP, A2A ou REST ; la plateforme s'appuie sur les vendeurs, le PSP et les transporteurs, et escalade les cas limites vers le service client ; le consentement passe par l'identity provider](/img/schemas/ecommerce-c4-contexte.drawio.svg)](pathname:///img/schemas/ecommerce-c4-contexte.drawio.svg)

*Le contexte : l'assistant converse et propose, la plateforme décide, exécute et enregistre.*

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

[![C4 niveau 2 : API gateway, agent interface, orchestrator, search index, services Catalogue, Cart, Payment, Orders (OMS) et Returns, systems of record (PIM, WMS, OMS), et une couche d'observabilité et de gouvernance transverse](/img/schemas/ecommerce-c4-conteneurs.drawio.svg)](pathname:///img/schemas/ecommerce-c4-conteneurs.drawio.svg)

*Les containers : le panier est réversible, la commande passe par l'orchestrator et l'approval du client.*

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
