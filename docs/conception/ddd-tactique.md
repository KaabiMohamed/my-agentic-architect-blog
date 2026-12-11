---
title: DDD tactique
sidebar_label: DDD tactique
sidebar_position: 5
description: "Entités, objets-valeur, agrégats, invariants, événements de domaine : où vivent les règles métier et qui les garantit. Application à l'agrégat PreConsultation de l'assistant de pré-consultation."
---

# DDD tactique

Le DDD tactique fournit les briques qui disent où vivent les règles métier et qui les garantit : entités, objets-valeur, agrégats, invariants, événements de domaine, dépôts.

:::tip En bref
- Un agrégat garantit ses invariants ; une transaction modifie un seul agrégat.
- Les objets-valeur sont immuables et se valident à la construction (`Intensite` entre 0 et 10).
- Le modèle de langage propose, l'agrégat dispose : toute sortie du modèle entre dans le domaine comme une proposition.
- Un slot refusé n'est pas une erreur, c'est un motif rendu au tour suivant ; une commande impossible, si.
- L'agrégat enregistre ses événements avec une clé déterministe ; le dépôt les écrit dans l'outbox, sous contrôle de version.
:::

## Le concept

Les briques viennent d'Eric Evans (2003) ; Vaughn Vernon en a précisé les règles d'agrégat.

| Brique | Sens | Test rapide |
| --- | --- | --- |
| Entité | un objet qui a une identité stable ; ses attributs changent | deux entités aux mêmes attributs restent distinctes |
| Objet-valeur | un objet caractérisé par ses attributs, immuable, remplaçable | deux valeurs égales sont interchangeables |
| Agrégat | un groupe d'entités et de valeurs modifié comme un tout, par une racine | une transaction modifie un seul agrégat |
| Invariant | une règle métier toujours vraie, que l'agrégat garantit | une commande qui la violerait est refusée |
| Commande | une intention adressée à un agrégat | `appliquer_tour`, `signaler_red_flag` |
| Événement de domaine | un fait passé, enregistré par l'agrégat | `step.completed` |
| Dépôt (*repository*) | ce qui charge et enregistre un agrégat entier | le dépôt des pré-consultations, qui écrit aussi l'outbox |
| Service de domaine | une règle qui n'appartient à aucun agrégat | la validation des slots proposés |

Les quatre règles de conception d'agrégat de Vernon :

1. Protéger les **vrais invariants** à l'intérieur de la frontière de cohérence.
2. Concevoir de **petits** agrégats.
3. Référencer les autres agrégats **par identifiant**.
4. Utiliser la **cohérence à terme** hors de la frontière, par événements.

## Le problème qu'il résout

Sans ces briques, les règles métier se dispersent : un `if` dans un contrôleur, un autre dans un prompt, un troisième dans une requête SQL. On ne sait plus où une règle est garantie, ni si elle l'est partout.

Dans un assistant conversationnel, la dispersion prend une forme dangereuse : **la règle finit dans le prompt**. « Ne passe à l'étape suivante que quand tu as la localisation, l'intensité et l'évolution » est une instruction, pas une garantie. Le modèle annoncera un jour « parfait, passons à vos traitements » sans avoir l'intensité. Le DDD tactique donne un propriétaire à la règle : l'agrégat.

Principe directeur, détaillé dans [Le LLM propose, le code décide](../fondamentaux/llm-propose-code-decide.md) : toute sortie du modèle entre dans le domaine comme une **proposition**, que l'agrégat accepte ou refuse selon ses invariants.

## Application à l'assistant de pré-consultation

Produit fictif, conçu pour illustrer des patterns d'architecture. Ce n'est ni un dispositif médical ni un avis médical.

Le domaine est **pur** : aucune base, aucun réseau, aucun modèle de langage. Il ne dépend ni du framework d'orchestration, ni de la model gateway, ni du pilote de base. Une règle de dépendance vérifiée en intégration continue le garantit (voir [Architecture hexagonale](./architecture-hexagonale.md)).

### Les objets-valeur

Un objet-valeur porte une règle de validité, vérifiée à sa construction : une valeur invalide n'existe pas.

| Objet-valeur | Règle de validité | Pourquoi immuable |
| --- | --- | --- |
| `Etape` | une valeur d'une liste fermée et ordonnée : motif, symptômes, traitements et allergies, antécédents, récapitulatif | l'ordre du parcours est une règle du domaine ; il ne se modifie pas en cours de route |
| `Preuve` | cite au moins un mot du patient | une preuve corrigée est une autre preuve ; la remplacer laisse la trace du changement |
| `Intensite` | un entier de 0 à 10 ; « 12 » est rejeté à la construction | une valeur partagée entre slots ne doit pas changer sous un autre lecteur |
| `Slot` | un nom, une valeur et sa preuve, toujours ensemble | corriger un slot, c'est le remplacer : jamais de valeur sans sa citation |

Les slots obligatoires de chaque étape sont une donnée du domaine, pas une consigne du prompt :

| Étape | Slots obligatoires |
| --- | --- |
| motif | motif, depuis quand |
| symptômes | localisation, intensité, évolution |
| traitements et allergies | traitements, allergies (une liste vide est une réponse) |
| antécédents | antécédents |
| récapitulatif | confirmation du patient |

### Le service de domaine : la validation des slots

La règle de preuve n'appartient pas à un agrégat particulier : c'est le noyau partagé (voir [DDD stratégique](./ddd-strategique.md)). Elle prend la forme d'une fonction pure : l'étape courante, les slots proposés et les messages du patient en entrée ; les slots acceptés et les refus motivés en sortie.

[![Flux de validation : chaque slot proposé passe deux contrôles. S'il n'est pas attendu à l'étape courante, refus motivé « slot inconnu pour l'étape ». Si sa citation est absente des messages du patient, après normalisation de la casse, de la ponctuation et des nombres en lettres, refus motivé « citation absente ». Sinon il est accepté. Les refus sont rendus au rédacteur du tour suivant, qui relance le patient.](/img/schemas/conception-ddd-validation-slots.drawio.svg)](pathname:///img/schemas/conception-ddd-validation-slots.drawio.svg)

*La fonction trie les propositions ; elle ne lève pas d'exception et ne touche à rien.*

La comparaison se fait sur des textes normalisés, et sur des mots entiers : une citation « 1 » ne doit pas être trouvée dans « 10 ». « Sept sur dix » et « 7/10 » ne donnent pourtant pas le même texte normalisé. C'est le genre de détail qu'un exemple d'[example mapping](./example-mapping-bdd.md) fait apparaître, et qu'un test fige. Le détail de la règle est dans [Slots avec preuves](../fondamentaux/slots-avec-preuves.md).

### L'agrégat `PreConsultation`

L'agrégat est la racine de cohérence du parcours. Il porte l'étape courante, les slots acceptés par étape, un statut, un compteur de red flags, la date de dernière activité et un numéro de version. Il ne connaît le rendez-vous que par son identifiant.

[![Diagramme d'états de l'agrégat PreConsultation. demarrer crée une pré-consultation en_cours et émet pre_consultation.started. En en_cours, appliquer_tour accepte des slots et rend des refus motivés ; une étape complète émet step.completed et passe à l'étape suivante. signaler_red_flag mène à suspendue_red_flag et émet red_flag.detected ; lever_red_flag, réservé à un humain du cabinet, ramène à en_cours. Le récapitulatif confirmé mène à terminee et émet step.completed puis pre_consultation.completed. expirer, après 7 jours sans activité, mène d'en_cours ou de suspendue_red_flag à expiree et émet pre_consultation.expired. Une commande hors de propos est refusée ; expirer sur un état final est sans effet.](/img/schemas/conception-ddd-etats-agregat.drawio.svg)](pathname:///img/schemas/conception-ddd-etats-agregat.drawio.svg)

*Quatre états, cinq commandes. L'agrégat garde l'entrée de chaque commande et enregistre ses événements sans les publier.*

Trois règles de comportement se lisent sur le diagramme.

- **L'agrégat garde l'entrée de chaque commande.** Avant toute progression, il vérifie qu'il est actif : ni terminé, ni expiré, ni suspendu par un red flag. Une commande qui ne passe pas cette garde est refusée, quoi que le modèle ait écrit dans sa réponse.
- **L'étape se clôt par la règle, pas par le texte.** `appliquer_tour` enregistre les slots acceptés, puis clôt l'étape si tous ses slots obligatoires sont présents. La réponse du modèle (« parfait, passons à vos traitements ») n'y est pour rien.
- **L'agrégat enregistre ses événements, il ne les publie pas.** Chaque événement reçoit une clé déterministe : `0` pour un événement unique, le nom de l'étape pour `step.completed`, le rang du red flag pour `red_flag.detected`. L'agrégat ne reçoit jamais l'heure d'une horloge cachée : chaque commande reçoit l'instant courant en paramètre.

Les invariants et ce qui les garantit :

| Invariant | Garant | Type de garantie |
| --- | --- | --- |
| Une étape n'est validée que si ses slots obligatoires ont une preuve valide | la commande `appliquer_tour`, via le service de validation | règle de domaine, testée sans infrastructure |
| Aucune progression tant que `suspendue_red_flag` | la garde d'entrée de l'agrégat ; le routage du graphe en plus | défense en profondeur : deux endroits |
| Pas de reprise après expiration (7 jours) | la garde d'entrée de l'agrégat, et la commande `expirer` | règle de domaine, horloge passée en paramètre |
| Une pré-consultation terminée est immuable | la garde d'entrée de l'agrégat | règle de domaine |
| Deux tours concurrents ne s'écrasent pas | le dépôt, par le numéro de version | contrôle à l'écriture (concurrence optimiste) |
| Les événements ne portent que des identifiants | l'agrégat n'accepte que des identifiants nommés ; la revue de code fait le reste | convention, tenue par la revue |

Deux distinctions à retenir.

- **Refus contre erreur.** Un slot refusé n'est pas une erreur : c'est un refus motivé, rendu avec le résultat du tour, que le nœud de rédaction utilise pour relancer le patient. Une commande impossible (un message après expiration) est une erreur, que l'application traite comme telle. Une proposition du modèle a le droit d'être mauvaise ; une commande de l'application, non.
- **Enregistrer contre publier.** L'agrégat accumule ses événements ; il ne les publie pas. Le dépôt les récupère et les écrit dans l'outbox dans la même transaction que l'état. La clé rend l'identifiant d'événement déterministe : une étape rejouée réécrit le même événement, que l'outbox ignore. Voir [Outbox et idempotence](./outbox-idempotence.md).

`expirer` est **idempotent** : un job planifié qui tourne deux fois n'écrit rien la seconde fois. L'idempotence est une propriété du domaine, pas seulement de l'infrastructure.

### Concurrence optimiste

Le patient peut envoyer deux messages presque en même temps, depuis deux onglets ou après une coupure réseau. Deux tours chargent alors la même version de l'agrégat.

| Étant donné | Quand | Alors |
| --- | --- | --- |
| deux tours chargent l'agrégat en version 4 | le dépôt sauvegarde le premier | l'écriture passe : l'agrégat passe en version 5, ses événements sont dans l'outbox |
| le second tour a calculé sur la version 4 | le dépôt tente de le sauvegarder | le dépôt détecte le conflit : rien n'est écrit, ni état ni événement |
| le second tour est en conflit | l'application le rejoue | il recharge la version 5 et réapplique le message ; un slot déjà accepté n'est pas dupliqué, une étape déjà close ne réémet rien |

Le verrou pessimiste (verrouiller la ligne pendant tout le tour) bloquerait la base pendant l'appel au modèle, qui dure plusieurs secondes. La concurrence optimiste ne coûte qu'un rejeu, rare. Le rejeu est sûr parce que les commandes sont idempotentes et que les identifiants d'événements sont déterministes.

## Compromis et alternatives

| Choix | Avantage | Coût |
| --- | --- | --- |
| Les slots dans l'agrégat | une transaction pour toute la pré-consultation ; invariants tenus localement | l'agrégat grossit avec le nombre d'étapes |
| Encapsulation par convention | modèle simple, lisible | l'encapsulation n'est pas garantie par le langage : rien n'empêche un appelant de modifier un champ sans passer par une commande ; c'est la revue de code qui la tient |
| Événements enregistrés par l'agrégat | l'agrégat reste pur ; l'outbox est remplie au bon moment | un agrégat modifié mais jamais sauvegardé perd ses événements avec son changement, ce qui est voulu |
| Concurrence optimiste (numéro de version) | aucun verrou pendant l'appel au modèle | un tour en conflit est rejoué ; les commandes doivent tolérer ce rejeu |
| Le red flag comme statut de l'agrégat | la règle « aucune progression » est tenue par l'agrégat lui-même | le suivi détaillé d'un signalement (qui l'a levé, quand) demandera peut-être son propre agrégat |

Alternatives :

- **Modèle anémique** : des structures de données et des services qui portent toutes les règles. C'est ce qui disperse les règles.
- **Event sourcing** : l'agrégat se reconstruit à partir de ses événements. Plus de traçabilité, plus de complexité ; le checkpointer LangGraph donne déjà un historique des états du graphe.
- **Un agrégat par étape** : chaque étape serait sa propre transaction, mais « la pré-consultation n'est terminée que quand toutes ses étapes le sont » demanderait une coordination entre agrégats.

## Pièges

- **Un invariant tenu par le routage seulement.** Si seul le graphe empêche de progresser pendant un red flag (parce qu'il route vers `escalate`), un autre point d'entrée qui oublie ce routage viole l'invariant. La garde d'entrée de l'agrégat le tient aussi : défense en profondeur.
- **Mettre le modèle dans l'agrégat.** Le domaine reçoit des slots proposés, jamais un client de modèle. C'est ce qui rend les [tests d'acceptance](./tests-acceptance.md) rapides et sans réseau.
- **Des événements trop riches.** Mettre le motif du patient dans l'événement est tentant pour la synthèse. C'est contraire à la règle « identifiants seulement » dès qu'un transport ou une rétention entre en jeu.
- **Une règle métier dans un adaptateur.** Si le calcul du délai de reprise vit dans le dépôt Postgres, l'agrégat ne le connaît pas et les tests en mémoire ne le voient pas.
- **Agréger par référence d'objet.** `PreConsultation` garde `rendez_vous_id`, pas un objet rendez-vous de l'Agenda (règle 3 de Vernon).
- **Une horloge cachée.** Toutes les commandes reçoivent l'instant courant. Un domaine qui lit lui-même l'heure système rend l'expiration intestable.
- **Un conflit de version traité comme une panne.** Un tour en conflit n'est pas une erreur à afficher au patient : il se rejoue sur la version à jour.

## Pour aller plus loin

- Eric Evans, *Domain-Driven Design* (2003), partie II « The Building Blocks of a Model-Driven Design ».
- Vaughn Vernon, « Effective Aggregate Design » (essai en trois parties, 2011), et *Implementing Domain-Driven Design* (2013).
- Martin Fowler, articles « ValueObject », « AnemicDomainModel » et « DomainEvent » (martinfowler.com).
- Harry Percival, Bob Gregory, *Architecture Patterns with Python* (O'Reilly, 2020) : agrégats, dépôts et événements.

## Voir aussi

- [DDD stratégique](./ddd-strategique.md)
- [Architecture hexagonale](./architecture-hexagonale.md)
- [Outbox et idempotence](./outbox-idempotence.md)
- [Le LLM propose, le code décide](../fondamentaux/llm-propose-code-decide.md)
- [Slots avec preuves](../fondamentaux/slots-avec-preuves.md)
