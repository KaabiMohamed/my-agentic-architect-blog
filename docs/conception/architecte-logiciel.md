---
title: "L'architecte logiciel en entreprise"
sidebar_label: Architecte logiciel
sidebar_position: 12
description: "Le rôle d'architecte logiciel dans une grande entreprise organisée en SAFe : sa place dans un ART (System Architect ou architecte d'équipe), sa frontière avec l'architecte solution du produit, son quotidien sur un PI (enablers, architectural runway, NFR, pipeline), ses livrables (ADR, C4, fitness functions, dette technique) et les référentiels qui le nomment."
---

# L'architecte logiciel en entreprise : sa place dans un ART, ses livrables et ses référentiels

L'architecte logiciel est le rôle d'architecture le plus proche du code, et le moins normalisé. Dans une grande entreprise française, il travaille souvent dans un **Agile Release Train** (ART) de SAFe, rattaché à un produit. Il y tient le rôle de **System Architect**, seul ou à plusieurs, ou celui d'architecte d'une des équipes du train. Cette fiche décrit ce que le rôle recouvre dans ce cadre, ce qu'il produit au fil d'un PI (Planning Interval), et ce que le corpus classique d'architecture logicielle lui apporte.

:::tip En bref
- SAFe est le cadre d'agilité à l'échelle **le plus répandu** en grande entreprise, souvent adapté et rarement appliqué en entier. C'est le contexte retenu ici.
- L'architecte logiciel répond de **la structure interne d'un système** : containers, components, patterns, attributs de qualité, décisions techniques, jusqu'au guidage du code.
- Dans un ART, il est **System Architect** (rôle partageable) ou **architecte d'une équipe agile**. L'[architecte solution](architecte-solution.md), binôme du Product Manager, porte le produit et ses échanges avec les autres produits.
- Son travail se planifie : **enablers** découpés en features et stories, **architectural runway**, **NFR**, capacity allocation négociée au PI Planning.
- Ses livrables restent proches du code : [ADR](adr.md) dans le dépôt, vues [C4](c4.md) 2 et 3, scénarios de qualité, **fitness functions** qui rendent les NFR exécutables dans le Continuous Delivery Pipeline.
- Le corpus de référence ne change pas : tout est **trade-off** (Richards et Ford), l'architecture est une **compréhension partagée** (Fowler). SAFe fournit le rythme, pas la méthode de conception.
:::

:::note Niveau de preuve
Les sources ont été consultées entre le 12 et le 13 décembre 2026, uniquement par extraits de moteur de recherche. Aucune page de Scaled Agile, d'O'Reilly ou de martinfowler.com n'a pu être lue en entier. Les citations SAFe reprennent des extraits rapportés par la recherche. Les faits connus seulement par un résumé, sans extrait cité, sont marqués **(à vérifier)**.
:::

## Le contexte : SAFe dans les grandes entreprises

### Un cadre dominant, pas universel

« Tout le monde est en SAFe » ne se défend pas. Les chiffres publics montrent un cadre dominant parmi les cadres d'agilité à l'échelle, sans plus.

| Mesure | Chiffre | Source |
| --- | --- | --- |
| Répondants qui utilisent SAFe pour passer à l'échelle, State of Agile 15e éd. (2021) | 37 % | Digital.ai, via résumés de presse |
| Idem, 16e éd. (2022, 3 220 répondants) | 53 %, devant Scrum@Scale à 28 % | Digital.ai, via Agility PR |
| Idem, 17e éd. (janvier 2024, 788 répondants) | 26 % **(à vérifier : absent des communiqués)** | Scrum.org, Breeze |
| Idem, 18e éd. (octobre 2025) | 44 %, « down from 53% at its peak » | Scrum.org, Breeze |
| Déclaration de l'éditeur | SAFe chez « 70 of the Fortune 100 » | Scaled Agile |
| Entreprises françaises revendiquant SAFe ou certains de ses concepts | 34 en mai 2018, 73 en avril 2020 | Le Monde Informatique |
| Estimation d'un cabinet, France | « plus de 85 grandes entreprises » (2021) | Ippon, via Le Monde Informatique |

Trois limites pèsent sur ces chiffres. Le State of Agile interroge des répondants auto-sélectionnés et il est publié par un éditeur d'outils. Le chiffre des Fortune 100 vient de Scaled Agile, et Intellyx note que l'usage y est souvent départemental. Les chiffres français sont déclaratifs et anciens.

### Souvent adapté, rarement appliqué en entier

Les témoignages publics français vont dans ce sens. Société Générale présente SAFe comme un cadre commun d'alignement, mais dit aussi préférer « a patchwork of proven practices » à un modèle unique. BNP Paribas et Société Générale ont témoigné en 2021 de leur mise en œuvre et de ses limites. Scaled Agile publie des études de cas sur le ministère de l'Intérieur et sur France Travail, où environ 70 % de la production logicielle passerait par des ARTs (source éditeur).

Le cadre a aussi des critiques sérieux. Le Technology Radar de Thoughtworks le classe en **Hold** depuis 2015, repris en 2025 : processus par phases, silos, contrôle descendant. Marty Cagan écrit que « SAFe is pretty much the antithesis of the product model ». LeSS, Scrum@Scale, Nexus, Disciplined Agile et Flight Levels sont les alternatives citées.

Conclusion pratique : SAFe est le cadre d'agilité à l'échelle le plus répandu dans les grandes entreprises, en France comme ailleurs, **souvent adapté et rarement appliqué en entier**. Avant de parler du rôle, il faut demander quelle partie du cadre l'entreprise applique vraiment.

### Les mots du cadre

| Terme | Sens | Glossaire |
| --- | --- | --- |
| **ART** (Agile Release Train) | Un train d'équipes agiles qui planifient, livrent et font la démo ensemble | [Glossaire](../glossaire.md) |
| **PI** (Planning Interval) | Le cycle de planification d'un ART ; « Program Increment » avant SAFe 6.0 | [Glossaire](../glossaire.md) |
| **Enabler** | Un élément de backlog qui prépare les livraisons futures sans livrer de fonctionnalité au client | [Glossaire](../glossaire.md) |
| **Architectural runway** | L'avance d'architecture et d'infrastructure qui permet de livrer les prochaines features sans refonte | [Glossaire](../glossaire.md) |

Les NFR sont des « system qualities that guide the design of the solution ». SAFe 6.0 date de mars 2023 **(à vérifier)**. En juin 2026, Scaled Agile a publié **AI-Native SAFe**, qui, selon l'éditeur, « does not replace Core SAFe » : il s'ajoute à côté.

## Le rôle en une phrase

L'architecte logiciel conçoit **comment un système est organisé de l'intérieur** pour tenir ses attributs de qualité, et il veille, PI après PI, à ce que le code reste fidèle à cette conception.

| Mot | Ce qu'il signifie | Ce qu'il exclut |
| --- | --- | --- |
| **Un** système | Une application ou un ensemble de services d'un produit | Les échanges entre produits, qui relèvent de l'architecte solution |
| De l'**intérieur** | Containers, components, patterns, contrats internes, modèle de données | Le portefeuille, qui relève de l'architecte d'entreprise |
| Attributs de **qualité** | Performance, disponibilité, sécurité, modifiabilité, testabilité, coût | Le contenu fonctionnel, qui revient au Product Manager et aux Product Owners |
| **Fidèle** au code | ADR, fitness functions, revues, enabler stories | Le dossier remis puis oublié |

Martin Fowler, dans « Who Needs an Architect? » (*IEEE Software*, 2003), reprend Ralph Johnson : l'architecture est la **compréhension partagée** du design par les développeurs experts, ou l'ensemble des **décisions qu'on voudrait prendre justes tôt**. Les deux définitions rattachent l'architecture au système et à l'équipe qui le construit.

## Sa place dans un ART

### Les trois architectes de SAFe

| Rôle SAFe | Niveau | Ce qu'il porte |
| --- | --- | --- |
| Enterprise Architect | Portefeuille | « The portfolio's technology vision, strategy, and roadmap » ; souvent Epic Owner des enabler epics |
| Solution Architect | Solution Train (plusieurs ARTs) | Une vision technique partagée pour un Solution Train ; coordonne les System Architects |
| **System Architect** | ART | Une vision technique et architecturale partagée pour l'ART **(à vérifier : formulation résumée)** |

SAFe 6.0 a mis à jour ces rôles pour refléter leurs collaborations avec Product Management et Solution Management. Le travail classique d'architecte (spécification, décomposition, allocation, gestion des interfaces) y reste, mais se fait « more collaboratively in Specification and Design Workshops ».

### System Architect ou architecte d'équipe

Le System Architect pilote l'ART avec Product Management et le Release Train Engineer (RTE). Il communique le chemin technique (runway, NFR) et conçoit et soutient le Continuous Delivery Pipeline **(à vérifier)**. Le rôle peut être tenu par une personne ou par une petite équipe d'architecture **(à vérifier : formulation de SAFe 4.x et 5, non relue dans la version 6.0)**.

Dans les grandes entreprises, l'architecte logiciel se trouve dans l'une de ces trois situations.

| Situation | Quand on la rencontre | Ce que fait l'architecte logiciel |
| --- | --- | --- |
| **System Architect seul** | ART centré sur un système, produit de taille moyenne | Il porte la vision d'architecture de l'ART, présente au PI Planning, négocie la capacité avec Product Management |
| **Membre d'une équipe System Architect** | ART large, plusieurs systèmes | L'architecte solution du produit présente la vision ; l'architecte logiciel porte un ou deux systèmes et leurs enablers |
| **Architecte ou tech lead d'une équipe agile** | Toute taille d'ART | Il conçoit le système de son équipe, découpe les enablers en stories, tient les ADR et les fitness functions |

Les offres d'emploi reflètent ce flou. Une offre de « System architect » demande de contribuer aux objectifs du prochain PI Planning par des enablers **(à vérifier)**. Des offres d'« architecte solution » ou d'« architecte produit » demandent la participation aux PI Planning et la cohérence de l'architecture applicative et data. Le titre ne dit donc pas le niveau : il faut demander quel système, quel ART, quelle équipe.

### La frontière avec l'architecte solution du produit

L'[architecte solution](architecte-solution.md) est rattaché au produit et travaille en binôme avec le Product Manager. L'architecte logiciel travaille un cran en dessous, dans le produit.

| | Architecte solution du produit | **Architecte logiciel** |
| --- | --- | --- |
| Objet | Le produit et ses échanges avec les autres produits et le SI | Un système du produit, de l'intérieur |
| Binôme | Product Manager | Product Owner et équipe agile |
| Backlog | Features et enablers de l'ART Backlog | Stories et enabler stories de l'équipe |
| Niveau C4 dominant | Contexte et containers du paysage | Containers et components d'un système |
| NFR | Les fixe au niveau du produit | Les décline en scénarios et en fitness functions |
| Gouvernance | ARB ou design authority pour les écarts | Revue d'équipe, revue de code, pipeline |
| Proximité du code | Moyenne | Forte |

Le critère de partage reste **le rayon d'impact**. Une décision qui reste dans un système appartient à l'architecte logiciel. Une décision qui engage plusieurs systèmes, plusieurs équipes ou un autre produit remonte à l'architecte solution. Quand une seule personne tient les deux casquettes, ce qui arrive dans un petit ART, le critère sert à choisir le bon niveau de revue.

**Architecte technique, un voisin.** En France, « architecte technique » désigne surtout le versant infrastructure et plateforme : hébergement, réseau, middleware, haute disponibilité, reprise après sinistre. L'APEC sépare « Architecte infrastructures » et « Architecte développement », ce dernier étant le plus proche de l'architecte logiciel. Dans un ART, l'architecte technique porte souvent les **enablers d'infrastructure** ; l'architecte logiciel, les **enablers d'architecture**. Dans une petite équipe, une même personne tient les deux.

## Le périmètre

[![L'architecte logiciel dans un ART : en haut, le produit (Product Manager et architecte solution : vision et roadmap, ART Backlog priorisé, capacity allocation, NFR du produit, contrats entre systèmes) transmet features, enablers, NFR et contrats à l'architecte logiciel (System Architect ou architecte d'équipe, un système, C4 niveaux 2 et 3) ; l'architecte logiciel décide et consigne ses choix dans des ADR versionnés, outillés par des fitness functions (NFR exécutables en CI) qui contrôlent chaque build, aux côtés des revues de design, de code et de dette, le tout dans le Continuous Delivery Pipeline ; il guide, revoit et mentore les équipes agiles de l'ART, qui portent stories et enabler stories et construisent, testent et opèrent le système ; le système contient des containers (interface API ou MCP server, service, données) et des components (domaine, application, adaptateurs) ; à droite, les qualités (NFR) arbitrées par trade-offs, dont évaluabilité, coût par requête et non-déterminisme pour un système à base de LLM ; en bas, la cadence d'un PI : PI Planning (vision d'architecture, enablers), itérations (enabler stories, ateliers), ART Sync (obstacles, features, enablers), System Demo (fondations techniques), Inspect & Adapt (problèmes du PI, dette)](/img/schemas/role-architecte-logiciel.drawio.svg)](pathname:///img/schemas/role-architecte-logiciel.drawio.svg)

*L'architecte logiciel répond d'un système : il arbitre ses qualités, consigne ses décisions et les rend vérifiables dans le code, au rythme des PI de l'ART.*

## Le quotidien sur un PI

### Les événements

| Moment | Ce que fait l'architecte | Ce que dit SAFe |
| --- | --- | --- |
| Avant le PI Planning | Prépare les enablers, met à jour la vision d'architecture, négocie la capacité avec Product Management | Le System Architect travaille avec Product Management pour allouer la capacité au travail d'architecture |
| PI Planning, jour 1 | Présente la vision d'architecture : enablers, architecture actuelle et cible, NFR du PI | Point d'agenda « Architecture vision and development practices » |
| PI Planning, jour 2 | Aide les équipes à découper les enablers, signale les dépendances, participe à la revue des plans | Personne clé de la Management Review and Problem Solving, selon le *SAFe Coaches Handbook* |
| Pendant les itérations | Anime les ateliers de conception, tient les ADR, fait évoluer le runway | Emergent design et intentional architecture étendent ensemble le runway |
| ART Sync | Lève les obstacles techniques, suit les features et enablers | Participation active, selon le *SAFe Coaches Handbook* |
| System Demo | Montre ce que les enablers ont rendu possible | Complète souvent Product Management sur les fondations techniques |
| Inspect & Adapt | Apporte la dette, les écarts de NFR et l'état du runway | Rôle de l'architecte non précisé dans les sources trouvées |

Une version plus ancienne du cadre désignait comme présentateur de la vision « the CTO, Enterprise Architect, or System Architect ». La dernière ligne du tableau relève de la pratique, pas du texte de SAFe.

### Enablers et architectural runway

SAFe distingue quatre types d'enablers.

| Type | Contenu | Exemple pour un architecte logiciel |
| --- | --- | --- |
| Exploration | Découvrir les exigences et la conception | PoC sur un moteur d'orchestration, spike de performance |
| Architecture | Construire le runway | Extraire un module, introduire un port, changer de stockage |
| Infrastructure | Outillage CI/CD et environnements | Ajouter un test de charge ou une fitness function au pipeline |
| Compliance | Vérification, validation, documentation, soumissions réglementaires | Traçabilité d'une décision de sécurité, preuve d'audit |

Les enablers existent à tous les niveaux du backlog : epics, capabilities, features et stories **(à vérifier)**. L'architecte logiciel travaille surtout aux deux derniers. Il découpe une enabler feature en enabler stories qu'une équipe tient dans une itération. Le conseil de SAFe est de garder le système en état de marche « for most of the time on the old architecture or infrastructure » pendant la transition : c'est le principe du strangler, appliqué au backlog.

L'**intentional architecture** est un ensemble de stratégies d'architecture « purposeful, planned » ; l'**emergent design** fournit « the technical basis for a fully evolutionary and incremental implementation approach ». Ensemble, ils « continuously develop and extend the architectural runway ». Le runway s'use à chaque livraison : un PI sans enabler d'architecture le consomme sans le renouveler.

### Les ateliers de conception collaboratifs

SAFe 6.0 met en avant les **Specification and Design Workshops**. L'architecte y passe du rôle de prescripteur à celui de facilitateur. Les formats utiles à son niveau existent déjà sur ce blog.

| Atelier | Ce qu'il produit | Fiche |
| --- | --- | --- |
| Event Storming de conception | Agrégats, événements, frontières des modules | [Event Storming](event-storming.md) |
| Atelier de scénarios de qualité | Les NFR du système en stimulus, réponse, mesure | Ci-dessous |
| Example Mapping | Règles et exemples d'une story, critères d'acceptation | [Example Mapping](example-mapping-bdd.md) |
| Revue d'ADR | Une décision discutée avant d'être écrite | [ADR](adr.md) |

### Built-in Quality et pipeline

Les NFR se testent par les pratiques **Built-in Quality**, idéalement automatisées. Le Continuous Delivery Pipeline compte quatre volets : Continuous Exploration, Continuous Integration, Continuous Deployment et **Release on Demand**. En Continuous Exploration, l'architecte prépare une approche technique qui permet la livraison et le « support of ongoing operations ». Release on Demand comprend la télémétrie et la surveillance qui « preserve the stability and ongoing value of solutions long after release ». L'architecte logiciel y apporte ce qui est propre à son système : feature flags, déploiement progressif, compatibilité des contrats, métriques des parcours critiques.

## Les livrables, reliés au train

| Livrable | Contenu | Où il vit dans SAFe |
| --- | --- | --- |
| ADR du système | Contexte, options, décision, conséquences ; dans le dépôt | Produit des ateliers et des enabler stories |
| Vues C4 niveaux 2 et 3 | Containers, components des containers critiques, vues dynamiques | Support de la vision d'architecture au PI Planning |
| Scénarios de qualité | Stimulus, environnement, réponse, mesure | La forme vérifiable des NFR |
| Fitness functions | Contrôles automatiques d'une propriété d'architecture | Built-in Quality dans le pipeline |
| Registre de dette | Dette connue, coût de portage, échéance | Argument de la capacity allocation |
| Enablers rédigés | Hypothèse, critères d'acceptation, découpage en stories | ART Backlog et backlogs d'équipe |

### Attributs de qualité, NFR et scénarios

Bass, Clements et Kazman (*Software Architecture in Practice*, 4e éd., 2021) consacrent un chapitre à chaque attribut de qualité, avec ses tactiques. L'outil central est le **scénario** : un stimulus, une réponse attendue, une mesure. « Le système doit être disponible » ne se vérifie pas ; « sur la perte d'un nœud, les réservations en cours reprennent sans doublon » se vérifie. Un NFR de SAFe gagne à être écrit ainsi.

L'**ATAM** du SEI évalue une architecture par un **utility tree** : l'utilité globale se divise en attributs de qualité, puis en scénarios priorisés. Ses sorties sont des risques, des points de sensibilité et des trade-offs. Le **Quality Attribute Workshop** fait émerger les scénarios en amont. Une version légère des deux tient dans un atelier de conception de l'ART.

Richards et Ford parlent de **caractéristiques d'architecture** et recommandent d'en retenir peu : chaque caractéristique ajoutée complique la conception. Le but est l'architecture « la moins mauvaise » au regard des priorités **(à vérifier sur la 2e édition)**.

### Fitness functions : des NFR exécutables

*Building Evolutionary Architectures* (Ford, Parsons, Kua) définit une fitness function comme une évaluation objective de l'intégrité d'une ou plusieurs caractéristiques d'architecture. La 2e édition la présente comme l'équivalent architectural d'un test unitaire, utile pour **automatiser la gouvernance**. Dans un ART, c'est la façon la plus directe de faire d'un NFR un contrôle Built-in Quality.

| NFR | Fitness function | Ce qu'elle protège |
| --- | --- | --- |
| Le domaine reste indépendant des frameworks | Règle de dépendances vérifiée au build | Modifiabilité, testabilité |
| Les contrats suivent le format d'erreur commun | Contrôle de schéma sur chaque contrat publié | Interopérabilité |
| Le p95 d'un parcours critique reste sous le budget | Test de charge dans le pipeline | Performance |
| Aucune vulnérabilité critique connue | Analyse des dépendances | Sécurité |
| Le couplage reste sous un seuil | Métrique de complexité | Modifiabilité |

Une propriété comme « être maintenable » ne peut pas être une fitness function ; une complexité cyclomatique inférieure à cinq, oui. Ajouter une fitness function est une **enabler story d'infrastructure** : elle se planifie et se démontre comme le reste.

### Dette technique et capacity allocation

La **capacity allocation** est un garde-fou qui équilibre « new features, enablers, and technical debt » pour le PI suivant. Product Management et les System Architects « negotiate capacity allocations ». SAFe **ne fixe pas de seuil chiffré** : les pourcentages qui circulent n'ont pas de source SAFe vérifiable. Software Improvement Group note que Built-in Quality reconnaît l'importance de la qualité du code mais « stops short of defining what to measure, how to measure it ».

Le travail de l'architecte logiciel est donc de rendre la dette **négociable** :

- la rendre visible dans un registre, avec un coût de portage estimé ;
- la traduire en enablers chiffrés, avec un bénéfice attendu (délai de livraison, incidents, coût) ;
- défendre une part de capacité avant le PI Planning, pas pendant ;
- montrer en System Demo ce que la dette remboursée a permis.

Thoughtworks décrit la dette technique comme le goulot d'étranglement le plus fréquent des scale-ups, tout en notant qu'une dette **prudente** est saine en début de vie. Une source fréquente de dette est le PoC passé en production : l'enabler d'exploration doit se conclure par une décision explicite, jeter, reprendre ou durcir.

## Ce que disent les références classiques

**Richards et Ford.** Première loi : tout est un trade-off. Deuxième loi : le pourquoi compte plus que le comment. La 2e édition ajoute une troisième loi, dont la formulation n'a pas été lue **(à vérifier)**. Le premier chapitre liste huit attentes envers un architecte, de la prise de décision à la navigation du climat politique ; seules ces deux-là sont confirmées par extrait. La **pyramide de connaissance** de Mark Richards rappelle que la largeur technique compte plus que la profondeur.

**Fowler.** L'*Architectus Reloadus* prend seul les décisions importantes. L'*Architectus Oryzus* travaille avec l'équipe et l'élève pour qu'elle traite elle-même les problèmes difficiles **(à vérifier : texte non lu)**. Dans un ART, le premier présente au PI Planning une architecture que les équipes découvrent ; le second l'a construite avec elles en atelier.

**Brown.** Le « just enough » up-front design pose la structure initiale, traite les risques majeurs et donne une vision avec laquelle l'équipe peut travailler, puis la fait évoluer pendant la livraison. C'est, en d'autres mots, l'équilibre entre intentional architecture et emergent design.

## Rôle ou titre ?

| Modèle | Où on le trouve | Comment le rôle s'exerce |
| --- | --- | --- |
| **Titre explicite** | DSI de grandes entreprises en SAFe, éditeurs, industrie, ESN | Architecte rattaché à un ART, à un produit ou à une équipe |
| **Rôle sans titre** | Big tech, scale-ups | Staff et principal engineers sur une échelle technique |
| **Responsabilité d'équipe** | Équipes produit matures | Architecture partagée : ADR, advice process, enabling teams |

Will Larson (*Staff Engineer*) décrit quatre archétypes, dont **Tech Lead** et **Architect** ; ce dernier dirige un domaine critique comme une couche mince à travers plusieurs équipes. En lecture croisée, c'est proche d'un membre de l'équipe System Architect ; le Tech Lead est proche de l'architecte d'équipe. C'est une interprétation, pas une correspondance publiée. Tanya Reilly (*The Staff Engineer's Path*, 2022) structure le rôle en trois piliers : vision d'ensemble, exécution, montée en compétence des autres.

Team Topologies (Skelton et Pais) part de la loi de Conway : structure des équipes et structure du système se façonnent mutuellement. Matthew Skelton précise que toutes les équipes n'ont pas besoin d'un architecte dédié. Dans un ART, cela se lit ainsi : une équipe **stream-aligned** porte un système, une équipe **plateforme** porte le socle, et l'architecte logiciel agit souvent comme une équipe **enabling**. L'advice process d'Andrew Harmel-Law (*Facilitating Software Architecture*, 2024) laisse la décision à qui la porte, après consultation ; il se combine bien avec un rôle System Architect partagé.

## Faut-il coder ?

| Position | Argument | Risque |
| --- | --- | --- |
| Coder sur le chemin critique | Crédibilité, connaissance fine du système | L'architecte devient un goulot ; les stories l'attendent |
| Coder à côté du chemin critique | PoC, enabler stories, fitness functions, outillage | Temps pris sur la coordination du PI |
| Ne plus coder | Temps consacré au PI Planning, aux syncs, aux parties prenantes | Tour d'ivoire ; vision d'architecture déconnectée |

Simon Brown se décrit comme un architecte qui code. Red Hat propose de ne coder que les tâches critiques : structure du code, frameworks cœur, failles de sécurité. On attribue à Mark Richards une position médiane : rester hands-on hors du chemin critique **(à vérifier : aucune source primaire lue)**. Dans un ART, la deuxième ligne a un nom : l'architecte prend des **enabler stories**, et les fitness functions qu'il code sont exactement les artefacts qui rendent ses décisions durables.

## Les cadres qui définissent le rôle

| Cadre | Ce qu'il dit du rôle | Vérification |
| --- | --- | --- |
| **SAFe** 6.0 | **System Architect** au niveau de l'ART ; rôle partageable | Par résumés **(à vérifier)** |
| **ESCO** 1.2.x | Occupation « software architect », code **2512.3**, rangée chez les développeurs | Codes confirmés par le crosswalk de l'ENISA ; définition **(à vérifier)** |
| **SFIA 9**, SWDN | « Software design », réécrite en 2024 pour inclure l'architecture logicielle, niveaux 2 à 6 | Confirmé par extrait |
| **IASA** CITA-A | « Software » est l'une des cinq spécialisations | Confirmé |
| Cadre britannique | Pas de « software architect » ; le plus proche est le **technical architect** | Confirmé par extraits |
| e-CF, CWA 16458-1 | Pas de profil dédié ; le plus proche est le **Systems Architect** | Copie de travail |
| **APEC** | Fiche « Architecte développement » | Confirmé par extrait |
| **Cigref** (oct. 2025) | Pas de profil « architecte logiciel » trouvé ; le plus proche est « Architecte technique » | **(à vérifier)** |

Aucun cadre ne décrit le rôle de bout en bout. SAFe en fixe la place, pas le contenu : le cadre « identifies the need for, but does not prescribe an enterprise technology strategy », selon un livre blanc de 2020 hébergé par Scaled Agile. Le contenu vient du corpus : Richards et Ford, Bass et al., le SEI.

## Ce que l'IA change

| Constat | Source |
| --- | --- |
| La valeur de l'ingénieur se déplace vers la conception, la coordination d'agents et l'évaluation de la qualité | Rapport d'un éditeur d'outils d'IA, intérêt commercial |
| Les architectes doivent suivre des protocoles comme MCP ; l'IA n'a pas changé ce qui fait un bon logiciel | O'Reilly Radar |
| Des ADR obsolètes ou contradictoires peuvent induire en erreur les agents de code | Thoughtworks Technology Radar |
| AI-Native SAFe (2026) ajoute un rôle d'**AI Value Architect** | Scaled Agile ; sa relation avec le System Architect n'est décrite que par un tiers **(à vérifier)** |

Les inférences suivantes ne sont pas des constats mesurés. ADR et fitness functions deviennent du **contexte lisible par machine** et des garde-fous pour le code généré. Le volume de code augmente, donc la détection automatique de dérive prend de la valeur. Les systèmes à base de LLM ajoutent des NFR : évaluabilité ([evals](../fiabilite-evals/evals-llm-as-judge.md)), coût par requête, non-déterminisme, résistance à la [prompt injection](../securite-identite/prompt-injection.md), [observabilité](../fiabilite-evals/observabilite-agents.md). Ces NFR se traitent comme les autres : en scénarios, en enablers et en fitness functions.

## Application : le MCP server voyage sur un PI

Le [PoC du MCP server de réservation](../portfolio/poc-travel-mcp-server.md) sert de terrain. On l'imagine comme le système d'une équipe d'un ART « plateforme de voyage ». Le découpage ci-dessous est une illustration, pas une organisation réelle.

| Équipe de l'ART | Ce qu'elle porte |
| --- | --- |
| Réservation (stream-aligned) | Le MCP server et l'API REST sur un même noyau [hexagonal](architecture-hexagonale.md) |
| Application voyageur | Le canal d'approval hors MCP |
| Plateforme | Le moteur d'orchestration durable et le pipeline |

L'architecte solution du produit travaille avec le Product Manager de l'ART. L'architecte logiciel est l'architecte de l'équipe Réservation, et membre de l'équipe System Architect pour ce système.

### Ce qui relève de lui, ce qui remonte

| Décision | Niveau | Pourquoi |
| --- | --- | --- |
| L'approval passe par un canal hors MCP ([ADR-003](../portfolio/adr-003-approval-hors-modele.md)) | Solution | Engage l'application voyageur, l'identity provider et le MCP server, donc trois équipes |
| Un workflow durable conduit les écritures ([ADR-004](../portfolio/adr-004-orchestration-durable.md)) | Solution | Introduit un moteur partagé, porté par l'équipe plateforme |
| MCP et REST sur le même noyau ([ADR-002](../portfolio/adr-002-exposition-mcp-rest-a2a.md)) | Solution, avec l'architecte logiciel | Touche les partenaires, mais structure aussi l'intérieur du système |
| Le protocole MCP reste un adaptateur, sans règle métier | **Logiciel** | Reste dans le système ; protège testabilité et modifiabilité |
| La validation se fait dans le domaine, pas dans le schéma annoncé | **Logiciel** | Le serveur ne fait jamais confiance aux arguments |
| Le prix est revalidé avant l'insertion de l'idempotency key | **Logiciel** | Un `PRICE_CHANGED` ne bloque pas la clé |
| Une erreur métier sort en résultat d'outil, pas en erreur de protocole | **Logiciel** | Le modèle lit le code, le caractère retryable et le hint |

Les quatre dernières lignes sont des ADR de système. Elles ne passent pas en ARB, mais elles doivent être écrites : un développeur ou un agent de codage qui ne les connaît pas les défera.

### Le PI en enablers

| Enabler | Type | Découpage en stories | Démontré en System Demo par |
| --- | --- | --- | --- |
| Remplacer l'idempotency store en mémoire par une base | Architecture | Port de stockage, adaptateur base, migration, test de concurrence | Vingt rappels concurrents, une seule réservation |
| Brancher les écritures sur le workflow durable | Architecture, avec l'équipe plateforme | Adaptateur d'orchestration, reprise après panne, état `IN_PROGRESS` | Une réservation qui survit au redémarrage du service |
| Ajouter les fitness functions au pipeline | Infrastructure | Règle de dépendances, contrôle des annotations, contrôle des erreurs | Un build qui échoue sur une dépendance interdite |
| Mesurer le p95 du chemin d'écriture | Exploration | Test de charge, budget de latence, tableau de bord | Le p95 mesuré face au budget produit |

Au PI Planning, l'architecte présente ces enablers, la cible (stockage persistant, orchestration durable) et les NFR du PI. La dépendance avec l'équipe plateforme apparaît sur le board de l'ART dès le premier jour. La part de capacité se négocie avant, avec le Product Manager, contre les features de l'application voyageur.

### Les NFR en scénarios

| Attribut | Étant donné | Quand | Alors |
| --- | --- | --- | --- |
| Exactitude des écritures | Une intention approuvée | Vingt rappels concurrents arrivent avec la même clé | Une seule réservation est faite |
| Sécurité | Un agent sous prompt injection | Il tente d'approuver sa propre réservation | Aucun outil ne le permet ; l'accord naît sur le canal du voyageur |
| Intégrité | Une clé déjà utilisée | Elle revient avec un autre payload | `IDEMPOTENCY_CONFLICT`, rien n'est rejoué |
| Disponibilité perçue | Une réservation plus lente que le timeout de l'outil | L'agent attend | `IN_PROGRESS`, puis l'état réel au rappel |
| Interopérabilité | Un client MCP standard | Il liste les outils | Les annotations (`readOnlyHint`, `destructiveHint`) sont exactes |
| Modifiabilité | Le passage du PoC à la production | L'idempotency store change | Le domaine et l'application ne changent pas |

### Les fitness functions dans le pipeline

| Règle | Effet | NFR protégé |
| --- | --- | --- |
| Domaine et application ne dépendent ni du framework ni du protocole MCP | Le build échoue sur une dépendance interdite | Modifiabilité |
| Tout outil qui écrit porte `destructiveHint` | Le build échoue sur un outil mal annoté | Sécurité, interopérabilité |
| Le catalogue ne contient aucun outil d'approval | Le build échoue si un tel outil apparaît | Sécurité (ADR-003) |
| Toute erreur métier a un code, un caractère retryable et un hint | Le build échoue sur une erreur incomplète | Interopérabilité |
| Le test de concurrence sur une même clé reste vert | Bloquant en CI | Exactitude des écritures |
| Le p95 du chemin d'écriture reste sous le budget | Mesuré en continu après l'enabler d'orchestration | Performance (ADR-004) |

Ces contrôles ne sont pas tous implémentés dans le PoC. Ce sont ceux qu'un architecte logiciel ajouterait avant d'ouvrir le système aux autres équipes du train, ou à des agents de codage. Le même raisonnement vaut pour l'[assistant de pré-consultation](../cas-usage-pre-consultation/architecture.md), dont les NFR dominants sont la sécurité des données de santé et l'évaluabilité.

## Pièges

| Piège | Pourquoi c'est un problème | À la place |
| --- | --- | --- |
| Écrire que l'entreprise « fait du SAFe » sans préciser | Le cadre est presque toujours adapté | Demander quels événements et quels rôles existent vraiment |
| Présenter au PI Planning une architecture que les équipes découvrent | Architectus Reloadus : les équipes contournent | Ateliers de conception pendant le PI, vision construite avec elles |
| Ne planifier aucun enabler d'architecture | Le runway s'use sans se renouveler | Une part de capacité négociée avant chaque PI |
| Négocier la dette pendant le PI Planning | Trop tard : la capacité est déjà promise | Registre de dette chiffré, présenté au Product Manager en amont |
| Citer un pourcentage « SAFe » pour la dette | SAFe n'en fixe pas | Partir des coûts de portage mesurés |
| Écrire des NFR qui ne se vérifient pas | Built-in Quality reste un vœu | Scénarios chiffrés, puis fitness functions |
| Laisser un enabler d'exploration sans conclusion | Le PoC part en production | Décider : jeter, reprendre ou durcir |
| Prendre du code sur le chemin critique | L'architecte devient le goulot du train | Enabler stories, outillage, fitness functions |
| Monter au niveau solution sans le dire | Décision multi-équipes prise sans l'architecte solution | Critère du rayon d'impact |
| Confondre System Architect et Solution Architect de SAFe | Le second opère sur plusieurs ARTs | Demander : ART ou Solution Train ? |

## Questions d'entretien

1. **Où se situe l'architecte logiciel dans un ART ?** System Architect, seul ou en équipe, ou architecte d'une équipe agile ; puis la frontière avec l'architecte solution du produit et le critère du rayon d'impact.
2. **Que faites-vous au PI Planning ?** Préparer les enablers et la capacité en amont, présenter la vision d'architecture et les NFR, aider au découpage, signaler les dépendances.
3. **Comment financez-vous la dette technique ?** Registre chiffré, enablers avec bénéfice attendu, capacity allocation négociée avec le Product Manager ; SAFe ne donne pas de seuil.
4. **Comment un NFR devient-il vérifiable ?** Un scénario chiffré, puis une fitness function dans le Continuous Delivery Pipeline.
5. **Intentional architecture ou emergent design ?** Les deux : l'une pose la direction et les risques majeurs, l'autre fait évoluer le design pendant la livraison ; ensemble, ils étendent le runway.
6. **Citez un trade-off sur un attribut de qualité.** Les deux attributs en tension, le scénario, ce qui a été sacrifié et pourquoi.
7. **Codez-vous encore ?** Oui, hors du chemin critique : enabler stories, PoC, fitness functions.
8. **Que pensez-vous de SAFe ?** Cadre le plus répandu à l'échelle, souvent adapté ; critiqué par Thoughtworks et Marty Cagan. Ce qui compte est ce que l'entreprise en applique.
9. **Qu'est-ce qui change quand le système contient un LLM ?** De nouveaux NFR (évaluabilité, coût par requête, non-déterminisme, prompt injection) et des garde-fous qui servent aussi aux agents de codage.

## Voir aussi

- [Architecte solution](architecte-solution.md) : l'architecte du produit, binôme du Product Manager.
- [Architecte d'entreprise](architecte-entreprise.md) : le rôle voisin, à l'échelle du portefeuille.
- [Glossaire](../glossaire.md) : ART, PI, enabler, architectural runway.
- [Le modèle C4](c4.md), [ADR](adr.md) et [arc42](arc42.md) : les vues, les décisions et le gabarit du système.
- [Architecture hexagonale](architecture-hexagonale.md) : la structure qui rend le cœur testable.
- [Event Storming](event-storming.md) et [Example Mapping](example-mapping-bdd.md) : des ateliers de conception collaboratifs.
- [PoC du MCP server voyage](../portfolio/poc-travel-mcp-server.md) : le système qui sert d'application.

## Sources

Les sources ont été consultées les 12 et 13 décembre 2026, par extraits de moteur de recherche. Aucune n'a pu être lue en entier : scaledagileframework.com, framework.scaledagile.com, scrum.org, oreilly.com, martinfowler.com, staffeng.com et le portail ESCO n'étaient pas accessibles directement.

**SAFe : rôles et pratiques**

- Scaled Agile, « What's new in SAFe 6.0 », 2023 : <https://scaledagileframework.com/whats-new-in-safe-6-0>
- Scaled Agile, « Say hello to SAFe 6.0 », 2023 : <https://scaledagileframework.com/blog/say-hello-to-safe-6-0/>
- Scaled Agile, « System Architect », s.d. : <https://scaledagileframework.com/system-architect>
- Scaled Agile, « Solution Architect », s.d. : <https://www.scaledagileframework.com/solution-architect>
- Scaled Agile, « Enterprise Architect », s.d. : <https://scaledagileframework.com/enterprise-architect>
- Seibert Group, « System Architect Using Scaled Agile Framework (SAFe) », s.d. : <https://seibert.group/blog/en/system-architect-using-scaled-agile-framework-safe/>
- Scaled Agile, « Agile Architecture », s.d. : <https://www.scaledagileframework.com/agile-architecture/>
- Scaled Agile, « Architectural Runway », s.d. : <https://www.scaledagileframework.com/architectural-runway>
- Scaled Agile, « Enablers », s.d. : <https://scaledagileframework.com/enablers>
- Scaled Agile, glossaire (capacity allocation) : <https://scaledagileframework.com/glossary>
- Scaled Agile, « Nonfunctional Requirements », s.d. : <https://scaledagileframework.com/nonfunctional-requirements>
- Scaled Agile, « Built-in Quality », s.d. : <https://scaledagileframework.com/built-in-quality>
- Scaled Agile, « Continuous Delivery Pipeline », s.d. : <https://scaledagileframework.com/continuous-delivery-pipeline>
- Scaled Agile, « Release on Demand », s.d. : <https://scaledagileframework.com/release-on-demand/>
- Scaled Agile, « PI Planning », s.d. : <https://scaledagileframework.com/pi-planning>
- Scaled Agile, « System Demo », s.d. : <https://scaledagileframework.com/system-demo/>
- Scaled Agile, « ART and Solution Train Backlogs », s.d. : <https://scaledagileframework.com/ART-and-solution-train-backlogs>
- *SAFe Coaches Handbook*, Packt, 2021, chap. « Day-to-Day – System Architect » : <https://packtpub.com/en-in/product/safe-coaches-handbook-9781839210457/chapter/chapter-7-release-trains-day-to-day-9/section/day-to-day-system-architect-ch09lvl1sec53>
- Software Improvement Group, sur SAFe et la qualité du code : <https://softwareimprovementgroup.com/blog/safe-agile-framework/>
- The Feld Group Institute et Scaled Agile, livre blanc, 2020 : <https://v45.scaledagileframework.com/wp-content/uploads/delightful-downloads/2020/02/TFGI-and-SAI-White-Paper-FINAL.pdf>
- Scaled Agile, « AI-Native SAFe is the Operating Model for the AI-Native Organization », 2026 : <https://framework.scaledagile.com/blog/ai-native-safe-is-the-operating-model-for-the-ai-native-organization>
- Scaled Agile, « AI-Native SAFe Session 3: AI-Native Teams, Roles, and ARTs », 2026 : <https://framework.scaledagile.com/blog/ai-native-safe-session-3-ai-native-teams-roles-and-arts>
- Moovijob, offre « System architect », Hays Luxembourg : <https://www.moovijob.com/offres-emploi/hays-luxembourg/system-architect-mf-76624>
- Free-Work, offre « Architecte produit », 2026 : <https://www.free-work.com/fr/tech-it/job-mission/architecte-de-base-de-donnees/architecte-produit-4>

**SAFe : adoption et critiques**

- Agility PR, résumé du 16e State of Agile, 2022 : <https://www.agilitypr.com/pr-news/public-relations/2022-state-of-agile-adoption-spreads-to-marketing-but-lack-of-leadership-is-limiting-its-success/>
- Scrum.org, « How State of Agile has evolved over 17 reports » : <https://www.scrum.org/resources/blog/how-state-agile-has-evolved-over-17-reports>
- Scrum.org, « 18th State of Agile Report » : <https://www.scrum.org/resources/blog/18th-state-agile-report>
- Breeze, « Agile statistics (2026) » : <https://www.breeze.pm/articles/agile-statistics>
- Scaled Agile, « Why SAFe » : <https://scaledagile.com/what-is-safe/why-safe>
- Intellyx : <https://intellyx.com/?p=29104>
- Le Monde Informatique, « SAFe poursuit son déploiement au sein des entreprises françaises », 2020 : <https://www.lemondeinformatique.fr/actualites/lire-safe-poursuit-son-deploiement-au-sein-des-entreprises-francaises-78840.html>
- Le Monde Informatique, « Framework SAFe : deux banques françaises témoignent », 2021 : <https://www.lemondeinformatique.fr/actualites/lire-framework-safe-deux-banques-francaises-temoignent-83184.html>
- Société Générale Securities Services, 2023 : <https://securities-services.societegenerale.com/en/insights/views/news/safe-agile-framework-enabling-group-societe-generalees-teams-aligned-common-approach>
- Scaled Agile, étude de cas ministère de l'Intérieur : <https://scaledagile.com/case_study/french-ministry-of-interior/>
- InfoQ FR, Michel Levaslot, agilité à l'échelle à la DSI Pôle emploi : <https://www.infoq.com/fr/presentations/agilite-a-l-echelle-a-la-dsi-pole-emploi-michel-levaslot>
- Thoughtworks Technology Radar, « SAFe » : <https://www.thoughtworks.com/radar/techniques/safe>
- Marty Cagan, « Agile and the product model », SVPG : <https://www.svpg.com/agile-the-product-model>
- Scrum.org, « Can Scrum and agility be scaled » : <https://www.scrum.org/resources/blog/can-scrum-and-agility-be-scaled-and-whats-best-way-do-it>

**Références sur le rôle**

- Mark Richards, Neal Ford, *Fundamentals of Software Architecture*, 2e éd., O'Reilly, mars 2025 : <https://www.oreilly.com/library/view/fundamentals-of-software/9781098175504/>
- Mark Richards, la pyramide de connaissance, O'Reilly Radar : <https://www.oreilly.com/radar/?p=1450>
- Len Bass, Paul Clements, Rick Kazman, *Software Architecture in Practice*, 4e éd., 2021 : <https://sei.cmu.edu/library/software-architecture-in-practice-fourth-edition/>
- SEI, *Architecture Tradeoff Analysis Method* : <https://sei.cmu.edu/library/architecture-tradeoff-analysis-method-collection/>
- Martin Fowler, « Who Needs an Architect? », *IEEE Software*, 2003 : <https://martinfowler.com/ieeeSoftware/whoNeedsArchitect.pdf>
- Simon Brown, propos rapportés par InfoQ, 2014 : <https://www.infoq.com/news/2014/05/minimal-architecture-design/>
- Neal Ford, Rebecca Parsons, Patrick Kua, *Building Evolutionary Architectures*, 2e éd., chapitre 2 : <https://oreilly.com/library/view/building-evolutionary-architectures/9781492097532/ch02.html>
- Tim Cochran, « Bottleneck #01: Tech Debt », martinfowler.com : <https://www.martinfowler.com/articles/bottlenecks-of-scaleups/01-tech-debt.html>
- Red Hat, du développeur à l'architecte : <https://www.redhat.com/en/blog/it-career-developer-architect-lessons>
- Will Larson, *Staff engineer archetypes* : <https://lethain.com/staff-engineer-archetypes/>
- Tanya Reilly, *The Staff Engineer's Path*, O'Reilly, 2022 : <https://www.oreilly.com/library/view/the-staff-engineers/9781098118723/>
- InfoQ, podcast avec Matthew Skelton : <https://www.infoq.com/podcasts/software-architecture-team-topologies>
- Andrew Harmel-Law, *Facilitating Software Architecture*, O'Reilly, 2024 : <https://www.oreilly.com/library/view/facilitating-software-architecture/9781098151850/>

**Cadres et référentiels**

- ENISA, crosswalk ESCO–ECSF, décembre 2024 : <https://www.enisa.europa.eu/sites/default/files/2024-12/esco-ecsf-crosswalk.pdf>
- SFIA 9, compétence SWDN : <https://sfia-online.org/en/skillcode/9/SWDN>
- IASA Global, Software Architecture : <https://www.iasaglobal.org/software-architecture>
- UK Government, *Technical architect* : <https://ddat-capability-framework.service.gov.uk/role/technical-architect>
- CEN, CWA 16458-1:2018 (copie de travail) : <https://www.myecole.it/biblio/wp-content/uploads/2020/11/CWA_Part_1_EU_ICT_PROFESSIONAL_ROLE_PROFILES.pdf>
- APEC, fiche « Architecte développement » : <https://www.apec.fr/tous-nos-metiers/informatique/architecte-developpement.html>
- Cigref, *Nomenclature des profils métiers du SI*, octobre 2025 : <https://www.cigref.fr/wp/wp-content/uploads/2025/10/Cigref_Nomenclature_des_profils_metiers_SI-octobre-2025.pdf>

**Évolution avec l'IA**

- Anthropic, *2026 Agentic Coding Trends Report* (source éditeur) : <https://claude.com/resources/guides/2026-agentic-coding-trends-report/foundation-trends-the-tectonic-shift>
- O'Reilly Radar, « Signals for 2026 » : <https://www.oreilly.com/radar/signals-for-2026/>
- Thoughtworks Technology Radar, *Lightweight Architecture Decision Records* : <https://www.thoughtworks.com/en-us/radar/techniques/lightweight-architecture-decision-records>
- businesstechnavigator.com, analyse d'AI-Native SAFe, 2026 : <https://businesstechnavigator.com/news/ai-native-safe-scaled-agile-framework-2026>
