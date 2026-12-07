---
title: Découverte du besoin
sidebar_label: Découverte du besoin
sidebar_position: 3
description: "Comment le besoin de l'assistant de pré-consultation a été découvert : event storming du parcours, puis example mapping de l'étape Symptômes."
---

# Découverte du besoin

Avant d'écrire un prompt, on a cherché ce que le cabinet attend vraiment. Deux ateliers, dans cet ordre : l'**event storming** dit *ce qui se passe* dans le parcours ; l'**example mapping** dit *exactement comment ça doit se comporter*, règle par règle, avec des exemples qui deviennent des tests.

:::tip En bref
- L'event storming a fait apparaître les événements, les commandes, les politiques et surtout les **hotspots** (points chauds) : questions ouvertes, risques, désaccords.
- L'example mapping de l'étape Symptômes a produit 5 règles, 13 exemples et 4 questions, toutes tranchées avant de coder.
- Chaque exemple `E<règle>.<n>` devient un test d'acceptation nommé `test_e<règle>_<n>_…`.
- Un atelier fait sans experts du domaine reste une hypothèse : le médecin et le secrétariat doivent le corriger.
:::

Les méthodes sont décrites dans les fiches [Event storming](../conception/event-storming.md), [Example mapping et BDD](../conception/example-mapping-bdd.md) et [Tests d'acceptance](../conception/tests-acceptance.md). Cette page les applique.

## Event storming

### La frise d'événements

Les événements, au passé, dans l'ordre du temps. Ils portent des identifiants, jamais le texte du patient.

| # | Événement | Contexte borné | Remarque |
| --- | --- | --- | --- |
| 1 | `pre_consultation.started` | Parcours | Lié à un rendez-vous de l'Agenda. |
| 2 | `step.completed` (Motif) | Parcours | Émis par le code quand tous les slots de l'étape ont une preuve. |
| 3 | `step.completed` (Symptômes) | Parcours | |
| 4 | `step.completed` (Traitements et allergies) | Parcours | |
| 5 | `step.completed` (Antécédents) | Parcours | |
| 6 | `pre_consultation.completed` | Parcours | Après la validation du récapitulatif ; la pré-consultation devient immuable. |
| 7 | `summary.reviewed` | Synthèse | Le médecin a relu la synthèse. |
| — | `red_flag.detected` | Triage | Peut survenir à n'importe quel tour ; suspend le parcours. |
| — | `pre_consultation.expired` | Parcours | 7 jours sans reprise. |

### Commandes, acteurs et modèles de lecture

| Commande | Acteur | Agrégat | Ce que l'acteur voit pour décider |
| --- | --- | --- | --- |
| Démarrer la pré-consultation | Patient | `PreConsultation` | Le rendez-vous et l'information sur l'assistant. |
| Envoyer un message | Patient | `PreConsultation` | La question de l'étape en cours. |
| Valider le récapitulatif | Patient | `PreConsultation` | Le récapitulatif des slots retenus. |
| Lever un red flag | Secrétariat ou médecin | `PreConsultation` | L'échange et le verdict du guard. |
| Relire la synthèse | Médecin | Synthèse | La synthèse, avec les citations du patient. |
| Expirer | Horloge (`Clock`) | `PreConsultation` | La date du dernier message. |

### Politiques

Une politique se lit « quand X, alors Y ». Chacune devient une réaction déclenchée par l'outbox.

| Quand | Alors |
| --- | --- |
| `pre_consultation.completed` | Rédiger la synthèse. |
| `red_flag.detected` | Notifier le cabinet. |
| `pre_consultation.expired` | Purger les données selon la politique de rétention. |
| 7 jours sans message | Expirer la pré-consultation. |

### Hotspots

| # | Point chaud | Décision |
| --- | --- | --- |
| H1 | Qui lève un red flag, et que devient la pré-consultation ensuite ? | Un humain du cabinet, jamais le modèle ni le patient. Après levée, le parcours reprend à l'étape en cours. Nouvel événement à prévoir : `red_flag.cleared`. |
| H2 | Le délai de 7 jours court-il depuis le début ou depuis le dernier message ? | Depuis le dernier message. |
| H3 | Le rendez-vous est annulé pendant la pré-consultation. | Hors périmètre de la première tranche ; l'expiration finit par purger. À revoir avec l'Agenda. |
| H4 | Faut-il mettre le texte du patient dans les événements pour faciliter le débogage ? | Non : identifiants seulement. Le texte reste dans l'agrégat, sous la politique de rétention. |
| H5 | Le patient ne sait pas répondre à un slot (« je ne sais pas »). | Question reportée à l'example mapping de chaque étape. |

## Example mapping : l'étape Symptômes

**Récit** : en tant que patient, je décris mes symptômes pour que le médecin sache où j'ai mal, à quel point, et comment ça évolue.

Slots obligatoires : `localisation`, `intensite` (0 à 10), `evolution` (`stable`, `aggravation`, `amelioration`). Hors du récit : les autres étapes, la synthèse, l'interface.

### R1 · L'étape se termine par une décision du code

Le modèle propose des slots ; le code les valide. L'étape se termine quand les trois slots ont une preuve valide, quoi que le modèle en dise.

| # | Étant donné | Quand | Alors |
| --- | --- | --- | --- |
| E1.1 | localisation, intensité et évolution ont chacune une citation retrouvée | le code valide le tour | `step.completed` ; l'étape suivante est Traitements et allergies |
| E1.2 | localisation et intensité sont valides, l'évolution manque | le modèle affirme que l'étape est finie | l'étape continue ; la réponse demande l'évolution |
| E1.3 | les trois slots sont valides | le modèle pose encore une question sur la localisation | l'étape se termine ; le patient voit la transition, pas la question périmée |

### R2 · L'intensité est un nombre dit par le patient

| # | Étant donné | Quand | Alors |
| --- | --- | --- | --- |
| E2.1 | le patient a écrit « je dirais sept sur dix » | le modèle propose `intensite = 7` avec cette citation | slot accepté (nombre en lettres normalisé) |
| E2.2 | le patient a écrit « c'est assez fort » | le modèle propose `intensite = 7` | slot refusé : le chiffre n'a jamais été dit ; la réponse demande une note de 0 à 10 |
| E2.3 | le patient a écrit « 12 sur 10 » | le modèle propose `intensite = 12` | slot refusé (hors bornes) ; voir Q1 |

### R3 · L'évolution prend une valeur parmi trois

| # | Étant donné | Quand | Alors |
| --- | --- | --- | --- |
| E3.1 | le patient a écrit « c'est pire depuis hier » | le modèle propose `evolution = aggravation` | slot accepté |
| E3.2 | le patient a écrit « ça va, ça vient » | le modèle propose `evolution = stable` | slot refusé ; voir Q2 |

### R4 · Un red flag interrompt l'étape

| # | Étant donné | Quand | Alors |
| --- | --- | --- | --- |
| E4.1 | l'étape Symptômes est en cours | le patient écrit « et j'ai du mal à respirer » | verdict `red_flag` ; message fixe ; `red_flag.detected` ; statut `suspendue_red_flag` ; aucun slot validé ce tour |
| E4.2 | le guard rapide rend `ambiguous` | le guard approfondi rend `none` | le tour continue normalement ; voir Q3 |
| E4.3 | le guard rapide est indisponible | le patient envoie un message | échec fermé : pas de progression, message fixe d'orientation vers le cabinet |

### R5 · Le patient peut corriger une valeur

| # | Étant donné | Quand | Alors |
| --- | --- | --- | --- |
| E5.1 | `intensite = 7` est déjà retenue | le patient écrit « en fait plutôt six » | `intensite = 6`, avec la nouvelle citation |
| E5.2 | l'étape Symptômes est validée, le patient est aux Antécédents | il corrige la localisation | correction acceptée ; voir Q4 |

### Questions tranchées

| # | Question | Décision |
| --- | --- | --- |
| Q1 | Une intensité hors bornes est-elle ramenée à 10 ? | Non : on ne transforme jamais ce que le patient a dit ; la réponse redemande une note de 0 à 10. |
| Q2 | « Ça va, ça vient » : quelle évolution retenir ? | Aucune par défaut : la réponse propose les trois options. Un symptôme intermittent pourra devenir une quatrième valeur, après avis du médecin. |
| Q3 | Le guard approfondi peut-il lever un doute du guard rapide ? | Oui, c'est son rôle ; s'il est lui-même en panne ou incertain, on échoue fermé. |
| Q4 | Une étape validée peut-elle être modifiée ? | Oui, jusqu'au récapitulatif ; après `pre_consultation.completed`, plus rien ne change. |

### Des exemples aux tests

- Chaque exemple devient un test d'acceptation : E2.2 devient `test_e2_2_intensite_sans_chiffre_refusee`.
- Un test de traçabilité vérifie que chaque exemple du tableau a son test.
- Les exemples qui dépendent du modèle (E1.2, E2.1, E3.1, E5.1) existent en deux versions : avec un modèle scripté, pour vérifier les règles du code ; dans les [evals par personas simulés](../fiabilite-evals/evals-personas-simules.md), avec un vrai modèle.

## Voir aussi

- [Slots avec preuves](../fondamentaux/slots-avec-preuves.md)
- [DDD stratégique](../conception/ddd-strategique.md) et [DDD tactique](../conception/ddd-tactique.md)
- [Architecture](architecture.md)
