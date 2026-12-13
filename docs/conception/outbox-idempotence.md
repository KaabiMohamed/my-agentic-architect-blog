---
title: Outbox et idempotence
sidebar_label: Outbox et idempotence
sidebar_position: 7
description: "Transactional outbox, livraison at-least-once et réactions idempotentes : ne perdre aucun événement sans transaction distribuée. Application aux réactions de l'assistant de pré-consultation."
---

# Outbox et idempotence

Quand un changement d'état doit être suivi d'une réaction (rédiger la synthèse, notifier le cabinet), on n'appelle pas la réaction directement : on écrit l'événement dans une table *outbox*, dans la même transaction que l'état. Un relais le lit ensuite et appelle des réactions idempotentes.

:::info Version courte
Pour l'essentiel en 5 minutes, voir la [fiche transactional outbox](../fiches-patterns/outbox.md).
:::

:::tip En bref
- Écrire en base puis publier sont deux opérations sans transaction commune : c'est le problème du *dual write*.
- L'outbox les ramène à une seule transaction : l'état et l'événement sont écrits ensemble, ou pas du tout.
- La livraison est *at-least-once* : on accepte les doublons, jamais les pertes.
- Chaque réaction enregistre `(event_id, handler)` ; un identifiant d'événement déterministe rend la déduplication possible.
- Un effet externe (une notification) ne se dédoublonne pas par une contrainte d'unicité : on enregistre l'intention avant d'agir.
- Un red flag passe aussi par l'outbox, avec un relais réveillé au commit et une priorité : un seul chemin, durable.
:::

## Le concept

Trois notions vont ensemble.

**La transactional outbox.** Quand un changement d'état doit produire un message, on insère le message dans une table `outbox`, **dans la même transaction** que le changement d'état. Un **relais** lit cette table et appelle les abonnés (ou publie sur un bus). Soit les deux sont écrits, soit aucun.

**La livraison at-least-once.** Le relais peut s'arrêter entre l'appel d'un abonné et le marquage « traité » ; il rappellera. On accepte donc les **doublons**, jamais les pertes. La livraison *exactly-once* n'existe pas en réseau ; on obtient un **effet** exactement une fois.

**L'idempotent consumer.** Traiter deux fois le même événement doit produire le même état que le traiter une fois. Deux moyens, souvent combinés :

| Moyen | Principe |
| --- | --- |
| Table de déduplication | on enregistre `(event_id, handler)` une fois le traitement fait ; un doublon est ignoré |
| Écritures idempotentes par construction | insertion ignorée si la clé existe déjà, upsert sur une clé naturelle, vérification de l'état avant d'agir |

Pour que la déduplication marche, l'identifiant de l'événement doit être **déterministe** : la même étape rejouée produit le même `event_id`.

## Le problème qu'il résout

Le *dual write* : écrire en base puis publier dans une file, ou appeler un service, sont deux opérations sans transaction commune.

| Ordre | Ce qui casse |
| --- | --- |
| Base, puis réaction | arrêt entre les deux : l'état a changé, la réaction est **perdue** |
| Réaction, puis base | arrêt entre les deux : la réaction a eu lieu pour un changement qui **n'existe pas** |
| Les deux dans un `try` | ne résout rien : le processus peut s'arrêter n'importe où |

Version la plus naïve : lancer la réaction dans une tâche de fond « fire-and-forget » après le commit. Un redéploiement au mauvais moment, et la synthèse n'est jamais rédigée. Le médecin ouvre la consultation sans rien. Pire : le red flag a été affiché au patient, mais le cabinet n'a jamais été notifié.

## Application à l'assistant de pré-consultation

Produit fictif, conçu pour illustrer des patterns d'architecture. Ce n'est ni un dispositif médical ni un avis médical.

### Les réactions et leur latence acceptable

| Événement | Réaction | Latence acceptable |
| --- | --- | --- |
| `pre_consultation.completed` | rédiger la synthèse | quelques minutes : la synthèse doit être prête avant l'ouverture de la consultation ; un rapprochement alerte si elle manque |
| `red_flag.detected` | notifier le cabinet | quelques dizaines de secondes au plus ; au-delà, alerte d'exploitation |
| `pre_consultation.expired` | purger les données | des heures : seule compte la garantie que la purge a lieu |

La sécurité du patient ne dépend d'aucune de ces réactions : le message d'urgence est affiché pendant le tour lui-même, de façon synchrone. La notification du cabinet vient en second, mais elle ne doit jamais se perdre.

### Red flag : par l'outbox ou en direct ?

| Option | Latence | Risque | Quand |
| --- | --- | --- | --- |
| Appel direct pendant le tour, sans outbox | la plus faible | *dual write* : un arrêt au mauvais moment perd la notification | jamais pour un red flag |
| Appel direct, plus l'outbox en filet | faible | deux chemins à tenir ; doublon possible, absorbé par la clé d'idempotence | si le sondage du relais ne tient pas l'objectif de latence |
| Outbox seule, relais réveillé à chaque commit et red flags traités en priorité | quelques secondes | aucun chemin de plus ; dépend de la santé du relais, donc surveillée | **retenu** |

Le choix retenu garde un seul chemin, durable. Deux conditions le rendent acceptable : le relais est réveillé dès le commit plutôt qu'au prochain sondage, et un arriéré de synthèses ne retarde jamais un red flag. L'âge du plus vieil événement `red_flag.detected` non distribué est une métrique d'alerte.

### 1. L'agrégat enregistre, le dépôt écrit tout ensemble

L'agrégat `PreConsultation` accumule ses événements (voir [DDD tactique](./ddd-tactique.md)). Le dépôt les récupère et les écrit avec l'état, dans une transaction, avec un contrôle de version optimiste.

[![Séquence d'une sauvegarde. Le nœud du graphe envoie appliquer_tour à l'agrégat, en version 4, qui enregistre step.completed avec pour clé le nom de l'étape. Le nœud demande au dépôt de sauvegarder l'agrégat ; le dépôt récupère les événements enregistrés. Dans une seule transaction : il écrit l'état seulement si la version est toujours 4, et la passe à 5 ; si aucune ligne n'est touchée, c'est un conflit de version et tout est annulé. Puis il écrit les événements dans l'outbox ; un event_id déjà présent est ignoré. Enfin, commit.](/img/schemas/conception-outbox-transaction.drawio.svg)](pathname:///img/schemas/conception-outbox-transaction.drawio.svg)

*L'état et ses événements sont écrits ensemble, ou pas du tout.*

Deux garde-fous dans la même transaction :

- **le contrôle de version** refuse d'écrire un état calculé sur une version périmée : deux tours concurrents ne s'écrasent pas, le second est rejoué ;
- **l'unicité de l'`event_id`** dédoublonne **à l'émission** : un nœud du graphe rejoué après une reprise réécrit le même événement, qui est ignoré.

### 2. L'identifiant est déterministe

L'identifiant d'un événement est un contrat entre l'agrégat, l'outbox et chaque abonné :

```text
<type>:<pre_consultation_id>:<key>
```

La clé vient de l'agrégat : `0` pour un événement unique (`pre_consultation.started`, `pre_consultation.completed`), le nom de l'étape pour `step.completed`, le rang du red flag pour `red_flag.detected`. Un identifiant aléatoire ici casserait toute la chaîne : chaque rejeu produirait un nouvel événement.

### 3. Le relais suit chaque abonné

[![Diagramme d'états d'un événement dans l'outbox. Au commit, l'événement est à distribuer ; un relais le lit avec un verrou par ligne. Le relais appelle les abonnés non encore traités ; chaque abonné réussi est enregistré avec l'event_id. Si tous ont réussi, l'événement est distribué et gardé jusqu'à la purge. Si un abonné échoue, l'échec est compté et l'événement est rejoué au passage suivant. Au N-ième échec, il part en dead letter : plus de rejeu automatique, une alerte ; un rejeu manuel est possible après correction.](/img/schemas/conception-outbox-etats-evenement.drawio.svg)](pathname:///img/schemas/conception-outbox-etats-evenement.drawio.svg)

*Un événement est suivi abonné par abonné, jusqu'à la distribution ou la dead letter.*

Quatre propriétés :

- un abonné en échec **n'empêche pas les autres** ;
- un abonné réussi **n'est pas rejoué** : le couple (événement, abonné) est enregistré ;
- l'événement **reste dans l'outbox** tant qu'un abonné n'a pas réussi ;
- au-delà de N échecs (cinq ici), l'événement part en **dead letter** : il cesse d'être rejoué, et une alerte se déclenche. Sans cette limite, un abonné qui échoue toujours serait rappelé sans fin.

Le marquage « traité » a lieu **après** l'appel de l'abonné, hors de sa transaction. Un arrêt entre les deux rappelle l'abonné : c'est pourquoi chaque abonné doit être idempotent par construction.

Avec plusieurs relais en parallèle, chacun pose un verrou par ligne et saute les lignes déjà verrouillées : deux relais ne prennent pas le même événement en même temps.

### 4. Des réactions idempotentes

| Réaction | Stratégie d'idempotence | Pourquoi |
| --- | --- | --- |
| Rédiger la synthèse | vérifier qu'aucune synthèse n'existe avant d'appeler le modèle ; insérer seulement si absente | idempotent n'est pas déterministe : rejouée sans vérification, la réaction rappellerait le modèle et remplacerait la synthèse par un autre texte, peut-être pendant que le médecin la lit |
| Notifier le cabinet | enregistrer l'intention avec une clé unique (l'`event_id`) avant d'agir ; envoyer avec la même clé comme idempotency key ; marquer envoyé à l'accusé de réception | un effet externe ne se défait pas et ne se dédoublonne pas dans notre base ; l'intention enregistrée permet aussi le rapprochement |
| Purger les données | supprimer ce qui existe encore | une suppression rejouée ne supprime rien de plus |

L'insertion « seulement si absente » couvre aussi le cas où deux relais traitent le même événement en même temps.

### 5. Le test qui le prouve

| Étant donné | Quand | Alors |
| --- | --- | --- |
| une pré-consultation terminée, et un relais qui a déjà tout distribué | on simule un arrêt entre les appels et leurs marquages, en effaçant les marques « traité » et « distribué », puis le relais repasse | aucun abonné n'échoue, et il existe toujours une seule synthèse pour cette pré-consultation |

C'est un [test d'acceptance](./tests-acceptance.md) avec le dépôt en mémoire et un rédacteur de synthèse factice. La version d'intégration fait la même chose avec PostgreSQL et un relais arrêté brutalement.

## Compromis et alternatives

| Choix | Avantage | Coût |
| --- | --- | --- |
| Outbox en base plutôt que publication directe | aucune perte, sans transaction distribuée | une table à purger, un relais à surveiller, de la latence |
| Cohérence à terme | le tour de conversation n'attend pas les réactions | la synthèse arrive quelques secondes après la fin du parcours |
| Marquage après le handler | simple ; le handler garde ses propres transactions | handlers idempotents par construction obligatoires |
| Marquage dans la transaction du handler | effet exactement une fois pour les écritures en base | impossible pour un effet externe (notification) |
| Relais par sondage de la table | aucune brique de plus | latence de sondage, charge sur la base |

Autres options :

- **Change data capture** (Debezium) : le relais lit le journal de réplication de PostgreSQL au lieu d'interroger la table. Moins de charge, plus d'infrastructure.
- **Les notifications de PostgreSQL** (`LISTEN / NOTIFY`) pour réveiller le relais au commit : réduit la latence du sondage, sans remplacer l'outbox (les notifications ne sont pas durables). C'est ce qui tient l'objectif de latence du red flag.
- **Un bus de messages** (Redis Streams, Kafka) derrière le relais, quand d'autres équipes doivent s'abonner. L'outbox reste la source.
- **Un moteur d'exécution durable** (Temporal) si les réactions deviennent des processus longs. Voir aussi les sagas du [cas voyage](../cas-usage-voyage/booking-saga.md).

## Pièges

- **Un identifiant non déterministe.** Un identifiant aléatoire ou un horodatage pris au moment de l'écriture rendent la déduplication inopérante.
- **Une réaction idempotente mais non déterministe.** Voir la rédaction de la synthèse : vérifier « déjà fait ? » avant d'agir quand le contenu compte.
- **Un effet externe sans intention enregistrée.** Une notification ne se défait pas. Enregistrer l'intention avec une clé unique, puis envoyer avec cette clé comme idempotency key.
- **Pas de limite de tentatives.** Un handler toujours en échec est rejoué sans fin et bloque l'observabilité. Dead letter et alerte.
- **Une seule file pour toutes les réactions.** Un arriéré de synthèses retarde la notification d'un red flag. Priorité, ou relais dédié, et une alerte sur l'âge du plus vieil événement non distribué.
- **Deux stockages sans transaction commune.** L'état du graphe (checkpointer) et l'agrégat (dépôt) sont écrits séparément. Un arrêt entre les deux rejoue le nœud ; l'outbox absorbe l'événement en double, mais le nœud lui-même doit tolérer d'être rejoué.
- **Mettre le texte du patient dans l'événement.** Les événements ne portent que des identifiants ; l'abonné relit avec ses propres droits.
- **Compter sur l'ordre.** Deux relais peuvent traiter des événements dans le désordre. Un abonné qui suppose « `step.completed` arrive avant `pre_consultation.completed` » doit relire l'état plutôt que compter sur l'ordre.
- **Purger l'outbox trop tôt.** Un rapprochement périodique (« chaque `pre_consultation.completed` a-t-il sa synthèse ? ») a besoin de l'outbox comme preuve.

## Pour aller plus loin

- Chris Richardson, *Microservices Patterns* (Manning, 2018), chapitre 3 ; et microservices.io, patterns « Transactional outbox », « Polling publisher », « Transaction log tailing », « Idempotent consumer ».
- Martin Kleppmann, *Designing Data-Intensive Applications* (O'Reilly, 2017), chapitres 9 et 11.
- Pat Helland, « Idempotence Is Not a Medical Condition » (ACM Queue, 2012).
- Gregor Hohpe, Bobby Woolf, *Enterprise Integration Patterns* (2003) : *Idempotent Receiver*, *Dead Letter Channel*.

## Voir aussi

- [Agents et Kafka](../integration/agents-kafka.md) : outbox et déduplication côté agent.
- [Exécution durable avec Temporal](../integration/execution-durable-temporal.md) : `workflowId` comme idempotency key.
- [DDD tactique](./ddd-tactique.md)
- [Architecture hexagonale](./architecture-hexagonale.md)
- [Booking saga (cas voyage)](../cas-usage-voyage/booking-saga.md)
- [Checkout saga (cas e-commerce)](../cas-usage-ecommerce/checkout-saga.md)
- [Deterministic simulation testing](../fiabilite-evals/deterministic-simulation-testing.md)
