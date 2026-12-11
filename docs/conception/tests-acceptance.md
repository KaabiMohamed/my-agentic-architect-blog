---
title: Tests d'acceptance tracés
sidebar_label: Tests d'acceptance tracés
sidebar_position: 10
description: "Un test par exemple d'example mapping, nommé d'après lui, et un contrôle qui vérifie que chaque exemple a son test. Application à l'assistant de pré-consultation : niveaux de test, traçabilité, suites qui bloquent la fusion."
---

# Tests d'acceptance tracés

Un test d'acceptance vérifie un comportement attendu par le métier, dans ses termes. Tracé, il est relié par son nom à l'exemple qu'il prouve, et un test de traçabilité vérifie que chaque exemple a son test.

:::tip En bref
- Chaque exemple de l'example mapping devient un test, nommé `test_e<règle>_<n>_<ce_qui_est_vrai>`.
- Un test de traçabilité lit le tableau des exemples et échoue si un exemple n'a pas de test, ou un test pas d'exemple.
- Le domaine pur se teste directement ; ce qui traverse le graphe se teste avec des faux et une horloge fixe.
- Un test scripté vérifie le câblage et les règles du code ; seule une eval dit si le modèle respecte la règle.
- Un nom n'est pas une preuve : la traçabilité garantit qu'un test existe, pas qu'il vérifie bien l'exemple.
:::

## Le concept

Dans une démarche BDD ([Example mapping et BDD](./example-mapping-bdd.md)), chaque exemple devient un test d'acceptance : le test est l'exemple rendu exécutable. Gojko Adzic appelle le résultat une **documentation vivante** : une spécification qui échoue dès qu'elle n'est plus vraie.

La **traçabilité** est le lien vérifiable entre une exigence et sa preuve. Elle va dans les deux sens :

- de l'exemple au test : chaque exemple E*x*.*y* a au moins un test ;
- du test à l'exemple : le nom du test dit quel exemple il prouve.

## Le problème qu'il résout

Une spécification par exemples se dégrade de trois façons.

| Dérive | Symptôme | Conséquence |
| --- | --- | --- |
| Exemple sans test | on ajoute E3.5 au tableau, personne ne l'implémente | la règle n'est garantie par rien |
| Test sans exemple | un test vérifie un détail que personne n'a demandé | on ne sait plus quel comportement il protège |
| Tableau et tests désynchronisés | on renumérote un exemple, le test garde l'ancien nom | la couverture affichée est fausse |

Une matrice de traçabilité tenue à la main (un tableur, une colonne « testé ») ment dès le premier oubli. La solution : **faire vérifier la traçabilité par un test**.

## Application à l'assistant de pré-consultation

Produit fictif, conçu pour illustrer des patterns d'architecture. Ce n'est ni un dispositif médical ni un avis médical.

### Les niveaux de test

| Niveau | Ce qu'il couvre | Vitesse et dépendances | Bloque la fusion ? |
| --- | --- | --- | --- |
| Unitaire | règle de dépendance, objets-valeur, normalisation des preuves | quelques secondes, sans réseau | oui |
| Acceptance du domaine | un test par exemple, sur l'agrégat ; le contrôle de traçabilité | quelques secondes, sans modèle ni base | oui |
| Acceptance de l'application | les exemples qui traversent le graphe, dans un monde de test : faux, dépôt en mémoire, horloge fixe | moins d'une minute | oui |
| Intégration | dépôt PostgreSQL, outbox, checkpointer, relais arrêté brutalement | quelques minutes, demande un PostgreSQL | oui |
| Evals | comportement des vrais modèles face à des patients simulés | longues, coûteuses, non déterministes | non : chaque nuit et avant une mise en production, avec un seuil |

Le budget de temps fait partie de la décision : tout ce qui bloque la fusion tient en moins de dix minutes, sinon l'équipe finit par le contourner. Ce qui dépend d'un vrai modèle ne bloque pas la fusion, parce qu'un échec peut venir du modèle plutôt que du code.

La règle d'architecture (le domaine ne dépend ni du framework d'orchestration, ni de la model gateway, ni du pilote de base) rend possibles des tests d'acceptance du domaine sans aucun faux. Voir [Architecture hexagonale](./architecture-hexagonale.md).

### Atteindre n'importe quelle étape

Chaque exemple commence au milieu du parcours. Un « étant donné » réutilisable rejoue un chemin heureux (un tour valide par étape, dans l'ordre) jusqu'à l'étape voulue, avec une horloge contrôlée : avancer l'horloge de huit jours teste la règle des 7 jours sans attendre.

### Un test par exemple

Chaque test porte l'identifiant de son exemple et ce qui est vrai, par exemple `test_e3_1_sept_sur_dix_donne_une_intensite_de_7`, et se lit comme la ligne du tableau. Les tests du domaine appellent l'agrégat directement :

| Exemple | Niveau testé | Ce que le test vérifie en plus |
| --- | --- | --- |
| E3.1 : « sept sur dix » donne une intensité de 7 | agrégat, à l'étape symptômes | le slot est accepté par l'agrégat, pas seulement reconnu par la normalisation |
| E3.2 : un chiffre jamais dit est refusé | agrégat, à l'étape symptômes | le refus est motivé (« citation absente ») et l'étape n'a pas bougé |
| E1.3 : après 8 jours, la reprise est refusée | agrégat, horloge avancée de 8 jours | c'est une erreur de commande, pas un refus de slot |

Les exemples qui traversent le graphe (triage, réponse de repli, réactions) passent par un **monde de test** : l'application câblée avec des faux, un dépôt en mémoire et une horloge fixe.

| Scénario | E5.1 : un red flag interrompt le parcours |
| --- | --- |
| Étant donné | une pré-consultation à l'étape symptômes, et un guard rapide scripté pour répondre `red_flag` |
| Quand | le patient écrit « J'ai une douleur dans la poitrine qui serre. » |
| Alors | la réponse est le message d'urgence constant |
| Et | la pré-consultation est en `suspendue_red_flag` |
| Et | l'outbox contient un seul événement, `red_flag.detected` |
| Et | l'extracteur de slots n'a jamais été appelé |

La dernière ligne compte : en cas de red flag, l'extracteur n'est **jamais** appelé. Le test vérifie le routage du graphe, pas seulement l'état final.

Il ne vérifie pas que le vrai guard reconnaît cette phrase : c'est le faux qui répond `red_flag`. Cette moitié-là relève des [evals avec personas simulés](../fiabilite-evals/evals-personas-simules.md). Produit fictif : les red flags des exemples ne constituent pas une liste médicale.

| Groupe de tests | Ce qu'il appelle | Pour quels exemples |
| --- | --- | --- |
| Règles du code | l'agrégat et le service de validation | R1 à R4 et R7 : preuves, complétion, reprise, listes vides, confirmation |
| Triage | le monde de test, avec guards factices | R5 |
| Réponses | le monde de test, avec guard de réponse factice | R6 : réponse de repli |
| Consignes du prompt | le prompt rendu, sans appel au modèle | consignes portées par le prompt |

Les tests de consignes vérifient qu'une consigne est **présente** dans le prompt (« si le patient ne connaît plus le nom du médicament, accepter sa description »), pas que le modèle la respecte. Leur description le dit.

### La traçabilité vérifiée par un test

[![Schéma de traçabilité. Un contrôle de traçabilité, dans la suite par défaut, lit les identifiants du tableau d'exemples (source unique en Markdown, possédée par le responsable produit) et les noms des tests d'acceptance (un test par exemple, nommé d'après lui). Il fait échouer la suite dans trois cas : un exemple sans test ni entrée en attente ; un test orphelin, nommé d'après un exemple qui n'existe plus ; une entrée de la liste d'attente dont l'échéance est dépassée ou dont l'exemple est déjà testé. Le lien entre les deux côtés est le même identifiant, E3.1 et e3_1.](/img/schemas/conception-tests-tracabilite.drawio.svg)](pathname:///img/schemas/conception-tests-tracabilite.drawio.svg)

*Un contrôle, trois motifs d'échec. Le tableau reste la seule source.*

Le contrôle lit le tableau tel qu'on l'édite : la spécification n'est pas recopiée. Il ne compte que les identifiants en première colonne du tableau : une mention « voir E3.2 » dans le texte ne crée pas d'exemple. Il vérifie aussi le nombre d'exemples attendu, ce qui attrape une ligne supprimée ou mal formée.

La liste d'attente est une soupape, pas une liste de souhaits : chaque exemple en attente porte une raison et une échéance, et la liste ne fait que diminuer.

Le **tableau d'exemples appartient au responsable produit** : c'est lui qui ajoute, renumérote ou retire un exemple, après l'atelier d'example mapping. L'équipe possède les tests. Le contrôle de traçabilité fait se rencontrer les deux : un exemple ajouté sans test casse la suite le jour même, et la discussion a lieu avant la fusion, pas en recette.

Les tests sans identifiant d'exemple existent aussi. Ils protègent une décision (`test_q2_une_description_de_medicament_est_acceptee`) ou un cas que l'atelier n'avait pas listé. Ils ne comptent pas dans la traçabilité, mais leur nom dit leur origine.

## Compromis et alternatives

| Choix | Ce qu'il apporte | Ce qu'il coûte |
| --- | --- | --- |
| Convention de nommage lue par un contrôle | zéro dépendance ; le Markdown reste la source | le lien est syntaxique : il prouve qu'un test existe, pas qu'il vérifie l'exemple |
| Nombre d'exemples attendu, écrit dans le contrôle | détecte une ligne perdue ou mal formée | chaque nouvel exemple demande de toucher ce contrôle |
| Lecture du tableau depuis les tests | une seule source de vérité | les tests dépendent de l'emplacement de la documentation |
| Tests d'acceptance surtout sur le domaine | rapides, déterministes, sans faux | les exemples du graphe passent par des faux qui peuvent diverger des vrais adaptateurs |
| Evals hors du chemin de fusion | la fusion reste rapide et déterministe | une régression du modèle n'est vue qu'à l'eval suivante |

Alternatives :

- **Gherkin** (Cucumber, pytest-bdd) : la traçabilité est native (le scénario *est* le test), au prix du *glue code* qui relie chaque phrase au code et d'un second format.
- **Étiquettes explicites** (un test marqué « E3.1 » plutôt que nommé) : plus robustes qu'un nom, mais il faut un collecteur de plus.
- **Matrice dans un tableur** : fausse dès le premier oubli.
- **Couverture de code** : elle dit quelles lignes sont exécutées, pas quels comportements sont garantis.

## Pièges

- **Un nom n'est pas une preuve.** Un test E3.1 qui teste seulement la normalisation de « sept sur dix » porte le bon nom, mais ne prouve pas qu'un slot d'intensité est accepté. La revue de code lit le corps.
- **La décision dans le test, pas dans le code.** Un test qui envoie deux refus avant d'accepter une liste vide laisse croire que « deux refus » est une règle du domaine, alors qu'elle est portée par le prompt.
- **Un « étant donné » trop puissant.** Il rejoue toujours le même chemin heureux. Un bug qui n'apparaît qu'avec d'autres réponses aux étapes précédentes échappe à tous les tests. Les evals et le [deterministic simulation testing](../fiabilite-evals/deterministic-simulation-testing.md) couvrent d'autres chemins.
- **Un « étant donné » fragile.** Un changement de la règle de preuve casse le chemin heureux, donc presque tous les tests à la fois. Signal utile, mais bruyant.
- **Sortir le test de traçabilité de la suite par défaut.** Il perd son rôle.
- **Faire grossir la liste d'attente.** C'est une soupape, pas une liste de souhaits. Une entrée sans échéance n'en sort jamais.

## Pour aller plus loin

- Gojko Adzic, *Specification by Example* (Manning, 2011) : documentation vivante et traçabilité par les exemples.
- Dan North, « Introducing BDD » (2006) : nommer les tests par le comportement.
- Matt Wynne, Aslak Hellesøy, *The Cucumber Book* (Pragmatic Bookshelf) : la version Gherkin de la même idée.
- Harry Percival, Bob Gregory, *Architecture Patterns with Python* (O'Reilly, 2020) : tests à haut et bas régime.

## Voir aussi

- [Example mapping et BDD](./example-mapping-bdd.md)
- [Architecture hexagonale](./architecture-hexagonale.md)
- [Outbox et idempotence](./outbox-idempotence.md)
- [Guardrails et escalade](../securite-identite/guardrails-et-escalade.md)
- [Evals avec personas simulés](../fiabilite-evals/evals-personas-simules.md)
