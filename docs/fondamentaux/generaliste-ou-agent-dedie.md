---
title: IA généraliste ou agent dédié
sidebar_label: IA généraliste ou agent dédié
sidebar_position: 4
description: "Servir ses capacités à une IA généraliste via MCP, ou construire son propre agent dédié : avantages, limites, et une architecture qui sert les deux."
---

# IA généraliste ou agent dédié

Une entreprise peut rendre ses capacités accessibles aux agents de deux façons : laisser une **IA généraliste** (ChatGPT, Claude, Copilot…) appeler son MCP server, ou construire son **agent dédié**, sur son site ou son app. Le choix détermine qui pilote la conversation, et donc où doit vivre le guidage.

:::tip En bref
- **IA généraliste via MCP** : accès immédiat aux clients, rien à exploiter côté agent, mais aucun contrôle du prompt, du modèle ni de l'interface.
- **Agent dédié** : contrôle total, evals de bout en bout, interface riche, mais tout est à construire, exploiter et payer.
- Les **tool contracts** sont l'actif commun : construits une fois, ils servent les deux.
- Moins on contrôle le client, plus le **guidage doit vivre dans les réponses du serveur** (facets, relaxations, hints).
- Variante : exposer l'agent dédié en **A2A**, pour qu'une IA généraliste lui délègue une mission entière.
:::

## Les deux modèles

[![Diagramme de containers. Éléments : côté IA généraliste, un client et l'assistant généraliste, système externe dont le prompt et le modèle sont hors de contrôle ; côté agent dédié, un client et l'agent du marchand, dont le prompt, le modèle, l'interface et les evals sont sous contrôle ; dans la plateforme, le MCP server (tool contracts, garde-fous, guidage dans les réponses), l'A2A server et les systèmes existants (catalogue, panier, gestion des commandes). Relations : chaque client converse avec son assistant ; l'assistant généraliste et l'agent du marchand appellent les outils du MCP server (MCP, tools/call) ; le MCP server appelle les systèmes existants ; en variante, l'assistant généraliste délègue une mission entière à l'A2A server (A2A), qui la fait exécuter par l'agent du marchand](/img/schemas/generaliste-dedie.drawio.svg)](pathname:///img/schemas/generaliste-dedie.drawio.svg)

*Diagramme de containers C4 : un seul MCP server, deux façons de le servir.*

| | IA généraliste via MCP | Agent dédié |
|---|---|---|
| Accès aux clients | Le client est déjà dans son assistant, rien à installer. | Il faut amener le trafic sur son site ou son app. |
| Ce qu'on construit | Le MCP server seulement. | L'agent, son prompt, son interface, son exploitation, en plus du MCP server. |
| Coût d'inférence | Porté par l'assistant. | Porté par l'entreprise. |
| Contrôle du prompt et du modèle | Aucun : les seuls leviers sont les descriptions d'outils et les réponses. | Total : choix du modèle, du prompt, des garde-fous. |
| Conversation | Le client peut comparer avec des concurrents dans la même conversation. | Parcours maîtrisé de bout en bout. |
| Interface | Du texte, selon ce que l'assistant affiche. | Interface riche : facets en boutons, cartes produit, panier visible. |
| Evals | Impossible de tester tous les assistants du marché ; on teste le serveur. | Testable de bout en bout, sur un jeu de conversations. |
| Personnalisation | Limitée, soumise au consentement donné dans l'assistant. | Données first-party : historique, tailles, préférences. |
| Contraintes | Limites des clients (nombre et taille des outils), OAuth avec chaque client. | Toute la sécurité et l'exploitation sont à sa charge. |

## Quand choisir quoi

| Situation | Choix | Pourquoi |
|---|---|---|
| Être présent là où sont déjà les clients | IA généraliste | La distribution est le critère principal. |
| Parcours complexe, à forte valeur, avec conseil | Agent dédié | Il faut maîtriser la conversation et la mesurer. |
| Données sensibles ou parcours réglementé | Agent dédié, ou IA généraliste en lecture seule | Les écritures restent dans un parcours contrôlé. |
| Démarrage, budget limité | IA généraliste en lecture seule | Aucun agent à exploiter, risque minimal. |

## L'architecture recommandée : les deux, sur une seule base

1. **Un seul MCP server**, avec les tool contracts, les garde-fous et le guidage dans les réponses. C'est l'actif durable. Voir [Interfaces agent-ready](../protocoles/interfaces-agent-ready.md).
2. **L'agent dédié comme premier client** : on y mesure, on y teste, on y maîtrise l'expérience.
3. **Ouverture progressive aux IA généralistes** : la lecture d'abord (recherche), puis les écritures réversibles (panier), puis les écritures engageantes (commande, réservation), toujours avec approval hors du modèle.
4. **Variante A2A** : l'agent dédié est exposé comme A2A server. L'IA généraliste ne lui délègue plus des outils un par un, mais une mission entière (« trouve et commande des chaussures de trail ») ; l'agent dédié garde le contrôle du parcours. Voir [A2A](../protocoles/a2a.md).

## Où mettre le guidage

| Levier | IA généraliste | Agent dédié |
|---|---|---|
| Prompt système | Non disponible | Oui |
| Descriptions des outils | Oui : c'est le premier levier | Oui |
| Réponses des outils (facets, `suggestedClarification`, relaxations, hints d'erreur) | Oui : c'est le levier principal | Oui |
| Garde-fous dans le code (scopes, schémas, idempotency key, approval) | Oui, indispensables | Oui, indispensables |

Exemple complet du guidage par les réponses : [Recherche de produits](../cas-usage-ecommerce/recherche-produits.md#comment-lagent-est-guidé).

## Pièges et points d'attention

- Concevoir les outils pour son propre agent seulement, en comptant sur son prompt : ils deviennent inutilisables par une IA généraliste.
- Exposer les écritures engageantes aux IA généralistes dès le départ.
- Mettre une règle importante dans le prompt de l'agent dédié au lieu du serveur : elle disparaît dès qu'un autre client appelle les outils.
- Oublier que chaque IA généraliste a ses propres limites (taille du catalogue d'outils, affichage).

## Application aux deux cas d'usage

| | Voyage | E-commerce |
|---|---|---|
| IA généraliste | Recherche d'offres, puis réservation avec approval du voyageur | Recherche de produits, panier, puis commande avec approval du client |
| Agent dédié | Servicing (change, cancel, perturbations), où le parcours doit être maîtrisé | Conseil, comparaison, retours |
| Variante A2A | Délégation du rebooking après une perturbation | Délégation d'une mission d'achat complète |

## Voir aussi

- [Agent ou workflow](agent-ou-workflow.md)
- [Interfaces agent-ready](../protocoles/interfaces-agent-ready.md)
- [Intégrer un MCP server aux systèmes existants](../protocoles/integration-mcp-server.md)
- [A2A](../protocoles/a2a.md)
- [Recherche de produits](../cas-usage-ecommerce/recherche-produits.md)
