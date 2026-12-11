---
title: "State graphs : une machine à états durable pour l'agent"
sidebar_label: State graphs
sidebar_position: 5
description: "Faire tourner un parcours conversationnel comme une machine à états durable : état typé, règles de fusion, routage écrit dans le code, journal d'état par conversation, évolution du graphe avec des conversations en cours. Outil retenu : LangGraph."
---

# State graphs : une machine à états durable pour l'agent

Un *state graph* exécute un parcours comme une machine à états : des nœuds lisent un état typé et renvoient une mise à jour, des arêtes choisissent la suite, et un journal enregistre l'état après chaque étape pour pouvoir reprendre. L'assistant de pré-consultation utilise LangGraph pour cela.

:::tip En bref
- Le graphe est paramétré par le type de son état ; chaque nœud renvoie une mise à jour **partielle**, fusionnée dans l'état.
- Les arêtes conditionnelles routent selon l'état ; le routage vit dans du code, pas dans le texte du modèle.
- Une règle de fusion par champ (ajouter, garder le maximum) ; sans règle, la dernière écriture gagne.
- Le journal d'état (checkpointer) est indexé par conversation : un thread par pré-consultation, reprise après crash ou après plusieurs jours.
- Déployer une nouvelle version du graphe alors que des threads sont en cours est une migration à concevoir.
- La pause en attente d'un humain au milieu d'un nœud existe ; c'est une option, pas un passage obligé.
:::

## Le concept

| Terme | Sens |
| --- | --- |
| état | une structure typée, partagée par tous les nœuds d'une exécution |
| nœud | une étape qui lit l'état et renvoie une mise à jour partielle |
| arête | une transition fixe d'un nœud à un autre, ou vers la fin |
| arête conditionnelle | une fonction de routage lit l'état et désigne le nœud suivant |
| règle de fusion (reducer) | comment une mise à jour se combine avec la valeur existante d'un champ |
| checkpointer | le journal d'état : un instantané après chaque étape, indexé par thread |
| thread | une suite d'exécutions qui partagent le même état journalisé |
| subgraph | un graphe utilisé comme nœud d'un autre graphe |
| interruption | une pause au milieu d'un nœud, en attente d'une réponse extérieure, puis une reprise |

Le modèle mental est celui d'une machine à états durable, bien antérieure aux LLM (les *statecharts* de Harel en sont la forme hiérarchique). L'outil apporte l'implémentation : la fusion des mises à jour, la persistance, le dessin du graphe et l'outillage autour.

## Le problème résolu

Un parcours conversationnel guidé dure plusieurs tours, parfois plusieurs jours, et un incident peut survenir à n'importe quel tour. Sans moteur d'états :

- l'étape courante vit dans des variables éparses, et la reprise après un crash est du code ad hoc ;
- le routage (« un red flag est-il ouvert ? l'étape est-elle complète ? ») se disperse en conditions imbriquées dans un gros handler ;
- rien ne permet de rejouer un tour pour comprendre ce qui s'est passé.

Le graphe rend le chemin **visible** (on le dessine), **testable** (chaque arête a une condition écrite dans le code) et **durable** (le journal). C'est le choix « le plan est dans le code » décrit dans [Agent ou workflow](./agent-ou-workflow.md).

## Application à l'assistant de pré-consultation

Rappel : l'assistant de pré-consultation est un produit fictif, conçu pour illustrer des patterns d'architecture ; ce n'est ni un dispositif médical ni un avis médical. Il recueille, étape par étape, ce que le médecin veut savoir avant le rendez-vous, puis produit une synthèse relue par le médecin.

### Le graphe d'un tour

Chaque message du patient déclenche **une invocation complète** d'un petit graphe :

[![Graphe d'un tour : input_guard, puis extract_slots, apply_turn (validation par le code), write_reply et reply_guard ; un red flag ou une panne de guard mène à escalate et à un message fixe ; une réponse non conforme est remplacée par une réponse de repli fixe](/img/schemas/preconsult-graphe-tour.drawio.svg)](pathname:///img/schemas/preconsult-graphe-tour.drawio.svg)

*Un tour : le modèle propose des slots et un texte, le code valide, fait progresser l'étape et décide de l'escalade.*

| Nœud | Nature | Ce qu'il fait |
| --- | --- | --- |
| `input_guard` | Modèle (classifier, temperature 0) | Classe le message : `none`, `ambiguous` ou `red_flag`. Un `ambiguous` passe par un guard approfondi qui tranche. |
| `escalate` | Code | Suspend le parcours jusqu'à sa levée par un humain, affiche le message fixe (jamais généré), émet `red_flag.detected`. |
| `extract_slots` | Modèle (structured output) | Propose les valeurs des slots, chacune avec sa citation. Ne rédige rien. |
| `apply_turn` | Code | Appelle le cas d'usage qui fait valider les slots par l'agrégat `PreConsultation` : preuves vérifiées, invariants appliqués. L'étape n'est terminée que si tous ses slots ont une preuve. |
| `write_reply` | Modèle | Rédige la réponse à partir de la décision du code (étape, slots manquants). |
| `reply_guard` | Modèle et règles | Relit la réponse avant envoi : diagnostic, traitement, posologie ou promesse sont refusés. |

Trois branches sortent du chemin nominal :

| Situation | Issue |
| --- | --- |
| `input_guard` rend `red_flag` | `escalate` : ni extraction ni progression dans ce tour. |
| Un guard tombe en panne ou dépasse son timeout | Traité comme un `red_flag` (échec fermé) : `escalate`, pas de progression. |
| `reply_guard` refuse la réponse | Une réponse de repli fixe est envoyée à la place ; le texte du modèle n'atteint pas le patient. |

Le routage après `input_guard` est une fonction pure de l'état : elle se teste avec un état écrit à la main, sans modèle. Chaque nœud appelle un cas d'usage de la couche application à travers un port, jamais un adaptateur directement (voir [Architecture hexagonale](../conception/architecture-hexagonale.md)).

### L'état et ses règles de fusion

| Champ | Règle de fusion | Pourquoi |
| --- | --- | --- |
| identifiant de pré-consultation | écrit une fois | relie le thread à l'agrégat |
| `tour` | dernière écriture | borne la portée des règles qui ne redescendent jamais |
| message du patient | dernière écriture | l'entrée du tour courant |
| `messages` | ajout en fin de liste, dédupliqué par identifiant | un nœud rejoué n'écrit pas deux fois le même message |
| `risque` | maximum **dans un même tour** ; un nouveau tour repart de sa valeur | un guard ne peut pas faire redescendre un risque levé par un autre ; sans notion de tour, un `red_flag` resterait pour toujours |
| refus, réponse | dernière écriture | un seul auteur par tour |

L'état d'un thread survit d'une invocation à l'autre : c'est ce qui rend la portée par tour nécessaire.

L'agrégat `PreConsultation` (étape courante, slots acceptés, statut) n'est **pas** dans l'état du graphe : il vit dans le dépôt, derrière son port. L'état du graphe garde la conversation et le risque du tour ; le domaine reste testable sans moteur de graphe.

### Le journal d'état

Un thread par pré-consultation, journalisé dans PostgreSQL : le patient qui revient trois jours plus tard retrouve sa conversation, relue depuis le journal. En test, un journal en mémoire remplace PostgreSQL sans changer le graphe.

L'expiration à 7 jours n'est pas l'affaire du graphe : c'est un invariant de l'agrégat (`expiree`), et la purge du journal est une réaction à `pre_consultation.expired`, au même titre que celle des données métier.

### Rétention du journal

Le journal contient le texte du patient : il relève de la même politique de rétention que la base métier. Trois règles :

| Règle | Effet | Pourquoi |
| --- | --- | --- |
| purge du thread à l'expiration ou à la clôture de la pré-consultation | plus aucun message du patient dans le journal après la fin du parcours | minimisation des données de santé |
| historique d'instantanés limité aux derniers tours utiles | le journal ne grossit pas indéfiniment | seul le dernier état sert à reprendre ; l'audit vit dans les événements métier |
| sauvegardes soumises au même délai | une purge n'est pas annulée par une restauration | la rétention s'applique à toutes les copies |

### Faire évoluer le graphe avec des threads en cours

Un thread journalisé avec la version N du graphe peut être repris après le déploiement de la version N+1. Le journal contient un état sérialisé et, souvent, le nœud où l'exécution s'est arrêtée. Trois cas :

| Changement en N+1 | Risque | Parade |
| --- | --- | --- |
| champ d'état ajouté | l'ancien état ne le contient pas | champ facultatif avec une valeur initiale explicite |
| champ renommé ou retypé | l'ancien état ne se relit plus | migration du journal au déploiement, ou lecture tolérante des deux formes pendant une période |
| nœud renommé ou supprimé | une exécution arrêtée sur ce nœud ne sait plus où reprendre | garder l'ancien nœud jusqu'à extinction des threads, ou ne reprendre qu'en début de tour |

Le choix d'une **invocation complète par message** simplifie beaucoup : aucune exécution n'est suspendue au milieu du graphe entre deux tours, donc seul le schéma d'état doit rester compatible, pas la topologie. Le numéro de version du graphe est écrit dans l'état, pour qu'un tour puisse détecter un thread ancien et le migrer explicitement.

### Subgraphs

On pourrait isoler « une étape du parcours » dans un subgraph réutilisé pour chaque étape. Ce découpage colle à un dessin hiérarchique, mais il a un prix : un subgraph renvoie son état au parent seulement à sa fin, et sans schéma de sortie explicite il renvoie **tout** son état, ce qui duplique les champs en ajout seul comme `messages`. Pour un tour court, un graphe plat qui délègue les règles au domaine reste plus simple.

### L'interruption : une option pour le human-in-the-loop

L'assistant **n'en a pas besoin** pour les red flags : aucun tour n'attend un humain. Le tour se termine sur le message fixe ; l'agrégat passe à `suspendue_red_flag` ; tant que ce statut tient, chaque nouveau message repart du début et le cas d'usage refuse toute progression. La levée par le cabinet est une commande métier ordinaire sur l'agrégat, pas une reprise de graphe.

L'interruption devient pertinente quand une exécution doit **réellement s'arrêter au milieu d'une décision** et reprendre au même endroit : une approval avant une action irréversible (envoyer la synthèse vers un système tiers, par exemple), une relecture humaine qui modifie un brouillon avant la suite. Deux conditions : l'attente est courte ou bien bornée, et le nœud interrompu supporte d'être **rejoué depuis son début** à la reprise.

## Compromis et alternatives

| Choix | Gain | Coût |
| --- | --- | --- |
| **LangGraph** (retenu) | règles de fusion, journal PostgreSQL, dessin, outillage, sans les écrire | suivre les versions de la bibliothèque ; typage parfois approximatif |
| Moteur d'états maison | aucune dépendance | réécrire la persistance, la reprise, le dessin |
| Temporal ou un moteur de workflow | exécution durable généraliste, très robuste | une brique de plus à opérer ; pas pensée pour des nœuds LLM ni le streaming |
| Une invocation par message, sans interruption | simple ; aucune exécution suspendue ; migrations limitées au schéma d'état | pas de reprise au milieu d'un nœud ; chaque tour se reroute depuis le début |
| Agrégat dans le dépôt, conversation dans le journal | domaine pur et testable | deux écritures qui ne sont pas dans la même transaction |

## Pièges

- **Deux sources de vérité.** Un crash entre l'enregistrement de l'agrégat et l'écriture du journal laisse une pré-consultation avancée et une conversation en retard. Rendre le tour rejouable (déduplication par identifiant, commandes idempotentes) et tester ce cas.
- **Règles de fusion et thread persistant.** L'état d'un thread est relu à chaque invocation : un champ en ajout seul grossit d'un tour à l'autre, une règle « maximum » ne redescend jamais. Borner la portée (un identifiant de tour) ou réinitialiser explicitement.
- **Écrasement silencieux.** Sans règle de fusion, deux nœuds qui écrivent le même champ s'écrasent. En déclarer une dès qu'un champ a plusieurs auteurs.
- **Déploiement sans compatibilité du journal.** Un champ renommé rend illisibles les threads en cours : la compatibilité de l'état se teste avec un journal produit par la version précédente.
- **Subgraph sans schéma de sortie.** Les messages apparaissent deux fois dans le parent.
- **Nœud rejoué à la reprise.** Après une interruption, le nœud repart de son début : tout effet de bord placé avant la pause doit être idempotent.
- **État non sérialisable.** Tout ce qui entre dans l'état passe par le journal : des types simples, pas d'objets de domaine ni de clients HTTP.
- **Texte du patient dans le journal.** Il entre dans la politique de rétention et de purge, comme la base métier.
- **Nettoyage des tests.** Vider aussi le journal entre deux tests d'intégration, sinon un thread précédent est relu.

## Pour aller plus loin

- Documentation LangGraph : *Graph API*, *Persistence*, *Subgraphs*, *Human-in-the-loop*.
- David Harel, *Statecharts: A Visual Formalism for Complex Systems* (1987).
- Anthropic, *Building effective agents* (2024) : workflows et agents.

## Voir aussi

- [Exécution durable avec Temporal](../integration/execution-durable-temporal.md).
- [Agent ou workflow](./agent-ou-workflow.md)
- [Le LLM propose, le code décide](./llm-propose-code-decide.md)
- [Guardrails et escalade](../securite-identite/guardrails-et-escalade.md)
- [Assistant de pré-consultation : architecture](../cas-usage-pre-consultation/architecture.md)
- [DDD tactique](../conception/ddd-tactique.md) et [Outbox et idempotence](../conception/outbox-idempotence.md)
