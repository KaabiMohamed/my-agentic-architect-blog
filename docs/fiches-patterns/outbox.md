---
title: "Fiche : transactional outbox"
sidebar_label: Transactional outbox
description: "Fiche de 5 minutes : écrire l'état et l'événement dans la même transaction, puis les publier avec un relais. Aucune perte, des doublons possibles."
---

# Transactional outbox

> **En une phrase** : on n'envoie pas l'événement au broker, on l'écrit dans sa propre base, dans la même transaction que l'état, et un relais le publie ensuite.

| Carte d'identité | |
| --- | --- |
| **Problème** | Modifier sa base et publier un événement : deux systèmes, aucune transaction commune |
| **Solution** | Une table `outbox` écrite dans la même transaction que l'état, lue par un relais qui publie |
| **Garantie** | Aucun événement perdu, aucun événement fantôme |
| **Coût** | Un relais à exploiter, des consommateurs idempotents obligatoires |
| **Famille** | Intégration et données |

## Le problème

Une commande passe à « payée ». Le service écrit en base, puis publie `order.paid` sur Kafka. Le processus s'arrête entre les deux : la commande est payée, mais l'entrepôt n'en saura jamais rien. Inverser l'ordre ne sauve rien : on publie alors un paiement qui n'existe pas en base. C'est le *dual write*.

## Le schéma

[![Schéma de la transactional outbox. En rouge pointillé, le chemin naïf : le service publie directement sur le broker après le commit ; un arrêt entre le commit et la publication perd l'événement. Le chemin outbox : dans une seule transaction, le service écrit le nouvel état dans la table métier (1) et l'événement dans la table outbox (2). Après le commit, un relais, par polling ou CDC, lit l'outbox (3), publie sur le broker (4), et le consommateur traite l'événement (5). Une note indique qu'un doublon est possible, la livraison étant at-least-once : le consommateur dédoublonne par event_id.](/img/schemas/fiche-outbox.drawio.svg)](pathname:///img/schemas/fiche-outbox.drawio.svg)

*Le chemin rouge perd des événements ; le chemin numéroté n'en perd aucun.*

## Comment ça marche

1. Le service écrit le **nouvel état** dans sa table métier.
2. Dans la **même transaction**, il écrit l'événement dans la table `outbox`. Commit : les deux existent, ou aucun.
3. Un **relais** lit les événements non publiés (par polling de la table, ou par CDC sur le journal de la base).
4. Il les **publie** sur le broker, puis les marque publiés. S'il s'arrête avant le marquage, il republiera.
5. Le **consommateur** traite l'événement et ignore un `event_id` déjà vu.

## Garantit / ne garantit pas

| Garantit | Ne garantit pas |
| --- | --- |
| Aucun événement perdu après un commit | La livraison *exactly-once* : des doublons arrivent |
| Aucun événement publié pour un état annulé | L'ordre global entre plusieurs relais ou partitions |
| Une publication sans transaction distribuée | Une publication immédiate : il y a la latence du relais |

## Quand l'utiliser, quand l'éviter

| Utiliser quand | Éviter quand |
| --- | --- |
| Un changement d'état doit déclencher une réaction chez un autre service | Perdre un événement de temps en temps est acceptable (télémétrie, cache) |
| Les événements ont une valeur métier (paiement, réservation, alerte) | Le service n'a pas de base transactionnelle propre |
| Un broker ou un service distant est sur le chemin | L'event sourcing est déjà en place : le journal d'événements joue ce rôle |

## Pièges classiques

- **Un `event_id` aléatoire.** Un nœud rejoué produit un nouvel identifiant, et la déduplication ne sert plus à rien. L'identifiant doit être déterministe.
- **Un consommateur non idempotent.** Le doublon n'est pas une anomalie, c'est le contrat : il doit être absorbé.
- **Pas de limite de tentatives.** Un événement toujours en échec est rejoué sans fin. Il faut une dead letter et une alerte.
- **Personne ne surveille le relais.** S'il tombe, rien ne casse visiblement : les événements s'accumulent. Il faut alerter sur l'âge du plus vieil événement non publié.

## Avec des agents

Un agent rejoue souvent ses étapes : reprise après panne, nouvel essai d'un outil, checkpoint relu. Chaque rejeu réécrit le même événement, et un `event_id` déterministe le dédoublonne dès l'outbox. Les effets de bord d'un agent qui comptent (notifier, réserver, payer) passent par l'outbox plutôt que par un appel direct dans la boucle.

## À retenir

- **État et événement dans la même transaction**, jamais base puis broker.
- **At-least-once** : on accepte les doublons, jamais les pertes.
- **Pas d'outbox sans consommateur idempotent ni relais surveillé.**

## Patterns voisins et pour aller plus loin

- **Idempotent consumer** : le complément obligatoire, côté réception.
- **CDC** (change data capture) : une façon de construire le relais, en lisant le journal de la base.
- **Saga** : enchaîne plusieurs transactions locales ; chaque étape publie souvent par l'outbox.
- **Listen to yourself** : l'alternative sans table outbox, publier d'abord puis se relire ; voir la [fiche](./listen-to-yourself.md).
- **Event sourcing** : le journal d'événements est la source, plus besoin d'outbox ; voir la [fiche](./event-sourcing.md).
- **Inbox** : le pendant côté consommateur, qui enregistre chaque message reçu avant de le traiter.
- Mise en œuvre détaillée, sur le cas pré-consultation : [Outbox et idempotence : mise en œuvre](../conception/outbox-idempotence.md).
