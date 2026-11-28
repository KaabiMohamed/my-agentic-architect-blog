# Anatomie d'un agent : la boucle, le harnais, et quand préférer un graphe

*17 novembre 2026 · sujets 2 (boucle d'agent), 4 (agent vs workflow), 8 (multi-agent) et 9 (MCP) de la [carte](../carte-des-sujets.md)*

Cet article vient d'une session de travail avec Claude Code dans le cloud, sur un autre projet (Brin, mon app de
planification). Je lui ai demandé comment il fonctionnait, de l'intérieur. Les réponses sont un bon cas concret
pour le sujet du jour : un agent de production, observé pendant qu'il travaille.

> **À lire avec prudence.** Ce qui suit distingue trois niveaux : ce qui a été **observé** dans le conteneur
> (processus, fichiers), ce que l'agent **dit de lui-même** à partir des outils qu'il reçoit, et ce qui reste
> **inconnu** (le code source du harnais, l'infrastructure).

---

## 1. Le modèle n'est pas l'agent

Un agent, c'est trois pièces :

| Pièce | Rôle | Garde un état ? |
|---|---|---|
| **Le modèle** | Produit du texte, ou un *appel d'outil* (nom + arguments JSON), à partir de ce qu'il a sous les yeux | Non : il oublie tout entre deux appels |
| **Les outils** | Agissent sur le monde : lire un fichier, lancer une commande, appeler une API, un serveur MCP | Selon l'outil |
| **Le harnais** | Fait tourner la boucle, contrôle, exécute, garde l'historique | Oui : c'est lui qui porte la mémoire |

Le modèle ne fait jamais rien lui-même : il *demande*, le harnais *exécute*.

### La boucle

```mermaid
flowchart LR
    U([Utilisateur]) -- message --> H
    subgraph Session["Session : un conteneur"]
        H[Harnais] -- "1. contexte" --> M[(Modèle)]
        M -- "2. appel d'outil" --> H
        H -- "3. permissions, hooks" --> P{Autorisé ?}
        P -- "4. exécution" --> T[Outils locaux<br/>shell, fichiers]
        P -- "4. exécution" --> X[Serveurs MCP<br/>GitHub, Brin…]
        T -- "5. résultat" --> C[Contexte]
        X -- "5. résultat" --> C
        C --> H
    end
    H -- "réponse finale" --> U
```

1. Le harnais envoie au modèle le **contexte** : prompt système, description des outils, consignes du projet
   (`CLAUDE.md`), conversation, résultats précédents.
2. Le modèle répond par du texte (fin du tour) ou par un **appel d'outil**.
3. Le harnais **contrôle** : mode de permissions, règles d'autorisation, *hooks* (scripts lancés avant ou après
   un outil). Un refus revient au modèle comme un résultat, et il doit faire autrement.
4. Il **exécute**, localement ou par un client MCP.
5. Le **résultat** est ajouté au contexte, et on recommence jusqu'à une réponse sans appel d'outil.

C'est le schéma ReAct (raisonner → agir → observer), industrialisé.

## 2. Le harnais en vrai

**Observé** dans le conteneur :

```
environment-manager task-run --session … --session-mode resume
/opt/claude-code/bin/claude
```

- `claude` est **Claude Code**, le même programme que la ligne de commande sur un poste : c'est le harnais.
- `environment-manager` est la couche cloud : prépare le conteneur, clone le dépôt, lance `claude`, le relie à
  l'app où l'utilisateur lit.
- L'historique de la session est un fichier JSONL sous `~/.claude/projects/…`, ce qui permet de la reprendre.
- Un hook de fin de tour est présent (`~/.claude/stop-hook-git-check.sh`, qui vérifie l'état de Git).
- Une sortie d'outil trop grosse est écrite dans un fichier, et le modèle n'en reçoit qu'un aperçu.

**Ce que le harnais gère en plus de la boucle** : le résumé du contexte quand la conversation devient trop longue
(*compaction*), les *skills* (consignes chargées à la demande), les sous-agents, la reprise de session.

Le **Claude Agent SDK** expose la même boucle en bibliothèque, pour construire son propre agent.

## 3. Session, sous-agent, et communication entre agents

| | Session | Sous-agent |
|---|---|---|
| Ce que c'est | Une conversation complète, avec son conteneur, son clone du dépôt, son historique | Une boucle lancée *dans* une session, pour une sous-tâche |
| Visible par l'humain | Oui, il peut lui écrire | Non : seul son compte rendu remonte |
| Durée | Aussi longtemps qu'il faut | Le temps d'une tâche |
| Communication | Messages | Une consigne en entrée, un compte rendu en sortie |
| Exemple | « Remettre ChatGPT comme assistant » : un chantier de plusieurs jours | Un relecteur de PR |

Entre deux sessions, la communication passe par un **outil MCP** (`send_message`) : un texte ajouté à la
conversation de l'autre session, **marqué comme venant d'une autre session**, que celle-ci doit traiter comme une
donnée et non comme un ordre de l'utilisateur. Aucune mémoire partagée : **l'état commun, c'est Git** (branches,
PR) et les systèmes externes.

Leçons pour le multi-agent (sujet 8) :
- Une consigne entre agents doit **se suffire à elle-même** : chemins, décisions, contexte. L'autre ne voit rien
  d'autre.
- Le canal entre agents est une **surface d'attaque** : d'où le marquage de provenance et l'interdiction d'agir
  de façon destructive sur la seule foi d'un message (sujets 10 et 16).
- Deux agents sur le même code se marchent dessus : ici, la deuxième session a signalé d'elle-même les clés de
  traduction qu'elle allait toucher, pour éviter un conflit de fusion.

## 4. Où vit le plan : agent ouvert ou graphe

La différence n'est pas d'abord le nombre de chemins, c'est **où vit le plan**.

- **Graphe** (LangGraph, workflow) : le plan est **dans le code**. Le développeur dessine les étapes et les
  transitions ; le modèle ne choisit qu'aux embranchements prévus. Les chemins sont finis et énumérables.
- **Agent ouvert** (Claude Code) : le plan est **dans le modèle**, guidé par du texte (consignes, skills). À chaque
  tour, n'importe quel outil, n'importe quels arguments, autant de fois que nécessaire. Les chemins ne sont pas
  bornés.

| | Graphe | Agent ouvert |
|---|---|---|
| Ce qui garantit le comportement | La structure du code | Les consignes + des garde-fous autour (permissions, hooks) |
| Face à l'imprévu | Bloqué, ou mauvaise branche | S'adapte : lit l'erreur, essaie autre chose |
| Comment on teste | Chaque chemin | Des scénarios et des évaluations |
| Coût | Faible, stable | Variable |

Ce n'est pas binaire : un graphe peut contenir un nœud « agent libre », et un agent ouvert peut être encadré par un
script d'orchestration (Claude Code a un outil `Workflow` pour ça).

### Correspondances pour un développeur Java

| Claude Code | Spring AI | LangGraph |
|---|---|---|
| Outils (shell, fichiers, MCP) | Méthodes `@Tool`, client MCP | Nœud « tools » |
| Boucle du harnais | Boucle d'appels d'outils du `ChatClient` | Arête qui reboucle modèle ↔ outils (agent ReAct) |
| Hooks | Advisors, intercepteurs | Nœuds ou callbacks avant/après |
| Permissions | À écrire soi-même | À écrire soi-même |
| Contexte + résumé | `ChatMemory` | État du graphe + checkpoints |
| Sous-agent | Un autre `ChatClient` exposé comme outil | Sous-graphe |

## 5. Quand choisir quoi

**Commencer par le plus simple qui suffit**, et ne monter d'un cran que si le cran du dessous ne suffit plus
(c'est aussi la ligne d'Anthropic dans *Building effective agents*, qui distingue *workflows* et *agents*) :

| Niveau | Quand | Exemple |
|---|---|---|
| Code sans IA | La règle s'écrit | Brin : proposition du jour, journée fermée à minuit |
| Un appel au modèle | Une transformation : résumer, classer, extraire | Suggérer un titre à partir d'une note |
| Chaîne ou graphe | Étapes connues, ordre imposé, prévisibilité | Flux d'un ticket : spec → TDD → CI → relecture → merge |
| Agent ouvert | Tâche variable, imprévus, un humain supervise | Coder un ticket, diagnostiquer un bug, une recherche |

**Graphe** quand l'ordre est une *règle* (relecture avant merge), qu'il faut *prouver* ce qui s'est passé
(audit, conformité), que le *volume* est grand et le coût doit être stable, ou qu'il y a des *points d'arrêt
humains* et des reprises après panne (sujets 6, 7, 12).

**Agent ouvert** quand on ne connaît pas les étapes d'avance, que l'environnement surprend, que le volume est faible
et qu'un humain regarde le résultat.

**Hybride** dans la plupart des cas réels : un squelette en graphe, des nœuds « agent » là où il faut s'adapter.

### Complexité de mise en place

| | Démarrer | Rendre fiable | Exploiter |
|---|---|---|---|
| Agent ouvert sur un harnais existant (Claude Code, Agent SDK) | Facile : consignes + outils | Difficile : évals, garde-fous, cas limites | Coût et durée variables |
| Graphe (LangGraph, LangGraph4j) | Moyen : états, transitions, persistance, reprises | Plus facile : chaque chemin se teste | Prévisible |
| Agent ouvert écrit soi-même (Spring AI, boucle maison) | Moyen | Très difficile : tout ce que fait un harnais est à refaire | À sa charge |

L'agent ouvert déplace la difficulté : peu de travail au départ, beaucoup pour le rendre fiable. Le graphe fait
l'inverse. Écrire son propre agent ouvert cumule les deux.

## 6. Un cas concret : Brin, serveur d'outils pour l'agent de l'utilisateur

Brin a fait un choix d'architecture net : **aucune IA côté serveur**. L'agent ouvert, c'est celui de l'utilisateur
(Claude, ChatGPT, Grok…). Brin est de l'autre côté de la boucle : un **serveur MCP** qui fournit :

- **des outils** (créer une tâche, proposer un découpage de projet…) ;
- **une méthode en texte**, que l'agent lit et applique (le plan vit dans le modèle, guidé par du texte) ;
- **des garde-fous dans le code**, là où le texte ne suffit pas : un aperçu obligatoire avant toute opération
  structurante (*propose* puis *apply*), aucun outil de suppression.

C'est le principe « l'IA propose, l'humain décide » traduit en contrat d'outils. Si Brin avait un jour sa propre IA
(trier une boîte de réception, par exemple), ce serait un petit **graphe** — classer → proposer → l'utilisateur
valide — pas un agent ouvert, parce que la décision doit rester à l'utilisateur.

Un détail d'interopérabilité vu le même jour : la liste des outils MCP de Brin pèse 113 Ko, au-delà d'une limite
d'environ 100 Ko que des développeurs rapportent pour ChatGPT. La **taille du contrat d'outils** est une contrainte
d'architecture (sujet 9).

## 7. Pour l'ADR-001 « agent ou workflow ? »

Questions à poser à chaque cas d'usage :

1. Les étapes sont-elles connues d'avance ? Si oui → graphe.
2. Faut-il prouver le chemin suivi (audit, réglementaire) ? Si oui → graphe, ou agent dans un squelette tracé.
3. Quel volume, quel budget par exécution ? Grand volume → graphe.
4. Qui décide de l'action finale ? Si c'est l'humain, prévoir un point d'approbation explicite dans le contrat
   d'outils, pas seulement dans le prompt.
5. Que se passe-t-il si l'agent se trompe ? Les garde-fous (permissions, pas de suppression, aperçu) vont dans le
   code, pas dans les consignes.

## Ce qui reste à vérifier

- Le code source du harnais n'a pas été lu : sa description vient de son comportement observé.
- La limite d'environ 100 Ko côté ChatGPT est rapportée par des développeurs, non confirmée par OpenAI.
- Les correspondances Spring AI / LangGraph sont des analogies de rôle, pas des équivalences d'API : à confronter
  au mini-lab Spring AI (fondations, semaines 1–2).

## Sources

- Anthropic, *Building effective agents* (déc. 2024) : workflows vs agents, « commencer simple ».
- Documentation de Claude Code : <https://code.claude.com/docs>
- Observation directe d'une session Claude Code dans le cloud, 17 novembre 2026.
