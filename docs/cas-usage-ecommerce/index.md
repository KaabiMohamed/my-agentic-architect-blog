---
title: "Cas d'usage : assistant e-commerce IA"
sidebar_label: Vue d'ensemble
sidebar_position: 1
description: "Le second cas de référence : un assistant e-commerce IA qui cherche, compare et commande au nom du client, son domaine et son scénario de référence."
---

# Cas d'usage : assistant e-commerce IA

Le second cas de référence de la documentation : un **assistant e-commerce IA** qui cherche, compare, prépare un panier et passe commande au nom du client. Il complète le [cas voyage](../cas-usage-voyage/index.md) : mêmes patterns, contraintes différentes (stock, panier, volumes, retours).

:::tip En bref
- L'agent conseille et prépare, le system of record (catalogue, stock, OMS) décide et enregistre.
- Le panier est **réversible** : l'agent peut le préparer librement. La commande est **irréversible** : elle exige l'approval du client.
- Ce qui se périme, c'est le panier (stock, prix) : la commande s'appuie sur la `cartVersion` que le client a vue.
- Le contenu du catalogue (avis, fiches vendeurs) est du **contenu non fiable** : il informe l'agent, il ne le commande jamais.
:::

## Principe directeur

L'agent interprète, conseille et propose ; le catalogue, le stock et l'OMS décident, exécutent et enregistrent. Le client approuve toute commande, hors du modèle (human-in-the-loop).

## Le domaine en bref

| Notion | Ce qu'il faut savoir |
| --- | --- |
| Catalogue (PIM) | Les produits, leurs variantes (taille, couleur) et leurs attributs. La source de vérité des fiches. |
| Search index | Le catalogue indexé pour la recherche : rapide, mais légèrement en retard sur le stock réel. |
| Stock (WMS) | La disponibilité réelle par entrepôt. Elle bouge en continu, surtout en période de pic. |
| Panier (cart) | Une liste versionnée de variantes et de quantités. Réversible tant que la commande n'est pas passée. |
| Checkout | Le passage du panier à la commande : adresse, livraison, paiement. |
| OMS | Order Management System : crée et suit les commandes, de la confirmation à la livraison. |
| PSP | Payment Service Provider : autorise puis capture le paiement. Une autorisation se libère, une capture se rembourse. |
| Retours (returns) | L'après-vente de l'e-commerce : retours, échanges, remboursements. L'équivalent du servicing du voyage. |
| Marketplace | Des vendeurs tiers qui publient leurs fiches : leur contenu n'est pas maîtrisé par la plateforme. |

## Ce qui change par rapport au voyage

| | Voyage | E-commerce |
|---|---|---|
| Ce qui se périme | L'offre (prix calculé à la volée) | Le panier (stock et prix) |
| Étape réversible | Aucune | Le panier |
| Volume | Peu de transactions, de forte valeur | Beaucoup de transactions, panier moyen plus faible |
| Pics de charge | Saisonniers | Événements commerciaux (soldes, Black Friday) |
| Contenu non fiable | Faible (données fournisseurs) | Fort (avis, fiches de vendeurs tiers) |
| Après-vente | Servicing (change, cancel) | Retours et remboursements |

## Le scénario de référence

1. Un assistant IA externe reçoit une demande du client (« des chaussures de trail en 42, moins de 100 € »).
2. Il cherche dans le catalogue et compare des variantes en stock.
3. Il prépare le panier ; le client peut l'ajuster à tout moment.
4. Il présente le panier final, avec sa version, son total et la livraison.
5. Il passe commande ; le client approuve sur son app, hors de la conversation.
6. La plateforme réserve le stock, autorise le paiement et crée la commande.
7. Le suivi et les retours passent par les mêmes outils, avec les mêmes garde-fous.

**Déploiement progressif** : recherche et conseil d'abord, puis panier, puis commande, puis retours.

## Pages de cette section

- [Architecture C4](architecture.md) : system context, containers, interfaces.
- [Recherche de produits](recherche-produits.md) : le modèle comprend, le moteur trouve.
- [Checkout saga](checkout-saga.md) : du panier à la commande, avec compensations.
- [Sécurité et contenu non fiable](securite.md) : délégation, approval, prompt injection par le catalogue.
- [Exigences non fonctionnelles](exigences.md) : latence, pics, cohérence du stock, coûts.

## Voir aussi

- [Interfaces agent-ready](../protocoles/interfaces-agent-ready.md) : les tool contracts `search_products`, `set_cart_item`, `place_order`.
- [Intégrer un MCP server aux systèmes existants](../protocoles/integration-mcp-server.md)
