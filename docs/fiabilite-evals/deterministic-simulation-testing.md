---
title: Deterministic simulation testing (DST)
sidebar_label: Deterministic simulation testing
sidebar_position: 1
description: Faire tourner un agent dans un monde simulé piloté par une seed pour rejouer chaque échec à l'identique et vérifier des invariants métier.
---

# Deterministic simulation testing (DST)

Le *deterministic simulation testing* (DST) exécute tout le système dans un monde simulé où rien n'avance seul : le test décide quand chaque composant progresse, et chaque exécution est reproductible à partir d'une seed.

:::tip En bref
- Le temps, le réseau, le disque et le hasard sont simulés ; une seed détermine les pannes et le résultat.
- Un agent est un système distribué non déterministe : modèle distant, outils distants, contraintes de temps.
- Quatre interfaces (`LlmClient`, `ToolGateway`, `Clock`, `Random`) rendent l'agent rejouable : une version réelle en production, une version simulée en test.
- On vérifie des invariants métier quelle que soit la seed, pas le texte des réponses.
- La simulation teste l'orchestration, pas la qualité du raisonnement du modèle : celle-ci relève des evals.
:::

Principe directeur : un agent qui réserve, paie ou modifie un dossier client n'est pas prêt pour la production sur des transactions réelles tant que ses échecs restent impossibles à rejouer. Sans reproduction, il n'y a ni diagnostic ni correction fiable.

Cette fiche relève des evals et de l'observabilité (sujets 14 et 15 de la [carte des sujets](../parcours/carte-des-sujets.md)).

## Fonctionnement

L'approche vient des bases de données distribuées. Unmesh Joshi (Thoughtworks) décrit un cluster entier exécuté sur un seul thread, face à une horloge, un réseau et un disque simulés. C'est le test qui décide quand chaque composant progresse.

### Les quatre mécanismes

| Mécanisme | Comportement en simulation |
| --- | --- |
| Temps | Le temps est un compteur. Les timeouts se mesurent en *ticks*, pas en secondes réelles. |
| Réseau | Chaque message a un tick de livraison ; le test peut le retarder, le perdre ou couper un lien. |
| Disque | Une écriture n'est durable qu'après `sync()`, et un crash ramène le fichier à son dernier état durable. |
| Seed | Les pannes sont tirées par un générateur initialisé par un nombre. La même seed produit les mêmes pannes et le même résultat. |

Comme rien n'attend le temps réel, des heures de fonctionnement se jouent en quelques secondes.

Lignée : FoundationDB a ouvert la voie, TigerBeetle l'a reprise, et Antithesis la propose sous forme d'hyperviseur commercial pour les systèmes qu'on ne peut pas réécrire.

Condition de conception : selon Joshi, cette approche ne s'ajoute pas après coup. Le cœur du code doit être conçu dès le départ derrière des interfaces `Clock`, `Network` et `FileIO`, avec une version réelle et une version simulée.

## Pourquoi un agent est un système distribué non déterministe

Un agent est d'abord un système distribué : une boucle d'orchestration qui appelle un modèle distant, puis des outils distants, sous des contraintes de temps. Le bug typique des systèmes distribués (un message arrivé une milliseconde trop tard, un thread passé avant un autre, une pause du garbage collector) disparaît quand on relance le scénario. Les agents aggravent ce problème en ajoutant un composant central qui ne répond jamais deux fois de la même manière : le modèle de langage.

Sources d'imprévisibilité :

- **Le modèle.** Il produit une réponse différente à chaque appel, même avec le même prompt.
- **Les outils.** Recherche de vols, tarification, création de dossier, paiement : ils peuvent être lents, en panne ou renvoyer des données déjà périmées.
- **Le temps.** Un tarif expire ; un timeout déclenche un retry pendant que l'appel initial finit par aboutir.
- **L'ordre.** Il varie quand l'agent lance plusieurs tool calls en parallèle.

Ce sont les *gray failures* que décrit Joshi : latences, réponses partielles, liens asymétriques. Elles ne font pas tomber le système. Elles le font se tromper en silence, par exemple en confirmant une réservation sur un prix qui n'existe plus.

## Transposition à l'agent : quatre interfaces et un simulation harness

Chaque source d'imprévisibilité de l'agent devient une interface, avec une implémentation réelle et une implémentation simulée. Le cœur d'orchestration ne parle jamais directement au monde extérieur.

[![Diagramme de composants du container Agent. Composants : l'Orchestration core, sur un seul thread, sans appel direct au monde extérieur ; quatre interfaces, LlmClient (vrai modèle en production, replayer en test), ToolGateway (vraies API en production, fault injection en test), Clock (horloge réelle en production, ticks en test) et Random (aléa réel en production, seed fixe en test). Hors du container, le Simulation harness : une seed égale un scénario rejouable, avec un log par tick et la vérification des invariants. Relations : l'Orchestration core appelle chacune des quatre interfaces ; le Simulation harness pilote chacune en test.](/img/schemas/simulation-banc.drawio.svg)](pathname:///img/schemas/simulation-banc.drawio.svg)

*Diagramme de composants C4 : en production, le cœur reçoit les vraies implémentations ; en test, le simulation harness lui branche les versions contrôlées.*

| Interface | En production | En test |
| --- | --- | --- |
| `LlmClient` | Vrai modèle | Un *replayer* sert des réponses enregistrées lors d'exécutions réelles, ou un faux modèle scripté force un cas limite. Le modèle devient un fournisseur de données comme un autre. |
| `ToolGateway` | Vraies API | Outils simulés avec fault injection tirée depuis la seed : timeout, erreur serveur, réponse partielle, tarif qui change entre deux appels. |
| `Clock` | Horloge réelle | Temps simulé en ticks : « l'offre expire pendant que l'agent réfléchit » se teste en quelques millisecondes. |
| `Random` | Aléa réel | Seed fixe : tout tirage, y compris l'ordre des appels parallèles, part de la même seed. |

Exécution :

1. Lancer des milliers de seeds ; chacune produit une combinaison différente de pannes.
2. Si une seed échoue, la relancer : le déroulé est exactement le même, étape par étape.
3. Exploiter la trace horodatée par tick (prompt, réponse, tool call, panne injectée) pour le diagnostic, l'audit et, comme le suggère Joshi, l'analyse de l'échec par un LLM.

## Invariants à vérifier

On ne teste pas un agent en comparant son texte mot à mot : la formulation change d'une version du modèle à l'autre. On vérifie des règles qui doivent tenir quelle que soit la seed, comme Joshi vérifie la *linearizability* d'un historique client.

| Invariant | Ce qu'il empêche |
| --- | --- |
| Une demande produit au plus une réservation | Le double dossier après un retry sur timeout |
| Pas de confirmation sans paiement validé | Le billet émis sur un paiement en échec |
| Le prix confirmé est le prix encore valide | La vente sur un tarif expiré pendant la réflexion de l'agent |
| Aucune action sensible sans accord de l'utilisateur | L'annulation ou le changement fait à l'insu du client |
| L'agent termine toujours | La boucle infinie : il réussit, échoue proprement ou passe la main à un humain |

### Liveness

Le dernier invariant correspond à la vérification de *liveness* de l'article de Joshi : après avoir rétabli le réseau, le système doit converger en un nombre borné de ticks.

## Pièges et points d'attention

### Sources de non-déterminisme cachées

Les pièges que liste Joshi valent aussi pour un orchestrateur d'agent. Chacun fait diverger deux replays de la même seed :

- l'horloge système lue en direct, au lieu de l'horloge injectée ;
- un aléa sans seed ;
- un ordre d'itération non garanti (une collection sans ordre défini, parcourue comme si elle en avait un) ;
- un thread lancé hors du contrôle du harness, par exemple dans un handler.

Plutôt que de compter sur la vigilance de chacun, des règles d'architecture automatisées les interdisent dans le cœur.

### Ce que la simulation ne teste pas

La simulation rend le test déterministe, pas le modèle. Rejouer une réponse enregistrée prouve que l'orchestration la traite correctement, pas que le modèle aurait choisi le bon vol.

| Discipline | Ce qu'elle mesure | Déclencheur |
| --- | --- | --- |
| Simulation (DST) | Robustesse de l'orchestration face aux pannes | Un changement d'orchestration passe par des milliers de seeds. |
| Evals | Qualité des décisions du modèle, sur des jeux de cas notés exécutés contre le vrai modèle | Un changement de modèle passe par les evals. |

Les deux approches se complètent.

### Limites transposées de l'article

- **Le coût initial.** Un agent déjà construit autour d'appels HTTP directs et de threads devra être restructuré.
- **La fidélité de la simulation.** Un faux outil ne reproduit que les pannes qu'on a imaginées. Les logs de production doivent nourrir le catalogue de pannes simulées.
- **Le non-déterminisme caché.** Une seule dépendance qui lit l'horloge système suffit à casser le replay, d'où l'intérêt des règles d'architecture automatisées.

## Exemple : la seed 4217

Scénario illustratif :

1. L'utilisateur demande un Paris–Tunis pour vendredi.
2. L'outil de tarification répond.
3. La création de dossier tombe en timeout et l'agent retente.
4. Sans idempotence, deux dossiers existent.

En production, ce bug n'apparaît qu'une fois de temps en temps. En simulation, il apparaît à chaque exécution de la seed 4217, jusqu'à sa correction. C'est la différence entre espérer et savoir.

## Application : assistant de voyage

Sur le [cas d'usage voyage](../cas-usage-voyage/index.md), la fiabilité se conçoit dès le départ, comme dans les systèmes distribués critiques. La leçon de FoundationDB et de TigerBeetle s'applique telle quelle : rendre remplaçable tout ce qui est imprévisible, pour que chaque échec puisse être rejoué.

Séparation retenue :

- un cœur d'orchestration déterministe, testé en simulation avec de la fault injection et des invariants métier (au plus une réservation par demande, pas de confirmation sans paiement validé, prix encore valide, accord de l'utilisateur pour toute action sensible, terminaison garantie) ;
- un modèle évalué par des evals.

Résultat visé : un agent dont les échecs sont reproductibles, auditables et corrigeables, plutôt qu'un agent dont on espère qu'il se comportera bien.

## Voir aussi

- [Evals et LLM-as-judge](evals-llm-as-judge.md).
- [Observabilité des agents](observabilite-agents.md).
- [Agent loop et harness](../fondamentaux/agent-loop-et-harness.md)
- [Booking saga](../cas-usage-voyage/booking-saga.md)

## Sources

- [Deterministic Simulation Testing](https://martinfowler.com/articles/deterministic-simulation-testing.html), Unmesh Joshi (Thoughtworks), martinfowler.com, 17 novembre 2026.
