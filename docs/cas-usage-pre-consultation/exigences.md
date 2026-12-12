---
title: Exigences non fonctionnelles
sidebar_label: Exigences non fonctionnelles
sidebar_position: 5
description: "NFR de l'assistant de pré-consultation : latence par tour, disponibilité, coût, rétention et purge, traçabilité, données de santé et question du statut réglementaire."
---

# Exigences non fonctionnelles

Les exigences non fonctionnelles de l'assistant de pré-consultation, et les questions à trancher pour chacune. Les cibles chiffrées restent à fixer sur mesures réelles ; celles indiquées ici sont des points de départ de discussion.

:::tip En bref
- La **sécurité du patient** prime sur tout le reste : en cas de doute ou de panne, on échoue fermé.
- La **latence par tour** est le compromis central : guards, extraction et rédaction s'enchaînent à chaque message.
- Les **données de santé** imposent une base légale (RGPD article 9), un hébergement adapté (HDS en France) et une rétention courte.
- Le **statut réglementaire** d'un outil qui oriente vers les urgences n'est pas une question d'architecture : il se fait qualifier.
:::

## Exigences

| Exigence | Questions à trancher | Leviers |
|---|---|---|
| Latence par tour | Quel délai acceptable entre le message du patient et la réponse ? Quelques secondes semblent le maximum dans une conversation. | Input guard rapide (petit classifier), guard approfondi seulement si `ambiguous`, prompts courts, streaming de la réponse. |
| Latence de l'escalade | En combien de temps le message d'urgence doit-il s'afficher ? | Le message est **fixe** : aucun appel au modèle après le verdict `red_flag`. |
| Disponibilité | Que voit le patient si le modèle ou un guard tombe ? | Échec fermé : le tour n'avance pas, un message fixe oriente vers le cabinet ; la pré-consultation reste reprenable. |
| Coût par pré-consultation | Combien de tokens et d'appels par parcours complet ? | Deux appels par tour (extraction puis rédaction) plus les guards ; modèle open-weight local ; mesure par étape. |
| Reprise | Combien de temps garder une pré-consultation inachevée ? | 7 jours, puis `pre_consultation.expired`. Checkpointer PostgreSQL, un thread par pré-consultation. |
| Rétention et purge | Combien de temps garder les messages, les slots, la synthèse ? | Purge déclenchée par l'expiration ou après le rendez-vous, via l'outbox ; durée fixée avec le délégué à la protection des données. |
| Traçabilité | Peut-on reconstituer pourquoi un slot a été retenu, ou pourquoi une escalade a eu lieu ? | Preuve (citation) attachée à chaque slot ; version du prompt et du modèle dans chaque trace ; verdicts des guards journalisés. |
| Minimisation | Que voient les logs, les traces et les événements ? | Événements de domaine avec des identifiants seulement, jamais le texte du patient ; voir [Sécurité](securite.md). |
| Qualité fonctionnelle | Comment mesurer qu'un parcours réussit ? | Evals par personas simulés : étapes atteintes, slots avec preuves, red flags escaladés, aucun diagnostic. |
| Fiabilité des réactions | Une synthèse peut-elle être rédigée deux fois, une notification perdue ? | Outbox dans la même transaction, relais at-least-once, réactions idempotentes, dead letter. |

## Données de santé

Les messages du patient sont des **données concernant la santé** au sens du RGPD. Leur traitement est interdit par principe (article 9) sauf exceptions, à documenter.

| Sujet | Ce qu'il faut prévoir |
|---|---|
| Base légale | Identifier l'exception de l'article 9 applicable (consentement explicite, prise en charge médicale…) avec le délégué à la protection des données. |
| AIPD | Une analyse d'impact relative à la protection des données est très probablement requise : données sensibles, traitement innovant. |
| Hébergement | En France, l'hébergement de données de santé pour le compte d'un tiers relève de la certification **HDS** (hébergeur de données de santé). Le choix d'un hébergeur ou d'un fournisseur de modèle hébergé en dépend. |
| Fournisseur de modèle | Un modèle appelé par API reçoit le texte du patient : localisation, conservation et réutilisation des données sont à vérifier contractuellement. Un modèle open-weight hébergé par le cabinet réduit cette question. |
| Information du patient | Le patient sait qu'il échange avec un assistant automatisé, ce qui est recueilli, qui le lit et combien de temps c'est gardé. |

## Statut réglementaire

:::caution À vérifier avec un avis réglementaire
Un logiciel qui recueille des symptômes et oriente vers les urgences peut, selon sa finalité revendiquée et son fonctionnement, être qualifié de **dispositif médical** au sens du règlement (UE) 2017/745. La qualification dépend de l'usage prévu, pas de la technique. Cette page ne tranche pas la question : elle se pose dès la conception, avec un avis réglementaire spécialisé. Le règlement européen sur l'IA peut également s'appliquer.
:::

Ce que l'architecture peut faire, quel que soit le statut retenu :

- borner la finalité dans le code : recueil et mise en forme, sans diagnostic, sans traitement, sans posologie (output guard) ;
- rendre l'orientation vers les urgences **déterministe** et auditable : message fixe, verdicts journalisés ;
- garder le médecin comme destinataire et relecteur de toute synthèse ;
- versionner prompts, modèles et règles, pour pouvoir dire quel comportement était en production à une date donnée.

## Voir aussi

- [Sécurité, red flags et escalade](securite.md)
- [Evals par personas simulés](../fiabilite-evals/evals-personas-simules.md)
- [Outbox et idempotence](../conception/outbox-idempotence.md)
- [Exigences non fonctionnelles du cas e-commerce](../cas-usage-ecommerce/exigences.md)
