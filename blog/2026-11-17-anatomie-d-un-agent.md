---
slug: anatomie-d-un-agent
title: "Anatomie d'un agent : la boucle, le harnais, et quand préférer un graphe"
description: "Ce que fait vraiment un agent de production, observé de l'intérieur, et comment choisir entre agent ouvert, graphe ou simple code."
authors: [mohamed]
tags: [agents, architecture, mcp]
---

L'autre jour, je travaillais avec Claude Code dans le cloud sur un tout autre projet : Brin, mon app de planification. À un moment, j'ai arrêté de lui demander du code et je lui ai posé une question plus curieuse : comment est-ce que tu fonctionnes, de l'intérieur ?

Les réponses se sont révélées être un excellent cas concret. Un agent de production, observé pendant qu'il travaille, c'est rare. Et ça éclaire très bien quatre sujets de ma [carte](/parcours/carte-des-sujets) : la boucle d'agent (sujet 2), agent contre workflow (sujet 4), le multi-agent (sujet 8) et MCP (sujet 9).

Une précaution avant d'entrer dans le détail. Je distingue trois niveaux tout au long du billet : ce que j'ai **observé** dans le conteneur (processus, fichiers), ce que l'agent **dit de lui-même** à partir des outils qu'il reçoit, et ce qui reste **inconnu** (le code source du harnais, l'infrastructure). À lire avec cette prudence en tête.

<!-- truncate -->

## Le modèle n'est pas l'agent

C'est la première chose à remettre en place. Un agent, c'est trois pièces, et le modèle n'en est qu'une.

| Pièce | Rôle | Garde un état ? |
|---|---|---|
| **Le modèle** | Produit du texte, ou un *appel d'outil* (nom + arguments JSON), à partir de ce qu'il a sous les yeux | Non : il oublie tout entre deux appels |
| **Les outils** | Agissent sur le monde : lire un fichier, lancer une commande, appeler une API, un serveur MCP | Selon l'outil |
| **Le harnais** | Fait tourner la boucle, contrôle, exécute, garde l'historique | Oui : c'est lui qui porte la mémoire |

Le modèle ne fait jamais rien lui-même. Il *demande*, le harnais *exécute*.

## La boucle, tour par tour

[![La boucle d'agent : l'utilisateur envoie un message au harnais, qui transmet le contexte au modèle ; le modèle renvoie un appel d'outil, contrôlé par les permissions et les hooks, puis exécuté par des outils locaux ou des serveurs MCP ; le résultat revient dans le contexte jusqu'à la réponse finale](/img/schemas/anatomie-boucle.drawio.svg)](pathname:///img/schemas/anatomie-boucle.drawio.svg)

*La boucle d'agent à l'intérieur d'une session : contexte, appel d'outil, contrôle, exécution, résultat, et on recommence.*

Concrètement, un tour se déroule en cinq temps. D'abord, le harnais envoie au modèle le **contexte** : prompt système, description des outils, consignes du projet (`CLAUDE.md`), conversation, résultats précédents. Le modèle répond alors soit par du texte, ce qui termine le tour, soit par un **appel d'outil**.

Avant d'exécuter quoi que ce soit, le harnais **contrôle** : mode de permissions, règles d'autorisation, *hooks* (des scripts lancés avant ou après un outil). Un refus revient au modèle comme un résultat ordinaire, et c'est à lui de faire autrement.

Si l'appel passe, le harnais l'**exécute**, localement ou par un client MCP. Le **résultat** est ajouté au contexte, et on recommence, jusqu'à une réponse sans appel d'outil.

Rien de magique, donc : c'est le schéma ReAct (raisonner, agir, observer), industrialisé.

## Le harnais en vrai

Voici ce que j'ai **observé** dans le conteneur :

```
environment-manager task-run --session … --session-mode resume
/opt/claude-code/bin/claude
```

`claude`, c'est **Claude Code**, le même programme que la ligne de commande sur un poste : c'est lui, le harnais. `environment-manager` est la couche cloud : elle prépare le conteneur, clone le dépôt, lance `claude` et le relie à l'app où l'utilisateur lit.

Quelques détails parlants. L'historique de la session est un fichier JSONL sous `~/.claude/projects/…`, ce qui permet de la reprendre. Un hook de fin de tour est présent (`~/.claude/stop-hook-git-check.sh`, qui vérifie l'état de Git). Et une sortie d'outil trop grosse est écrite dans un fichier : le modèle n'en reçoit qu'un aperçu.

Au-delà de la boucle, le harnais gère tout le reste : le résumé du contexte quand la conversation devient trop longue (*compaction*), les *skills* (des consignes chargées à la demande), les sous-agents, la reprise de session. Le **Claude Agent SDK** expose d'ailleurs la même boucle en bibliothèque, pour construire son propre agent.

## Session, sous-agent, et comment les agents se parlent

Deux notions se ressemblent mais ne jouent pas le même rôle.

| | Session | Sous-agent |
|---|---|---|
| Ce que c'est | Une conversation complète, avec son conteneur, son clone du dépôt, son historique | Une boucle lancée *dans* une session, pour une sous-tâche |
| Visible par l'humain | Oui, il peut lui écrire | Non : seul son compte rendu remonte |
| Durée | Aussi longtemps qu'il faut | Le temps d'une tâche |
| Communication | Messages | Une consigne en entrée, un compte rendu en sortie |
| Exemple | « Remettre ChatGPT comme assistant » : un chantier de plusieurs jours | Un relecteur de PR |

Entre deux sessions, la communication passe par un **outil MCP** (`send_message`). C'est un texte ajouté à la conversation de l'autre session, **marqué comme venant d'une autre session** : celle-ci doit le traiter comme une donnée, pas comme un ordre de l'utilisateur. Il n'y a aucune mémoire partagée. **L'état commun, c'est Git** (branches, PR) et les systèmes externes.

J'en tire trois leçons pour le multi-agent (sujet 8). Une consigne entre agents doit **se suffire à elle-même** : chemins, décisions, contexte, car l'autre ne voit rien d'autre. Le canal entre agents est une **surface d'attaque**, d'où le marquage de provenance et l'interdiction d'agir de façon destructive sur la seule foi d'un message (sujets 10 et 16). Enfin, deux agents sur le même code se marchent dessus : ici, la deuxième session a signalé d'elle-même les clés de traduction qu'elle allait toucher, pour éviter un conflit de fusion.

## Graphe ou agent ouvert : tout dépend d'où vit le plan

On présente souvent la différence comme une question de nombre de chemins. Je pense que la vraie question est ailleurs : **où vit le plan ?**

Dans un **graphe** (LangGraph, un workflow), le plan est **dans le code**. Le développeur dessine les étapes et les transitions, et le modèle ne choisit qu'aux embranchements prévus. Les chemins sont finis et énumérables.

Dans un **agent ouvert** (Claude Code), le plan est **dans le modèle**, guidé par du texte (consignes, skills). À chaque tour, n'importe quel outil, n'importe quels arguments, autant de fois que nécessaire. Les chemins ne sont pas bornés.

[![Comparaison de l'emplacement du plan : dans un graphe, le plan est dans le code et le modèle ne choisit qu'aux embranchements prévus ; dans un agent ouvert, le plan est dans le modèle, guidé par des consignes, et encadré par des permissions et des hooks](/img/schemas/anatomie-plan.drawio.svg)](pathname:///img/schemas/anatomie-plan.drawio.svg)

*Où vit le plan : dans la structure du code pour un graphe, dans le modèle guidé par du texte pour un agent ouvert.*

| | Graphe | Agent ouvert |
|---|---|---|
| Ce qui garantit le comportement | La structure du code | Les consignes + des garde-fous autour (permissions, hooks) |
| Face à l'imprévu | Bloqué, ou mauvaise branche | S'adapte : lit l'erreur, essaie autre chose |
| Comment on teste | Chaque chemin | Des scénarios et des évaluations |
| Coût | Faible, stable | Variable |

Ce n'est pas binaire pour autant. Un graphe peut contenir un nœud « agent libre », et un agent ouvert peut être encadré par un script d'orchestration (Claude Code a un outil `Workflow` pour ça).

### Les correspondances côté Java

Pour me repérer, j'ai fait la table des équivalences avec Spring AI et LangGraph.

| Claude Code | Spring AI | LangGraph |
|---|---|---|
| Outils (shell, fichiers, MCP) | Méthodes `@Tool`, client MCP | Nœud « tools » |
| Boucle du harnais | Boucle d'appels d'outils du `ChatClient` | Arête qui reboucle modèle ↔ outils (agent ReAct) |
| Hooks | Advisors, intercepteurs | Nœuds ou callbacks avant/après |
| Permissions | À écrire soi-même | À écrire soi-même |
| Contexte + résumé | `ChatMemory` | État du graphe + checkpoints |
| Sous-agent | Un autre `ChatClient` exposé comme outil | Sous-graphe |

Attention : ce sont des analogies de rôle, pas des équivalences d'API. J'y reviens plus bas.

## Quand choisir quoi

Ma règle : **commencer par le plus simple qui suffit**, et ne monter d'un cran que si le cran du dessous ne suffit plus. C'est aussi la ligne d'Anthropic dans *Building effective agents*, qui distingue *workflows* et *agents*.

| Niveau | Quand | Exemple |
|---|---|---|
| Code sans IA | La règle s'écrit | Brin : proposition du jour, journée fermée à minuit |
| Un appel au modèle | Une transformation : résumer, classer, extraire | Suggérer un titre à partir d'une note |
| Chaîne ou graphe | Étapes connues, ordre imposé, prévisibilité | Flux d'un ticket : spec → TDD → CI → relecture → merge |
| Agent ouvert | Tâche variable, imprévus, un humain supervise | Coder un ticket, diagnostiquer un bug, une recherche |

Je prends un **graphe** quand l'ordre est une *règle* (relecture avant merge), qu'il faut *prouver* ce qui s'est passé (audit, conformité), que le *volume* est grand et que le coût doit être stable, ou qu'il y a des *points d'arrêt humains* et des reprises après panne (sujets 6, 7, 12).

Je prends un **agent ouvert** quand on ne connaît pas les étapes d'avance, que l'environnement surprend, que le volume est faible et qu'un humain regarde le résultat.

Et dans la plupart des cas réels, ce sera **hybride** : un squelette en graphe, des nœuds « agent » là où il faut s'adapter.

### Le vrai coût de mise en place

| | Démarrer | Rendre fiable | Exploiter |
|---|---|---|---|
| Agent ouvert sur un harnais existant (Claude Code, Agent SDK) | Facile : consignes + outils | Difficile : évals, garde-fous, cas limites | Coût et durée variables |
| Graphe (LangGraph, LangGraph4j) | Moyen : états, transitions, persistance, reprises | Plus facile : chaque chemin se teste | Prévisible |
| Agent ouvert écrit soi-même (Spring AI, boucle maison) | Moyen | Très difficile : tout ce que fait un harnais est à refaire | À sa charge |

L'agent ouvert déplace la difficulté : peu de travail au départ, beaucoup pour le rendre fiable. Le graphe fait l'inverse. Écrire son propre agent ouvert cumule les deux.

## Un cas concret : Brin, serveur d'outils pour l'agent de l'utilisateur

Brin a fait un choix d'architecture net : **aucune IA côté serveur**. L'agent ouvert, c'est celui de l'utilisateur (Claude, ChatGPT, Grok…). Brin se tient de l'autre côté de la boucle : c'est un **serveur MCP**.

Il fournit trois choses. Des **outils** : créer une tâche, proposer un découpage de projet… Une **méthode en texte**, que l'agent lit et applique : le plan vit dans le modèle, guidé par du texte. Et des **garde-fous dans le code**, là où le texte ne suffit pas : un aperçu obligatoire avant toute opération structurante (*propose* puis *apply*), et aucun outil de suppression.

C'est le principe « l'IA propose, l'humain décide » traduit en contrat d'outils. Si Brin avait un jour sa propre IA (pour trier une boîte de réception, par exemple), ce serait un petit **graphe** : classer, proposer, l'utilisateur valide. Pas un agent ouvert, parce que la décision doit rester à l'utilisateur.

Un détail d'interopérabilité vu le même jour : la liste des outils MCP de Brin pèse 113 Ko, au-delà d'une limite d'environ 100 Ko que des développeurs rapportent pour ChatGPT. La **taille du contrat d'outils** devient une contrainte d'architecture (sujet 9).

## Cinq questions pour l'ADR-001 « agent ou workflow ? »

Voici les questions que je compte poser à chaque cas d'usage.

1. Les étapes sont-elles connues d'avance ? Si oui, graphe.
2. Faut-il prouver le chemin suivi (audit, réglementaire) ? Si oui, graphe, ou agent dans un squelette tracé.
3. Quel volume, quel budget par exécution ? Grand volume, graphe.
4. Qui décide de l'action finale ? Si c'est l'humain, prévoir un point d'approbation explicite dans le contrat d'outils, pas seulement dans le prompt.
5. Que se passe-t-il si l'agent se trompe ? Les garde-fous (permissions, pas de suppression, aperçu) vont dans le code, pas dans les consignes.

## Ce qui reste à vérifier

Le code source du harnais n'a pas été lu : sa description vient de son comportement observé. La limite d'environ 100 Ko côté ChatGPT est rapportée par des développeurs, non confirmée par OpenAI. Et les correspondances Spring AI / LangGraph sont des analogies de rôle, pas des équivalences d'API : à confronter au mini-lab Spring AI (fondations, semaines 1–2).

## Ce que j'en retiens

Le modèle demande, le harnais exécute et se souvient : c'est le harnais qui fait l'agent. La question « agent ou workflow » se ramène à « où vit le plan ». Et les garde-fous qui comptent vraiment vont dans le code, pas dans le prompt.

## Sources

- Anthropic, *Building effective agents* (déc. 2024) : workflows vs agents, « commencer simple ».
- Documentation de Claude Code : <https://code.claude.com/docs>
- Observation directe d'une session Claude Code dans le cloud, 17 novembre 2026.
