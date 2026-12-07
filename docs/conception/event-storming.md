---
title: Event storming
sidebar_label: Event storming
sidebar_position: 8
description: "L'atelier d'Alberto Brandolini : coller les événements du métier sur un mur, dans l'ordre du temps, et en tirer frontières, règles et agrégats. Application au parcours de pré-consultation."
---

# Event storming

L'event storming est un atelier de modélisation inventé par Alberto Brandolini : on colle sur un mur, dans l'ordre du temps, les **événements de domaine** d'un métier, puis ce qui les provoque et ce qui en découle.

:::tip En bref
- On part des faits passés (« étape terminée »), pas des données ni des écrans.
- Huit types de post-it : événement, commande, acteur, agrégat, politique, modèle de lecture, système externe, point chaud.
- Trois niveaux : vue d'ensemble, processus, conception.
- Les points chauds (post-it rouges) sont le produit le plus précieux : ils deviennent des décisions.
- Pour un assistant conversationnel, l'atelier fait apparaître que proposer un tour ne produit aucun événement : seul l'agrégat en produit.
:::

## Le concept

| Élément | Question | Forme |
| --- | --- | --- |
| Événement de domaine | Qu'est-ce qui s'est passé ? | verbe au passé : `step.completed` |
| Commande | Quelle intention l'a provoqué ? | impératif : `AppliquerTour` |
| Acteur | Qui a émis la commande ? | une personne ou un rôle : Patient, Médecin |
| Agrégat | Qui reçoit la commande et garantit les règles ? | un nom : `PreConsultation` |
| Politique | Quelle réaction automatique suit ? | « quand X, alors Y » |
| Modèle de lecture | Que voit l'acteur pour décider ? | un écran, une liste |
| Système externe | Quel tiers intervient ? | Agenda, fournisseur de modèle |
| Point chaud | Qu'est-ce qui coince ? | une question, un conflit, un risque |

Brandolini distingue trois niveaux, du plus large au plus précis.

1. **Vue d'ensemble** (*big picture*) : tous les événements d'un parcours, sans souci de détail. On cherche les trous, les désaccords et les frontières.
2. **Processus** (*process level*) : pour un flux, la chaîne complète acteur → commande → agrégat → événement → politique → commande suivante.
3. **Conception** (*design level*) : on vérifie que les agrégats tiennent leurs invariants et on en tire le modèle du code.

## Le problème qu'il résout

Sans atelier, le modèle naît du code existant ou de la tête d'un développeur.

- **Les frontières sont implicites.** Un même module gère le parcours, le triage et la synthèse, parce que c'était pratique.
- **Les règles sont cachées dans le transport.** Une décision métier (« le patient a confirmé le récapitulatif ») passe par un drapeau dans une requête HTTP, pas par une commande nommée.
- **Les désaccords arrivent tard.** On découvre en recette que le médecin attendait autre chose dans la synthèse.

Partir des événements force à parler du **temps** et des **conséquences**. C'est là que se cachent les règles métier : « que se passe-t-il si le patient revient dix jours plus tard ? » ne se pose pas devant un schéma de base de données.

## Application à l'assistant de pré-consultation

Produit fictif, conçu pour illustrer des patterns d'architecture. Ce n'est ni un dispositif médical ni un avis médical.

Participants idéaux : un médecin, une personne du secrétariat, l'équipe de développement, quelqu'un qui connaît l'Agenda existant. Une version préparée seule, à partir d'un dossier, est utile pour démarrer ; elle doit le dire, car c'est une hypothèse tant qu'aucun expert ne l'a contredite.

### Niveau 1 : la frise

| # | Événement | Contexte | Remarque |
| --- | --- | --- | --- |
| 1 | Rendez-vous pris | Agenda (externe) | déclencheur, hors périmètre |
| 2 | `pre_consultation.started` | Parcours | le patient ouvre le lien |
| 3 | `step.completed` (motif) | Parcours | |
| 4 | `step.completed` (symptômes) | Parcours | |
| 5 | `step.completed` (traitements et allergies) | Parcours | |
| 6 | `step.completed` (antécédents) | Parcours | |
| 7 | `step.completed` (récapitulatif) | Parcours | le patient confirme |
| 8 | `pre_consultation.completed` | Parcours | |
| 9 | Synthèse rédigée | Synthèse | événement candidat, voir les points chauds |
| 10 | `summary.reviewed` | Synthèse | le médecin a relu |

Deux événements n'ont pas de place fixe dans la frise.

- **`red_flag.detected`** peut survenir à n'importe quel tour. On le sort de la frise et on l'explique à part : il interrompt le parcours, quel que soit l'endroit.
- **`pre_consultation.expired`** survient quand rien ne se passe pendant 7 jours. C'est le temps qui agit : on le représente avec un acteur « horloge » ou « planificateur ».

La colonne « Contexte » est le premier pont vers le [DDD stratégique](./ddd-strategique.md) : les changements de couleur le long de la frise suggèrent les frontières.

### Niveau 2 : le processus d'un tour

| Acteur ou politique | Commande | Agrégat ou système | Événement | Remarque |
| --- | --- | --- | --- | --- |
| Patient | `EnvoyerMessage` | — | — | le message est du contenu non fiable |
| Politique : trier chaque message | `EvaluerMessage` | input guard (modèle) | — | verdict `none`, `ambiguous` ou `red_flag` |
| Politique : si red flag, interrompre | `SignalerRedFlag` | `PreConsultation` | `red_flag.detected` | message fixe, jamais généré |
| Politique : sinon, extraire | `ProposerSlots` | extracteur (modèle) | — | rend des slots avec citation |
| Politique : appliquer la proposition | `AppliquerTour` | `PreConsultation` | `step.completed` si l'étape est complète | preuves vérifiées par le code |
| Politique : répondre | `RedigerReponse` | rédacteur (modèle), puis output guard | — | réponse de repli si refusée |

La ligne la plus instructive est celle de `ProposerSlots` : **elle ne produit aucun événement**. Seule `AppliquerTour`, reçue par l'agrégat, en produit. Le mur rend visible la règle centrale : le modèle propose, le code décide (voir [Le LLM propose, le code décide](../fondamentaux/llm-propose-code-decide.md)).

Le processus de fin de parcours :

| Déclencheur | Politique | Commande | Événement |
| --- | --- | --- | --- |
| `pre_consultation.completed` | quand une pré-consultation est terminée, rédiger la synthèse | `RedigerSynthese` | synthèse rédigée |
| `red_flag.detected` | quand un red flag est détecté, notifier le cabinet | `NotifierCabinet` | — |
| 7 jours sans activité | quand le délai est écoulé, expirer | `ExpirerPreConsultation` | `pre_consultation.expired` |
| `pre_consultation.expired` | quand une pré-consultation expire, purger | `PurgerDonnees` | — |

Chaque politique « quand X, alors Y » deviendra une réaction de l'[outbox](./outbox-idempotence.md).

### Les points chauds

| Point chaud | Question | Proposition | Devenu |
| --- | --- | --- | --- |
| H1 | Qui lève un red flag, et dans quel délai ? | un humain du cabinet, via la console ; pas de levée automatique | commande `LeverRedFlag`, réservée à un rôle |
| H2 | Le patient évoque un second motif en cours de route | on garde le premier, on note le second dans la synthèse | question pour l'[example mapping](./example-mapping-bdd.md) |
| H3 | Le rendez-vous est annulé dans l'Agenda pendant la pré-consultation | expirer immédiatement | à confirmer avec le secrétariat |
| H4 | « Synthèse rédigée » est-il un événement de domaine ? | oui si d'autres réactions en dépendent ; sinon un état | laissé ouvert, noté |
| H5 | Un slot refusé est-il un événement ? | non : c'est un résultat de tour, rendu au rédacteur | écrit dans le glossaire |
| H6 | Que garde-t-on d'un échange interrompu par un red flag ? | tout, pour la relecture par le médecin, puis rétention normale | renvoyé au délégué à la protection des données |

H5 illustre bien la méthode. La première version du mur avait des post-it `slot.accepted` et `slot.rejected`. La discussion a montré que personne ne réagit à un slot refusé : seul le rédacteur du tour suivant en a besoin. Ce n'est pas un fait métier, c'est une donnée de travail. La décision est écrite, sinon le mur et le code divergent en silence.

### Niveau 3 : ce qui change dans le modèle

Le niveau conception vérifie que l'agrégat tient ses invariants face aux commandes du mur.

- `AppliquerTour` est refusée si la pré-consultation est terminée, expirée ou suspendue : trois invariants, une garde.
- `SignalerRedFlag` fait passer le statut à `suspendue_red_flag` ; `LeverRedFlag` le rend à `en_cours`.
- `ExpirerPreConsultation` est idempotente : un planificateur qui passe deux fois n'émet qu'un événement.

Les événements deviennent un type fermé dans le code, avec la même convention `contexte.verbe_au_passé` :

```python
from typing import Literal

EventType = Literal[
    "pre_consultation.started",
    "step.completed",
    "red_flag.detected",
    "pre_consultation.completed",
    "pre_consultation.expired",
    "summary.reviewed",
]
```

Le détail de l'agrégat est dans [DDD tactique](./ddd-tactique.md).

## Compromis et alternatives

| Choix | Ce qu'il apporte | Ce qu'il coûte |
| --- | --- | --- |
| Version préparée seule | rapide ; fait apparaître les points chauds | biais de l'auteur ; aucun expert n'a contredit le modèle |
| Mur physique ou tableau blanc numérique | énergie de l'atelier, vue d'ensemble | se périme vite ; à transcrire |
| Transcription en Markdown | versionnée, relue en diff | perd la spatialisation ; deux sources à aligner |
| Événements en anglais, `point.séparés` | identiques dans le dossier, le code et l'outbox | le dossier en français mêle deux langues |

Alternatives :

- **Partir des tables de la base** : on reproduit le modèle de données existant, avec ses défauts.
- **Commencer par les user stories** : elles découpent par écran, pas par fait métier. Elles servent après, dans l'example mapping.
- **Event modeling** (Adam Dymitruk) : plus prescriptif sur les écrans et les modèles de lecture ; plus lourd.

## Pièges

- **Prendre la version préparée pour un résultat.** Sans experts, c'est une hypothèse. Le statut des points chauds (proposé, tranché) doit suivre les décisions.
- **Écrire des événements techniques.** `row.updated` ou `message.sent` ne disent rien du métier. Un bon événement est un fait que le médecin comprend.
- **Confondre commande et événement.** Une commande peut être refusée (`AppliquerTour` sur une pré-consultation expirée) ; un événement, jamais.
- **Laisser le mur et le code diverger.** Un événement prévu au mur et absent du code, ou l'inverse, doit être expliqué par une décision écrite.
- **Oublier le temps.** Les événements déclenchés par l'absence d'action (expiration) sont souvent oubliés : on ne les voit pas quand on raconte le parcours nominal.
- **Oublier le triage.** Un parcours raconté sans red flag est un parcours où le triage sera ajouté après coup, comme un `if`.

## Pour aller plus loin

- Alberto Brandolini, *Introducing EventStorming* (Leanpub) : la référence, avec les trois niveaux et la grammaire des post-it.
- Vaughn Vernon, *Domain-Driven Design Distilled* (2016), chapitre sur l'event storming.
- Adam Dymitruk, travaux sur l'event modeling, pour comparer.

## Voir aussi

- [DDD stratégique](./ddd-strategique.md)
- [DDD tactique](./ddd-tactique.md)
- [Outbox et idempotence](./outbox-idempotence.md)
- [Example mapping et BDD](./example-mapping-bdd.md), l'étape suivante
- [Cas d'usage : découverte](../cas-usage-pre-consultation/decouverte.md)
