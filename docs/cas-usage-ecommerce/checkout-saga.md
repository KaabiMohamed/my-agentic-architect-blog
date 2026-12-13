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

[![Diagramme dynamique C4, style séquence. Participants : client, assistant IA externe, agent interface (MCP server), orchestrator, WMS, PSP et OMS. Préparation réversible : 1, l'assistant recherche avec search_products ; 2, il remplit le panier avec set_cart_item, idempotent ; 3, il relit le panier et sa cartVersion figée ; 4, le client donne son accord explicite sur la cartVersion, out-of-band. Saga orchestrée : 5, l'agent interface lance la saga, workflowId égal à l'idempotency key ; 6, l'orchestrator réserve le stock auprès du WMS ; 7, il autorise le paiement auprès du PSP, sans capture ; 8, il crée la commande dans l'OMS ; 9, il confirme la commande. Compensations : 10, si 8 échoue, il annule l'autorisation (void authorization) ; 11, si 7 ou 8 échoue, il libère le stock (release stock)](/img/schemas/ecommerce-checkout-saga.drawio.svg)](pathname:///img/schemas/ecommerce-checkout-saga.drawio.svg)

*Diagramme dynamique C4 : le panier se prépare librement (1 à 4) ; la commande s'écrit en saga (5 à 9), avec ses compensations (10 et 11).*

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
| 6. Réserver le stock | WMS | Libérer le stock | On ne fait payer que ce qui peut être livré. |
| 7. Autoriser le paiement | PSP | Annuler l'autorisation | Une autorisation se libère sans frais pour le client. |
| 8. Créer la commande | OMS | Annuler la commande | L'OMS ne voit que des commandes payables et livrables. |
| Ensuite : capturer le paiement | PSP | Rembourser | Au moment de l'expédition, hors de la saga de commande. |

Le workflow est identifié par l'idempotency key de `place_order` (`workflowId`) : un second appel avec la même clé ne relance rien, il renvoie l'état de la saga.

:::caution Règle
Un agent ne transforme jamais une intention ambiguë en commande. Sans accord du client sur une `cartVersion` précise, il n'y a pas de saga.
:::

## Cas limites

| Situation | Comportement |
|---|---|
| Stock épuisé à l'étape 6 | Fin de la saga, `OUT_OF_STOCK` ; l'agent propose une autre variante. |
| Paiement refusé à l'étape 7 | Compensation : stock libéré ; `PAYMENT_DECLINED`. |
| OMS indisponible à l'étape 8 | Retries bornés, puis compensations : autorisation annulée, stock libéré. |
| Timeout du tool call | `IN_PROGRESS` ; l'agent rappelle avec la même clé. |
| Commande partiellement livrable | Décision métier à formaliser en ADR : scinder la commande ou demander au client. |

## Voir aussi

- [Interfaces agent-ready](../protocoles/interfaces-agent-ready.md) : le contrat de `place_order`.
- [Intégrer un MCP server aux systèmes existants](../protocoles/integration-mcp-server.md) : l'orchestrator et l'idempotency store.
- [Booking saga](../cas-usage-voyage/booking-saga.md) : la saga équivalente côté voyage.
- [UCP (Universal Commerce Protocol)](../protocoles/ucp.md) : exposer ce checkout aux agents du marché, devant la même saga.
- [ACP (Agentic Commerce Protocol)](../protocoles/acp.md) : le même checkout exposé par un second adaptateur fin.
- [Deterministic simulation testing](../fiabilite-evals/deterministic-simulation-testing.md) : rejouer les échecs de la saga.
