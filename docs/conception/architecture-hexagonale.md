---
title: Architecture hexagonale
sidebar_label: Architecture hexagonale
sidebar_position: 6
description: "Ports et adaptateurs : un noyau qui ne connaît ni la base, ni le modèle de langage, ni l'interface. Application à l'assistant de pré-consultation : ports par rôle, chemins dégradés, un faux par port pour les tests."
---

# Architecture hexagonale

L'architecture hexagonale, ou *ports and adapters*, place l'application au centre : elle ne connaît ni l'interface, ni la base, ni les services externes. Elle communique par des **ports**, sur lesquels des **adaptateurs** branchent une technologie.

:::tip En bref
- Les dépendances pointent vers l'intérieur : le domaine ne dépend de rien.
- Un port est posé par le noyau, dans ses propres termes : « extraire les slots », pas « appeler un LLM ».
- Pour un système agentique, le port isole ce qui est lent, coûteux et non déterministe : le modèle.
- Le chemin dégradé (que faire si le port tombe) se déclare sur le port.
- Un faux par port, une racine de composition par usage : production, tests, evals.
:::

## Le concept

L'architecture hexagonale a été décrite par Alistair Cockburn en 2005.

| Terme | Sens |
| --- | --- |
| Port | une interface posée par le noyau, dans ses propres termes : ce dont il a besoin, ou ce qu'il offre |
| Adaptateur | une implémentation d'un port pour une technologie : PostgreSQL, une model gateway, une CLI |
| Côté pilotant (*driving*, primaire) | ce qui appelle l'application : API, CLI, tests |
| Côté piloté (*driven*, secondaire) | ce que l'application appelle : base, modèle, notifications |
| Racine de composition | l'endroit unique où l'on choisit quels adaptateurs brancher |

La règle de dépendance : **les dépendances pointent vers l'intérieur**. Le domaine ne dépend de rien ; l'application dépend du domaine et de ses propres ports ; les adaptateurs dépendent des ports. L'hexagone n'a rien de géométrique : la forme dit seulement « plusieurs côtés équivalents, sans haut ni bas ».

Des variantes partagent cette règle : l'architecture en oignon (Jeffrey Palermo) et la *Clean Architecture* (Robert C. Martin).

## Le problème qu'il résout

Dans une architecture en couches naïve, la logique métier appelle directement la base et les API.

- **On ne teste rien sans infrastructure.** Tester la règle « une étape se termine quand ses slots ont une preuve » demande une base et un modèle.
- **On ne change pas de fournisseur sans réécrire.** Passer d'un modèle local à un modèle hébergé touche le métier.
- **Les détails techniques fuient dans le métier** : un format de réponse d'API, une exception de pilote SQL.

Pour un système agentique, un problème s'ajoute : **le modèle est lent, coûteux et non déterministe**. Sans port, chaque test appelle un modèle, et chaque échec de test peut venir du modèle plutôt que du code. On ne sait plus ce qu'on teste.

## Application à l'assistant de pré-consultation

Produit fictif, conçu pour illustrer des patterns d'architecture. Ce n'est ni un dispositif médical ni un avis médical.

### Trois couches

| Couche | Contenu | Connaît le modèle ? |
| --- | --- | --- |
| Domaine | l'agrégat `PreConsultation`, les objets-valeur, la validation des slots, les événements | non |
| Application | cas d'usage, ports, graphe du tour | par des ports seulement |
| Adaptateurs | model gateway, PostgreSQL, mémoire, faux, CLI, rendu des prompts | oui |

Le graphe LangGraph est dans la couche application : il **est** l'orchestration du tour (voir [State graphs](../fondamentaux/state-graphs-langgraph.md)). Ses nœuds n'appellent que des ports.

### L'hexagone

[![Diagramme de composants C4 de l'hexagone de l'assistant. Éléments : dans le container Application de pré-consultation, le port pilotant « traiter un tour », le graphe du tour (LangGraph), le domaine pur (agrégat PreConsultation et validation des slots, qui ne dépend de rien) et quatre ports pilotés : guards, modèle, dépôt, horloge. Sur le bord gauche, les adaptateurs pilotants : l'API, la CLI locale, les tests et les evals. Sur le bord droit, les adaptateurs pilotés : la model gateway (LiteLLM), le dépôt PostgreSQL et l'horloge système ; une annotation rappelle qu'en test, il y a un faux par port. Relations : l'API, la CLI et les tests appellent « traiter un tour », qui appelle le graphe ; le graphe appelle l'agrégat et les quatre ports pilotés ; la model gateway implémente les ports guards et modèle, le dépôt PostgreSQL implémente le dépôt, l'horloge système implémente l'horloge : les dépendances du code pointent toutes vers l'intérieur.](/img/schemas/conception-hexagone.drawio.svg)](pathname:///img/schemas/conception-hexagone.drawio.svg)

*Diagramme de composants C4 : l'appel va vers l'extérieur ; la dépendance du code, toujours vers l'intérieur.*

### Les ports

Chaque port est posé par l'application, dans les termes du domaine, et déclare son chemin dégradé.

| Port | Côté | Promesse, en termes du domaine | Chemin dégradé |
| --- | --- | --- | --- |
| Traiter un tour | pilotant | reçoit le message d'un patient pour une pré-consultation et rend la réponse du tour | aucun : l'appelant reçoit toujours une réponse, éventuellement fixe |
| Guard d'entrée | piloté | rend un verdict sur un message : `none`, `ambiguous` ou `red_flag` | échec fermé : le tour n'avance pas, message d'orientation constant |
| Extraction des slots | piloté | propose les slots de l'étape courante, chacun avec sa citation | aucun slot proposé : l'étape ne progresse pas |
| Rédaction de la réponse | piloté | rédige la réponse du tour à partir de l'étape, des slots manquants et des refus | réponse de repli fixe |
| Guard de réponse | piloté | accepte ou refuse une réponse rédigée | échec fermé : la réponse est remplacée par la réponse de repli |
| Rédaction de la synthèse | piloté | rédige la synthèse d'une pré-consultation terminée | la réaction reste dans l'outbox et sera rejouée ; dead letter et alerte au-delà de N échecs |
| Dépôt des pré-consultations | piloté | charge un agrégat ; sauvegarde l'agrégat et ses événements ensemble, ou rien | conflit de version : le tour est rejoué ; base indisponible : le tour échoue sans effet |
| Horloge | piloté | donne l'instant courant | aucun |

Trois propriétés à remarquer.

1. **Le port parle le langage du domaine.** L'extraction prend une étape et rend des slots. Aucun message au format d'un fournisseur, aucun JSON Schema. Le port ne dit pas « appelle un LLM », il dit « extrais les slots de cette étape ». C'est l'adaptateur qui construit le schéma de sortie strict (voir [Structured outputs](../fondamentaux/structured-outputs.md)).
2. **Le chemin dégradé est déclaré sur le port.** Le contrat de chaque port de modèle dit ce qui se passe s'il tombe. L'appelant applique la règle ; le lecteur la trouve à côté du contrat.
3. **Le dépôt est un port comme un autre.** Il promet de sauvegarder l'agrégat et ses événements ensemble ; l'adaptateur PostgreSQL le fait dans une transaction, l'adaptateur en mémoire dans une structure locale.

Le contexte transmis à la rédaction porte les messages du patient comme des messages, jamais interpolés dans un gabarit de prompt : un contenu non fiable reste à sa place de donnée.

### Un nœud qui n'appelle que des ports : le triage

Deux adaptateurs du port « guard d'entrée » servent le triage : un guard rapide (petit classifier, temperature 0) et un guard approfondi, appelé seulement si le premier répond `ambiguous`. Même port, deux adaptateurs.

[![Schéma de décision du triage. Le message du patient passe d'abord par le guard rapide. none : suite du tour, avec l'extraction des slots. red_flag : escalade, l'agrégat passe en suspendue_red_flag et le patient reçoit un message d'urgence constant (15, 112). ambiguous : le guard approfondi est appelé ; none mène à la suite du tour, red_flag à l'escalade, un verdict encore ambigu ou une panne à l'orientation vers un humain. Une panne ou un timeout du guard rapide mène aussi à l'orientation : message constant, étape inchangée, échec fermé.](/img/schemas/conception-hexa-triage.drawio.svg)](pathname:///img/schemas/conception-hexa-triage.drawio.svg)

*Seul `none` fait avancer le tour. Une panne de guard n'est jamais un feu vert.*

Le message d'urgence est une constante : il n'est jamais généré. Le nœud ne fait que du routage et des appels de ports : la décision de suspendre le parcours appartient à l'agrégat, que le nœud charge et sauvegarde par le dépôt. Les règles de triage sont détaillées dans [Guardrails et escalade](../securite-identite/guardrails-et-escalade.md).

### Les adaptateurs

| Rôle | Adaptateur | Ce qu'il doit respecter |
| --- | --- | --- |
| Extraction, rédaction, synthèse | appel au modèle via la model gateway et le [registre de prompts](../fondamentaux/prompt-registry.md) | traduire la panne du fournisseur en chemin dégradé du port |
| Guards d'entrée et de réponse | même chemin, avec un modèle et un prompt propres à chaque guard | un timeout est une panne, donc un échec fermé |
| Dépôt de production | PostgreSQL : état et outbox dans une transaction | contrôle de version à chaque sauvegarde |
| Dépôt de test | en mémoire, même contrat | copier l'agrégat en entrée et en sortie, comme un vrai stockage |
| Faux de modèle | un faux par port, scripté | rendre des réponses ou des pannes dans l'ordre du script, sans imiter le modèle |
| Horloge de test | horloge fixe | avancer seulement quand le test le demande |
| Conversation locale | CLI, côté pilotant | appeler le même port « traiter un tour » que l'API |

Un faux par port, scripté : simuler une panne du guard, c'est lui donner un timeout comme première réponse. Le test vérifie alors que le tour s'arrête sur le message d'orientation et que l'étape n'a pas bougé.

Le dépôt en mémoire **copie** les agrégats en entrée et en sortie : un changement non sauvegardé est perdu. Sinon, un test passerait en mémoire (parce que l'objet est partagé) et échouerait sur PostgreSQL.

### La racine de composition

Une racine de composition par usage ; le même code d'application sert les trois.

| Port | Production | Tests | Evals |
| --- | --- | --- | --- |
| Traiter un tour (pilotant) | API | test d'acceptance | patient simulé |
| Guards | modèles via la model gateway | faux scriptés | vrais modèles |
| Extraction, rédaction, synthèse | modèles via la model gateway | faux scriptés | vrais modèles |
| Dépôt | PostgreSQL | en mémoire | en mémoire |
| Horloge | horloge système | horloge fixe | horloge système |

Les [evals](../fiabilite-evals/evals-personas-simules.md) mesurent ce que les tests ne peuvent pas mesurer : la qualité des vrais modèles, face à un patient simulé.

### La règle de dépendance, vérifiée en intégration continue

Une règle d'architecture non vérifiée finit par être violée. Un contrôle automatique, exécuté en intégration continue avec un outil de type import-linter ou ArchUnit, échoue si le domaine dépend de l'application, d'un adaptateur ou d'une bibliothèque d'entrée-sortie (framework d'orchestration, model gateway, pilote de base, client HTTP, moteur de gabarits). La règle symétrique s'ajoute facilement : l'application ne dépend d'aucun adaptateur.

## Compromis et alternatives

| Choix | Avantage | Coût |
| --- | --- | --- |
| LangGraph dans la couche application | le graphe est l'orchestration ; checkpointer et reprise fournis | l'application dépend d'un framework |
| Typage structurel plutôt qu'héritage | un adaptateur n'hérite de rien ; faux triviaux | une signature divergente n'apparaît qu'à la vérification statique |
| Ports par rôle (guard de réponse) plutôt qu'un port « LLM » | tests lisibles, chemins dégradés par rôle | un port de plus à chaque nouvel usage du modèle |
| Model gateway unique dans les adaptateurs | métriques, timeout et retry en un seul endroit | les adaptateurs de modèle ne se testent pas sans la remplacer |

Alternatives :

- **Couches classiques** (présentation, métier, accès aux données) : le métier dépend de l'accès aux données ; le domaine n'est plus testable sans base.
- **Un port générique `LLM.complete(prompt)`** : simple, mais le prompt, le schéma et l'interprétation remontent dans l'application.
- **Conteneur d'injection de dépendances** : inutile à cette taille ; une fonction de câblage suffit.
- **Graphe dans les adaptateurs**, l'application sans framework : plus orthodoxe, mais il faut réécrire la reprise et les points d'attente que fournit le framework.

## Pièges

- **Des ports qui fuient la technologie.** Un port qui renvoie un objet de réponse du fournisseur ou prend un paramètre de format propre au fournisseur n'est plus un port.
- **Un adaptateur qui dépend d'un autre adaptateur.** Si le dépôt PostgreSQL réutilise une fonction du dépôt en mémoire, c'est souvent une règle métier mal rangée : sa place est dans le domaine.
- **Des faux trop intelligents.** Un faux qui imite le modèle finit par tester le faux. Les faux vérifient le câblage et les règles du code ; la qualité du modèle se mesure par les evals.
- **L'horloge cachée.** Un adaptateur qui lit l'heure système au lieu de passer par le port horloge fait échapper l'expiration aux tests.
- **Croire que l'hexagone suffit à la sécurité.** Le port guard de réponse ne protège que si le graphe passe toujours par `reply_guard` et traite une panne comme un refus. La structure aide ; le routage garantit.

## Pour aller plus loin

- Alistair Cockburn, « Hexagonal Architecture » (2005) ; et *Hexagonal Architecture Explained* (Cockburn, Garrido de Paz, 2024).
- Robert C. Martin, *Clean Architecture* (Prentice Hall, 2017).
- Harry Percival, Bob Gregory, *Architecture Patterns with Python* (O'Reilly, 2020) : ports, adaptateurs et racine de composition.
- Steve Freeman, Nat Pryce, *Growing Object-Oriented Software, Guided by Tests* (2009), pour « ne pas simuler ce qu'on ne possède pas ».

## Voir aussi

- [DDD tactique](./ddd-tactique.md)
- [Tests d'acceptance tracés](./tests-acceptance.md)
- [Structured outputs](../fondamentaux/structured-outputs.md)
- [Deterministic simulation testing](../fiabilite-evals/deterministic-simulation-testing.md), qui pousse la même idée jusqu'au temps et au réseau
- [Agent loop et harness](../fondamentaux/agent-loop-et-harness.md)
