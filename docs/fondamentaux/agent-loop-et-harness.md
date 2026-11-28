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

[![La boucle d'agent : l'utilisateur envoie un message au harness, qui transmet le contexte au modèle ; le modèle renvoie un tool call, contrôlé par les permissions et les hooks, puis exécuté par des outils locaux ou des serveurs MCP ; le résultat revient dans le contexte jusqu'à la réponse finale](/img/schemas/anatomie-boucle.drawio.svg)](pathname:///img/schemas/anatomie-boucle.drawio.svg)

*La boucle d'agent à l'intérieur d'une session : contexte, tool call, contrôle, exécution, résultat, et on recommence.*

Un tour se déroule en cinq temps :

1. **Contexte.** Le harness envoie au modèle le system prompt, la description des outils, les instructions du projet (`CLAUDE.md`), la conversation et les résultats précédents.
2. **Réponse du modèle.** Soit du texte, ce qui termine le tour, soit un **tool call**.
3. **Contrôle.** Avant toute exécution, le harness applique le mode de permissions, les règles d'autorisation et les *hooks* (scripts lancés avant ou après un outil). Un refus revient au modèle comme un résultat ordinaire : c'est à lui de faire autrement.
4. **Exécution.** Si le tool call passe, le harness l'exécute, localement ou par un client MCP.
5. **Résultat.** Le résultat est ajouté au contexte, et la boucle recommence, jusqu'à une réponse sans tool call.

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

Processus observés dans le conteneur :

```
environment-manager task-run --session … --session-mode resume
/opt/claude-code/bin/claude
```

| Élément | Rôle |
|---|---|
| `claude` | **Claude Code**, le même programme que la ligne de commande sur un poste : c'est le harness |
| `environment-manager` | Couche cloud : prépare le conteneur, clone le dépôt, lance `claude` et le relie à l'app où l'utilisateur lit |
| Fichier JSONL sous `~/.claude/projects/…` | Historique de la session, qui permet de la reprendre |
| `~/.claude/stop-hook-git-check.sh` | Hook de fin de tour, qui vérifie l'état de Git |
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
Ce sont des analogies de rôle, pas des équivalences d'API : à confronter au mini-lab Spring AI (fondations, semaines 1–2).
:::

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
