---
title: "Fiche : idempotency key"
sidebar_label: Idempotency key
description: "Fiche de 5 minutes : l'appelant joint une clé unique à chaque écriture ; le serveur exécute l'effet une seule fois et rejoue la réponse enregistrée."
---

# Idempotency key

> **En une phrase** : l'appelant joint une clé unique à chaque intention d'écriture, et le serveur, s'il a déjà vu cette clé, renvoie la réponse enregistrée au lieu de refaire l'effet.

| Carte d'identité | |
| --- | --- |
| **Problème** | Après un timeout, l'appelant ne sait pas si l'écriture a eu lieu |
| **Solution** | Une clé fournie par l'appelant, enregistrée par le serveur avec la réponse |
| **Garantie** | Rejouer la même requête avec la même clé ne produit l'effet qu'une fois |
| **Coût** | Un store des clés, une règle de rétention, la gestion des requêtes concurrentes |
| **Famille** | Résilience |

## Le problème

Un assistant réserve un vol et paie. L'API débite la carte, mais la réponse se perd : timeout. Pour l'assistant, le résultat est inconnu, pas négatif. S'il rappelle, il risque un double débit. S'il ne rappelle pas, il risque une réservation jamais faite. Sans aide du serveur, il n'existe pas de bon choix.

## Le schéma

[![Diagramme dynamique C4 du pattern idempotency key, en style séquence. Participants : l'assistant (container agent, client de l'API), l'API de réservation (container), le store des clés (PostgreSQL : clé, empreinte, état, réponse) et le PSP (container externe). Premier appel, 1 à 5 : 1. l'assistant réserve avec l'en-tête Idempotency-Key K (HTTPS) ; 2. l'API enregistre K, l'empreinte de la requête et l'état en cours (SQL) ; 3. l'API débite auprès du PSP en transmettant une clé dérivée de K (HTTPS) ; 4. l'API enregistre la réponse sous K (SQL) ; 5. l'API renvoie 201 Created, mais la réponse se perd (timeout). Rejeu, 6 à 8 : 6. l'assistant rejoue la même requête avec la même clé K ; 7. l'API lit K et trouve la réponse déjà enregistrée ; 8. l'API renvoie la réponse enregistrée, sans nouveau débit. En rouge pointillé, le chemin évité : rejouer avec une nouvelle clé ; le serveur ne reconnaît pas le rejeu, d'où deux réservations et deux débits. Une note indique le prix : un store des clés à exploiter, avec rétention, empreinte de la requête et requêtes concurrentes.](/img/schemas/fiche-idempotency-key.drawio.svg)](pathname:///img/schemas/fiche-idempotency-key.drawio.svg)

*Diagramme dynamique C4 : le premier appel enregistre la clé avant l'effet et la réponse après (1 à 5) ; le rejeu avec la même clé relit la réponse, sans nouvel effet (6 à 8).*

## Comment ça marche

1. L'appelant génère **une clé par intention** (un UUID) et l'envoie dans l'en-tête `Idempotency-Key`.
2. Le serveur **enregistre la clé** avant tout effet, avec une empreinte de la requête et l'état « en cours ». Une seconde requête avec la même clé ne peut plus passer en parallèle.
3. Il exécute l'effet et **propage une clé dérivée** vers le système en aval (PSP, fournisseur), pour que l'aval soit protégé lui aussi.
4. Il **enregistre la réponse** sous la clé, de préférence dans la transaction de l'écriture métier.
5. La réponse peut se perdre en route : c'est le cas que le pattern couvre.
6. L'appelant **rejoue la même requête avec la même clé**.
7. Le serveur trouve la clé et sa réponse.
8. Il **renvoie la réponse enregistrée**, sans refaire l'effet.

## Garantit / ne garantit pas

| Garantit | Ne garantit pas |
| --- | --- |
| Un retry avec la même clé ne refait pas l'effet | L'idempotence si l'appelant change de clé à chaque essai |
| La même réponse à chaque rejeu | La protection de l'aval, sauf si la clé y est propagée |
| Le refus d'une clé réutilisée avec une autre requête | Une protection illimitée dans le temps : la clé expire |

## Quand l'utiliser, quand l'éviter

| Utiliser quand | Éviter quand |
| --- | --- |
| Une écriture a un effet coûteux ou irréversible (paiement, réservation, commande) | L'opération est déjà idempotente par nature (PUT d'un état complet, DELETE) |
| L'appelant rejoue automatiquement : SDK, agent, workflow durable | Un identifiant métier naturel fait déjà office de clé (numéro de commande fourni) |
| Le réseau entre l'appelant et l'API n'est pas fiable | L'écriture est purement interne, dans une seule transaction locale |

## Pièges classiques

- **Une nouvelle clé à chaque retry.** C'est le piège numéro un : la clé doit être générée une fois par intention, puis gardée jusqu'au succès ou à l'abandon.
- **La même clé pour une autre requête.** Le serveur doit comparer l'empreinte et refuser (le brouillon IETF propose `422`). Sinon, il renvoie la réponse d'une autre opération.
- **Enregistrer la clé après l'effet.** Deux requêtes concurrentes passent toutes les deux. La clé se pose avant l'effet, avec l'état « en cours » ; une requête concurrente reçoit `409` (brouillon IETF, à vérifier).
- **Confondre la clé et l'intention.** La clé protège une requête HTTP. L'intention (la commande, la saga) a son propre identifiant : ne pas indexer une saga sur la clé, comme le montre l'article [UCP](../protocoles/ucp.md).

## Avec des agents

Un agent rejoue beaucoup : timeout d'outil, reprise après panne, modèle qui rappelle le même tool. La clé ne doit pas venir du modèle, qui peut en inventer une nouvelle à chaque appel. Le harness ou le MCP server la dérive de l'intention (dossier, panier, étape du workflow), et le tool contract la rend obligatoire sur toute écriture.

## À retenir

- **Une clé par intention**, réutilisée à chaque retry.
- **Clé posée avant l'effet**, réponse enregistrée après, empreinte vérifiée.
- **Après un timeout, on rejoue avec la même clé** : le résultat est inconnu, pas négatif.

## Patterns voisins et pour aller plus loin

- **Idempotent consumer** : la même idée côté messagerie, avec l'`event_id` à la place de la clé ; voir la [fiche](./idempotent-consumer.md).
- **Retry** : sans idempotency key, un retry sur une écriture est dangereux.
- **Saga** : chaque étape de la saga porte sa clé, et la saga a son identifiant propre.
- **Transactional outbox** : la clé et l'événement s'écrivent dans la même transaction ; voir la [fiche](./outbox.md).
- Références : la documentation de l'API Stripe sur les requêtes idempotentes, et le brouillon IETF *The Idempotency-Key HTTP Header Field* (statut à vérifier).
- Sur le site : [Booking saga](../cas-usage-voyage/booking-saga.md), [ACP](../protocoles/acp.md), [UCP](../protocoles/ucp.md), [Interfaces agent-ready](../protocoles/interfaces-agent-ready.md).
