---
title: Agent ou workflow
sidebar_label: Agent ou workflow
sidebar_position: 3
description: "Choisir entre code, appel au modèle, graphe ou agent ouvert : la question est de savoir où vit le plan."
---

# Agent ou workflow

Le choix entre un graphe (workflow) et un agent ouvert se ramène à une question : où vit le plan, dans le code ou dans le modèle ?

:::tip En bref
- Graphe : le plan est dans le code, les chemins sont finis et énumérables.
- Agent ouvert : le plan est dans le modèle, guidé par du texte, les chemins ne sont pas bornés.
- Commencer par le plus simple qui suffit : code, un appel, graphe, puis agent ouvert.
- La plupart des cas réels sont hybrides.
- L'agent ouvert est facile à démarrer et difficile à rendre fiable ; le graphe fait l'inverse.
:::

## Fonctionnement : où vit le plan

La différence est souvent présentée comme une question de nombre de chemins. La vraie question est : **où vit le plan ?**

- **Graphe** (LangGraph, un workflow) : le plan est **dans le code**. Le développeur dessine les étapes et les transitions ; le modèle ne choisit qu'aux embranchements prévus. Les chemins sont finis et énumérables.
- **Agent ouvert** (Claude Code) : le plan est **dans le modèle**, guidé par du texte (instructions, skills). À chaque tour, n'importe quel outil, n'importe quels arguments, autant de fois que nécessaire. Les chemins ne sont pas bornés.

[![Comparaison de l'emplacement du plan : dans un graphe, le plan est dans le code et le modèle ne choisit qu'aux embranchements prévus ; dans un agent ouvert, le plan est dans le modèle, guidé par des instructions, et encadré par des permissions et des hooks](/img/schemas/anatomie-plan.drawio.svg)](pathname:///img/schemas/anatomie-plan.drawio.svg)

*Où vit le plan : dans la structure du code pour un graphe, dans le modèle guidé par du texte pour un agent ouvert.*

| | Graphe | Agent ouvert |
|---|---|---|
| Ce qui garantit le comportement | La structure du code | Les instructions + des guardrails autour (permissions, hooks) |
| Face à l'imprévu | Bloqué, ou mauvaise branche | S'adapte : lit l'erreur, essaie autre chose |
| Comment on teste | Chaque chemin | Des scénarios et des evals |
| Coût | Faible, stable | Variable |

Ce n'est pas binaire : un graphe peut contenir un nœud « agent libre », et un agent ouvert peut être encadré par un script d'orchestration (Claude Code a un outil `Workflow` pour ça). Les correspondances entre Claude Code, Spring AI et LangGraph sont dans [Agent loop et harness](./agent-loop-et-harness.md#correspondances-claude-code--spring-ai--langgraph).

## Commencer simple

Règle : **commencer par le plus simple qui suffit**, et ne monter d'un cran que si le cran du dessous ne suffit plus. C'est aussi la ligne d'Anthropic dans *Building effective agents*, qui distingue *workflows* et *agents*.

| Niveau | Quand | Exemple |
|---|---|---|
| Code sans IA | La règle s'écrit | Brin : proposition du jour, journée fermée à minuit |
| Un appel au modèle | Une transformation : résumer, classer, extraire | Suggérer un titre à partir d'une note |
| Chaîne ou graphe | Étapes connues, ordre imposé, prévisibilité | Workflow d'un ticket : spec → TDD → CI → review → merge |
| Agent ouvert | Tâche variable, imprévus, un humain supervise | Coder un ticket, diagnostiquer un bug, une recherche |

## Quand choisir quoi

| Choisir un graphe quand… | Choisir un agent ouvert quand… |
|---|---|
| l'ordre est une *règle* (review avant merge) | on ne connaît pas les étapes d'avance |
| il faut *prouver* ce qui s'est passé (audit, conformité) | l'environnement surprend |
| le *volume* est grand et le coût doit être stable | le volume est faible |
| il y a du *human-in-the-loop* et des reprises après panne (sujets 6, 7, 12 de la [carte](../parcours/carte-des-sujets.md)) | un humain regarde le résultat |

Dans la plupart des cas réels, la solution est **hybride** : un squelette en graphe, des nœuds « agent » là où il faut s'adapter.

## Complexité de mise en place

| | Démarrer | Rendre fiable | Exploiter |
|---|---|---|---|
| Agent ouvert sur un harness existant (Claude Code, Agent SDK) | Facile : prompts + outils | Difficile : evals, guardrails, cas limites | Coût et durée variables |
| Graphe (LangGraph, LangGraph4j) | Moyen : états, transitions, persistance, reprises | Plus facile : chaque chemin se teste | Prévisible |
| Agent ouvert écrit soi-même (Spring AI, boucle maison) | Moyen | Très difficile : tout ce que fait un harness est à refaire | À sa charge |

L'agent ouvert déplace la difficulté : peu de travail au départ, beaucoup pour le rendre fiable. Le graphe fait l'inverse. Écrire son propre agent ouvert cumule les deux.

## Exemple d'architecture : Brin comme serveur MCP

Brin, une app de planification, fait un choix d'architecture net : **aucune IA côté serveur**. L'agent ouvert est celui de l'utilisateur (Claude, ChatGPT, Grok…). Brin se tient de l'autre côté de la boucle : c'est un **serveur MCP**.

Brin fournit trois choses :

- des **outils** : créer une tâche, proposer un découpage de projet… ;
- une **méthode en texte**, que l'agent lit et applique : le plan vit dans le modèle, guidé par du texte ;
- des **guardrails dans le code**, là où le texte ne suffit pas : un aperçu obligatoire avant toute opération structurante (*propose* puis *apply*), et aucun outil de suppression.

C'est le principe « l'IA propose, l'humain décide » traduit en contrat d'outils. Si Brin avait un jour sa propre IA (pour trier une boîte de réception, par exemple), ce serait un petit **graphe** : classer, proposer, l'utilisateur valide. Pas un agent ouvert, parce que la décision doit rester à l'utilisateur.

### Contrainte : la taille du contrat d'outils

Constat du 17 novembre 2026 : la liste des outils MCP de Brin pèse 113 Ko, au-delà d'une limite d'environ 100 Ko que des développeurs rapportent pour ChatGPT. La **taille du contrat d'outils** devient une contrainte d'architecture (sujet 9 de la [carte](../parcours/carte-des-sujets.md)).

:::caution À vérifier
La limite d'environ 100 Ko côté ChatGPT est rapportée par des développeurs, non confirmée par OpenAI.
:::

## Questions pour l'ADR-001 « agent ou workflow ? »

À poser pour chaque cas d'usage :

1. Les étapes sont-elles connues d'avance ? Si oui, graphe.
2. Faut-il prouver le chemin suivi (audit, réglementaire) ? Si oui, graphe, ou agent dans un squelette tracé.
3. Quel volume, quel budget par exécution ? Grand volume, graphe.
4. Qui décide de l'action finale ? Si c'est l'humain, prévoir une étape d'approval explicite dans le contrat d'outils, pas seulement dans le prompt.
5. Que se passe-t-il si l'agent se trompe ? Les guardrails (permissions, pas de suppression, aperçu) vont dans le code, pas dans le prompt.

## Pièges et points d'attention

- Réduire le choix au nombre de chemins au lieu de se demander où vit le plan.
- Mettre l'approval ou les guardrails seulement dans le prompt.
- Écrire son propre agent ouvert : difficulté de démarrage et de fiabilisation cumulées.
- Négliger la taille du contrat d'outils exposé à des agents tiers.

## Voir aussi

- [ADR-001 : agent ou workflow](../portfolio/adr-001-agent-ou-workflow.md), appliqué au cas voyage.
- [Patterns multi-agent](patterns-multi-agent.md).
- [Agent loop et harness](./agent-loop-et-harness.md)
- [Sessions et subagents](./sessions-et-subagents.md)
- [Carte des sujets](../parcours/carte-des-sujets.md) : agent contre workflow (sujet 4), MCP (sujet 9)

## Sources

- Anthropic, *Building effective agents* (déc. 2024) : workflows vs agents, « commencer simple ».
- Documentation de Claude Code : <https://code.claude.com/docs>
- Observation directe d'une session Claude Code dans le cloud, 17 novembre 2026 (taille du contrat d'outils de Brin).
