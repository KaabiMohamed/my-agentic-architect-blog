---
title: Checkout saga
sidebar_label: Checkout saga
sidebar_position: 4
description: "Du panier à la commande : une préparation réversible, puis une saga orchestrée avec compensations (stock, paiement, OMS)."
---

# Checkout saga

Le checkout transforme un panier réversible en une commande irréversible. La préparation se fait librement ; l'écriture engageante passe par une saga orchestrée, avec une compensation pour chaque étape.

:::tip En bref
- **Préparation réversible** : search, panier (`set_cart_item`, idempotent), revue du panier, accord du client.
- **Saga** : réservation du stock, autorisation du paiement, création de la commande.
- **Compensations** : libérer le stock, annuler l'autorisation.
- **Autoriser n'est pas encaisser** : la capture a lieu à l'expédition.
:::

[![Checkout saga : préparation réversible (search, cart, review cart, customer consent) puis saga orchestrée (reserve stock, authorize payment, create order, commande confirmée), avec les compensations release stock et void authorization en cas d'échec](/img/schemas/ecommerce-checkout-saga.drawio.svg)](pathname:///img/schemas/ecommerce-checkout-saga.drawio.svg)

*Le panier se prépare librement ; la commande s'écrit en saga.*

## La préparation, réversible

| Étape | Outil | Point de conception |
|---|---|---|
| Recherche | `search_products` | Renvoie des variantes en stock, avec leur `variantId`. |
| Panier | `set_cart_item` | Quantité absolue : un retry ne double jamais un article. |
| Revue | lecture du panier | Le client voit le panier exact et sa `cartVersion`. |
| Accord | approval hors du modèle | L'accord porte sur cette `cartVersion` et ce total. |

Si le panier change entre la revue et l'accord (stock épuisé, prix modifié, ajout depuis un autre appareil), la version change : on revient à la revue.

## La saga, orchestrée

| Étape | Système | Compensation si une étape suivante échoue | Pourquoi cet ordre |
|---|---|---|---|
| 1. Réserver le stock | WMS | Libérer le stock | On ne fait payer que ce qui peut être livré. |
| 2. Autoriser le paiement | PSP | Annuler l'autorisation | Une autorisation se libère sans frais pour le client. |
| 3. Créer la commande | OMS | Annuler la commande | L'OMS ne voit que des commandes payables et livrables. |
| 4. Capturer le paiement | PSP | Rembourser | Au moment de l'expédition, hors de la saga de commande. |

Le workflow est identifié par l'idempotency key de `place_order` (`workflowId`) : un second appel avec la même clé ne relance rien, il renvoie l'état de la saga.

:::caution Règle
Un agent ne transforme jamais une intention ambiguë en commande. Sans accord du client sur une `cartVersion` précise, il n'y a pas de saga.
:::

## Cas limites

| Situation | Comportement |
|---|---|
| Stock épuisé à l'étape 1 | Fin de la saga, `OUT_OF_STOCK` ; l'agent propose une autre variante. |
| Paiement refusé à l'étape 2 | Compensation : stock libéré ; `PAYMENT_DECLINED`. |
| OMS indisponible à l'étape 3 | Retries bornés, puis compensations : autorisation annulée, stock libéré. |
| Timeout du tool call | `IN_PROGRESS` ; l'agent rappelle avec la même clé. |
| Commande partiellement livrable | Décision métier à formaliser en ADR : scinder la commande ou demander au client. |

## Voir aussi

- [Interfaces agent-ready](../protocoles/interfaces-agent-ready.md) : le contrat de `place_order`.
- [Intégrer un MCP server aux systèmes existants](../protocoles/integration-mcp-server.md) : l'orchestrator et l'idempotency store.
- [Booking saga](../cas-usage-voyage/booking-saga.md) : la saga équivalente côté voyage.
- [UCP (Universal Commerce Protocol)](../protocoles/ucp.md) : exposer ce checkout aux agents du marché, devant la même saga.
- [ACP (Agentic Commerce Protocol)](../protocoles/acp.md) : le même checkout exposé par un second adaptateur fin.
- [Deterministic simulation testing](../fiabilite-evals/deterministic-simulation-testing.md) : rejouer les échecs de la saga.
