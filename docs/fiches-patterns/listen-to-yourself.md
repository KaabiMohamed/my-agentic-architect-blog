---
title: "Fiche : listen to yourself"
sidebar_label: Listen to yourself
description: "Fiche de 5 minutes : publier l'événement d'abord, puis mettre à jour sa propre base en le consommant soi-même. Une seule écriture, au prix du read-your-writes."
---

# Listen to yourself

> **En une phrase** : le service publie l'événement sur le broker, puis le consomme lui-même pour mettre à jour sa propre base : il n'y a qu'une seule écriture, celle du broker.

| Carte d'identité | |
| --- | --- |
| **Problème** | Modifier sa base et publier un événement : deux systèmes, aucune transaction commune |
| **Solution** | Publier seulement, puis se mettre à jour en lisant son propre événement, comme n'importe quel abonné |
| **Garantie** | La base du service et les autres abonnés dérivent du même événement : ils ne divergent pas |
| **Coût** | Le service ne relit pas tout de suite sa propre écriture ; il valide sur un état peut-être en retard |
| **Famille** | Intégration et données |

## Le problème

Le même que pour l'outbox : le service de commande écrit en base, puis publie `order.placed`. Un arrêt entre les deux, et la facturation ne voit jamais la commande. Ici, le broker est déjà un journal durable (Kafka, par exemple), et l'on ne veut pas ajouter une table `outbox` ni un relais.

## Le schéma

[![Schéma du pattern listen to yourself. En rouge pointillé, le chemin classique : le service écrit en base, puis publie ; un arrêt entre les deux fait diverger la base et les autres services (dual write). Avec le pattern : le service valide la commande et publie l'événement sur le broker, un journal durable, qui est la seule écriture (1). Le consommateur interne du même service se relit (2) et met à jour la base du service (3). Les autres services, facturation et stock, consomment le même événement (4). Une note indique le prix : le service ne relit pas tout de suite sa propre écriture, il n'y a pas de read-your-writes.](/img/schemas/fiche-listen-to-yourself.drawio.svg)](pathname:///img/schemas/fiche-listen-to-yourself.drawio.svg)

*Une seule écriture, sur le broker ; la base du service n'est qu'un abonné de plus.*

## Comment ça marche

1. Le service **valide** la commande avec son état local, puis **publie** l'événement. Une fois que le broker l'a accepté, la commande est acceptée : l'appelant reçoit « en cours », pas le résultat final.
2. Le **consommateur interne** du service lit l'événement, comme n'importe quel abonné.
3. Il **met à jour la base du service**, de façon idempotente (`event_id` ou offset déjà traité).
4. Les **autres services** consomment le même événement, de leur côté.

## Garantit / ne garantit pas

| Garantit | Ne garantit pas |
| --- | --- |
| Aucune divergence : la base et les abonnés partent du même événement | Le *read-your-writes* : juste après la publication, la base montre encore l'ancien état |
| Aucun événement perdu une fois accepté par le broker | Des invariants forts : deux commandes peuvent être validées sur le même état en retard |
| Pas de table outbox ni de relais à exploiter | Une réponse synchrone avec le résultat final |

## Quand l'utiliser, quand l'éviter

| Utiliser quand | Éviter quand |
| --- | --- |
| Un journal durable (Kafka) est déjà la colonne vertébrale | Un invariant fort se vérifie à l'écriture (dernier siège, solde, stock) |
| L'interface accepte un statut « en cours » | L'utilisateur doit voir le résultat tout de suite |
| Les conflits peuvent être détectés à la consommation, puis compensés | Le broker n'est pas durable, ou sa rétention est courte |

## Pièges classiques

- **Relire sa base juste après avoir publié.** L'écran affiche l'ancien état. Renvoyer le statut « en cours », ou l'état attendu calculé depuis l'événement.
- **Valider sur un état en retard.** Deux réservations du dernier siège passent toutes les deux. Partitionner par clé d'agrégat, détecter le conflit à la consommation et publier un rejet.
- **Un consommateur interne non idempotent.** La livraison est *at-least-once*, pour lui comme pour les autres abonnés.
- **Une rétention courte.** Si la base doit être reconstruite à partir du topic, les événements doivent encore y être.

## Avec des agents

Un agent qui agit, puis relit l'état au tour suivant, peut ne pas voir sa propre action : l'événement n'est pas encore consommé. Il risque alors de la refaire. Il faut donner à l'agent la confirmation tirée de l'événement publié (« réservation en cours, réf. 123 ») plutôt que l'état relu en base, et dédoublonner ses actions par une clé d'idempotence.

## À retenir

- **Une seule écriture : le broker.** La base du service n'est qu'un abonné.
- **Cohérence à terme, y compris pour le service lui-même.**
- **À réserver aux domaines sans invariant fort à l'écriture**, ou avec un rejet géré à la consommation.

## Patterns voisins et pour aller plus loin

- **Transactional outbox** : l'inverse, écrire en base d'abord, puis publier ; à préférer pour les invariants forts. Voir la [fiche outbox](./outbox.md).
- **Event sourcing** : le journal est aussi la source ; on peut le voir comme une forme poussée de ce pattern, avec un event store. Voir la [fiche](./event-sourcing.md).
- **CQRS** : la base du service joue le rôle d'un read model.
- **Idempotent consumer** : obligatoire pour le consommateur interne.
- Le nom vient d'un article d'Oliver Libutzki, « Listen to Yourself: A Design Pattern for Event-Driven Microservices » (2018, à vérifier).
