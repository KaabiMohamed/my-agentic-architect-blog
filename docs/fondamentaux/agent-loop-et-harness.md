---
title: Agent loop et harness
sidebar_label: Agent loop et harness
sidebar_position: 1
description: "Les trois pièces d'un agent (modèle, outils, harness), la boucle tour par tour et tout ce que le harness gère autour."
---

# Agent loop et harness

Un agent est l'assemblage d'un modèle, d'outils et d'un harness qui fait tourner la boucle : le modèle demande, le harness exécute.

:::tip En bref
- Le modèle n'est pas l'agent : c'est une pièce sur trois, et il ne garde aucun état entre deux appels.
- Le harness porte la mémoire, contrôle chaque tool call et l'exécute.
- L'agent loop est le pattern ReAct (raisonner, agir, observer), industrialisé.
- Au-delà de la boucle, le harness gère permissions, hooks, compaction, skills, subagents et reprise de session.
- Les guardrails qui comptent vraiment vont dans le code, pas dans le prompt.
:::

## Les trois pièces

| Pièce | Rôle | Garde un état ? |
|---|---|---|
| **Le modèle** | Produit du texte, ou un *tool call* (nom + arguments JSON), à partir de ce qu'il a sous les yeux | Non : il oublie tout entre deux appels |
| **Les outils** | Agissent sur le monde : lire un fichier, lancer une commande, appeler une API, un serveur MCP | Selon l'outil |
| **Le harness** | Fait tourner la boucle, contrôle, exécute, garde l'historique | Oui : c'est lui qui porte la mémoire |

Le modèle ne fait jamais rien lui-même. Il *demande*, le harness *exécute*.

## Fonctionnement : la boucle, tour par tour

[![Diagramme dynamique de la boucle d'agent. Éléments : l'utilisateur et, dans la session (un conteneur), les composants harness, modèle, permissions (modes, règles, hooks), outils locaux, serveurs MCP et contexte. Relations : 1, l'utilisateur envoie un message au harness ; 2, le harness envoie le contexte au modèle ; 3, le modèle renvoie un tool call ; 4, le harness fait vérifier le tool call par les permissions ; 5, il est exécuté en local par les outils locaux, ou 6, via un serveur MCP ; 7 et 8, le résultat est ajouté au contexte ; 9, le harness relit le contexte et recommence en 2 ; 10, quand le modèle répond sans tool call, le harness renvoie la réponse finale à l'utilisateur](/img/schemas/anatomie-boucle.drawio.svg)](pathname:///img/schemas/anatomie-boucle.drawio.svg)

*Diagramme dynamique C4 : la boucle d'agent à l'intérieur d'une session ; contexte, tool call, contrôle, exécution, résultat, et on recommence.*

Un tour se déroule en cinq temps (entre parenthèses, les flèches du schéma) :

- **Contexte** (2). Le harness envoie au modèle le system prompt, la description des outils, les instructions du projet (`CLAUDE.md`), la conversation et les résultats précédents.
- **Réponse du modèle** (3). Soit du texte, ce qui termine le tour, soit un **tool call**.
- **Contrôle** (4). Avant toute exécution, le harness applique le mode de permissions, les règles d'autorisation et les *hooks* (scripts lancés avant ou après un outil). Un refus revient au modèle comme un résultat ordinaire : c'est à lui de faire autrement.
- **Exécution** (5 ou 6). Si le tool call passe, le harness l'exécute, localement ou par un client MCP.
- **Résultat** (7 ou 8, puis 9). Le résultat est ajouté au contexte, et la boucle recommence, jusqu'à une réponse sans tool call (10).

Rien de magique : c'est le pattern ReAct (raisonner, agir, observer), industrialisé.

## Ce que le harness gère

Au-delà de la boucle, le harness prend en charge :

- **Permissions** : mode de permissions et règles d'autorisation, appliqués avant chaque tool call.
- **Hooks** : scripts exécutés avant ou après un outil, ou en fin de tour.
- ***Compaction*** (résumé du contexte quand la conversation devient trop longue).
- ***Skills*** (instructions chargées à la demande).
- **Subagents** : boucles lancées dans la session pour une sous-tâche (voir [Sessions et subagents](./sessions-et-subagents.md)).
- **Reprise de session** : l'historique est persisté, ce qui permet de reprendre une session.
- **Sorties volumineuses** : une sortie d'outil trop grosse est écrite dans un fichier, le modèle n'en reçoit qu'un aperçu.

## Observation : Claude Code dans le cloud (17/11/2026)

Observation directe d'une session Claude Code dans le cloud, le 17 novembre 2026. Trois niveaux sont distingués :

- ce qui est **observé** dans le conteneur (processus, fichiers) ;
- ce que l'agent **dit de lui-même** à partir des outils qu'il reçoit ;
- ce qui reste **inconnu** (le code source du harness, l'infrastructure).

Deux processus sont observés dans le conteneur : un gestionnaire d'environnement, lancé en mode reprise de session, et le programme Claude Code lui-même.

| Élément | Rôle |
|---|---|
| Claude Code | Le même programme que la ligne de commande sur un poste : c'est le harness |
| Gestionnaire d'environnement | Couche cloud : prépare le conteneur, clone le dépôt, lance le harness et le relie à l'app où l'utilisateur lit |
| Journal de session, dans le répertoire de configuration de l'utilisateur | Historique de la session, qui permet de la reprendre |
| Hook de fin de tour | Vérifie l'état de Git avant de rendre la main |
| Fichier de sortie d'outil | Une sortie trop grosse est écrite dans un fichier ; le modèle n'en reçoit qu'un aperçu |

:::caution À vérifier
Le code source du harness n'a pas été lu : sa description vient de son comportement observé.
:::

## Claude Agent SDK

Le **Claude Agent SDK** expose la même boucle en bibliothèque, pour construire son propre agent. Voir le coût de mise en place comparé dans [Agent ou workflow](./agent-ou-workflow.md#complexité-de-mise-en-place).

## Correspondances Claude Code / Spring AI / LangGraph

| Claude Code | Spring AI | LangGraph |
|---|---|---|
| Outils (shell, fichiers, MCP) | Méthodes `@Tool`, client MCP | Nœud « tools » |
| Boucle du harness | Boucle de tool calling du `ChatClient` | Edge qui reboucle modèle ↔ outils (agent ReAct) |
| Hooks | Advisors, intercepteurs | Nœuds ou callbacks avant/après |
| Permissions | À écrire soi-même | À écrire soi-même |
| Contexte + compaction | `ChatMemory` | State + checkpoints |
| Subagent | Un autre `ChatClient` exposé comme outil | Subgraph |

:::caution À vérifier
Ce sont des analogies de rôle, pas des équivalences d'API.
:::

## Exigences non fonctionnelles du harness

Un harness qu'on construit soi-même (avec un SDK ou un framework) doit borner sa boucle. Ce sont des exigences à écrire, pas des réglages par défaut :

| Exigence | Exemple de règle | Pourquoi |
| --- | --- | --- |
| budget de tours | au plus N tool calls par tâche, puis arrêt avec un compte rendu | une boucle sans fin coûte et ne rend rien |
| budget de coût | plafond de tokens ou de dépense par tâche et par utilisateur | le coût d'un agent varie d'un ordre de grandeur d'une tâche à l'autre |
| timeouts | un délai par appel de modèle, par outil, et un délai global de la tâche | un outil bloqué ne doit pas geler la session |
| détection de boucle | même outil avec les mêmes arguments plusieurs fois de suite : arrêt ou changement de stratégie | le modèle répète souvent un appel qui échoue |
| traçabilité | chaque tour journalisé (contexte envoyé, tool call, décision de permission, résultat) | expliquer après coup ce que l'agent a fait, et reprendre |

## Pièges et points d'attention

- Confondre le modèle et l'agent : le modèle ne garde rien, l'état est dans le harness.
- Un refus de permission n'arrête pas la boucle : il revient au modèle comme un résultat, et le modèle peut tenter autre chose.
- Avec Spring AI ou LangGraph, les permissions sont à écrire soi-même.

## Voir aussi

- [Sessions et subagents](./sessions-et-subagents.md)
- [Agent ou workflow](./agent-ou-workflow.md)
- [Carte des sujets](../parcours/carte-des-sujets.md) : boucle d'agent (sujet 2)

## Sources

- Documentation de Claude Code : <https://code.claude.com/docs>
- Observation directe d'une session Claude Code dans le cloud, 17 novembre 2026.
