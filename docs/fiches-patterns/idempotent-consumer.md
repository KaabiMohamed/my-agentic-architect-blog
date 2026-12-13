---
title: "Fiche : idempotent consumer"
sidebar_label: Idempotent consumer
description: "Fiche de 5 minutes : le consommateur enregistre l'identifiant de chaque message traité dans la transaction de l'effet, et ignore un message déjà vu."
---

# Idempotent consumer

> **En une phrase** : le consommateur traite un message reçu deux fois sans produire deux effets, soit en se souvenant des messages déjà traités, soit en rendant l'effet lui-même rejouable.

| Carte d'identité | |
| --- | --- |
| **Problème** | Un broker *at-least-once* livre parfois deux fois le même message |
| **Solution** | Une trace des messages traités, ou un effet idempotent par construction (upsert, contrainte métier, version) |
| **Garantie** | L'effet n'a lieu qu'une fois, même si le message arrive plusieurs fois |
| **Coût** | Selon la technique : une table à purger, un identifiant ou une version stables exigés du producteur |
| **Famille** | Données et événements |

## Le problème

Le service stock reçoit `order.paid` et réserve le stock. Il s'arrête avant de commiter son offset. Au redémarrage, Kafka lui relivre le même message, et le stock est réservé une seconde fois. Le doublon n'est pas une panne du broker : c'est le contrat *at-least-once*. Une outbox ou un relais qui republie produisent le même effet.

## Le schéma

[![Diagramme dynamique C4 du pattern idempotent consumer, en style séquence. Participants : le broker Kafka (container externe, livraison at-least-once), le service stock (container, consommateur de order.paid) et la base du service (PostgreSQL : table métier et table processed_messages). Première livraison, 1 à 4 : 1. le service fait un poll et reçoit order.paid avec l'event_id E1 ; dans une seule transaction, 2. il insère E1 dans processed_messages et 3. il réserve le stock de la commande ; 4. il s'arrête avant de commiter l'offset. Redelivery du même message, 5 à 8 : 5. il reçoit encore E1 ; 6. l'insertion de E1 échoue sur un conflit de clé, le message est déjà traité ; 7. il annule la transaction, sans aucun effet ; 8. il commite l'offset. En rouge pointillé, le chemin évité : appliquer l'effet sans enregistrer E1 ; la redelivery réserverait alors le stock une seconde fois. Une note indique le prix : une table qui grossit, une rétention à fixer et un event_id stable exigé du producteur.](/img/schemas/fiche-idempotent-consumer.drawio.svg)](pathname:///img/schemas/fiche-idempotent-consumer.drawio.svg)

*Diagramme dynamique C4 de la technique la plus générale, la trace des messages traités : la trace et l'effet sont écrits ensemble (2, 3) ; à la redelivery, la trace bloque l'effet (6, 7). Les autres techniques sont décrites plus bas.*

## Comment ça marche

1. Le consommateur **reçoit le message** avec son identifiant (`event_id`), fixé par le producteur.
2. Il ouvre une transaction et **insère l'identifiant** dans `processed_messages`, dont il est la clé primaire.
3. Dans la **même transaction**, il applique l'effet métier, puis commite.
4. Il s'arrête avant de **commiter l'offset** : le broker considère le message comme non lu.
5. Le broker **relivre** le même message.
6. L'insertion de l'identifiant **échoue sur la clé primaire** : le message est déjà traité.
7. Le consommateur **annule la transaction** : aucun effet métier.
8. Il **commite l'offset**, et le message est enfin acquitté.

## Les techniques

Hohpe et Woolf distinguent deux familles : **se souvenir** des messages traités, ou rendre le message **idempotent par sa sémantique**. En pratique :

| Technique | Principe | Convient quand | Limite |
| --- | --- | --- | --- |
| **Trace des messages traités** (le schéma) | `event_id` inséré sous contrainte d'unicité, dans la transaction de l'effet | Cas général, effet en base locale | Une table à purger, un identifiant stable exigé |
| **Effet naturellement idempotent** | Écrire un état absolu (`status = PAID`, *upsert*), jamais un delta (`stock - 1`) | Le message porte l'état cible, pas une variation | Ne marche pas pour un incrément ou un effet externe |
| **Contrainte métier** | Une contrainte d'unicité sur la clé métier (une réservation par `order_id`) refuse le doublon | L'effet crée une chose identifiée par le métier | Ne couvre que les créations |
| **Version ou numéro de séquence** | On ignore un événement dont la version est inférieure ou égale à la dernière appliquée | Événements ordonnés par agrégat (event sourcing, CDC) | Exige un ordre par clé ; un trou de séquence est à traiter |
| **Offset stocké avec l'effet** | Le consommateur range l'offset Kafka dans sa base, dans la transaction de l'effet, et repart de là | Un seul consommateur par partition, une base transactionnelle | Couplé au broker ; un rejeu par un autre canal n'est pas couvert |
| **Transactions Kafka** (*exactly-once*) | Lecture, traitement et écriture dans Kafka, dans une transaction Kafka | Le flux va de Kafka vers Kafka (Kafka Streams) | Ne couvre pas un effet en base ou vers une API |
| **Clé propagée en aval** | L'`event_id` devient l'idempotency key de l'API appelée | L'effet est un appel externe (PSP, fournisseur) | Dépend de l'API en aval ; voir la [fiche idempotency key](./idempotency-key.md) |

Deux techniques sont **best-effort** et ne suffisent pas seules : un cache de déduplication avec TTL (Redis `SET NX`), et la détection de doublons du broker (fenêtre de 5 minutes pour SQS FIFO, fenêtre configurable sur Azure Service Bus). Une redelivery après la fenêtre passe.

### Les meilleures alternatives, en schéma

Chaque schéma suit le même scénario : première livraison (1 et 2), redelivery du même message (3 et 4), et en rouge le chemin évité.

**Effet naturellement idempotent.** Le message porte l'état cible : le réécrire ne change rien.

[![Diagramme dynamique C4 en style séquence : broker Kafka, service commande, base des commandes. 1. Le service reçoit order.paid pour la commande 42. 2. Il écrit status = PAID. 3. Il reçoit encore le même message. 4. Il réécrit status = PAID : même état, rien ne change. Chemin évité : appliquer un delta, stock = stock - 1.](/img/schemas/fiche-ic-etat-absolu.drawio.svg)](pathname:///img/schemas/fiche-ic-etat-absolu.drawio.svg)

*Diagramme dynamique C4 : un état absolu se réécrit sans effet (4) ; un delta s'appliquerait deux fois.*

**Contrainte métier.** La base refuse une seconde création pour la même clé métier.

[![Diagramme dynamique C4 en style séquence : broker Kafka, service stock, base avec la table des réservations et une contrainte UNIQUE sur order_id. 1. Le service reçoit order.paid pour la commande 42. 2. Il insère la réservation. 3. Il reçoit encore le message. 4. La seconde insertion viole l'unicité sur order_id et est ignorée. Chemin évité : insérer sans contrainte d'unicité.](/img/schemas/fiche-ic-contrainte-metier.drawio.svg)](pathname:///img/schemas/fiche-ic-contrainte-metier.drawio.svg)

*Diagramme dynamique C4 : la contrainte d'unicité sur order_id refuse la seconde réservation (4).*

**Version par agrégat.** Une mise à jour conditionnelle ignore une version déjà appliquée, ou plus ancienne.

[![Diagramme dynamique C4 en style séquence : broker Kafka, service catalogue, base des produits avec la dernière version appliquée. 1. Le service reçoit product.updated pour le produit 7 en version 12. 2. Il met à jour si la version stockée est inférieure à 12 : une ligne modifiée. 3. Il reçoit encore la version 12. 4. La mise à jour conditionnelle ne modifie aucune ligne. Chemin évité : appliquer sans comparer la version.](/img/schemas/fiche-ic-version.drawio.svg)](pathname:///img/schemas/fiche-ic-version.drawio.svg)

*Diagramme dynamique C4 : la mise à jour conditionnelle ne touche aucune ligne au second passage (4), et protège aussi des messages en retard.*

**Clé propagée en aval.** L'effet est un appel externe : l'`event_id` devient l'idempotency key de l'API.

[![Diagramme dynamique C4 en style séquence : broker Kafka, service remboursement, PSP externe qui gère l'Idempotency-Key. 1. Le service reçoit refund.requested avec l'event_id E1. 2. Il demande le remboursement au PSP avec Idempotency-Key E1. 3. Il reçoit encore E1. 4. Il rappelle avec la même clé E1, et le PSP rejoue sa réponse sans second remboursement. Chemin évité : générer une nouvelle clé à chaque essai.](/img/schemas/fiche-ic-cle-propagee.drawio.svg)](pathname:///img/schemas/fiche-ic-cle-propagee.drawio.svg)

*Diagramme dynamique C4 : le PSP reconnaît la clé E1 et ne rembourse qu'une fois (4).*

## Garantit / ne garantit pas

| Garantit | Ne garantit pas |
| --- | --- |
| Un seul effet par identifiant de message | La déduplication si le producteur change d'identifiant à chaque envoi |
| La survie à un crash entre l'effet et l'offset | L'idempotence d'un effet externe hors de la transaction (e-mail, appel d'API) |
| Une déduplication sans coordination avec le broker | L'ordre des messages |

## Quand l'utiliser, quand l'éviter

| Utiliser quand | Éviter quand |
| --- | --- |
| La livraison est *at-least-once* : Kafka, files, outbox, webhooks | Une technique plus simple suffit : effet absolu, contrainte métier (voir le tableau) |
| Un doublon a un coût métier (stock, paiement, notification) | Le flux reste dans Kafka : les transactions Kafka le couvrent |
| Plusieurs producteurs ou relais peuvent republier | Le flux est de la télémétrie, où un doublon ne change rien |

## Pièges classiques

- **Vérifier, puis traiter, en deux transactions.** Deux instances lisent « pas encore traité » en même temps, et les deux appliquent l'effet. C'est l'insertion sous contrainte d'unicité qui décide.
- **Un identifiant généré à la réception.** Chaque livraison a alors un nouvel identifiant. Il doit venir du producteur, et être déterministe s'il rejoue.
- **Un effet externe dans la transaction.** Un e-mail envoyé puis une transaction annulée : le rollback ne rappelle pas l'e-mail. L'effet externe passe par une outbox, ou porte lui-même une idempotency key.
- **Prendre un cache ou le broker pour une garantie.** Un TTL ou une fenêtre de déduplication laisse passer une redelivery tardive.
- **Purger trop tôt.** Une redelivery tardive arrive après la purge de la trace et passe. La rétention doit couvrir la fenêtre de redelivery du broker.

## Avec des agents

Un agent consommateur coûte cher à rejouer : un appel de modèle, des outils, une proposition. La trace se pose avant d'appeler le modèle, et la décision de l'agent s'écrit dans la même transaction que la trace. Une redelivery retrouve ainsi la décision au lieu de rappeler le LLM, comme le montre l'article [Agents sur Kafka](../integration/agents-kafka.md).

## À retenir

- **Le doublon est le contrat**, pas une anomalie.
- **La trace et l'effet dans la même transaction**, sous contrainte d'unicité.
- **Un identifiant fixé par le producteur**, gardé assez longtemps.

## Patterns voisins et pour aller plus loin

- **Idempotency key** : la même idée côté API, avec une clé fournie par l'appelant ; voir la [fiche](./idempotency-key.md).
- **Transactional outbox** : produit des doublons, que l'idempotent consumer absorbe ; voir la [fiche](./outbox.md).
- **Transactional inbox** : variante qui enregistre d'abord le message reçu, puis le traite à part.
- Références : *Idempotent Consumer* sur microservices.io (Chris Richardson), et *Idempotent Receiver* dans *Enterprise Integration Patterns* (Hohpe et Woolf).
- Mise en œuvre sur le site : [Outbox et idempotence : mise en œuvre](../conception/outbox-idempotence.md), [Agents sur Kafka](../integration/agents-kafka.md).
