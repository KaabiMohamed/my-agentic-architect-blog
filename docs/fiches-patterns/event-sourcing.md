---
title: "Fiche : event sourcing"
sidebar_label: Event sourcing
description: "Fiche de 5 minutes : stocker la suite des événements plutôt que l'état courant, et recalculer l'état en les rejouant. Historique, audit et rejeu, au prix des projections."
---

# Event sourcing

> **En une phrase** : on ne stocke pas l'état courant, on stocke la suite des événements qui y ont mené, et l'état se recalcule en les rejouant.

| Carte d'identité | |
| --- | --- |
| **Problème** | Une table mise à jour en place dit où l'on en est, jamais comment on y est arrivé |
| **Solution** | Un journal d'événements en ajout seul (*append-only*) par agrégat, qui devient la source de vérité |
| **Garantie** | Historique complet et rejouable ; chaque événement est publié sans *dual write* |
| **Coût** | Lire l'état passe par des projections ; les événements deviennent un contrat à faire évoluer |
| **Famille** | Données et cohérence |

## Le problème

Une commande est « expédiée ». Le client conteste : a-t-elle été payée avant d'être expédiée ? Qui a changé l'adresse, et quand ? La table `commandes` ne garde que la dernière valeur : l'historique a été écrasé à chaque `UPDATE`. Un journal d'audit à côté ne règle rien : c'est une deuxième écriture qui peut diverger de la première.

## Le schéma

[![Diagramme dynamique de l'event sourcing. Éléments : un appelant qui envoie les commandes, l'agrégat, l'event store en ajout seul (v1 commande créée, v2 article ajouté, v3 commande payée, v4 commande expédiée), une projection abonnée au flux, un read model, et en externe une table d'état. Relations : 1, l'appelant envoie la commande à l'agrégat ; 2, l'agrégat relit son flux dans l'event store ; 3, il ajoute v4, seulement si la version est toujours 3 ; 4, la projection lit le nouvel événement ; 5, elle met à jour le read model, une vue pour les lectures. En rouge pointillé, le chemin évité : l'agrégat met à jour la table d'état en place, et l'historique est écrasé ; on sait où l'on en est, pas comment on y est arrivé. Une note indique le prix : lire l'état passe par des projections, et chaque événement est un contrat à faire évoluer.](/img/schemas/fiche-event-sourcing.drawio.svg)](pathname:///img/schemas/fiche-event-sourcing.drawio.svg)

*Diagramme dynamique C4 : l'état n'est jamais stocké ; il se déduit du flux. Les lectures passent par des vues construites à partir de ce flux.*

## Comment ça marche

1. L'appelant envoie une **commande** à un agrégat (la commande 42).
2. L'agrégat **relit son flux** et rejoue ses événements pour retrouver son état. Au-delà de quelques centaines d'événements, un *snapshot* évite de tout rejouer.
3. Il **décide**, puis **ajoute** les nouveaux événements, seulement si la version du flux n'a pas bougé : c'est le contrôle de concurrence optimiste.
4. Les **projections** s'abonnent au flux et lisent chaque nouvel événement.
5. Elles mettent à jour des **read models** adaptés aux lectures : liste des commandes, tableau de bord, recherche.

## Garantit / ne garantit pas

| Garantit | Ne garantit pas |
| --- | --- |
| L'historique complet, dans l'ordre, pour chaque agrégat | Des lectures simples : il faut une projection par besoin de lecture |
| Le rejeu : reconstruire un état passé, ou une nouvelle vue, à partir du journal | Des read models à jour immédiatement : ils suivent avec un léger retard |
| La publication sans *dual write* : l'événement écrit est l'événement publié | L'oubli : effacer une donnée personnelle demande une technique dédiée |

## Quand l'utiliser, quand l'éviter

| Utiliser quand | Éviter quand |
| --- | --- |
| L'historique a une valeur métier ou réglementaire (paiements, dossiers, décisions) | Le domaine est surtout du CRUD sans règle métier |
| Le domaine s'exprime déjà en événements (issus d'un event storming, par exemple) | L'équipe découvre à la fois DDD, CQRS et l'event sourcing |
| On veut pouvoir créer de nouvelles vues à partir du passé | Les requêtes ad hoc sur l'état courant sont le besoin principal |

## Pièges classiques

- **Des événements CRUD** (`commande.modifiée`). Ils ne disent rien du métier : préférer `adresse.corrigée`, `commande.annulée`.
- **Des événements jamais versionnés.** Le journal est éternel : un changement de format sans *upcasting* casse le rejeu.
- **Des effets de bord au rejeu.** Reconstruire l'état ne doit ni renvoyer d'e-mail ni rappeler un service : les effets partent des projections ou de l'outbox, une seule fois.
- **Des données personnelles en clair dans le journal.** L'effacement devient impossible. Garder les données personnelles à part, ou les chiffrer avec une clé par personne qu'on détruit (*crypto-shredding*).

## Avec des agents

Le journal d'événements est un bon support pour le journal d'un agent : chaque décision, chaque appel d'outil et chaque validation humaine devient un événement daté. Le rejeu ne doit jamais rappeler le modèle : la réponse du modèle est **dans** l'événement, sinon le rejeu produirait une autre décision. C'est aussi ce qui rend les evals sur des cas réels reproductibles.

## À retenir

- **Le journal est la source, l'état en est une conséquence.**
- **On écrit des faits métier, au passé, versionnés.**
- **On lit par des projections, et un rejeu ne déclenche aucun effet de bord.**

## Patterns voisins et pour aller plus loin

- **CQRS** : sépare l'écriture (le flux) de la lecture (les projections) ; presque toujours associé.
- **Snapshot** : un état intermédiaire mis en cache pour éviter de rejouer tout le flux.
- **Transactional outbox** : l'alternative quand l'état reste en table ; voir la [fiche outbox](./outbox.md).
- **Listen to yourself** : publier d'abord, puis se mettre à jour en lisant son propre événement ; voir la [fiche](./listen-to-yourself.md).
- Dans le blog : [DDD tactique](../conception/ddd-tactique.md) (agrégats et événements) et [event storming](../conception/event-storming.md) (trouver les événements).
