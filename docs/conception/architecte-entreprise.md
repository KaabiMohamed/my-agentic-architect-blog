---
title: "L'architecte d'entreprise en grande organisation SAFe"
sidebar_label: Architecte d'entreprise
sidebar_position: 10.5
description: "L'Enterprise Architect de SAFe au niveau du portefeuille : Lean Portfolio Management, epics et enablers, guardrails, architectural runway, lien avec les architectes produit des ART, ce que SAFe ne couvre pas (FinOps, obsolescence, modernisation), DORA, outils, critiques et référentiels."
---

# L'architecte d'entreprise en grande organisation SAFe : portefeuille, epics et guardrails

L'architecte d'entreprise ne conçoit pas de produits. Il décide de ce que le patrimoine technique du portefeuille doit devenir, fixe les règles que les trains respectent et tient la carte qui permet de savoir où l'on est. Dans une grande entreprise française organisée en SAFe, il siège au niveau du **portefeuille**, à côté du Lean Portfolio Management, pendant que des architectes rattachés aux **produits** et aux **ART** conçoivent. Cette fiche décrit ce rôle. Elle complète les fiches [Architecte solution](architecte-solution.md) et [Architecte logiciel](architecte-logiciel.md), et ne reprend pas la méthode [TOGAF](togaf.md). Les termes SAFe sont définis dans le [glossaire](../glossaire.md).

:::tip En bref
- Dans SAFe, l'**Enterprise Architect** établit la vision, la stratégie et la feuille de route technologiques du **portefeuille**. Il ne répond pas de la livraison d'un produit.
- Ses leviers SAFe : les **strategic themes** qu'il aide à façonner, les **enabler epics** dont il est souvent l'**Epic Owner**, l'**architectural runway** à l'échelle du portefeuille, et les **guardrails** du Lean budget.
- Ses leviers hors SAFe : la **carte des capacités**, la **rationalisation** (TIME), les **principes et standards**, le **référentiel EA**.
- Il outille les architectes produit (**System Architect** par ART, **Solution Architect** par Solution Train) : exigences transverses, standards devenus **capacités de plateforme**, trajectoires du patrimoine consolidées.
- SAFe ne prescrit **pas de stratégie technologique** : FinOps, obsolescence et modernisation du patrimoine se comblent par des pratiques d'architecture d'entreprise classiques.
- SAFe est le cadre d'agilité à l'échelle **le plus répandu** en grande entreprise, mais il est souvent adapté et rarement appliqué en entier.
- Dans la finance de l'UE, **DORA** fait du référentiel EA une source de conformité.
:::

:::note Niveau de preuve
Les sources ont été consultées en décembre 2026, surtout par extraits de recherche. Les sites de Scaled Agile, de l'Open Group, de SFIA, du Cigref, de Gartner et d'EUR-Lex n'ont pas pu être lus directement : les définitions SAFe viennent d'extraits cités par les moteurs de recherche. Les points rapportés sans extrait cité, ou non relus dans la source primaire, sont marqués **(à vérifier)**.
:::

## Le contexte : SAFe en grande entreprise

« Tout le monde est en SAFe » ne se défend pas. Ce qui se défend : **SAFe est le cadre d'agilité à l'échelle le plus répandu dans les grandes entreprises, en France comme ailleurs, souvent adapté et rarement appliqué en entier.** C'est le contexte de cette fiche.

| Mesure | Chiffre | Limite |
| --- | --- | --- |
| State of Agile, 15e édition (2021) | SAFe cité par 37 % des répondants | Répondants auto-sélectionnés, enquête d'un éditeur d'outils |
| State of Agile, 16e édition (2022, 3 220 répondants) | 53 %, devant Scrum@Scale (28 %) | Idem |
| State of Agile, 17e édition (2024, 788 répondants) | 26 % selon deux sources secondaires **(à vérifier)** | Absent des communiqués ; baisse surprenante |
| State of Agile, 18e édition (octobre 2025) | 44 %, « down from 53% at its peak » | Sources secondaires |
| Scaled Agile | SAFe chez « 70 of the Fortune 100 » ; ailleurs « 70% of Fortune 100 companies have certified SAFe professionals » | Déclaratif ; deux mesures différentes ; usage souvent départemental selon Intellyx |
| France, Le Monde Informatique | 34 entreprises revendiquant SAFe ou certains de ses concepts en 2018, 73 en 2020 | Déclarations publiques |
| France, Ippon (2021) | « Plus de 85 grandes entreprises françaises » | Chiffre d'un cabinet |

Les témoignages français confirment l'adoption et sa forme adaptée. Société Générale présente SAFe comme un cadre commun d'alignement, tout en préférant « a patchwork of proven practices » ; son programme Agile@Scale s'inspire de SAFe et de Spotify. BNP Paribas (banque de détail en France) a témoigné de sa mise en œuvre de SAFe et de ses limites en 2021. France Travail livrerait environ 70 % de sa production logicielle via des ART, et le Ministère de l'Intérieur a ouvert une « station » SAFe for Government ; ces deux cas sont publiés par Scaled Agile, source intéressée.

**Version du cadre.** Core SAFe en est à la version 6.0, sortie en mars 2023 **(à vérifier)**. Depuis la 6.0, le **PI (Planning Interval)** remplace le Program Increment : c'est le cycle de planification commun d'un ART. En juin 2026, Scaled Agile a publié **AI-Native SAFe** **(à vérifier)**, qui, selon l'éditeur, « does not replace Core SAFe ».

## Le rôle en une phrase

Selon SAFe, l'Enterprise Architect est « responsible for establishing the portfolio's technology vision, strategy, and roadmap ». En pratique, il **relie les strategic themes au patrimoine technique** : il décrit ce que le portefeuille doit savoir faire, ce qui le réalise aujourd'hui, ce que cela doit devenir, et il fixe les règles qui gardent l'ensemble cohérent pendant que les trains livrent.

| Mot | Ce qu'il signifie | Ce qu'il exclut |
| --- | --- | --- |
| **Portefeuille** | Les value streams, les trains et le patrimoine qu'ils partagent | Un ART isolé, qui a son System Architect |
| **Vision technologique** | Cible à 3 à 5 ans, principes, standards, cycle de vie | La conception d'un produit |
| **Enabler epics** | Le travail d'architecture assez gros pour passer par le portfolio Kanban | Les enablers d'un ART, priorisés par son Product Management |
| **Trajectoire** | Runway, transitions, rationalisation du patrimoine | Le planning d'un PI |

## Trois architectes, trois niveaux

SAFe définit trois rôles d'architecte, un par niveau de configuration **(à vérifier)**. Les trois rôles produit ont été revus en 6.0, qui sépare « System Architect/Engineering » et « Solution Architect/Engineering ».

| | Enterprise Architect | Solution Architect | System Architect |
| --- | --- | --- | --- |
| Niveau SAFe | Portefeuille | Solution Train (Large Solution) | ART (Essential) |
| Définition | Vision, stratégie et feuille de route technologiques du portefeuille | « Shared technical and architectural vision for a Solution Train » | Vision technique et architecturale partagée pour un ART **(à vérifier)** |
| Partenaires | Lean Portfolio Management, Epic Owners, Business Owners | Solution Management, qui porte la Solution Intent | Product Management et RTE **(à vérifier)** |
| Backlog d'influence | Portfolio Kanban : enabler epics | Solution Train Backlog | ART Backlog, capacity allocation négociée avec Product Management |
| Rendez-vous | Strategic Portfolio Review, PI Planning, communautés de pratique | Architect Sync, PI Planning | PI Planning (vision d'architecture le jour 1), ART Sync, System Demo |
| Horizon | 3 à 5 ans | Plusieurs PI | Le PI suivant et le runway |

Dans l'usage français, le System Architect d'un ART est souvent appelé **architecte produit** ou architecte solution du produit. Des offres d'emploi le décrivent comme garant de l'architecture fonctionnelle, applicative et data d'un produit, présent aux PI Planning et aux réunions SAFe de la DSI. Selon Gartner, en modèle produit, « product architects must support the emergent design required for agile delivery ».

Le chercheur Svyatoslav Kotusev range les artefacts d'architecture d'entreprise en six types (modèle **CSVLOD**) : les **règles** (Considerations, Standards), les **structures** (Visions, Landscapes) et les **changements** (Outlines, Designs). L'architecte d'entreprise produit surtout les quatre premiers ; les Outlines et Designs, propres à une initiative, reviennent aux architectes produit.

## Dans le portefeuille SAFe

[![L'architecte d'entreprise dans un portefeuille SAFe, en quatre bandes de haut en bas : la stratégie, où les strategic themes définis avec le Lean Portfolio Management sont traduits en carte des capacités ; le portefeuille, avec le portfolio Kanban qui porte les business epics (Lean business case), les enabler epics dont l'architecte d'entreprise est souvent Epic Owner, et les Lean budgets avec leurs guardrails ; la vision technologique, avec l'architectural runway du portefeuille et la trajectoire du patrimoine (tolérer, investir, migrer, éliminer) que construisent les enabler epics ; les produits et trains (deux ART avec leur System Architect, un Solution Train avec son Solution Architect), qui reçoivent principes, NFR et runway et font remonter leurs trajectoires produit. À droite, les garde-fous : principes et standards, plateformes communes qui transforment les standards en capacités, référentiel EA qui répond aux cartographies exigées par le risque et la conformité (DORA, BCE, AI Act), revue d'architecture réservée à l'irréversible, au transverse et au coûteux. En bas, un horizon va du PI en cours à la vision à 3 à 5 ans](/img/schemas/role-architecte-entreprise.drawio.svg)](pathname:///img/schemas/role-architecte-entreprise.drawio.svg)

*L'architecte d'entreprise tient la chaîne qui va des strategic themes aux trains ; chaque train conçoit son produit avec son architecte, sous les garde-fous.*

| Mécanisme SAFe | Ce que fait l'architecte d'entreprise |
| --- | --- |
| **Strategic themes** | Les façonne avec le LPM : un thème comme « ouvrir nos offres aux agents IA » a une traduction technologique |
| **Portfolio Kanban** | Aide le LPM à découvrir les epics, avec Business Owners, Product et Solution Management et Epic Owners |
| **Business epics** | Évalue leur impact sur le patrimoine dans le **Lean business case** : dépendances, runway manquant, applications à retirer |
| **Enabler epics** | Les crée et en est souvent l'Epic Owner : « Enterprise Architects typically act as Epic Owners for Enabler epics » |
| **Architectural runway** | Mène la stratégie de construction et d'entretien du runway à l'échelle du portefeuille |
| **Guardrails** | Défend la part du budget consacrée aux enablers et à la dette via la capacity allocation |
| **PI Planning** | Participe ; une version ancienne de SAFe le citait parmi les présentateurs possibles de la vision d'architecture |

Les **quatre guardrails** du Lean budget sont l'investissement par horizon, la capacity allocation, l'approbation des initiatives significatives et l'implication continue des Business Owners. Les deux premiers sont ceux où l'architecte d'entreprise pèse le plus : l'horizon dit combien va au patrimoine de demain, la capacity allocation équilibre « new features, enablers, and technical debt ».

Un epic s'arrête quand le LPM le retire du Kanban ou quand le MVP invalide l'hypothèse du Lean business case. Un enabler epic doit donc lui aussi formuler une hypothèse mesurable : « retirer l'ancien moteur de tarification réduit le délai de mise en marché des offres », pas « moderniser la tarification ».

SAFe distingue quatre types d'enablers : **exploration**, **architecture** (le runway), **infrastructure** (CI/CD, environnements) et **compliance** (V&V, documentation, soumissions réglementaires). Ils existent à tous les niveaux du backlog **(à vérifier)**. SAFe conseille d'organiser ce travail pour que le système continue de fonctionner « for most of the time on the old architecture or infrastructure » : c'est la logique des architectures de transition.

## Ce qu'il produit

SAFe nomme le rôle mais ne liste pas ses livrables. Le tableau est une synthèse de SFIA, de la CWA européenne et des outils du marché, reliée aux mécanismes SAFe.

| Livrable | Question | Type CSVLOD | Où il sert dans SAFe |
| --- | --- | --- | --- |
| Carte des capacités | Que doit savoir faire l'entreprise ? | Vision | Strategic themes, découpage des value streams et des ART |
| Paysage applicatif | Quelles applications réalisent quelles capacités ? | Landscape | Lean business case, dépendances entre trains |
| Rationalisation (TIME) | Que garder, faire évoluer, remplacer, retirer ? | Landscape | Enabler epics, horizons d'investissement |
| Cible et transitions | Où va-t-on, par quels états stables ? | Vision | Architectural runway du portefeuille |
| Principes et standards | Quelles règles chaque train respecte-t-il ? | Considerations, Standards | NFR transverses, Definition of Done |
| Cycle de vie technologique | Quoi adopter, contenir, retirer ? | Standards | Enablers d'infrastructure, plateformes |
| Registre des dérogations | Quelle dette s'accumule ? | Landscape | Capacity allocation, revue de portefeuille |

### La carte des capacités, pivot du dialogue

Une capacité décrit **ce que** l'entreprise fait (« gérer une réservation », « encaisser un paiement »), pas **comment** ni **qui**. Elle change peu quand l'organisation change, ce qui en fait le langage commun entre le LPM et la DSI. En SAFe, elle sert aussi à vérifier le découpage : une capacité éclatée entre trois ART, ou un ART qui porte dix capacités sans lien, se voit sur la carte.

### La rationalisation : le modèle TIME

Le modèle **TIME** de Gartner classe chaque application selon son adéquation fonctionnelle et technique.

| Décision | Fonctionnel | Technique | Traduction en SAFe |
| --- | --- | --- | --- |
| **Tolerate** | Faible | Bonne | Maintien minimal, pas d'epic |
| **Invest** | Bonne | Bonne | Features du train qui porte l'application |
| **Migrate** | Bonne | Faible | Enabler epic de migration, transitions par PI |
| **Eliminate** | Faible | Faible | Enabler epic de décommissionnement |

Les praticiens y ajoutent souvent la sécurité, la sensibilité des données et l'éligibilité au cloud. La définition primaire de Gartner est payante : les descriptions publiques viennent d'éditeurs d'outils.

## Le lien avec les architectes produit

Le System Architect d'un ART répond de son produit. L'architecte d'entreprise répond de ce que les produits partagent. Le lien se fait dans les deux sens.

| Ce qui descend vers les trains | Ce qui remonte vers le portefeuille |
| --- | --- |
| Principes avec leurs implications | Principes qui ne tiennent plus sur le terrain |
| Exigences transverses : NFR de sécurité, de résilience, de traçabilité, de conformité | NFR propres au produit, qui enrichissent le socle commun |
| Standards et cycle de vie technologique | Demandes de dérogation, avec plan de remédiation |
| Runway du portefeuille : plateformes, socles d'intégration | Besoins de runway découverts en PI Planning |
| Enabler epics découpés en features d'ART | Trajectoire du patrimoine du produit : quoi retirer, migrer, quand |

### Des standards transformés en capacités de plateforme

Un standard que chaque train doit réimplémenter sera contourné. La pratique qui fonctionne est de le transformer en **capacité de plateforme** : un pipeline CI/CD qui embarque les contrôles, une passerelle d'API qui impose l'authentification, une model gateway qui mesure les coûts. Le standard devient le chemin le plus court. SAFe range ce travail dans les enablers d'infrastructure ; la décision de mutualiser, et ce qui en est exempté, revient à l'architecte d'entreprise. C'est une pratique d'architecture, pas une prescription SAFe.

### Des trajectoires consolidées

Chaque architecte produit tient la trajectoire de son patrimoine : versions à monter, composants à retirer, dette à résorber. L'architecte d'entreprise les **consolide** : deux trains qui migrent la même base de données doivent le savoir, un socle retiré par l'un ne doit pas être adopté par l'autre. La consolidation alimente les enabler epics et les horizons d'investissement.

### Les rendez-vous

| Moment | Rôle de l'architecte d'entreprise |
| --- | --- |
| Avant le PI Planning | Vérifie que les enablers transverses sont dans les backlogs ; le System Architect négocie la capacity allocation avec Product Management |
| [PI Planning](../glossaire.md) | Participe ; porte les sujets qui traversent plusieurs trains |
| Architect Sync (Solution Train) | Arbitre les interfaces et les choix communs entre System Architects |
| Communautés de pratique | Fait vivre les principes et recueille ce qui ne marche pas |
| Strategic Portfolio Review | Présente l'état du runway, des enabler epics et de la dette |

Sa présence au Portfolio Sync et son rôle à l'Inspect & Adapt ne sont pas décrits dans les sources trouvées. Gartner décrit en 2025 comment les architectes d'entreprise peuvent soutenir les équipes produit même sans autorité formelle **(à vérifier)**.

## Ce que SAFe ne couvre pas

Un livre blanc de 2020 hébergé par Scaled Agile le dit : SAFe « identifies the need for, but does not prescribe an enterprise technology strategy ». Les entreprises comblent ces vides avec l'architecture d'entreprise classique.

| Sujet | Ce que dit SAFe | Comment les entreprises le comblent |
| --- | --- | --- |
| **Stratégie de modernisation** | Rien de prescrit | Cible et transitions, TIME, enabler epics de migration |
| **Obsolescence** (fin de support, montées de version) | Aucun article dédié ; relève indirectement des enablers | Cycle de vie technologique dans le référentiel EA, alertes de fin de support, part réservée de capacity allocation |
| **FinOps, coût d'exploitation** | Lean budgets par value stream ; rien sur le coût unitaire d'exploitation | Pratique FinOps hors SAFe, coût par produit rapporté en revue de portefeuille |
| **Dette technique** | Citée dans la capacity allocation, sans seuil ni mesure | Registre des dérogations, indicateurs de qualité de code |
| **Résilience** | NFR, Release on Demand (stabilité, télémétrie) ; pas de doctrine SRE ni de PRA | Exigences DORA, standards de résilience, tests de reprise |
| **Part à réserver aux enablers** | Aucun pourcentage | Négociée par portefeuille ; un chiffre de 10 à 15 % circule sans source SAFe |

Software Improvement Group note que Built-in Quality reconnaît l'importance de la qualité du code mais « stops short of defining what to measure, how to measure it ». Aucune source trouvée ne décrit FinOps, obsolescence et résilience comme des activités SAFe de l'architecte : ce sont des **retours d'expérience**, pas du SAFe.

## Organisation

### Une pyramide fédérée, calée sur SAFe

| Niveau | Rôle | Correspondance SAFe |
| --- | --- | --- |
| Chief architect, head of EA | Cible d'ensemble, lien avec la direction | Souvent au LPM |
| Architectes d'entreprise | Principes, standards, cartes, enabler epics | Enterprise Architect d'un portefeuille |
| Architectes de domaine ou de plateforme | Cible d'un domaine ou d'un socle commun | Solution Architect, ou architecte d'un ART plateforme |
| Architectes produit | Conception sous les garde-fous | System Architect d'un ART |

Ce découpage est une **synthèse**. Il est cohérent avec TOGAF G249 (Enterprise, Segment, Solution et Chief Architect). Forrester parle d'un modèle « toujours en cours de fédération » et relève des unités d'architecture dédiées dans 46 % des organisations en 2022, 69 % en 2025 (résumé public seul). Dans les banques, des praticiens décrivent un partage net : les architectes produit et plateforme décident au quotidien, l'architecte d'entreprise garde le transverse, le risqué et le coûteux.

Le rattachement varie : environ 40 % des heads of EA reporteraient au CEO selon Gartner en 2025 **(à vérifier)**. En France, le rattachement à la DSI reste vraisemblablement le plus courant, mais c'est une inférence.

### Les interfaces

| Interlocuteur | Sujet | Apport de l'architecte d'entreprise |
| --- | --- | --- |
| Lean Portfolio Management | Strategic themes, budgets, epics | Carte des capacités, impact patrimoine, enabler epics |
| Business Owners | Valeur, conformité, ROI d'une solution | Risques techniques et dette de leur périmètre |
| Product et Solution Management | Backlogs, WSJF | Enablers transverses à prioriser |
| System et Solution Architects | Conception des produits | Principes, NFR, plateformes, avis sur les dérogations |
| RSSI, risque, conformité | DORA, AI Act | Inventaires, cartes de dépendances |
| CDO, achats | Données, fournisseurs | Sources de vérité, lien application-fournisseur-contrat |

## Gouvernance : des guardrails plutôt que des comités

SAFe gouverne par les **guardrails** et le flux du Kanban, pas par un comité qui valide chaque projet. Les mécanismes décrits sur la [page TOGAF](togaf.md) (principes, dérogations, comité) ne disparaissent pas, ils changent de place.

| Mécanisme | Position de l'architecte d'entreprise | Position de l'architecte produit |
| --- | --- | --- |
| Principes | Les écrit, les révise | Les applique, signale ceux qui ne tiennent plus |
| Standards et cycle de vie | Les tient à jour, les pousse en plateforme | Choisit dans le catalogue ou demande une exception |
| Revue d'architecture | La réserve à l'irréversible, au transverse, au coûteux | Y présente les décisions qui sortent de son ART |
| Dérogations | Fixe l'échéance, tient le registre | Demande, avec un plan de remédiation |

Un principe ne vaut que par ses **implications** : « le system of record décide, l'agent propose » n'a d'effet que s'il dit ce qu'un train n'a pas le droit de faire. Un résumé Gartner de juin 2026 juge la gouvernance par comité inefficace face au rythme de l'IA **(à vérifier)**. Les secteurs régulés gardent un comité formel, mais les standards deviennent des contrôles automatiques dans les pipelines.

## Réglementation : ce que DORA et la BCE attendent

Dans la banque et l'assurance de l'UE, la réglementation a donné aux cartographies une force qu'elles n'avaient pas. SAFe range ces travaux dans les enablers de **compliance** ; leur contenu vient du référentiel EA.

| Texte | Ce qu'il exige | Livrable d'architecture |
| --- | --- | --- |
| **DORA**, règlement (UE) 2022/2554, applicable depuis le 17 janvier 2025, **art. 8(1)** | Identifier, classer et documenter les fonctions métier soutenues par les TIC et les actifs | Carte des capacités, paysage applicatif, inventaire |
| DORA, **art. 8(4) et 8(5)** | Cartographier les actifs critiques et leurs interdépendances ; documenter les dépendances aux prestataires | Cartes de dépendances, flux |
| DORA, **art. 28(3)**, règlement d'exécution (UE) 2024/2956 | Registre d'information des accords avec les prestataires TIC tiers | Lien application, fournisseur, contrat |
| Règlement délégué (UE) 2024/1774 | Classification des actifs | Typologie du référentiel |
| **EBA/GL/2019/04**, modifiées le 11 février 2025 | Restent applicables hors DORA | Selon le statut de l'entité |
| **BCBS 239**, principe 2, guide **BCE RDARR** (mai 2024) | Architecture de données intégrée, lineage complet | Modèle de données d'entreprise, lineage |

Les commentaires de cabinets précisent que DORA vise les dépendances qui comptent pour les fonctions critiques ou importantes, pas chaque connexion. La newsletter de supervision BCE de février 2025 cite l'**infrastructure informatique fragmentée** parmi les causes du retard de remédiation : un constat d'architecture, formulé par un superviseur.

:::caution Une inférence, pas une obligation nominative
Aucun de ces textes ne nomme l'architecte d'entreprise. L'obligation pèse sur l'entité et son organe de direction. Une banque qui a un référentiel EA l'utilise comme source ; une banque qui n'en a pas reconstruit les mêmes données dans un tableur de conformité, avec le risque d'une seconde vérité. En SAFe, la tentation est de laisser chaque ART tenir sa propre cartographie : la consolidation au niveau du portefeuille reste nécessaire.
:::

## Outils et notation

La notation de référence est **ArchiMate 3.2** (The Open Group, octobre 2022). Un successeur présenté comme une simplification radicale est en préparation **(à vérifier)**. ArchiMate sert au portefeuille (capacités, paysages, cible, transitions) ; le [modèle C4](c4.md) sert aux produits ; les deux se complètent.

| Catégorie d'outil EAM | Usage | Exemples cités par les sources |
| --- | --- | --- |
| Référentiel et portefeuille | Inventaire, capacités, TIME, cycle de vie | SAP LeanIX, Ardoq |
| Modélisation et transformation | ArchiMate, cible, analyse d'impact | Bizzdesign (Horizzon, HOPEX, Alfabet), BOC Group (ADOIT) |
| Registres réglementaires | Inventaire DORA, inventaire IA | Modules des mêmes éditeurs |

Bizzdesign a racheté MEGA (HOPEX) en 2024, puis Alfabet en janvier 2025. Ces noms sont des exemples, pas une recommandation : un outil vaut par la qualité des données qu'on saura y maintenir.

## La tradition française : l'urbanisation du SI

En France, l'architecture d'entreprise s'est longtemps appelée **urbanisation du SI** : zones, quartiers et îlots, avec une carte d'urbanisme qui tient lieu de plan d'occupation des sols. Le **Club Urba-EA**, créé en 2000 par AXA, la FNAC, ORESYS, la RATP et Suez Lyonnaise des Eaux, en porte la tradition. Le **Cigref** décrit le profil « Architecte d'entreprise » (fiche 1.6 en 2024), l'**APEC** la fiche « Urbaniste du système d'information ». « Urbaniste » domine des années 1990 à 2010 ; « architecte d'entreprise » aujourd'hui. Dans une DSI organisée en SAFe, l'urbaniste d'hier est souvent l'architecte d'entreprise du portefeuille, et ses quartiers sont devenus des value streams ou des ART.

## Valeur et critiques

### Les critiques de l'architecture d'entreprise

| Critique | Source | Ce qu'elle dit |
| --- | --- | --- |
| La tour d'ivoire | Forrester, 2026 | Des équipes isolées produisent des cadres que peu utilisent ; un cycle de dissolution et de recréation |
| Cartographe ou éclaireur | Gregor Hohpe | L'architecte doit aller sur le terrain avec les équipes et répondre du résultat |
| L'écart avec TOGAF | Kotusev | Les organisations utilisent de petits ensembles d'artefacts utiles ; l'ADM n'est suivi tel quel nulle part |
| Des preuves minces | Tamm et al., 2011 ; *BISE*, 2019 | Sur 50 études de bénéfices, 6 contenaient des données empiriques ; aucune étude causale de ROI trouvée |

La valeur de l'architecture d'entreprise est donc **plausible mais peu démontrée**. Elle se justifie par des résultats visibles : applications retirées, dérogations résorbées, temps de réponse à un régulateur.

### Les critiques de SAFe

| Critique | Source |
| --- | --- |
| Classé **Hold** par le Thoughtworks Technology Radar depuis janvier 2015, avec une reprise en avril 2025 : processus rigides, silos, contrôle descendant | Thoughtworks |
| « SAFe is pretty much the antithesis of the product model » | Marty Cagan, SVPG |
| Architecturé « around levels and not the value stream » | Disciplined Agile (PMI), source concurrente |
| Peut donner l'illusion d'adopter l'agilité en gardant les processus | Synthèse Wikipédia |

Ces critiques touchent directement le rôle. Un Enterprise Architect qui transforme le portfolio Kanban en comité d'approbation reproduit le cycle en V sous d'autres noms. Les alternatives (LeSS, Scrum@Scale, Nexus, Flight Levels) suppriment souvent le niveau portefeuille : l'architecte d'entreprise y perd son point d'ancrage formel, pas sa fonction.

## Compétences et parcours

| Bloc | Ce qui compte | Différence avec l'architecte produit |
| --- | --- | --- |
| Stratégie et portefeuille | Traduire des strategic themes en capacités, écrire un Lean business case, arbitrer | Cœur du rôle |
| Influence | Convaincre sans autorité hiérarchique, au LPM comme dans les trains | Plus marqué |
| Technique | Largeur sur métier, données, applications, technologies ; cycle de vie | Moins de profondeur, plus de largeur |

**SFIA 9** formalise la bascule : la compétence d'architecture solution (ARCH) s'arrête au niveau 6, la compétence « Enterprise and business architecture » (**STPL**) couvre les niveaux 5 à 7. Le parcours type va de l'ingénieur à l'architecte produit d'un ART, puis à l'architecte de domaine et à l'architecte d'entreprise. La vraie bascule n'est pas technique : on passe d'une conception que l'on produit à des décisions d'investissement que l'on ne contrôle pas.

## L'IA : registre, gouvernance, AI-Native SAFe

| Effet | Ce qui change | Niveau de preuve |
| --- | --- | --- |
| **Inventaire des systèmes d'IA** | L'AI Act demande finalité, fournisseur, classe de risque, supervision humaine ; l'inventaire se greffe sur le référentiel applicatif | Établi |
| **Calendrier** | Avec l'accord Digital Omnibus, obligations de l'annexe III au 2 décembre 2027, de l'annexe I au 2 août 2028 | Publication au Journal officiel **(à vérifier)** |
| **Gouvernance des plateformes d'agents** | Décider ce qui se mutualise : model gateway, control plane, registre des agents | Pratique émergente |
| **AI-Native SAFe** | Nouveau rôle d'**AI Value Architect**, « business-literate without being the business owner, AI-fluent without being the AI developer » ; sa place à côté des System et Enterprise Architects n'est décrite que par une source tierce | **(à vérifier)** |
| **Automatisation du travail d'EA** | Gartner prévoit que d'ici 2028 des agents aideront à produire 50 % des résultats d'architecture d'entreprise | **Prévision** |

Pour l'inventaire, le champ qui compte le plus est celui qui désigne **qui détient les preuves** (evidence owner). Le risque du moment : devenir le régulateur interne de l'IA tout en automatisant sa propre production, et redevenir un producteur de documentation, cette fois générée.

## Existe-t-il un framework pour ce rôle ?

**Oui : le rôle est nommé par presque tous les référentiels, SAFe compris. Mais aucun ne décrit seul la pratique.** SAFe dit où le rôle s'insère dans le portefeuille ; il ne dit ni quels livrables produire ni quelle stratégie technologique suivre.

| Cadre | Version | Ce qu'il apporte | Vérification |
| --- | --- | --- | --- |
| **SAFe**, Enterprise Architect | 6.0, mars 2023 **(à vérifier)** | **La place dans le portefeuille** : vision technologique, enabler epics, runway | Par extraits |
| **TOGAF G249** | Septembre 2024 | **La place dans le paysage** : Enterprise, Segment, Chief Architect | Définitions **(à vérifier)** |
| **SFIA 9**, STPL | 30 octobre 2024 | **La compétence** : niveaux 5 à 7 | Par extrait |
| **CWA 16458-1:2018**, profil n° 8 | 2018 | **Le profil européen** | Copie de travail |
| **Cigref**, « Architecte d'entreprise » | 2024, 2025 | **Le profil français** | PDF 2025 **(à vérifier)** |
| **Open CA**, **IASA** | 2021 ; BTABoK v3.x | **La certification** | Par extraits |

En contexte SAFe, trois sources suffisent : **SAFe** pour la place, **SFIA STPL** pour la compétence, le **Cigref** pour le contexte français.

## Application : trois assistants IA, une seule entreprise

Le blog suit trois cas : l'[assistant de voyage](../cas-usage-voyage/index.md), l'[assistant e-commerce](../cas-usage-ecommerce/index.md) et l'[assistant de pré-consultation](../cas-usage-pre-consultation/index.md). Supposons un même groupe, organisé en SAFe, avec un ART par cas et un System Architect par ART. L'architecte d'entreprise regarde **ce que les trois partagent et ce qu'ils changent au portefeuille**.

### Le strategic theme et les capacités

Le LPM adopte un strategic theme : « servir nos clients par des assistants IA, sans perte de contrôle ». L'architecte d'entreprise le traduit en capacités.

| Capacité | Voyage | E-commerce | Pré-consultation | Lecture |
| --- | --- | --- | --- | --- |
| Exposer l'offre à des agents externes | Oui | Oui | Non | Nouvelle, partagée par deux ART |
| Transaction engageante avec approval | Réservation | Commande, paiement | Non | Un principe, deux systems of record |
| Exécution d'agents (modèles, outils, budgets) | Oui | Oui | Oui | Candidate à la mutualisation |
| Traitement de données de santé | Non | Non | Oui | Exigences propres (RGPD article 9) |

### Les epics

| Epic | Type | Epic Owner | Hypothèse du Lean business case |
| --- | --- | --- | --- |
| Assistant de réservation | Business | Product Management voyage | Les clients réservent plus vite, sans hausse des annulations |
| Socle d'exécution d'agents : model gateway et control plane | Enabler (architecture) | Architecte d'entreprise | Le deuxième et le troisième cas se lancent sans reconstruire de socle |
| Inventaire IA dans le référentiel | Enabler (compliance) | Architecte d'entreprise | Chaque système d'IA a un owner et une qualification tracée |

L'enabler epic du socle se découpe en features pour un ART plateforme, ou pour l'ART voyage s'il passe en premier. Il doit exister **avant** le deuxième cas, sinon chaque train construit le sien et la rationalisation viendra trois ans plus tard, au prix d'une migration.

### Les guardrails et ce qui se mutualise

| Brique | Décision probable | Pourquoi |
| --- | --- | --- |
| Model gateway | Mutualiser, en capacité de plateforme | Quotas, budgets de tokens et mesure du coût identiques ; le FinOps de l'IA s'y lit |
| Control plane : registre, policy engine, tool gateway, kill switch | Mutualiser | Un registre unique conditionne l'inventaire IA (voir [gouvernance des agents](../securite-identite/gouvernance-audit-multitenancy.md)) |
| Identité et délégation | Mutualiser le standard | Même modèle d'[identité des agents](../securite-identite/identite-agents-delegation.md) |
| Observabilité | Mutualiser le standard | Mêmes conventions de traces (voir [observabilité des agents](../fiabilite-evals/observabilite-agents.md)) |
| Environnement du cas santé | Isoler, par dérogation documentée | Données de santé, modèle local, hébergement propre |

Côté budget, l'architecte d'entreprise défend une capacity allocation qui réserve, dans chaque ART, une part aux enablers du socle et à l'inventaire IA. Les principes deviennent des NFR transverses : [le LLM propose, le code décide](../fondamentaux/llm-propose-code-decide.md), [l'approval se fait hors du modèle](../portfolio/adr-003-approval-hors-modele.md), aucun outil appelé hors du tool gateway, un owner des preuves par système d'IA. Chaque System Architect les présente au PI Planning de son ART et les enrichit : le cas santé ajoute une escalade vers un humain là où les deux autres ont une confirmation de transaction.

## Pièges

| Piège | Pourquoi c'est un problème | À la place |
| --- | --- | --- |
| Transformer le portfolio Kanban en comité d'approbation | Le cycle en V revient sous d'autres noms | Des guardrails et une revue réservée à l'irréversible |
| Laisser les enablers au bon vouloir des trains | Les features gagnent toujours au WSJF ; le runway s'épuise | Enabler epics portés par l'architecte, capacity allocation négociée |
| Croire que SAFe fournit une stratégie technologique | Obsolescence, FinOps et modernisation tombent entre les trains | Cible, TIME et cycle de vie tenus au niveau du portefeuille |
| Écrire des standards sans plateforme | Chaque train les réimplémente ou les contourne | Les livrer en capacités de plateforme |
| Ignorer les trajectoires des produits | Deux trains migrent la même chose, un troisième adopte ce qui se retire | Consolider les trajectoires à chaque revue de portefeuille |
| Modéliser tout le SI avant d'avoir une question | Un référentiel complet, inutilisé, périmé | Partir d'une décision : un epic, une demande du régulateur |
| Descendre dans la conception des produits | Il prend la place du System Architect et perd la vue du portefeuille | Fixer les garde-fous, revoir le transverse |
| Accorder des dérogations sans échéance | La dette du portefeuille devient invisible | Échéance, plan de remédiation, registre suivi |
| Affirmer que tout le monde est en SAFe | Les chiffres ne le montrent pas | « Le plus répandu, souvent adapté », avec la source |
| Citer une prévision comme un fait | Les chiffres Gartner sur l'IA sont des prévisions | Dire « prévision », dater, citer |

## Questions d'entretien

1. **Quel est le rôle de l'Enterprise Architect dans SAFe ?** Vision, stratégie et feuille de route technologiques du portefeuille ; strategic themes avec le LPM ; Epic Owner des enabler epics ; runway du portefeuille.
2. **Quelle différence avec le System Architect d'un ART ?** Le portefeuille contre un train, plusieurs années contre le PI suivant, les règles et les enabler epics contre la conception du produit.
3. **Comment faites-vous financer un travail d'architecture en SAFe ?** Un enabler epic avec une hypothèse mesurable dans son Lean business case, et une capacity allocation défendue dans les guardrails.
4. **Que ne couvre pas SAFe ?** Il ne prescrit pas de stratégie technologique : obsolescence, FinOps et modernisation se traitent par le cycle de vie, TIME et des enablers dédiés.
5. **Comment un standard est-il réellement appliqué par vingt équipes ?** En devenant une capacité de plateforme et un contrôle automatique, pas un document.
6. **Quelle application avez-vous fait retirer, et comment ?** L'analyse TIME, l'enabler epic, les transitions par PI.
7. **Que demande DORA, et quel lien avec l'architecture d'entreprise ?** Inventaires, cartes de dépendances, registre des prestataires ; le référentiel EA en devient la source, consolidée au-dessus des ART.
8. **Votre organisation applique-t-elle SAFe en entier ?** Une réponse honnête parle d'une adaptation ; c'est aussi le constat publié par Société Générale.
9. **Comment évitez-vous la tour d'ivoire ?** Présence au PI Planning et dans les communautés de pratique, livrables choisis pour une décision, résultats mesurables.

## Voir aussi

- [Architecte solution](architecte-solution.md) et [Architecte logiciel](architecte-logiciel.md) : les rôles voisins, côté produit.
- [Glossaire](../glossaire.md) : PI, ART, enabler, architectural runway.
- [TOGAF](togaf.md) : la méthode, l'ADM, les principes et le comité d'architecture.
- [ADR](adr.md) : le format des décisions, utile aussi pour les décisions de portefeuille.
- [Le modèle C4](c4.md) et [arc42](arc42.md) : les vues et le gabarit des dossiers de solution.
- [Gouvernance, audit et multi-tenancy des agents](../securite-identite/gouvernance-audit-multitenancy.md) : le control plane à mutualiser.
- [Agents : du pilote à la production](../veille/agents-pilote-production.md) : le passage à l'échelle vu par des praticiens.

## Sources

Les sources ont été consultées en décembre 2026, par recherche web. Les sites de Scaled Agile, de l'Open Group, de SFIA, du Cigref, de l'APEC, de Gartner et d'EUR-Lex n'étaient pas accessibles directement : leur contenu a été lu par extraits de moteur de recherche, sans le contexte complet de la page. Les études Gartner et Forrester sont payantes : seuls leurs résumés publics ont été lus. Les pages du framework SAFe sont des pages vivantes, sans date.

**SAFe**

- Scaled Agile, *Enterprise Architect* : <https://scaledagileframework.com/enterprise-architect>
- Scaled Agile, *Epic Owner* : <https://scaledagileframework.com/epic-owner>
- Scaled Agile, *Solution Architect* : <https://www.scaledagileframework.com/solution-architect>
- Scaled Agile, *System Architect* : <https://scaledagileframework.com/system-architect>
- Scaled Agile, *Portfolio Kanban* : <https://scaledagileframework.com/portfolio-kanban> ; *Portfolio Flow* : <https://scaledagileframework.com/portfolio-flow/>
- Scaled Agile, *Enablers* : <https://scaledagileframework.com/enablers> ; *Architectural Runway* : <https://www.scaledagileframework.com/architectural-runway> ; *Agile Architecture* : <https://www.scaledagileframework.com/agile-architecture/>
- Scaled Agile, *PI Planning* : <https://scaledagileframework.com/pi-planning> ; *ART and Solution Train Backlogs* : <https://scaledagileframework.com/ART-and-solution-train-backlogs> ; *Glossary* : <https://scaledagileframework.com/glossary>
- Scaled Agile, *What's new in SAFe 6.0*, 2023 : <https://scaledagileframework.com/whats-new-in-safe-6-0> ; *Say hello to SAFe 6.0* : <https://scaledagileframework.com/blog/say-hello-to-safe-6-0/>
- Scaled Agile, *AI-Native SAFe is the Operating Model for the AI-Native Organization*, 2026 : <https://framework.scaledagile.com/blog/ai-native-safe-is-the-operating-model-for-the-ai-native-organization> ; session 3 : <https://framework.scaledagile.com/blog/ai-native-safe-session-3-ai-native-teams-roles-and-arts>
- VMblog, annonce d'AI-Native SAFe, 23 juin 2026 : <https://vmblog.com/news/scaled-agile-releases-ai-native-safe-a-new-version-of-the-worlds-most-trusted-framework-to-provide-governance-for-the-ai-era/>
- The Feld Group Institute et Scaled Agile, livre blanc, 2020 : <https://v45.scaledagileframework.com/wp-content/uploads/delightful-downloads/2020/02/TFGI-and-SAI-White-Paper-FINAL.pdf>
- Software Improvement Group, sur SAFe et la qualité du code : <https://softwareimprovementgroup.com/blog/safe-agile-framework/>

**Adoption et critiques de SAFe**

- Agility PR, 16e State of Agile, 2022 : <https://www.agilitypr.com/pr-news/public-relations/2022-state-of-agile-adoption-spreads-to-marketing-but-lack-of-leadership-is-limiting-its-success/>
- Scrum.org, « How State of Agile has evolved over 17 reports » : <https://www.scrum.org/resources/blog/how-state-agile-has-evolved-over-17-reports> ; « 18th State of Agile Report » : <https://www.scrum.org/resources/blog/18th-state-agile-report>
- Business Wire, communiqués Digital.ai, 16 janvier 2024 : <https://www.businesswire.com/news/home/20240116199385/en> ; 28 octobre 2025 : <https://www.businesswire.com/news/home/20251028047166/en>
- Scaled Agile, *Why SAFe* : <https://scaledagile.com/what-is-safe/why-safe> ; Intellyx : <https://intellyx.com/?p=29104>
- Le Monde Informatique, « SAFe poursuit son déploiement au sein des entreprises françaises », 2020 : <https://www.lemondeinformatique.fr/actualites/lire-safe-poursuit-son-deploiement-au-sein-des-entreprises-francaises-78840.html>
- Le Monde Informatique, « Framework SAFe : deux banques françaises témoignent », 2021 : <https://www.lemondeinformatique.fr/actualites/lire-framework-safe-deux-banques-francaises-temoignent-83184.html>
- Société Générale Securities Services, 2023 : <https://securities-services.societegenerale.com/en/insights/views/news/safe-agile-framework-enabling-group-societe-generalees-teams-aligned-common-approach>
- Scaled Agile, étude de cas Ministère de l'Intérieur (source éditeur) : <https://scaledagile.com/case_study/french-ministry-of-interior/> ; InfoQ FR, agilité à l'échelle à la DSI Pôle emploi : <https://www.infoq.com/fr/presentations/agilite-a-l-echelle-a-la-dsi-pole-emploi-michel-levaslot>
- Thoughtworks Technology Radar, « SAFe » : <https://www.thoughtworks.com/radar/techniques/safe>
- SVPG, « Agile and the product model » : <https://www.svpg.com/agile-the-product-model>
- PMI, « The good, the bad and the ugly of SAFe » : <https://www.pmi.org/disciplined-agile/da-flex-toc/the-good-the-bad-and-the-ugly-of-safe>
- Wikipédia, « Scaled agile framework » : <https://en.wikipedia.org/wiki/Scaled_agile_framework>
- Free-Work, offre « Architecte produit », juin 2026 : <https://www.free-work.com/fr/tech-it/job-mission/architecte-de-base-de-donnees/architecte-produit-4>
- Gartner, *How Enterprise Architects Empower Product Teams*, juillet 2025 (résumé, correspondance probable) : <https://www.gartner.com/en/documents/6759334>

**Cadres et référentiels**

- The Open Group, *Architecture Roles and Skills*, G249, septembre 2024 : <https://pubs.opengroup.org/togaf-standard/architecture-roles-and-skills/>
- The Open Group, *Open Certified Architect (Open CA)* : <https://www.opengroup.org/certifications/certified-architect-open-ca>
- IASA Global, CITA Professional : <https://www.iasaglobal.org/iasa-professional/>
- SFIA Foundation, SFIA 9, compétence STPL : <https://sfia-online.org/en/skillcode/9/STPL>
- CEN, CWA 16458-1:2018 (copie de travail) : <https://www.myecole.it/biblio/wp-content/uploads/2020/11/CWA_Part_1_EU_ICT_PROFESSIONAL_ROLE_PROFILES.pdf>
- The Open Group, ArchiMate 3.2, octobre 2022 : <https://digital-portfolio.opengroup.org/archimate-specs/latest/00-front-matter/copyright.html>
- Cigref, *Nomenclature des profils métiers du SI*, 2024 : <https://www.cigref.fr/wp/wp-content/uploads/2024/10/Cigref_Nomenclature_des_profils_metiers_SI_version_2024.pdf> ; octobre 2025 : <https://www.cigref.fr/wp/wp-content/uploads/2025/10/Cigref_Nomenclature_des_profils_metiers_SI-octobre-2025.pdf>
- APEC, « Urbaniste du système d'information » : <https://www.apec.fr/tous-nos-metiers/informatique/urbaniste-du-systeme-dinformation.html>
- Le Monde Informatique, « Ordre et chaos du SI » (Club Urba-EA), 2010 : <https://www.lemondeinformatique.fr/donnees-ia/2010-07-07-ordre-et-chaos-du-si>

**Réglementation**

- DORA, article 8, via un miroir : <https://advisera.com/dora-regulation/identification/>
- BDO Malta, *DORA asset and dependency mapping* : <https://www.bdo.com.mt/en-gb/insights/dora-insights/dora-asset-and-dependency-mapping-operational-resilience>
- EBA, Single Rulebook, DORA article 28 : <https://www.eba.europa.eu/regulation-and-policy/single-rulebook/interactive-single-rulebook/17753>
- EBA, modification des orientations TIC, 11 février 2025 : <https://eba.europa.eu/publications-and-media/press-releases/eba-amends-its-guidelines-ict-and-security-risk-management-measures-context-dora-application>
- BCE, guide RDARR, mai 2024 : <https://www.ssm.europa.eu/ecb/pub/pdf/ssm.supervisory_guides240503_riskreporting.en.pdf> ; Supervision Newsletter, 19 février 2025 : <https://www.bankingsupervision.europa.eu/press/publications/newsletter/2025/html/ssm.nl250219.en.html>
- Gibson Dunn, accord Digital Omnibus sur l'AI Act : <https://www.gibsondunn.com/eu-ai-act-omnibus-agreement>

**Pratique, valeur, outils et IA**

- Kotusev, synthèse CSVLOD (BCS) : <https://www.bcs.org/media/3787/csvlod.pdf> ; « Enterprise architecture is not TOGAF » : <https://www.bcs.org/articles-opinion-and-research/enterprise-architecture-is-not-togaf>
- Tamm et al., 2011 : <https://uio.no/studier/emner/matnat/ifi/ITLED4260/litteratur/how-does-enterprise-architecture-add-value-to-organisations.pdf> ; *BISE*, 2019 : <https://link.springer.com/article/10.1007/s12599-019-00605-3>
- Gregor Hohpe, « Enterprise Architects: From Cartographers to Scouts » : <https://architectelevator.com/architecture/enterprise-architects-cartographers-scouts/>
- Forrester, « Enterprise Architects Have Stepped Out Of The Ivory Tower », février 2026 : <https://www.forrester.com/blogs/enterprise-architects-have-stepped-out-of-the-ivory-tower/> ; *Enterprise Architecture Continues To Solidify Its Role*, 2025 (résumé) : <https://www.forrester.com/report/enterprise-architecture-continues-to-solidify-its-role-in-modern-organizations-2025/RES190512>
- LeanIX, *Gartner TIME model* (source éditeur) : <https://www.leanix.net/en/wiki/ea/gartner-time-model>
- Bizzdesign, acquisition d'Alfabet, janvier 2025 : <https://bizzdesign.com/news/news-bizzdesign-adds-alfabet>
- Gartner, *Predict 2026: AI Agents Will Redefine How EA Works* (résumé, prévision) : <https://www.gartner.com/en/documents/7173730>
- Information Age, « The AI inventory is the EU AI Act artefact most teams underestimate » : <https://www.information-age.com/the-ai-inventory-is-the-eu-ai-act-artefact-most-teams-underestimate-123516820/>

Non consultés directement et cités par leur résumé ou par des tiers : les résumés Gartner sur le rattachement au CEO, la gouvernance par comité et les product architects (« How to Document Product Architecture », avril 2025, adresse non établie) ; l'analyse tierce sur l'AI Value Architect (businesstechnavigator.com) ; le texte d'ArchiMate « Snapshot 1 ».
