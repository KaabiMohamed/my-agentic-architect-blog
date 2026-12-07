---
title: "arc42 en profondeur"
sidebar_label: arc42
sidebar_position: 3
description: "arc42 en profondeur : les douze sections, comment s'en servir sans se noyer, docs-as-code, et la place de TOGAF et C4."
---

# arc42 : un plan en douze tiroirs pour documenter une architecture

*7 décembre 2026 · article de fond, structure du dossier d'architecture EIMP de la [carte](../parcours/carte-des-sujets.md)*

arc42 est un **modèle de document d'architecture** en douze sections. Il a été créé par Gernot Starke et Peter Hruschka, publié en 2005, et il est open source. Il est très répandu dans les pays germanophones, et de plus en plus ailleurs.

arc42 répond à deux questions : **quoi** documenter sur une architecture, et **où** le ranger. Il ne dit rien sur la façon de concevoir. C'est un plan, pas une méthode.

:::tip En une phrase
arc42 est une **armoire à douze tiroirs** : chaque type d'information d'architecture a sa place. On ne remplit que les tiroirs utiles, et on sait toujours où chercher.
:::

---

## 1. Pourquoi un modèle de document ?

Un dossier d'architecture sans structure commune pose toujours les mêmes problèmes : chaque projet invente son plan, les lecteurs ne savent pas où trouver les décisions, et les informations importantes (exigences de qualité, risques) sont oubliées parce qu'aucune section ne les réclame.

arc42 apporte trois choses :

- **un emplacement pour chaque information**, donc moins d'oublis ;
- **un plan connu**, donc un lecteur qui passe d'un projet à l'autre s'y retrouve ;
- **une approche pragmatique** : le modèle est conçu pour être allégé, pas rempli intégralement.

La version actuelle est la **9.1** (fin 2026). La structure en douze sections n'a pas bougé depuis plus de dix ans ; les dernières versions ont surtout précisé la section sur la qualité, qui s'appuie maintenant sur la norme ISO 25010:2023 et sur le modèle de qualité **Q42** du projet. Il existe une version française.

## 2. Les douze sections

Les sections vont du plus général au plus détaillé, et se regroupent en trois familles.

```mermaid
flowchart LR
    subgraph EX["Exigences et cadre"]
        S1["1 · Introduction et objectifs"]
        S2["2 · Contraintes"]
        S3["3 · Contexte et périmètre"]
    end
    subgraph ST["Solution et structures"]
        S4["4 · Stratégie de solution"]
        S5["5 · Vue en blocs"]
        S6["6 · Vue d'exécution"]
        S7["7 · Vue de déploiement"]
        S8["8 · Concepts transverses"]
    end
    subgraph DE["Décisions, qualité, risques"]
        S9["9 · Décisions d'architecture"]
        S10["10 · Exigences de qualité"]
        S11["11 · Risques et dette technique"]
        S12["12 · Glossaire"]
    end
    EX --> ST --> DE
```

### Section 1 · Introduction et objectifs

Ce qui pousse le système à exister. Trois sous-parties :

- **les exigences essentielles**, résumées : les quelques cas d'usage qui comptent vraiment ;
- **les trois à cinq objectifs de qualité principaux**, classés par priorité : c'est la contribution la plus importante de la section, parce qu'ils orientent toutes les décisions ;
- **les parties prenantes**, avec ce qu'elles attendent de l'architecture.

*Exemple voyage :* objectifs de qualité dans l'ordre : 1. exactitude des prix et des réservations, 2. sécurité des données des voyageurs, 3. traçabilité des actions des agents, 4. temps de réponse de la recherche, 5. coût par réservation.

### Section 2 · Contraintes

Tout ce qui limite la liberté de l'architecte et qu'il ne peut pas négocier : techniques (Java imposé, hébergement en Europe), organisationnelles (budget, équipe, délais), réglementaires (RGPD, PCI DSS pour le paiement), conventions (standards de l'entreprise).

C'est ici que remontent les **principes d'architecture d'entreprise** issus de [TOGAF](togaf.md). Un projet qui ignore cette section découvre les contraintes en revue de conformité.

### Section 3 · Contexte et périmètre

Ce qui est dedans et ce qui est dehors. Deux vues :

- **le contexte métier** : avec qui le système échange, et quoi ;
- **le contexte technique** : par quels canaux et protocoles.

Le [diagramme de contexte C4](modele-c4.md) s'y place naturellement, accompagné d'un tableau des interfaces.

| Partenaire | Entrée | Sortie | Canal |
|---|---|---|---|
| Assistant IA externe | Demandes de recherche, de réservation | Offres, prix, références | MCP sur HTTPS, OAuth2 |
| GDS et compagnies | Offres, disponibilités | Requêtes de tarification, ordres de réservation | NDC (XML), EDIFACT |
| Prestataire de paiement | Résultat d'autorisation | Demande de paiement | API REST |

### Section 4 · Stratégie de solution

Un résumé court des **décisions fondamentales** : technologies principales, découpage de haut niveau, approches retenues pour atteindre les objectifs de qualité. Une demi-page suffit.

Le format le plus efficace est un tableau qui relie chaque objectif de qualité à l'approche choisie :

| Objectif de qualité | Approche |
|---|---|
| Exactitude des prix | L'agent ne calcule jamais un prix : il appelle la tarification et reçoit une durée de validité |
| Sécurité des données | Jeton délégué limité au voyageur, données personnelles masquées dans les traces |
| Traçabilité | Chaque appel d'outil est journalisé avec l'identité de l'agent et du voyageur |
| Temps de réponse | Cache des offres, recherche asynchrone pour les itinéraires complexes |

### Section 5 · Vue en blocs

La **structure statique** : comment le système se décompose. On procède par niveaux, comme un zoom :

- **niveau 1** : les grands blocs du système (c'est le diagramme de conteneurs C4) ;
- **niveau 2** : l'intérieur des blocs qui le méritent (diagrammes de composants C4) ;
- chaque bloc est décrit comme une **boîte noire** (responsabilité, interfaces) puis, si besoin, comme une **boîte blanche** (son contenu).

C'est la section la plus volumineuse, et la seule où C4 et arc42 se recouvrent vraiment.

### Section 6 · Vue d'exécution

Le **comportement** : comment les blocs collaborent dans les scénarios importants. On n'en documente que quelques-uns : les parcours critiques, les cas d'erreur difficiles, le démarrage.

Format : un diagramme de séquence ou un diagramme dynamique C4, plus quelques lignes d'explication. *Exemple :* réservation par un agent avec confirmation du voyageur ; expiration d'un prix entre la recherche et la réservation.

### Section 7 · Vue de déploiement

L'**infrastructure** : où tournent les blocs, sur quels environnements, avec quelle topologie. Clusters Kubernetes, régions, réseaux, environnements (développement, recette, production), et le placement de chaque conteneur.

### Section 8 · Concepts transverses

Les sujets qui touchent **plusieurs blocs à la fois** et qu'on ne veut pas répéter partout. C'est souvent la section la plus précieuse, parce qu'elle explique comment l'équipe a décidé de travailler.

Exemples typiques : modèle de domaine, sécurité et autorisation, gestion des erreurs, journalisation et observabilité, persistance, transactions, internationalisation, tests.

*Pour un système agentique*, c'est ici qu'on documente : la gestion du contexte et de la mémoire des agents, les garde-fous (validation des entrées, contrôle des sorties), l'approbation humaine, l'évaluation continue, la protection contre l'injection de prompt.

### Section 9 · Décisions d'architecture

Les décisions **importantes, coûteuses ou risquées**, avec leur justification. Le format de référence est l'**ADR** (*Architecture Decision Record*) : contexte, options envisagées, décision, conséquences.

Une bonne pratique consiste à garder les ADR dans des fichiers séparés, versionnés, et à n'en faire qu'un index dans cette section.

### Section 10 · Exigences de qualité

Les objectifs de qualité de la section 1, rendus **mesurables**. La version 9 sépare deux parties :

- **10.1 · Vue d'ensemble** : un arbre de qualité, qui classe les attributs (performance, sécurité, maintenabilité…) ;
- **10.2 · Scénarios de qualité** : chacun décrit un **stimulus**, un **contexte** et une **réponse mesurable**.

| Attribut | Scénario |
|---|---|
| Performance | Quand 200 assistants lancent une recherche en même temps, 95 % des réponses arrivent en moins de 3 s |
| Sécurité | Quand un agent tente de lire la réservation d'un autre voyageur, la requête est refusée et l'incident journalisé |
| Exactitude | Quand un prix expire avant la confirmation, la réservation est bloquée et un nouveau prix est proposé |
| Évolutivité | Quand on change de fournisseur de modèle, aucun service métier n'est modifié |

Un objectif comme « le système doit être rapide » n'est pas testable. Un scénario l'est.

### Section 11 · Risques et dette technique

Les problèmes connus, classés par priorité, avec les mesures prévues. C'est la section que le management lit en premier, et celle que les équipes osent le moins écrire. Elle est pourtant un signe de maturité.

*Exemples :* dépendance à un seul fournisseur de modèle ; cache de prix rafraîchi par un batch horaire ; aucune évaluation automatique des réponses de l'agent avant mise en production.

### Section 12 · Glossaire

Les termes métier et techniques, avec leur définition. Dans le voyage : PNR, NDC, servicing, look-to-book. Dans l'agentique : outil, harnais, garde-fou, LLM-as-judge. Un glossaire évite des réunions entières de malentendus.

## 3. Comment s'en servir sans se noyer

Les auteurs mettent eux-mêmes en garde contre les « zombies du modèle » : prendre arc42 pour un formulaire et remplir chaque case. Quelques règles pratiques :

| Règle | En pratique |
|---|---|
| **Adapter la profondeur au projet** | Un petit service : sections 1, 3, 4, 5, 9. Un système critique : les douze |
| **Commencer par les sections qui ont le plus de valeur** | Contexte (3), stratégie (4), décisions (9), qualité (10). Puis compléter |
| **Laisser les sections vides visibles** | « Sans objet pour ce projet » vaut mieux qu'une section supprimée : le lecteur sait qu'on y a pensé |
| **Préférer les schémas et les tableaux à la prose** | Un tableau d'interfaces se relit en 30 secondes |
| **Écrire pour un lecteur précis** | Un nouveau développeur, un auditeur, l'exploitation. Pas pour soi |
| **Mettre à jour en continu** | Le dossier évolue avec le code, pas à la fin du projet |

Le volume visé par les auteurs est souvent de **quelques dizaines de pages**, pas de centaines.

## 4. La documentation comme du code

arc42 est publié en AsciiDoc et en Markdown, et se prête très bien à l'approche *docs-as-code* :

- le dossier vit **dans le dépôt Git**, à côté du code ;
- les modifications passent par des **merge requests** relues comme le code ;
- les diagrammes sont écrits en texte (Structurizr, PlantUML, Mermaid) ;
- la publication est automatique : **docToolchain** pour AsciiDoc, ou un générateur de site comme Docusaurus, celui de ce blog.

Une arborescence type :

```text
docs/architecture/
├── 01-introduction-et-objectifs.md
├── 02-contraintes.md
├── 03-contexte.md
├── 04-strategie.md
├── 05-vue-en-blocs.md
├── 06-vue-execution.md
├── 07-deploiement.md
├── 08-concepts/
│   ├── securite.md
│   ├── observabilite.md
│   └── garde-fous-agents.md
├── 09-decisions/
│   ├── index.md
│   ├── adr-001-agent-ou-workflow.md
│   └── adr-002-serveur-mcp-lecture-seule.md
├── 10-qualite.md
├── 11-risques.md
├── 12-glossaire.md
└── diagrammes/
    └── workspace.dsl
```

Le projet ne génère plus de fichiers pour Confluence. Il recommande de publier depuis AsciiDoc avec docToolchain, qui sait aussi pousser vers Confluence.

## 5. arc42, C4, TOGAF : qui fait quoi

Les trois sont souvent cités ensemble. Ils ne jouent pas au même niveau.

| | TOGAF | arc42 | C4 |
|---|---|---|---|
| Nature | Méthode et cadre d'architecture d'entreprise | Modèle de document | Méthode de diagrammes |
| Périmètre | L'entreprise, plusieurs années | Un système | Un système, ou un paysage |
| Répond à | Comment conduire la transformation du SI ? | Où ranger chaque information sur mon architecture ? | Comment dessiner mon architecture à chaque niveau ? |
| Livrable | Vision, cible, feuille de route, gouvernance | Un dossier d'architecture | Des diagrammes |
| Utilisateur principal | Architecte d'entreprise | Architecte solution, équipe | Architecte solution, développeurs |

La combinaison la plus courante pour un architecte solution :

```mermaid
flowchart LR
    T["TOGAF<br/>principes, cible, contraintes"] -->|alimente la section 2| A["Dossier arc42"]
    C["Diagrammes C4"] -->|"remplissent les sections 3, 5, 6, 7"| A
    R["ADR"] -->|remplissent la section 9| A
```

## 6. Et pour l'IA agentique ?

arc42 n'a besoin d'aucune section nouvelle pour un système à base d'agents, mais certaines prennent plus de poids.

| Section | Ce qu'un système agentique y ajoute |
|---|---|
| **1 · Objectifs** | La part d'autonomie acceptée : ce que l'agent peut faire seul, ce qui exige un humain |
| **2 · Contraintes** | Règlement européen sur l'IA, résidence des données, fournisseurs de modèles autorisés |
| **3 · Contexte** | Le fournisseur de modèle comme système externe ; les serveurs MCP et les agents partenaires (A2A) |
| **6 · Exécution** | La boucle d'agent, les validations humaines, les reprises après échec |
| **8 · Concepts** | Gestion du contexte, garde-fous, autorisation des outils, évaluations, observabilité des traces |
| **10 · Qualité** | Des scénarios mesurables sur l'exactitude, le taux d'hallucination, le coût par tâche |
| **11 · Risques** | Injection de prompt, dérive du modèle, coût incontrôlé, dépendance à un fournisseur |

Pour EIMP, c'est la structure du dossier du portfolio : arc42 en Markdown dans le dépôt, diagrammes C4 en Structurizr, et les 8 à 12 ADR prévus dans la section 9.

---

## À retenir

- arc42 = **douze sections**, du général au détaillé : objectifs, contraintes, contexte, stratégie, blocs, exécution, déploiement, concepts, décisions, qualité, risques, glossaire.
- C'est un **plan**, pas une méthode de conception, et pas un formulaire à remplir intégralement.
- Les sections les plus rentables : **contexte (3), stratégie (4), décisions (9), qualité (10)**.
- Les exigences de qualité deviennent utiles quand elles sont écrites en **scénarios mesurables**.
- arc42 et C4 se combinent : arc42 donne le plan, C4 fournit les schémas.

## Questions d'entretien pour s'entraîner

1. Comment documentez-vous une architecture ? Quel plan utilisez-vous et pourquoi ?
2. Quelle différence entre la stratégie de solution (section 4) et les décisions d'architecture (section 9) ?
3. Donnez un exemple de scénario de qualité mesurable pour un assistant IA.
4. Comment évitez-vous que la documentation d'architecture devienne obsolète ?
5. Où placeriez-vous la description des garde-fous d'un agent dans un dossier arc42 ?

## Exercice (1 h)

Créer le squelette du dossier arc42 d'EIMP dans le dépôt du portfolio :

1. section 1 : trois à cinq objectifs de qualité classés ;
2. section 3 : le contexte (diagramme C4 de l'[article précédent](modele-c4.md)) et le tableau des interfaces ;
3. section 10 : quatre scénarios de qualité mesurables ;
4. section 11 : les trois principaux risques.

Les autres sections restent marquées « à compléter ».

## Voir aussi

- La fiche [arc42](../conception/arc42.md), appliquée au cas pré-consultation.

## Sources

- [arc42 — site officiel, vue d'ensemble des 12 sections](https://arc42.org/overview)
- [arc42 — téléchargements et versions](https://arc42.org/download)
- [arc42 — documentation, conseils et exemples par section](https://docs.arc42.org/home/)
- [arc42 — exemples de dossiers](https://examples.arc42.org/sections/)
- [Brief introduction to arc42 — INNOQ, Gernot Starke](https://www.innoq.com/en/blog/brief-introduction-to-arc42/)
- [Communicating Software Architectures with arc42 — Starke et Hruschka, Leanpub](https://leanpub.com/arc42inpractice)
