---
title: ADR (Architecture Decision Records)
sidebar_label: ADR
sidebar_position: 3
description: "Enregistrer une décision d'architecture par une note courte et immuable : contexte, décision, conséquences. Application à l'assistant de pré-consultation, avec un ADR remplacé."
---

# ADR (Architecture Decision Records)

Un ADR est une note courte qui enregistre une décision d'architecture : son contexte, la décision elle-même et ses conséquences. Il répond à la question que tout lecteur se pose devant le code : « pourquoi c'est fait comme ça ? ».

:::tip En bref
- Une décision par ADR : titre, statut, contexte, décision, conséquences (positives et négatives).
- Un ADR accepté est immuable : on ne le réécrit pas, on en écrit un nouveau qui le remplace.
- Les alternatives écartées, avec la raison et la condition de réouverture, évitent de rejouer les débats.
- Les arbitrages plus fins (un seuil, une règle métier) vont dans un journal de décisions, plus léger.
- Le code peut citer l'identifiant d'une décision : la trace devient navigable.
:::

## Le concept

Le format a été popularisé par Michael Nygard en 2011, dans le billet « Documenting Architecture Decisions ». Sa forme canonique :

| Rubrique | Contenu |
| --- | --- |
| Titre | une phrase nominale, numérotée : « ADR-PC-02 : chaque slot porte sa preuve » |
| Statut | proposé, accepté, déprécié, remplacé par ADR-PC-n |
| Contexte | les forces en présence : contraintes, faits, tensions |
| Décision | ce qu'on fait, à la voix active |
| Conséquences | ce qui devient plus facile et plus difficile, y compris le négatif |

Des variantes ajoutent les **alternatives considérées** (MADR, *Markdown Any Decision Records*) ou les critères de choix. Deux règles comptent plus que le format.

1. **Un ADR est immuable une fois accepté.** On ne le réécrit pas ; on en écrit un nouveau qui le **remplace** (*supersedes*), et on met à jour le statut de l'ancien.
2. **Un ADR est architectural.** Il touche la structure, les qualités (sécurité, disponibilité, coût) ou ce qui est coûteux à changer. Un choix de nommage n'en est pas un.

## Le problème qu'il résout

Sans trace écrite des décisions :

- **On rejoue les débats.** Six mois plus tard, quelqu'un propose Kafka ; personne ne se rappelle pourquoi on l'a écarté.
- **On subit des décisions sans les comprendre.** Un nouveau venu voit deux appels au modèle par tour, conclut à un gaspillage et les fusionne. Le bug corrigé revient.
- **On ne sait plus quand revenir dessus.** Une décision était bonne « tant que le volume reste modeste » ; sans contexte écrit, personne ne voit que la condition a changé.
- **Le comité ne sait pas sur quoi il vote.** Un dossier sans liste de décisions oblige à approuver un document entier.

## Application à l'assistant de pré-consultation

Produit fictif, conçu pour illustrer des patterns d'architecture. Ce n'est ni un dispositif médical ni un avis médical. Les ADR du cas d'usage sont numérotés `ADR-PC-01`, `ADR-PC-02`, etc. ; le registre de référence est dans l'[architecture du cas d'usage](../cas-usage-pre-consultation/architecture.md). Les exemples ci-dessous illustrent la forme.

### Trois niveaux de décision

| Niveau | Forme | Exemple |
| --- | --- | --- |
| ADR accepté | contexte, décision, alternatives, conséquences | « le code possède le parcours » |
| ADR proposé | une ligne de décision et un renvoi vers la section de conception qui le motive | « les prompts sont des artefacts versionnés » |
| Journal de décisions (*decision log*) | question, réponse, où elle s'applique | « la reprise est possible pendant 7 jours » |

Le journal de décisions recueille les **réponses aux questions ouvertes** des ateliers d'[event storming](./event-storming.md) et d'[example mapping](./example-mapping-bdd.md). Il évite qu'un arbitrage important se perde dans un compte rendu.

| | ADR | Entrée du journal |
| --- | --- | --- |
| Origine | un choix de structure | une question ouverte, souvent métier |
| Portée | durable, coûteuse à changer | précise : le réglage d'une règle |
| Forme | contexte, alternatives, conséquences | question, réponse, où elle s'applique |
| Validation | comité d'architecture | arbitrage daté, parfois « à confirmer par une mesure » |

### Un ADR complet

```text
ADR-PC-02 : chaque slot porte sa preuve

Statut : accepté

Contexte : le modèle remplit les slots d'une étape à partir des messages du
patient. Un modèle de 7B déduit parfois une valeur jamais dite (« ça fait
vraiment mal » devient une intensité de 8). Le médecin lit la synthèse comme
si le patient l'avait dite.

Décision : chaque slot proposé par le modèle porte une citation exacte des mots
du patient. Le code vérifie que la citation figure dans les messages du patient,
après normalisation (casse, espaces, nombres écrits en lettres). Un slot sans
preuve valide est refusé et l'étape ne progresse pas.

Alternatives :
- confiance dans le modèle (écarté : aucune garantie, aucune trace) ;
- comparaison approchée par similarité (écarté pour l'instant : seuil arbitraire,
  faux positifs ; à reconsidérer si les refus injustifiés dépassent 5 % en eval) ;
- validation par un second modèle (écarté : déplace le problème, double le coût).

Conséquences :
+ la synthèse ne contient que des valeurs citées ; le médecin peut remonter à la phrase.
+ la règle est vérifiable par un test, sans appel au modèle.
- des refus injustifiés quand le patient reformule ; l'assistant doit relancer.
- la normalisation est un code à maintenir (nombres, unités de durée).
```

Ce qui est bien fait ici :

- **Les alternatives disent pourquoi elles sont écartées**, et parfois *quand* les reconsidérer. C'est la condition de réouverture : elle transforme un « non » en « pas maintenant, sauf si ».
- **Les conséquences ont un signe.** « + » et « − » obligent à écrire le coût, pas seulement le bénéfice.
- **La décision est reliée à un invariant** (« une étape n'est validée que si ses slots ont une preuve valide »). Le détail est dans [Slots avec preuves](../fondamentaux/slots-avec-preuves.md).

### Un ADR remplacé

Premier choix, retenu pour sa simplicité : un seul appel au modèle par tour, qui remplit les slots et rédige la réponse. Mesure faite sur un modèle de 7B : le modèle suivait le script du prompt, rédigeait une réponse fluide et laissait les slots vides. Séparer **extraction** (prompt court, slots seuls) et **rédaction** (réponse seule) a corrigé le problème, au prix d'un second appel.

La mauvaise façon de l'enregistrer : réécrire l'ADR d'origine en remplaçant « un appel » par « deux appels ». Le lecteur ne voit plus ni la décision initiale, ni pourquoi elle a changé, ni la mesure qui l'a fait changer.

La bonne façon, selon Nygard :

| ADR | Titre | Statut |
| --- | --- | --- |
| ADR-PC-04 | un appel structuré par tour : slots et réponse | remplacé par ADR-PC-06 |
| ADR-PC-06 | extraction puis rédaction, deux appels par tour | accepté |

L'ADR-PC-06 cite la mesure dans son contexte et le coût dans ses conséquences (latence, coût par tour). Le détail du pattern est dans [Extraction puis rédaction](../fondamentaux/extraction-puis-redaction.md).

### La décision citée dans le code

Une entrée du journal dit où elle s'applique, et le code qu'elle gouverne la cite par son identifiant :

| Entrée | Réponse | Appliquée dans |
| --- | --- | --- |
| DL-03 | reprise possible pendant 7 jours après la dernière activité | la règle d'expiration de l'agrégat `PreConsultation`, dont la constante cite DL-03 |

Un lecteur qui tombe sur la constante sait où chercher la raison. En retour, le journal indique où la décision s'applique. Le lien est bidirectionnel.

## Compromis et alternatives

| Choix | Avantage | Coût |
| --- | --- | --- |
| ADR regroupés dans le dossier | lecture d'une traite par le comité | historique Git moins lisible par décision ; statut global |
| Un fichier par ADR | historique propre, statut individuel, liens *supersedes* | dispersion ; il faut un index |
| Rubrique « Alternatives » | évite de rejouer les débats | allonge chaque ADR |
| Journal de décisions séparé | les arbitrages métier ne polluent pas le registre d'architecture | deux registres à tenir cohérents |

Alternatives au format :

- **Un fichier par ADR** (`docs/adr/0005-extraction-puis-redaction.md`), avec un outil comme `adr-tools` : c'est la pratique la plus répandue.
- **MADR** : gabarit plus structuré (options, critères, pour et contre par option). Utile quand les alternatives sont nombreuses.
- **Y-statements** (Olaf Zimmermann) : une phrase type « Dans le contexte de…, face à…, nous avons choisi… pour obtenir…, en acceptant… ». Très compact, adapté aux décisions mineures.
- **Comptes rendus de réunion** : la décision y est, mais introuvable.

## Pièges

- **Modifier un ADR au lieu de le remplacer.** C'est le piège le plus fréquent, et l'exemple ci-dessus le montre : la réécriture efface la mesure qui justifie le changement.
- **Une décision citée mais absente du registre.** Le code et le dossier mentionnent « deux appels par tour », mais aucun ADR ne la porte. Un test peut vérifier que chaque identifiant cité dans le code existe dans le registre.
- **Oublier le contexte.** « Postgres d'abord » sans contexte ne dit pas que le volume est modeste ni qu'une brique de plus coûte une certification d'hébergement. Le seuil de réouverture doit être motivé par le contexte.
- **Des conséquences seulement positives.** Un ADR sans « − » est une plaidoirie, pas une décision.
- **Écrire l'ADR après coup pour justifier.** Il liste rarement les vraies alternatives. Écrire l'ADR proposé avant le code, l'accepter après la preuve.
- **Confondre décision et exigence.** « Détecter tout red flag avant de répondre » est une exigence ; « triage en couche, échec fermé » est une décision.
- **Un registre que personne ne relit.** Les décisions marquées « à confirmer par une mesure » doivent revenir au registre une fois mesurées, sinon elles restent des hypothèses.

## Pour aller plus loin

- Michael Nygard, « Documenting Architecture Decisions » (2011).
- MADR, *Markdown Any Decision Records* (adr.github.io).
- Olaf Zimmermann, les Y-statements et ses travaux sur les décisions d'architecture.
- Michael Keeling, *Design It!* (Pragmatic Bookshelf), chapitre sur l'enregistrement des décisions.

## Voir aussi

- [Portfolio](../portfolio/index.md) : quatre ADR complets sur le cas voyage.
- [arc42](./arc42.md), section 9
- [Extraction puis rédaction](../fondamentaux/extraction-puis-redaction.md)
- [Le LLM propose, le code décide](../fondamentaux/llm-propose-code-decide.md)
- [Slots avec preuves](../fondamentaux/slots-avec-preuves.md)
- [Cas d'usage : architecture](../cas-usage-pre-consultation/architecture.md)
