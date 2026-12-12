---
title: "TOGAF"
sidebar_label: TOGAF
sidebar_position: 2.5
description: "TOGAF, le cadre d'architecture d'entreprise de l'Open Group : l'ADM, les building blocks, la gouvernance, et ce qu'un architecte solution doit en retenir."
---

# TOGAF : la méthode pour penser l'architecture d'une entreprise entière

*En marge du sujet gouvernance de la [carte des sujets](../parcours/carte-des-sujets.md).*

TOGAF (*The Open Group Architecture Framework*) est le cadre de référence de l'Open Group pour l'**architecture d'entreprise**. Il ne dit pas quelle technologie choisir : il dit comment s'organiser pour que, sur plusieurs années, les choix techniques restent alignés avec la stratégie.

Cet article fait le tour du cadre, avec un fil conducteur : ce qu'il apporte à un architecte solution qui évolue vers l'architecture de systèmes agentiques.

:::tip En une phrase
TOGAF, c'est un **cycle discipliné** (l'ADM) qui part d'une vision métier, décrit l'existant et la cible sur quatre domaines, planifie la transition par paliers, puis **gouverne** la mise en œuvre. Pas une usine à documents.
:::

---

## Trois niveaux d'architecture

Avant TOGAF, il faut situer les rôles. Le mot « architecte » recouvre trois métiers qui ne regardent pas à la même distance.

| Niveau | Question | Horizon | Livrable typique |
|---|---|---|---|
| **Architecture d'entreprise** | Quel SI pour quelle stratégie ? | 3 à 5 ans | Cartographie des capacités, cible, feuille de route |
| **Architecture de solution** | Comment construire ce projet dans le respect de la cible ? | Un projet, 6 à 18 mois | Dossier d'architecture, ADR, diagrammes C4 |
| **Architecture logicielle** | Comment organiser le code de ce composant ? | Un produit | Modules, patterns, conventions |

TOGAF vise surtout le premier niveau. L'architecte solution intervient dans les dernières phases du cycle, et il doit en parler la langue. C'est l'objet de cet article.

## Ce qu'est le standard aujourd'hui

La version actuelle est la **10ᵉ édition**, publiée en 2022. Elle a été réorganisée en deux blocs : un socle stable, et des guides pratiques qui évoluent plus vite.

| Bloc | Contenu | Rythme d'évolution |
|---|---|---|
| **Fundamental Content** | Six documents : introduction et concepts clés, l'ADM, les techniques de l'ADM, l'application de l'ADM, le contenu d'architecture, la capacité d'architecture et sa gouvernance | Lent, c'est le noyau |
| **Series Guides** | Guides thématiques : agilité, sécurité, architecture métier, entreprise numérique, données, architecture technique… | Plus rapide, au fil des pratiques |
| **TOGAF Library** | Livres blancs et idées émergentes | Hors standard |

Ce découpage est utile pour réviser : la certification Foundation porte surtout sur le Fundamental Content. Les Series Guides servent sur le terrain, par exemple le guide sur l'agilité quand on travaille avec des équipes Scrum.

## Le cœur : l'ADM

L'ADM (*Architecture Development Method*) est un cycle de phases. On le parcourt pour chaque grande transformation, et on peut le relancer partiellement quand quelque chose change.

[![Le cycle ADM : phase préliminaire, puis phases A à H en boucle de la vision à la gestion du changement, avec la gestion des exigences au centre reliée à chaque phase](/img/schemas/fond-togaf-adm.drawio.svg)](pathname:///img/schemas/fond-togaf-adm.drawio.svg)

*Le cycle ADM : neuf phases et la gestion des exigences, au centre, qui les relie toutes.*

### Phase par phase

| Phase | Question à laquelle elle répond | Livrables principaux |
|---|---|---|
| **Préliminaire** | Comment l'entreprise fait-elle de l'architecture ? Qui décide ? Quels principes ? | Principes d'architecture, organisation, outillage, adaptation de TOGAF |
| **A · Vision** | Pourquoi ce chantier ? Pour qui ? Quel périmètre ? | Vision d'architecture, parties prenantes, *Statement of Architecture Work* (le mandat signé) |
| **B · Métier** | Quelles capacités, quels processus, quelles organisations ? | Carte des capacités, chaînes de valeur, processus existants et cibles |
| **C · Systèmes d'information** | Quelles données et quelles applications portent ces capacités ? | Modèle de données, cartographie applicative, flux |
| **D · Technique** | Sur quelle infrastructure et quelles plateformes ? | Plateformes, réseau, middleware, standards techniques |
| **E · Opportunités et solutions** | Quels écarts entre l'existant et la cible ? Comment les regrouper en projets ? | Analyse d'écarts consolidée, lots de travail, architectures de transition |
| **F · Migration** | Dans quel ordre, avec quel budget et quels risques ? | Feuille de route, plan de migration |
| **G · Gouvernance** | Les projets respectent-ils la cible ? | Contrats d'architecture, revues de conformité |
| **H · Changement** | Un changement justifie-t-il un nouveau cycle, complet ou partiel ? | Demandes de changement, décision de relancer |
| **Exigences** | Comment les exigences circulent-elles d'une phase à l'autre ? | Référentiel des exigences, suivi de leur impact |

### Les phases B, C et D suivent le même schéma

C'est le point qui rend l'ADM facile à mémoriser. Pour chaque domaine, on fait la même chose :

1. décrire l'**existant** (*baseline*) ;
2. décrire la **cible** (*target*) ;
3. analyser les **écarts** (*gap analysis*) : ce qu'il faut créer, garder, modifier ou supprimer ;
4. identifier les **impacts** sur la feuille de route.

L'analyse d'écarts est souvent une simple matrice : existant en lignes, cible en colonnes. Ce qui est dans l'existant et pas dans la cible est à retirer ; ce qui est dans la cible et pas dans l'existant est à construire.

## Les concepts qu'il faut savoir expliquer

### Building blocks

Un **building block** est un morceau d'architecture réutilisable. TOGAF en distingue deux sortes.

| | ABB · *Architecture Building Block* | SBB · *Solution Building Block* |
|---|---|---|
| Nature | Une capacité, décrite sans produit | Un composant concret qui la réalise |
| Exemple voyage | « Gestion des consentements voyageur » | Le service `consent-service` sur Spring Boot, ou un outil du marché |
| Exemple intégration | « Bus d'événements d'entreprise » | Confluent Platform 7.x sur Kubernetes |
| Qui le décrit | L'architecte d'entreprise | L'architecte solution |

C'est exactement la frontière entre les deux métiers : l'architecte d'entreprise dit **quoi**, l'architecte solution choisit **avec quoi**.

### Artefacts, livrables, building blocks

Le vocabulaire du contenu d'architecture se résume en trois mots :

- un **artefact** est une vue précise : un catalogue (liste), une matrice (relations) ou un diagramme ;
- un **livrable** est un document contractuel, revu et validé : il regroupe des artefacts ;
- un **building block** est ce que les artefacts décrivent.

Le **métamodèle de contenu** (*Content Framework*) définit les entités et leurs relations : acteur, rôle, capacité, processus, service, composant applicatif, entité de données, composant technique… C'est ce qui permet d'avoir un référentiel cohérent plutôt qu'une pile de schémas.

### Le référentiel et l'Enterprise Continuum

Le **référentiel d'architecture** (*Architecture Repository*) range tout ce que produit la pratique : le métamodèle, les standards, les architectures de référence, les architectures en cours, les décisions de gouvernance.

L'**Enterprise Continuum** est une façon de classer ce contenu du plus générique au plus spécifique :

[![L'Enterprise Continuum en quatre étapes : fondation, systèmes communs, industrie, organisation](/img/schemas/fond-togaf-continuum.drawio.svg)](pathname:///img/schemas/fond-togaf-continuum.drawio.svg)

*Du plus générique au plus spécifique : fondation, systèmes communs, industrie, organisation.*

L'idée est simple : avant d'inventer, on réutilise. Une architecture de référence du secteur (par exemple les standards NDC du transport aérien) vaut mieux qu'une page blanche.

### Parties prenantes, préoccupations, points de vue

TOGAF reprend la norme ISO/IEC/IEEE 42010 :

- une **partie prenante** a des **préoccupations** (*concerns*) : le DSI s'inquiète du coût, le RSSI des données personnelles, le métier du délai de mise sur le marché ;
- un **point de vue** (*viewpoint*) est le modèle d'une vue qui répond à ces préoccupations ;
- une **vue** est son application à un système donné.

C'est le même principe que les niveaux de zoom du [modèle C4](c4.md) : on ne montre pas le même schéma au comité de direction et à l'équipe de développement.

### Les principes d'architecture

Fixés en phase préliminaire, ils guident toutes les décisions. Chaque principe a un énoncé, une justification et des implications. Exemple, pour une plateforme de voyage qui s'ouvre aux agents IA :

| Énoncé | Justification | Implications |
|---|---|---|
| Le système de référence décide, l'agent propose | Un agent est non déterministe ; une réservation engage l'entreprise | Toute opération engageante passe par un service métier qui valide ; l'agent n'écrit jamais directement dans le PNR |
| Une donnée a une seule source de vérité | Trois référentiels clients qui se contredisent coûtent plus cher que leur fusion | Les nouveaux projets lisent le référentiel client unique, jamais une copie locale |
| On expose des capacités, pas des bases | Le couplage par la base empêche toute évolution | Accès par API ou événements uniquement |

### La gouvernance et le comité d'architecture

Le **comité d'architecture** (*Architecture Board*) garantit que les projets respectent la cible. Il s'appuie sur :

- des **contrats d'architecture** entre l'équipe d'architecture et les projets ;
- des **revues de conformité** à des moments clés ;
- un processus de **dérogation** : on peut s'écarter de la cible, mais c'est une décision tracée, motivée et limitée dans le temps.

Bien faite, la gouvernance n'est pas un frein : c'est ce qui empêche un projet pressé de recréer un quatrième référentiel client.

## Un exemple complet : ouvrir la plateforme de voyage aux agents IA

Reprenons le [cas d'usage fil rouge](../cas-usage-voyage/index.md) et déroulons un cycle.

**Préliminaire.** Le comité d'architecture existe déjà. On ajoute un principe : « le système de référence décide, l'agent propose ».

**A · Vision.** Objectif métier : être réservable par les assistants IA du marché d'ici douze mois, en commençant par la lecture. Parties prenantes : direction commerciale, sécurité, juridique (données personnelles), équipes produit. Le mandat fixe le périmètre : recherche, prix, réservation simple. Le servicing (modifications, remboursements) est hors périmètre pour ce cycle.

**B · Métier.** On cartographie les capacités : recherche d'offres, tarification, réservation, paiement, servicing. On découvre que la vérification de l'identité du voyageur se fait encore à la main par le centre de contact. C'est un écart métier, pas technique.

**C · Données et applications.** Trois constats : les offres sont calculées par le moteur de tarification, mais le cache de prix est rafraîchi par un batch toutes les heures ; le consentement du voyageur n'est stocké nulle part de façon exploitable ; aucune API n'est documentée pour un consommateur externe.

**D · Technique.** L'entreprise dispose d'une API gateway, mais pas de gestion d'identité pour des agents (OAuth2 avec délégation). Kafka est déjà en place en interne, utile pour propager les changements de disponibilité.

**E · Solutions.** L'analyse d'écarts donne quatre lots : un MCP server en lecture seule devant les services de recherche et de prix ; la gestion du consentement ; l'identité déléguée pour les agents ; l'ouverture de la réservation avec confirmation explicite.

**F · Migration.** Trois architectures de transition :

[![Trois paliers entre l'existant et la cible : MCP lecture seule, puis identité déléguée et consentement, puis réservation par agent avec confirmation](/img/schemas/fond-togaf-transitions.drawio.svg)](pathname:///img/schemas/fond-togaf-transitions.drawio.svg)

*Les architectures de transition, de l'existant sans agents à la réservation par agent avec confirmation.*

**G · Gouvernance.** Une équipe propose que l'agent lise directement la base des PNR « pour aller plus vite ». Le comité refuse : cela contredit deux principes. Il accepte en revanche une dérogation temporaire sur le cache de prix horaire, à condition que l'outil MCP renvoie la date de validité du prix.

**H · Changement.** Six mois plus tard, un nouveau règlement impose de tracer chaque action d'un agent. On ne relance pas tout le cycle : on refait un passage ciblé sur les phases C, D et G.

## TOGAF et l'agilité

L'objection classique : « TOGAF, c'est du cycle en V ». Ce n'est pas ce que dit le standard, mais c'est souvent ce que font les organisations.

| Idée reçue | Ce qu'il faut répondre |
|---|---|
| Il faut tout documenter avant de commencer | L'ADM s'adapte : on peut faire des itérations courtes, et ne produire que les artefacts utiles |
| TOGAF remplace Scrum | Non : Scrum organise une équipe qui livre, TOGAF organise la cohérence de l'ensemble. Ils se complètent |
| L'architecture se fait au début | La phase G gouverne pendant toute la mise en œuvre, et la phase H fait revenir le cycle |
| Il faut tout faire comme dans le livre | La phase préliminaire existe justement pour adapter le cadre à l'entreprise |

Une organisation qui marche bien ressemble à ceci : l'architecture d'entreprise fixe la cible et les principes, les architectes solution traduisent en décisions de projet (ADR, diagrammes C4), et les équipes Scrum construisent sprint après sprint. La gouvernance vérifie à intervalles réguliers que la trajectoire tient.

## Et pour l'IA agentique ?

TOGAF n'a pas été écrit pour les agents, mais ses mécanismes s'y appliquent bien. Trois exemples concrets :

- **Un agent est un building block.** L'ABB est la capacité (« qualifier une demande de voyage »), le SBB est l'implémentation (un agent Spring AI avec trois outils MCP). Cette séparation évite de figer le choix du modèle ou du framework dans l'architecture.
- **Les principes cadrent l'autonomie.** « Le système de référence décide » est un principe d'architecture au sens TOGAF. Il produit des implications vérifiables en revue de conformité.
- **La gouvernance s'étend aux agents.** Un registre des agents, un tool registry des outils exposés, leurs droits, leurs évaluations : c'est le prolongement naturel du référentiel d'architecture. Le comité d'architecture devient le lieu où l'on décide qu'un agent peut passer de la lecture à l'écriture.

### Application : une migration TIBCO vers Spring Boot et Kafka

Le cadre sert aussi de grille de lecture pour un projet de migration TIBCO vers Spring Boot et Kafka : la découverte de l'existant TIBCO correspond à la *baseline*, la cible Spring Boot et Kafka à la *target*, et le plan de décommissionnement à la phase F.

## Ce que l'architecte solution doit en retenir

Un architecte solution n'a pas besoin de piloter un cycle ADM complet. Il a besoin de :

1. **savoir lire** une vision, des principes et une feuille de route, et en tirer les contraintes de son projet ;
2. **parler la langue** : ABB/SBB, analyse d'écarts, architecture de transition, contrat d'architecture, dérogation ;
3. **préparer une revue de conformité** : montrer comment sa solution respecte chaque principe, et justifier les écarts ;
4. **remonter les exigences** qui remettent en cause la cible (phase H).

## La certification

La certification se passe en deux niveaux.

| | Foundation (niveau 1) | Practitioner (niveau 2) |
|---|---|---|
| Format | 40 questions à choix multiples, 60 min, livre fermé | 8 scénarios, 90 min, standard consultable |
| Seuil | 60 % | 60 % |
| Ce qui est testé | Le vocabulaire et la structure | L'application à des situations réalistes |
| Préparation estimée | 2 à 4 semaines | 4 à 6 semaines de plus |

Les deux niveaux peuvent se passer ensemble lors d'un examen combiné, et la certification n'expire pas. Pour un architecte solution, Foundation suffit souvent à court terme : un signal sur le CV pour les grands comptes. Le Practitioner devient utile pour viser un poste d'architecte d'entreprise.

---

## À retenir

- TOGAF est un cadre d'**architecture d'entreprise** ; son cœur est l'**ADM**, un cycle itératif de neuf phases plus la gestion des exigences.
- Les phases B, C et D suivent le même schéma : **existant, cible, écarts, impacts**.
- **ABB** = la capacité, **SBB** = le composant qui la réalise.
- La **gouvernance** (phase G) et la **gestion du changement** (phase H) font la différence entre une architecture vivante et un document oublié.
- TOGAF et Scrum ne sont pas concurrents : l'un donne la direction, l'autre livre.

## Questions d'entretien pour s'entraîner

1. Quelle différence entre un ABB et un SBB ? Donnez un exemple dans votre dernier projet.
2. Comment concilier TOGAF et une organisation agile ?
3. À quoi sert une architecture de transition ? Pourquoi ne pas aller directement à la cible ?
4. Un projet veut déroger à un principe d'architecture. Comment le comité doit-il traiter la demande ?
5. Comment appliqueriez-vous la gouvernance d'architecture à des agents IA en production ?

## Exercice (1 h)

Pour un projet de migration TIBCO vers Spring Boot et Kafka, rédiger en une page :

1. trois principes d'architecture avec énoncé, justification et implications ;
2. une matrice d'écarts simple : composants TIBCO existants en lignes, composants cibles en colonnes ;
3. deux architectures de transition entre l'existant et la cible.

Ces trois éléments alimentent directement un premier ADR et le dossier [arc42](arc42.md) du projet.

## Voir aussi

- [Le modèle C4](c4.md) et [arc42](arc42.md) : les deux autres cadres de documentation de Conception et méthode.
- [ADR](adr.md) : consigner les décisions prises pendant l'ADM.
- [Architecte d'entreprise](architecte-entreprise.md) et [architecte solution](architecte-solution.md) : les rôles qui portent l'ADM au quotidien.
- [Gouvernance, audit et multi-tenancy des agents](../securite-identite/gouvernance-audit-multitenancy.md) : la gouvernance d'architecture appliquée aux agents.
- [Portfolio](../portfolio/index.md) : des ADR et un threat model sur le cas voyage.

## Sources

- [The TOGAF Standard, 10th Edition — The Open Group](https://pubs.opengroup.org/togaf-standard/)
- [The TOGAF Documentation Set — chapitre 2 de l'introduction](https://pubs.opengroup.org/togaf-standard/introduction/chap02.html)
- [TOGAF Series Guides](https://pubs.opengroup.org/togaf-standard/guides)
- [Introduction to the TOGAF Standard, 10th Edition — livre blanc W212](https://pubs.opengroup.org/architecture/w212)
- [What is New in the TOGAF Standard, 10th Edition](https://www.opengroup.org/togaf/new-version)
- [TOGAF Exam Guide 2026 — Open Exam Prep](https://open-exam-prep.com/blog/togaf-enterprise-architecture-exam-guide-2026)
