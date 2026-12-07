---
title: DDD stratégique
sidebar_label: DDD stratégique
sidebar_position: 4
description: "Découper un métier en sous-domaines et en contextes bornés, nommer les relations entre contextes, tenir un langage ubiquitaire. Application à l'assistant de pré-consultation."
---

# DDD stratégique

Le DDD stratégique dit comment découper un métier et organiser les modèles entre eux : sous-domaines, contextes bornés, relations entre contextes, langage partagé.

:::tip En bref
- Les sous-domaines décrivent le problème ; les contextes bornés décrivent la solution.
- À l'intérieur d'un contexte, un mot a un seul sens ; entre deux contextes, on traduit.
- La carte des contextes nomme chaque relation : noyau partagé, conformiste, langage publié, couche anticorruption.
- Pour l'assistant : Parcours, Triage et Synthèse, plus deux systèmes existants (Agenda, Identité patient).
- Le Triage impose ses règles aux autres contextes : c'est une relation conformiste, voulue.
:::

## Le concept

Le *Domain-Driven Design*, formalisé par Eric Evans en 2003, a deux moitiés. La moitié **tactique** dit comment écrire le modèle dans le code ([DDD tactique](./ddd-tactique.md)). La moitié **stratégique**, objet de cette fiche, dit comment découper.

| Concept | Sens |
| --- | --- |
| Domaine | le métier que le logiciel sert |
| Sous-domaine | une partie du problème. **Cœur** (*core*) : ce qui différencie. **Support** : nécessaire, propre au métier, non différenciant. **Générique** : un problème que tout le monde a, qu'on achète ou qu'on outille |
| Contexte borné (*bounded context*) | une frontière dans la solution, à l'intérieur de laquelle un modèle et ses mots ont un sens unique |
| Langage ubiquitaire | le vocabulaire partagé par le métier et l'équipe, identique dans les conversations, la documentation, le code et les prompts, à l'intérieur d'un contexte |
| Carte des contextes (*context map*) | les relations entre contextes : qui dépend de qui, et comment les modèles se traduisent |

Idéalement, un sous-domaine correspond à un contexte, mais ce n'est pas obligatoire.

Les relations classiques d'une carte des contextes :

| Relation | Sens |
| --- | --- |
| Noyau partagé (*shared kernel*) | deux contextes partagent un petit modèle commun, modifié d'un commun accord |
| Client-fournisseur (*customer-supplier*) | l'aval exprime ses besoins, l'amont s'engage à les servir |
| Conformiste (*conformist*) | l'aval adopte le modèle de l'amont tel quel, sans négocier |
| Langage publié (*published language*) | un format d'échange documenté et stable, souvent des événements |
| Couche anticorruption (*anticorruption layer*, ACL) | l'aval traduit le modèle de l'amont pour ne pas être pollué par lui |

## Le problème qu'il résout

Un seul grand modèle pour tout le métier finit en « grosse boule de boue » : un même mot recouvre plusieurs sens, chaque changement casse ailleurs, personne ne sait qui possède quelle donnée.

Dans un assistant conversationnel, le problème a une forme particulière : **les mots fuient dans les prompts**. Si « consultation » désigne tantôt le rendez-vous de l'agenda, tantôt la pré-consultation, tantôt l'acte médical, le modèle reçoit des instructions ambiguës, et l'ambiguïté devient un comportement.

Le découpage stratégique répond : un concept, un nom, un propriétaire, une frontière.

## Application à l'assistant de pré-consultation

Produit fictif, conçu pour illustrer des patterns d'architecture. Ce n'est ni un dispositif médical ni un avis médical.

### Sous-domaines

| Sous-domaine | Type | Pourquoi |
| --- | --- | --- |
| Recueil de pré-consultation | cœur | ce qui fait la valeur : obtenir, en cinq étapes, des informations fiables et citées |
| Triage | cœur (contrainte) | ne différencie pas commercialement, mais une erreur y est grave ; reçoit l'investissement d'un cœur |
| Synthèse pour le médecin | support | nécessaire, propre au métier, peu différenciant |
| Agenda | générique, existant | rendez-vous, créneaux ; hors périmètre |
| Identité patient | générique, existant | authentification, identifiant du patient |
| Accès aux modèles | générique | appeler un modèle, tracer, router ; outillé (LiteLLM) |

Deux choix méritent attention. **Le Triage est « cœur (contrainte) »** : on lui donne les meilleurs développeurs et les tests les plus durs, même s'il ne fait rien vendre. **L'accès aux modèles est générique** : le modèle n'est pas le cœur du produit, c'est une ressource. Cela justifie une model gateway outillée plutôt qu'un développement maison.

### Contextes bornés

| Contexte | Agrégats et valeurs | Publie |
| --- | --- | --- |
| Noyau partagé « étape / slot / preuve » | spécifications d'étape, `Slot`, `Preuve`, `validate_slots` | — |
| Parcours | `PreConsultation` | `pre_consultation.started`, `step.completed`, `pre_consultation.completed`, `pre_consultation.expired` |
| Triage | verdicts des guards, signalement | `red_flag.detected` |
| Synthèse | synthèse et sa relecture | `summary.reviewed` |
| Agenda (existant) | rendez-vous | — (consommé par traduction) |
| Identité patient (existant) | patient authentifié | — (consommé par traduction) |

**Le noyau partagé** est le choix le plus intéressant. Le Parcours a besoin de la mécanique « une étape est terminée quand ses slots obligatoires ont une preuve valide ». La Synthèse a besoin de relire ces mêmes slots et leurs preuves pour que le médecin puisse remonter à la phrase du patient. On partage la **mécanique** (spécification, slot, preuve, règle de validation), pas l'agrégat. La Synthèse ne manipule jamais une `PreConsultation`.

### Carte des contextes

| Amont | Aval | Relation | Ce qui passe |
| --- | --- | --- | --- |
| Noyau partagé | Parcours, Synthèse | noyau partagé | slots, preuves, règle de validation |
| Triage | Parcours | conformiste | un tour ne progresse pas tant qu'un red flag est ouvert |
| Parcours | Synthèse | langage publié (événements) | `pre_consultation.completed` → rédiger la synthèse |
| Parcours, Triage | Cabinet (notifications) | langage publié | `red_flag.detected` → notifier le cabinet |
| Agenda | Parcours | couche anticorruption | le rendez-vous existant devient un `rendez_vous_id` et une date |
| Identité patient | Parcours | conformiste, derrière un port | l'identifiant du patient, tel quel |

Lecture :

- **Le Triage impose, le Parcours se plie.** Aucun développeur du Parcours ne peut affaiblir le triage « pour ce cas-là ». C'est la traduction stratégique d'une décision de sécurité : triage à chaque tour, échec fermé. Voir [Guardrails et escalade](../securite-identite/guardrails-et-escalade.md).
- **Le Parcours ne connaît pas ses abonnés.** Il publie `pre_consultation.completed` ; la Synthèse en tire la rédaction. Ajouter une réaction (un export vers le dossier médical, plus tard) ne touche pas au Parcours.
- **Les événements ne portent que des identifiants.** Le langage publié est stable et pauvre : un `pre_consultation_id`, une étape, une date. Jamais le texte du patient. L'abonné relit ce dont il a besoin avec ses propres droits.
- **L'Agenda passe par une couche anticorruption.** Le système existant parle de « créneaux », d'« actes », de « motifs de rendez-vous » codés. Le Parcours ne veut aucun de ces mots : un adaptateur traduit le rendez-vous en ce dont le Parcours a besoin.

### Langage ubiquitaire

Un tableau à quatre colonnes tient le glossaire : terme, nom dans le code, mots à ne pas utiliser, sens.

| Terme | Code | À éviter | Sens |
| --- | --- | --- | --- |
| Pré-consultation | `PreConsultation` | consultation, session, ticket | l'échange avec l'assistant avant un rendez-vous donné |
| Étape | `Etape` | question, écran, phase | une partie du parcours, avec ses slots obligatoires |
| Slot | `Slot` | champ, réponse | une information attendue par le médecin, avec sa preuve |
| Preuve | `Preuve` | source, justification | la citation exacte des mots du patient |
| Red flag | `red_flag` | alerte, urgence | un signe qui impose d'interrompre le parcours et d'orienter vers les secours |
| Synthèse | `Synthese` | résumé, compte rendu | le document que le médecin relit avant la consultation |
| Valider (une étape) | `validate_slots` | confirmer | décision du code : tous les slots obligatoires ont une preuve valide |
| Confirmer | `confirmation` | valider | l'accord du patient sur le récapitulatif |

Les deux dernières lignes montrent l'intérêt du tableau. « Valider » et « confirmer » se confondent dans la langue courante. Dans le modèle, l'un est une décision du code, l'autre un acte du patient. Le prompt de l'étape Récapitulatif doit employer « confirmer », jamais « valider », sinon le modèle finit par annoncer « votre étape est validée » alors qu'il n'en a pas le pouvoir.

Le langage ne vaut que s'il est dans le code et les prompts. La règle « un concept, un nom » se vérifie en revue de code, et le [registre de prompts](../fondamentaux/prompt-registry.md) est relu avec le glossaire ouvert.

## Compromis et alternatives

| Choix | Avantage | Coût |
| --- | --- | --- |
| Noyau partagé étape / slot / preuve | une seule règle de validation, une seule normalisation des preuves | tout changement du noyau touche Parcours et Synthèse : il se négocie |
| Triage conformiste | aucune équipe ne peut affaiblir le triage dans son contexte | les autres contextes subissent ses contraintes (gel du parcours) |
| Événements comme langage publié | le Parcours ignore ses abonnés | cohérence à terme, chaînes d'événements à tracer |
| Contextes dans un seul paquet Python | une équipe, un dépôt : simple | les frontières ne tiennent que par discipline et par des tests d'import |

Alternatives écartées :

- **Un contexte unique « Assistant »** : rapide au début, puis les mots se mélangent et le triage devient un `if` parmi d'autres.
- **Un microservice par contexte** : aucune raison à ce stade (une équipe, un volume modeste). Le découpage en paquets laisse la porte ouverte.
- **Partager l'agrégat plutôt que la mécanique** : une Synthèse qui manipulerait la `PreConsultation` hériterait de règles (expiration, red flag) qui ne la concernent pas.

## Pièges

- **Confondre sous-domaine et contexte.** Le sous-domaine « Recueil » donne un contexte (Parcours) et une partie du noyau partagé.
- **Un noyau partagé qui grossit.** Il doit rester petit. Le jour où il porte des règles propres au Parcours (expiration, red flag), il faut les rendre au Parcours.
- **Un contexte sans code.** Prévoir un contexte Triage dans le dossier et laisser son état dans les variables du graphe, c'est une frontière qui n'existe que sur le papier. Une règle métier qui vit dans un adaptateur est le signe qu'un agrégat manque.
- **Des noms d'événements qui divergent.** `red_flag.detected` dans le code, `red_flag.raised` dans le dossier, `alerte_urgence` dans le schéma : le langage publié doit être un seul langage.
- **Le glossaire limité au glossaire.** S'il n'est pas dans le code et les prompts, il ne sert à rien.
- **Oublier la couche anticorruption.** Importer tels quels les codes de motifs de l'Agenda dans le modèle du Parcours, c'est adopter son vocabulaire et ses défauts.

## Pour aller plus loin

- Eric Evans, *Domain-Driven Design: Tackling Complexity in the Heart of Software* (Addison-Wesley, 2003), partie IV « Strategic Design ».
- Vaughn Vernon, *Implementing Domain-Driven Design* (Addison-Wesley, 2013), chapitres 2 et 3 ; et *Domain-Driven Design Distilled* (2016).
- Vlad Khononov, *Learning Domain-Driven Design* (O'Reilly, 2021), pour les types de sous-domaines.
- Alberto Brandolini, *Introducing EventStorming* (Leanpub), pour trouver les frontières en atelier.

## Voir aussi

- [DDD tactique](./ddd-tactique.md)
- [Event storming](./event-storming.md)
- [Outbox et idempotence](./outbox-idempotence.md)
- [Guardrails et escalade](../securite-identite/guardrails-et-escalade.md)
- [Cas d'usage : découverte](../cas-usage-pre-consultation/decouverte.md)
