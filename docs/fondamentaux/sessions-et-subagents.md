---
title: Sessions et subagents
sidebar_label: Sessions et subagents
sidebar_position: 2
description: "Différence entre session et subagent, communication entre sessions par send_message et provenance, leçons pour le multi-agent."
---

# Sessions et subagents

Une session est une conversation complète avec son propre environnement ; un subagent est une boucle lancée à l'intérieur d'une session pour une sous-tâche.

:::tip En bref
- Session et subagent se ressemblent mais ne jouent pas le même rôle.
- Entre sessions, la communication passe par un outil MCP (`send_message`), avec marquage de provenance.
- Aucune mémoire partagée : l'état commun, c'est Git et les systèmes externes.
- Un prompt entre agents doit se suffire à lui-même.
- Le canal entre agents est une surface d'attaque.
:::

## Session ou subagent

| | Session | Subagent |
|---|---|---|
| Ce que c'est | Une conversation complète, avec son conteneur, son clone du dépôt, son historique | Une boucle lancée *dans* une session, pour une sous-tâche |
| Visible par l'humain | Oui, il peut lui écrire | Non : seul son compte rendu remonte |
| Durée | Aussi longtemps qu'il faut | Le temps d'une tâche |
| Communication | Messages | Un prompt en entrée, un compte rendu en sortie |
| Exemple | Une migration de framework sur un dépôt : un chantier de plusieurs jours | Un reviewer de PR |

La boucle elle-même est décrite dans [Agent loop et harness](./agent-loop-et-harness.md).

## Fonctionnement : communication entre sessions

- Le canal est un **outil MCP** : `send_message`.
- Le message est un texte ajouté à la conversation de l'autre session, **marqué comme venant d'une autre session** (provenance).
- La session destinataire doit le traiter comme une donnée, pas comme un ordre de l'utilisateur.
- Il n'y a aucune mémoire partagée. **L'état commun, c'est Git** (branches, PR) et les systèmes externes.

## Leçons pour le multi-agent

1. **Un prompt entre agents se suffit à lui-même** : chemins, décisions, contexte, car l'autre agent ne voit rien d'autre.
2. **Le canal entre agents est une surface d'attaque** : d'où le marquage de provenance et l'interdiction d'agir de façon destructive sur la seule foi d'un message (sujets 10 et 16 de la [carte](../parcours/carte-des-sujets.md)).
3. **Deux agents sur le même code se marchent dessus.** Cas observé : une deuxième session a signalé d'elle-même les clés de traduction qu'elle allait toucher, pour éviter un conflit de merge.

## Pièges et points d'attention

- Attendre d'un subagent qu'il « voie » la conversation de la session : il ne reçoit que son prompt.
- Traiter un message d'une autre session comme une instruction de l'utilisateur.
- Compter sur une mémoire partagée entre agents : coordonner par Git et les systèmes externes.

## Voir aussi

- [Patterns multi-agent](patterns-multi-agent.md).
- [Agent loop et harness](./agent-loop-et-harness.md)
- [Agent ou workflow](./agent-ou-workflow.md)
- [A2A](../protocoles/a2a.md) : protocole de communication entre agents
- [Carte des sujets](../parcours/carte-des-sujets.md) : multi-agent (sujet 8)

## Sources

- Documentation de Claude Code : <https://code.claude.com/docs>
- Observation directe d'une session Claude Code dans le cloud, 17 novembre 2026.
