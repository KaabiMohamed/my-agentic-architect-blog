---
title: "L'architecte d'entreprise en grande organisation"
sidebar_label: Architecte d'entreprise
sidebar_position: 10.5
description: "Le rôle d'architecte d'entreprise (urbaniste du SI) : portefeuille, cartes de capacités, cible et feuille de route, organisation, gouvernance, attentes réglementaires (DORA, BCE), outils, tradition française, critiques, IA, et les référentiels qui le définissent."
---

# L'architecte d'entreprise en grande organisation : rôle, gouvernance et référentiels

L'architecte d'entreprise ne conçoit pas de systèmes. Il décide de ce que le portefeuille de l'entreprise doit devenir, fixe les règles que les projets respectent et tient la carte qui permet de savoir où l'on est. Le rôle est ancien, nommé par presque tous les référentiels, et régulièrement contesté. Cette fiche le décrit tel qu'il se pratique dans une grande entreprise utilisatrice. Elle complète la fiche [Architecte solution](architecte-solution.md) et ne reprend pas la méthode [TOGAF](togaf.md), qui a sa propre page.

:::tip En bref
- L'architecte d'entreprise répond de la **cohérence du portefeuille** (capacités, applications, données, technologies) sur un horizon de **3 à 5 ans**. Il ne répond pas de la livraison d'un système.
- Ses leviers sont des **règles** (principes, standards), des **cartes** (capacités, paysage applicatif) et une **trajectoire** (cible, transitions, feuille de route). La conception des solutions revient aux architectes solution.
- Il travaille souvent dans un **modèle fédéré** : une petite cellule centrale autour d'un chief architect, et des architectes de domaine au plus près des métiers.
- Dans la finance de l'UE, **DORA** et la **BCE** exigent des inventaires et des cartographies de dépendances. Les textes ne nomment pas l'architecte d'entreprise, mais son référentiel en devient de fait la source.
- Le rôle est **nommé par tous les référentiels** (TOGAF G249, SFIA STPL, CWA 16458, Cigref), contrairement à l'architecte solution. Ses bénéfices restent pourtant **peu démontrés** par la recherche.
- L'IA lui confie l'**inventaire des systèmes d'IA** et la gouvernance des plateformes d'agents ; les gains annoncés sur son propre travail sont encore des **prévisions**.
:::

:::note Niveau de preuve
Les sources de cette fiche ont été consultées le 12 décembre 2026, surtout par extraits de recherche. Les sites de l'Open Group, de SFIA, du Cigref, de l'APEC, de Gartner et d'EUR-Lex n'ont pas pu être lus directement : les définitions sont paraphrasées, les articles de DORA ont été lus via des miroirs, et les études Gartner et Forrester ne sont connues que par leurs résumés publics. Les points qui n'ont pas été relus dans la source primaire sont marqués **(à vérifier)**.
:::

## Le rôle en une phrase

L'architecte d'entreprise **relie la stratégie au portefeuille** : il décrit ce que l'entreprise doit savoir faire, ce qui le réalise aujourd'hui, ce que cela doit devenir, et il fixe les règles qui gardent l'ensemble cohérent pendant le trajet.

| Mot | Ce qu'il signifie | Ce qu'il exclut |
| --- | --- | --- |
| **Stratégie** | Les objectifs métier, traduits en capacités | Le choix de la stratégie elle-même, qui revient à la direction |
| **Portefeuille** | Toutes les applications, données et technologies, ou un grand segment | Une initiative isolée, qui relève de l'architecte solution |
| **Règles** | Principes, standards, cycle de vie technologique, dérogations | La conception détaillée d'une solution |
| **Trajet** | Architecture cible, transitions, feuille de route sur plusieurs années | Le planning d'un projet |

## Ce qui le distingue

Tous les référentiels s'accordent : l'architecte d'entreprise couvre les quatre domaines (métier, données, applications, technologies) et aligne la technologie sur la stratégie. SFIA définit sa compétence comme l'alignement de la stratégie technologique d'une organisation sur sa mission, sa stratégie et ses processus, documenté par des modèles d'architecture. TOGAF le place au niveau **stratégique** du paysage d'architecture, au-dessus des niveaux segment et capability où travaillent les architectes de segment et de solution.

Ce qui le sépare de l'architecte solution n'est pas l'objet, mais l'**échelle** et l'**horizon**.

| | Architecte d'entreprise | [Architecte solution](architecte-solution.md) | [Architecte logiciel](architecte-logiciel.md) |
| --- | --- | --- | --- |
| Périmètre | Le portefeuille, ou un grand segment | Une initiative qui traverse plusieurs systèmes | Un système ou un produit |
| Horizon | 3 à 5 ans | La durée du projet ou du programme | La vie du produit |
| Leviers | Principes, standards, cartes, feuille de route | HLD, ADR, exigences non fonctionnelles, transition | LLD, modules, contrats d'API |
| Répond de | La cohérence et la rationalisation du parc | Une solution conforme, mise en service | Un système qui tient ses qualités |
| Forme de la gouvernance | Fixe les règles, tient le registre des dérogations | Présente son dossier au comité | Revue d'équipe, revue de code |

Le chercheur Svyatoslav Kotusev propose une grille qui rend la différence concrète. Il range les artefacts d'architecture d'entreprise en six types (modèle **CSVLOD**) regroupés en trois familles : les **règles** (Considerations, Standards), les **structures** (Visions, Landscapes) et les **changements** (Outlines, Designs). L'architecte d'entreprise produit surtout les quatre premiers ; les Outlines et les Designs, qui décrivent une initiative, sont le terrain de l'architecte solution.

## Ce qu'il produit

[![Le périmètre de l'architecte d'entreprise, en quatre bandes de haut en bas : la stratégie (objectifs métier réalisés par une carte des capacités) ; le portefeuille qui soutient ces capacités (paysage applicatif, données, technologie) ; la cible et la feuille de route (architecture cible, transitions, rationalisation du parc : tolérer, investir, migrer, éliminer) ; les initiatives lancées et cadrées par la feuille de route, chacune confiée à un architecte solution. À droite, les garde-fous : principes et standards qui s'appliquent à toute la stratégie ; un référentiel EA (inventaires, dépendances, registres) qui décrit le portefeuille et répond aux cartographies exigées par le risque et la conformité (DORA, BCE, AI Act) ; un architecture board qui revoit les initiatives et décide des dérogations. En bas, une flèche d'horizon va d'aujourd'hui à la cible à 3 à 5 ans en passant par les transitions](/img/schemas/role-architecte-entreprise.drawio.svg)](pathname:///img/schemas/role-architecte-entreprise.drawio.svg)

*L'architecte d'entreprise tient la chaîne qui va des objectifs aux initiatives ; la conception de chaque initiative revient à un architecte solution, sous les garde-fous.*

Les activités ci-dessous apparaissent de façon cohérente dans SFIA, dans la CWA européenne et dans les outils du marché. Aucun référentiel ne les liste toutes sous forme normative : la liste est une synthèse.

| Livrable | Question à laquelle il répond | Type CSVLOD | Pour qui |
| --- | --- | --- | --- |
| Carte des capacités (business capability map) | Que doit savoir faire l'entreprise, indépendamment de l'organisation et des applications ? | Vision | Direction, métiers, portefeuille de projets |
| Paysage applicatif | Quelles applications réalisent quelles capacités, avec quels flux ? | Landscape | Tous, et d'abord les régulateurs |
| Rationalisation du portefeuille | Que garder, faire évoluer, remplacer ou retirer ? | Landscape | Comité d'investissement, DSI |
| Architecture cible et transitions | Où va-t-on, et par quels états intermédiaires stables ? | Vision | Direction, architectes solution |
| Feuille de route | Dans quel ordre, avec quelles dépendances ? | Vision | Portefeuille de projets, PMO |
| Principes et standards | Quelles règles chaque initiative respecte-t-elle ? | Considerations, Standards | Architectes solution, équipes |
| Cycle de vie technologique | Quelles technologies sont à adopter, à contenir, à retirer ? | Standards | Équipes plateforme, achats |
| Dette au niveau du portefeuille | Quelles dérogations et quelles obsolescences s'accumulent ? | Landscape | Comité d'architecture, risque |

### La carte des capacités, pivot du dialogue

Une capacité décrit **ce que** l'entreprise fait (« gérer une réservation », « encaisser un paiement »), pas **comment** ni **qui**. Elle change peu quand l'organisation ou les applications changent. C'est ce qui en fait le langage commun entre la direction et la DSI : on y projette les applications, les coûts, la criticité, les investissements. Une capacité couverte par trois applications concurrentes, ou une capacité stratégique sans application solide, se voit sur la carte.

### La rationalisation : le modèle TIME

Le modèle **TIME** de Gartner classe chaque application selon son adéquation fonctionnelle et technique.

| Décision | Adéquation fonctionnelle | Adéquation technique | Action |
| --- | --- | --- | --- |
| **Tolerate** (tolérer) | Faible | Bonne | Garder sans investir |
| **Invest** (investir) | Bonne | Bonne | Faire évoluer |
| **Migrate** (migrer) | Bonne | Faible | Changer de socle, garder la fonction |
| **Eliminate** (éliminer) | Faible | Faible | Retirer, reprendre ailleurs |

Il sert à rationaliser après une fusion, à réduire la dette technique ou à réallouer un budget. Les praticiens y ajoutent souvent la sécurité, la sensibilité des données et l'éligibilité au cloud. La définition primaire de Gartner est payante : les descriptions publiques viennent surtout d'éditeurs d'outils.

### Cible, transitions, feuille de route

La cible seule ne suffit pas. Ce qui distingue un travail d'architecture d'entreprise utile, c'est la suite d'**architectures de transition** : des états intermédiaires stables, chacun exploitable, qui permettent d'arrêter le trajet sans laisser le SI à moitié migré. La [page TOGAF](togaf.md) décrit la mécanique (phases E et F de l'ADM) ; la fiche ne la reprend pas.

## Organisation

### Une pyramide fédérée

Le schéma dominant en grande entreprise réunit une petite cellule centrale et des architectes répartis dans les domaines. Forrester parle d'un modèle « toujours en cours de fédération après toutes ces années » ; un résumé Gartner d'avril 2026 décrit un modèle opérationnel d'EA « distribué » **(à vérifier)**.

| Niveau | Rôle | Ce qu'il porte |
| --- | --- | --- |
| Chief architect, head of EA | Dirige la fonction | Cible d'ensemble, arbitrages transverses, lien avec la direction |
| Cellule EA (EA office) | Architectes d'entreprise transverses, business architects, gestion du référentiel et de l'outil | Principes, standards, cartes, méthode |
| Architectes de domaine ou de segment | Un métier ou une plateforme | Cible et feuille de route du domaine, décisions courantes |
| Architectes solution | Une initiative | Conception sous les garde-fous |

Ce découpage est une **synthèse** des sources. Il est cohérent avec TOGAF, dont le guide G249 nomme Enterprise, Segment, Solution et Chief Architect, et avec l'équipe type décrite par G198 : Architecture Board, sponsor, manager, puis architectes métier, données, applications et technologie. Dans les banques, des praticiens décrivent un partage clair : les architectes de domaine et de plateforme prennent la plupart des décisions courantes, l'EA central garde les choix transverses, à fort risque ou à fort coût.

Forrester relève une progression des unités d'architecture dédiées : 46 % des organisations en 2022, 69 % en 2025, selon un rapport dont seul le résumé est public.

### Le rattachement

| Source | Constat | Statut |
| --- | --- | --- |
| Enquête ancienne, non datée | L'EA reporte au CIO (42 %), à un responsable de la stratégie ou de la gouvernance technologique (20 %), au CTO (15 %) | Probablement antérieure à 2020 |
| Gartner, janvier 2025 | Environ 40 % des heads of EA reportent au CEO | Résumé public seul **(à vérifier)** |
| Forrester, 2024 | Les équipes EA rattachées au CEO déclarent plus souvent une croissance supérieure à leur secteur | **Corrélation**, pas causalité |

Aucune donnée française récente n'a été trouvée. En France, le rattachement à la DSI reste vraisemblablement le plus courant, mais c'est une inférence.

### Les interfaces

| Interlocuteur | Sujet | Ce que l'architecte d'entreprise apporte |
| --- | --- | --- |
| Direction, stratégie, transformation | Objectifs, priorités | Carte des capacités, cible, feuille de route |
| Portefeuille de projets, PMO, product management | Arbitrage des investissements | Analyse TIME, dépendances, séquencement |
| RSSI | Principes de sécurité, actifs | Cartographie des actifs et des flux |
| CDO, gouvernance des données | Modèle de données d'entreprise, lineage | Sources de vérité, flux entre applications |
| Risque, conformité | DORA, AI Act | Inventaires et cartes de dépendances |
| Achats | Stratégie de sourcing, fournisseurs | Lien application, fournisseur, contrat |
| Architectes solution | Initiatives | Garde-fous, avis sur les dérogations |

## Gouvernance

Les mécanismes sont ceux que la [page TOGAF](togaf.md) décrit : comité d'architecture, contrats d'architecture, revues de conformité, dérogations. Ce qui change avec le rôle, c'est la **position** occupée.

| Mécanisme | Position de l'architecte d'entreprise | Position de l'architecte solution |
| --- | --- | --- |
| Principes | Les écrit, les fait valider, les révise | Les applique, signale ceux qui ne tiennent plus |
| Standards et cycle de vie | Les tient à jour (adopter, contenir, retirer) | Choisit dans le catalogue ou demande une exception |
| Architecture board | Le prépare ou le préside, porte la cohérence d'ensemble | Présente son dossier |
| Dérogations | Évalue le risque, fixe l'échéance, tient le registre | Demande, avec un plan de remédiation |
| Registre des dérogations | En fait une mesure de la dette du portefeuille | Le consulte avant de concevoir |

Un principe ne vaut que par ses **implications** : « le system of record décide, l'agent propose » n'a d'effet que s'il dit ce qu'une équipe n'a pas le droit de faire. La page TOGAF en donne trois exemples rédigés pour la plateforme de voyage.

Les secteurs régulés gardent un comité formel. La tendance décrite par les analystes va pourtant vers une gouvernance plus automatique : un résumé Gartner de juin 2026 juge la gouvernance par comité inefficace face au rythme de l'IA **(à vérifier)**. Les standards deviennent des capacités de plateforme et des contrôles automatiques, ce que la fiche [Architecte solution](architecte-solution.md) décrit côté projet. Côté entreprise, la conséquence est simple : le comité se concentre sur l'irréversible, le transverse et le coûteux.

## Réglementation : ce que DORA et la BCE attendent

Dans la banque et l'assurance de l'UE, la réglementation a donné aux cartographies une force qu'elles n'avaient pas.

| Texte | Ce qu'il exige | Livrable d'architecture correspondant |
| --- | --- | --- |
| **DORA**, règlement (UE) 2022/2554, applicable depuis le 17 janvier 2025, **art. 8(1)** | Identifier, classer et documenter les fonctions métier soutenues par les TIC, les rôles et responsabilités, les actifs informationnels et TIC | Carte des capacités, paysage applicatif, inventaire des actifs |
| DORA, **art. 8(4) et 8(5)** | Cartographier les actifs critiques avec leurs configurations, liens et interdépendances ; documenter les processus qui dépendent de prestataires tiers | Cartes de dépendances, flux, interconnexions |
| DORA, **art. 28(3)**, et règlement d'exécution (UE) 2024/2956 | Tenir un registre d'information de tous les accords avec des prestataires TIC tiers, sous-traitants compris pour les fonctions critiques ou importantes | Lien application, fournisseur, contrat |
| Règlement délégué (UE) 2024/1774 | Précise la classification des actifs dans le cadre de gestion du risque TIC | Typologie du référentiel |
| **Orientations EBA/GL/2019/04**, modifiées le 11 février 2025 (EBA/GL/2025/02) | Restent applicables aux entités hors DORA ou partiellement couvertes ; la partie redondante avec DORA est abrogée | Selon le statut de l'entité |
| **BCBS 239**, principe 2, et guide **BCE RDARR** (mai 2024) | Une architecture de données intégrée : définitions uniformes, règles de validation, lineage complet et à jour | Modèle de données d'entreprise, lineage |

Les commentaires de cabinets précisent la portée de DORA : il ne s'agit pas de documenter chaque connexion, mais les dépendances qui comptent pour les fonctions critiques ou importantes, en général après une analyse d'impact. Côté BCE, la newsletter de supervision de février 2025 cite l'**infrastructure informatique fragmentée** et l'agrégation manuelle parmi les causes du retard de remédiation : un constat d'architecture, formulé par un superviseur.

:::caution Une inférence, pas une obligation nominative
Aucun de ces textes ne nomme l'architecte d'entreprise. L'obligation pèse sur l'entité et son organe de direction. Le lien est une **inférence** : les inventaires, les cartes de dépendances et le lien application-prestataire sont précisément ce que tient un référentiel d'architecture d'entreprise. Une banque qui en a un l'utilise naturellement comme source ; une banque qui n'en a pas reconstruit les mêmes données dans un tableur de conformité, avec le risque d'une seconde vérité. Le statut post-DORA des orientations EIOPA sur la gouvernance TIC des assureurs n'a pas été vérifié.
:::

La conséquence pour le rôle est double. Le référentiel EA devient un **actif de conformité**, avec des exigences de complétude et de fraîcheur qu'un outil de modélisation n'avait pas. Et l'architecte d'entreprise gagne un interlocuteur durable, la fonction risque, ce qui renforce sa légitimité sans garantir son influence sur la stratégie.

## Outils et notation

### ArchiMate

La notation de référence de l'architecture d'entreprise est **ArchiMate 3.2**, publiée par The Open Group en **octobre 2022**. L'édition imprimée date de janvier 2023, d'où une confusion fréquente sur l'année. Les changements par rapport à 3.1 sont mineurs. Un successeur est en préparation, présenté comme une simplification radicale (« Snapshot 1 ») **(à vérifier)**.

| Notation | Niveau | Usage |
| --- | --- | --- |
| ArchiMate | Entreprise : métier, applications, technologie, motivation, migration | Cartes de capacités, paysages, cible, transitions, vues de conformité |
| [C4](c4.md) | Solution et logiciel : contexte, containers, components | Dossiers de solution, conception d'un système |
| BPMN | Processus métier | Description fine d'un processus |

Les deux premières ne s'opposent pas : un architecte solution part souvent d'une vue ArchiMate du référentiel pour dessiner son contexte C4.

### Les outils de gestion d'architecture (EAM)

| Catégorie | Usage | Exemples cités par les sources |
| --- | --- | --- |
| Référentiel et portefeuille | Inventaire applicatif, carte des capacités, TIME, cycle de vie technologique | SAP LeanIX, Ardoq |
| Suites de modélisation et de transformation | Modèles ArchiMate, cible et transitions, analyse d'impact | Bizzdesign (Horizzon, HOPEX, Alfabet), BOC Group (ADOIT) |
| Registres réglementaires | Inventaire DORA, inventaire des systèmes d'IA | Modules dédiés des mêmes éditeurs |

Le marché s'est consolidé : Bizzdesign a racheté MEGA (HOPEX) en 2024, puis Alfabet en janvier 2025, et l'ensemble opère sous le nom Bizzdesign ; LeanIX appartient désormais à SAP (date de finalisation **à vérifier**). Ces noms sont des exemples, pas une recommandation. Le choix d'un outil se fait sur la qualité des données qu'on saura y maintenir, plus que sur sa richesse de modélisation.

## La tradition française : l'urbanisation du SI

En France, l'architecture d'entreprise s'est longtemps appelée **urbanisation du SI**. La métaphore emprunte à l'urbanisme : le SI se découpe en zones, quartiers et îlots, et la carte d'urbanisme joue le rôle d'un plan d'occupation des sols. L'origine exacte de cette image n'a pas été sourcée **(à vérifier)**.

| Repère | Ce qu'il apporte | Statut |
| --- | --- | --- |
| **Club Urba-EA** | Association créée en 2000 par AXA, la FNAC, ORESYS, la RATP et Suez Lyonnaise des Eaux, pour les organisations qui font évoluer leur SI par l'urbanisme ou l'architecture d'entreprise ; ouvrage *Urbanisme des SI et gouvernance* (Dunod) | Création confirmée ; activité et taille actuelles **(à vérifier)** |
| **CEISAR** | Centre d'excellence en architecture d'entreprise de l'École Centrale Paris, fondé vers 2007–2008 avec des sponsors industriels ; livres blancs sur des cas réels | Activité actuelle **(à vérifier)** |
| **Cigref**, profil « Architecte d'entreprise » | Fiche 1.6 dans l'édition 2024 de la nomenclature, double dimension SI et métier ; responsabilité sur les décisions stratégiques SI, sourcing compris, dans la version 2025 | Numéro de fiche dans la nomenclature d'octobre 2025 **(à vérifier)** |
| **APEC**, fiche « Urbaniste du système d'information » | Relier le SI aux stratégies métier, accompagner les projets, être référent de la cohérence du SI ; poste en DSI ; Bac+5 et environ 7 ans d'expérience ; architecte d'entreprise cité comme intitulé proche | Fiche non datée **(à vérifier)** |
| Fonction publique, fiche « Urbaniste des SI » | Concevoir et tenir à jour la cartographie du SI, en garantir l'intégrité au regard du plan directeur | Confirmé |

« Urbaniste » est l'intitulé historique des années 1990 à 2010 ; « architecte d'entreprise » domine aujourd'hui, comme dans le Cigref. Le Club Urba-EA a d'ailleurs ajouté « EA » à son nom. Dans une offre d'emploi française, les deux intitulés désignent souvent le même poste ; le niveau se lit dans le périmètre (un domaine ou l'entreprise) plus que dans le titre.

## Valeur et critiques

### Le cycle de la tour d'ivoire

La critique est ancienne et constante : des équipes isolées qui produisent des cadres élaborés que peu de gens comprennent et que moins encore utilisent. Forrester la reprend en février 2026 dans un billet qui affirme que les architectes d'entreprise sont « sortis de la tour d'ivoire ». Le même analyste décrit, dans une étude antérieure, un **cycle** : des équipes d'architecture dissoutes après être tombées dans ces travers, puis recréées quelques années plus tard.

Gregor Hohpe propose une autre image : l'architecte d'entreprise ne doit pas seulement être le **cartographe** qui dessine de loin, mais l'**éclaireur** qui va sur le terrain avec les équipes et répond du résultat.

### L'écart entre la pratique et TOGAF

Les travaux de Kotusev sont la critique la plus documentée. Ses études de cas montrent que les organisations pratiquent l'architecture d'entreprise avec de **petits ensembles pragmatiques d'artefacts utiles**, pas avec le corpus complet de TOGAF. Il soutient que les étapes de l'ADM ne sont suivies telles quelles par aucune des entreprises étudiées, et que TOGAF fonctionne davantage comme un symbole que comme un guide. Une étude de 27 organisations (2022) conclut que l'architecture de l'information n'y forme pas un plan complet, mais un ensemble variable d'instruments faiblement reliés. Ce sont des positions d'auteur, sur des échantillons limités ; elles rejoignent cependant ce que décrivent beaucoup de praticiens.

### Des preuves minces

| Source | Constat |
| --- | --- |
| Tamm et al., 2011 | Sur 50 études consacrées aux bénéfices de l'architecture d'entreprise, 6 seulement contenaient des données empiriques |
| Revue *BISE*, 2019 | Il n'existe que quelques études empiriques reliant les activités d'EA à des bénéfices |
| Étude finlandaise, 2024 | Reconnaissance modérée des bénéfices, peu de recherche sur leur mesure |
| Enquêtes d'analystes | Déclaratives ; la plus citée (Forrester, rattachement au CEO) établit une corrélation |

Aucune étude causale sur le retour sur investissement de l'architecture d'entreprise n'a été trouvée. La position honnête est de présenter sa valeur comme **plausible mais peu démontrée quantitativement**, et de la justifier par des résultats visibles : applications retirées, dérogations résorbées, temps de réponse à un régulateur.

### La réponse des analystes : orienter vers les résultats

Gartner défend depuis 2012 une architecture d'entreprise **orientée résultats métier** (business-outcome-driven EA), reprise en 2014–2017 avec une approche « design-driven ». En 2025, ses résumés parlent de **services d'architecture** rendus aux parties prenantes métier et IT, et prédisent l'échec des démarches lancées sans résultat métier clair **(à vérifier)**. Chaque génération du discours se présente comme celle qui sort de la tour d'ivoire ; c'est un indice que le problème tient à l'organisation plus qu'à la méthode.

## Compétences et parcours

| Bloc | Ce qui compte | Différence avec l'architecte solution |
| --- | --- | --- |
| Stratégie et métier | Lire une stratégie, la traduire en capacités, parler coûts et investissements | Devient le cœur du rôle |
| Portefeuille | Arbitrer, séquencer, rationaliser | Spécifique au rôle |
| Influence | Convaincre sans autorité hiérarchique, tenir une position devant la direction | Plus marqué encore |
| Technique | Largeur sur les quatre domaines, cycle de vie des technologies | Moins de profondeur, plus de largeur |

**SFIA 9** formalise la bascule. La compétence d'architecture solution (ARCH) s'arrête au niveau 6. La compétence « Enterprise and business architecture » (**STPL**) couvre les **niveaux 5 à 7** ; au niveau 6, elle inclut le développement d'une architecture à l'échelle de l'entreprise et de ses feuilles de route. Atteindre le niveau 7 suppose donc de passer à l'architecture d'entreprise. Une demande de changement pour SFIA 10, publication visée fin 2027, propose de scinder STPL en « Enterprise architecture » et « Business architecture » ; elle est en attente **(à vérifier)**.

Le parcours type, reconstitué à partir des sources, va de l'ingénieur à l'architecte technique ou applicatif, puis à l'architecte solution, à l'architecte de domaine, à l'architecte d'entreprise et au chief architect. Une variante passe par la business architecture, pour des profils venus du conseil ou du métier. La vraie bascule n'est pas technique : on passe de la responsabilité d'une conception que l'on produit à l'influence sur des décisions d'investissement que l'on ne contrôle pas.

## L'IA : registre, gouvernance, prévisions

L'IA touche le rôle de deux façons, avec des niveaux de preuve très différents.

| Effet | Ce qui change | Niveau de preuve |
| --- | --- | --- |
| **L'inventaire des systèmes d'IA** | L'AI Act demande de savoir quels systèmes d'IA existent, leur finalité, leur fournisseur, leur classe de risque et leur supervision humaine. L'inventaire se greffe sur le référentiel applicatif : système d'IA, application, capacité, owner, fournisseur | Établi : obligations publiées, modules lancés par les éditeurs d'EAM |
| **La gouvernance des plateformes d'agents** | Décider ce qui se mutualise (model gateway, control plane, registre des agents) et ce qui reste propre à chaque cas | Pratique émergente |
| **Le calendrier réglementaire** | Avec l'accord Digital Omnibus, les obligations des systèmes à haut risque de l'annexe III passent au 2 décembre 2027, celles de l'annexe I au 2 août 2028 | Accord confirmé ; publication au Journal officiel **(à vérifier)** |
| **L'automatisation du travail d'EA** | Gartner prévoit que d'ici 2028 des agents IA aideront à produire 50 % des résultats d'architecture d'entreprise | **Prévision** |
| **L'inquiétude des responsables** | Selon le rapport Gartner Heads of EA Agenda 2026, 41 % des heads of EA craignent que leur fonction ne puisse suivre les ambitions IA du métier sans adaptation | **Déclaratif**, résumé seul **(à vérifier)** |

Deux avertissements indépendants valent pour l'inventaire : une liste de noms d'outils n'est pas un inventaire, et le champ qui compte le plus est celui qui désigne **qui détient les preuves** (evidence owner). Un éditeur propose même un patron ArchiMate de référentiel de systèmes d'IA ; c'est une source commerciale, mais les champs qu'il retient (finalité, fournisseur, déployeur, owner métier, classe de risque, supervision humaine) forment une base raisonnable.

Les autres chiffres qui circulent sont des prévisions ou des enquêtes Gartner : 40 % des applications d'entreprise intégrant des agents spécialisés fin 2026 (prévision d'août 2025), 40 % des entreprises rétrogradant ou retirant des agents autonomes d'ici 2027 faute d'une gouvernance différenciée (prévision de mai 2026), 35 % des organisations bloquées en phase pilote (enquête de décembre 2026). Ils disent une direction, pas un fait mesuré.

La tension du moment est nette. Le même discours demande à l'architecte d'entreprise de devenir le **régulateur interne de l'IA** et d'automatiser sa propre production. Le risque est de redevenir un producteur de documentation, cette fois générée.

## Existe-t-il un framework pour ce rôle ?

**Oui, et davantage que pour l'architecte solution : le rôle est nommé par presque tous les référentiels. Mais aucun ne décrit seul la pratique, et la méthode n'est pas le rôle.** TOGAF dit comment conduire une démarche d'architecture d'entreprise ; il ne dit pas comment l'organiser ni comment la faire accepter.

| Cadre | Version, date | Ce qu'il apporte au rôle | Statut de vérification |
| --- | --- | --- | --- |
| **TOGAF G249** « Architecture Roles and Skills » | Septembre 2024, remplace G198 | **La place** : Enterprise, Segment et Chief Architect, au niveau stratégique du paysage | Existence et date confirmées ; définitions non lues **(à vérifier)** |
| **Open CA** (The Open Group) | Exigences v4.0, février 2021 | **La certification par l'expérience** : spécialisation Enterprise Architect, trois niveaux, revue de pairs | Intitulés confirmés ; définitions par extraits |
| **IASA** (CITA) | BTABoK v3.x, date non confirmée | **La certification de la profession** : CITA-P devant un jury, au moins 10 ans d'expérience | Existence d'une spécialisation propre à l'entreprise **(à vérifier)** |
| **SFIA 9**, compétence STPL | 30 octobre 2024 ; SFIA 10 visé fin 2027 | **La compétence** : définition, niveaux 5 à 7, quatre domaines | Définition et niveaux confirmés par extrait |
| **CWA 16458-1:2018**, profil n° 8 « Enterprise Architect » | 2018 | **Le profil européen** : architecture d'ensemble des processus métier et des SI, liée à la stratégie | Texte issu d'une copie de travail |
| **Cigref**, profil « Architecte d'entreprise » | Fiche 1.6 en 2024 ; nomenclature d'octobre 2025 (52 profils) | **Le profil français** : dimensions SI et métier, décisions stratégiques SI | PDF 2025 non lu en entier **(à vérifier)** |
| **APEC**, « Urbaniste du SI » | Non datée | **Le marché de l'emploi français** : missions, profil, intitulés proches | Lue par extraits |
| SAFe | 6.0, mars 2023 | Un Enterprise Architect au niveau du portefeuille | Cohérent avec l'usage courant, contrairement au Solution Architect de SAFe |
| Zachman | v3.0, 2011 | Une ontologie 6×6 dont l'EA est l'usager historique, pas un rôle | Secondaire |

Pour définir le rôle de façon solide, trois sources datées suffisent : **TOGAF G249** pour la place, **SFIA 9 STPL** pour la compétence et les niveaux, le **Cigref** pour le contexte français. Open CA ou IASA s'y ajoutent pour la certification.

## Application : trois assistants IA, une seule entreprise

Le blog suit trois cas : l'[assistant de voyage](../cas-usage-voyage/index.md), l'[assistant e-commerce](../cas-usage-ecommerce/index.md) et l'[assistant de pré-consultation](../cas-usage-pre-consultation/index.md). Supposons qu'un même groupe lance les trois. L'architecte solution de chaque cas regarde sa solution. L'architecte d'entreprise regarde **ce que les trois ont en commun, ce qui les distingue, et ce qu'ils changent au portefeuille**.

### Les capacités

| Capacité | Voyage | E-commerce | Pré-consultation | Lecture |
| --- | --- | --- | --- | --- |
| Exposer l'offre à des agents externes | Oui | Oui | Non | Une capacité nouvelle, partagée par deux métiers |
| Transaction engageante avec approval | Réservation, émission | Commande, paiement | Non | Un même principe, deux systems of record |
| Recueil guidé d'informations | Non | Non | Oui | Propre au cas santé |
| Exécution d'agents (modèles, outils, budgets) | Oui | Oui | Oui | Candidate à la mutualisation |
| Traitement de données de santé | Non | Non | Oui | Exigences propres (RGPD article 9) |

La carte montre d'emblée deux décisions de portefeuille : une capacité « exposition aux agents » commune au voyage et à l'e-commerce, et une capacité « exécution d'agents » commune aux trois.

### Ce qui se mutualise, ce qui ne se mutualise pas

| Brique | Décision probable | Pourquoi |
| --- | --- | --- |
| Model gateway | Mutualiser | Quotas, budgets de tokens, routage de modèles et mesure du coût sont les mêmes partout ; changer de fournisseur ne doit pas toucher chaque cas |
| Control plane des agents : registre, policy engine, tool gateway, kill switch, audit | Mutualiser | Un registre unique est la condition d'un inventaire IA fiable (voir [gouvernance des agents](../securite-identite/gouvernance-audit-multitenancy.md)) |
| Identité et délégation | Mutualiser le standard, pas forcément l'instance | Même modèle d'[identité des agents](../securite-identite/identite-agents-delegation.md) ; périmètres de consentement différents |
| Observabilité | Mutualiser le standard | Mêmes conventions de traces pour comparer coût et qualité (voir [observabilité des agents](../fiabilite-evals/observabilite-agents.md)) |
| MCP server d'exposition | Un par domaine | Chaque system of record garde ses règles ; un serveur unique deviendrait un monolithe d'intégration |
| Environnement du cas santé | Isoler | Données de santé, modèle open-weight local, exigences d'hébergement propres |

Le dernier point illustre le travail réel de l'architecte d'entreprise : une plateforme commune est un principe par défaut, pas un dogme. Le cas santé peut justifier une **dérogation documentée** à la mutualisation, avec son motif et son coût.

### Les principes

| Principe | Effet sur les trois cas |
| --- | --- |
| [Le LLM propose, le code décide](../fondamentaux/llm-propose-code-decide.md) | Aucun agent n'écrit directement dans un system of record |
| [L'approval se fait hors du modèle](../portfolio/adr-003-approval-hors-modele.md) | Réservation et commande passent par une confirmation hors conversation ; la pré-consultation n'a pas d'action irréversible, mais une escalade vers un humain |
| Un agent n'appelle un outil qu'à travers le tool gateway | Le registre reste complet, l'audit aussi |
| Tout système d'IA a un owner métier et un owner des preuves | L'inventaire IA reste exploitable |

### L'inventaire IA

Chacun des trois assistants entre dans le référentiel comme système d'IA, relié à une application, à une capacité, à un owner, à un fournisseur de modèle et à une classe de risque. La **qualification** au sens de l'AI Act relève d'une analyse juridique, que l'architecte d'entreprise ne fait pas ; il garantit que la question a été posée pour chaque système et que la réponse est tracée. Le cas santé, qui touche des données de santé et peut orienter un patient vers les urgences, est celui dont la qualification demande le plus d'attention.

### La feuille de route

Les trois cas suivent déjà un déploiement progressif : lecture d'abord, opérations engageantes ensuite. L'architecte d'entreprise ajoute la dimension transverse : le model gateway et le control plane doivent exister **avant** le deuxième cas, sinon chaque équipe construit le sien et la rationalisation viendra trois ans plus tard, au prix d'une migration.

## Pièges

| Piège | Pourquoi c'est un problème | À la place |
| --- | --- | --- |
| Modéliser tout le SI avant d'avoir une question | Un référentiel complet et inutilisé, périmé avant d'être fini | Partir d'une décision à éclairer : une rationalisation, une demande du régulateur, un arbitrage d'investissement |
| Confondre la méthode et le rôle | Appliquer l'ADM à la lettre, produire des livrables que personne ne lit | Un petit jeu d'artefacts utiles, choisis pour leurs lecteurs |
| Dessiner une cible sans transitions | La cible est juste, le chemin est impossible ou s'arrête à mi-parcours | Des états intermédiaires stables et exploitables |
| Écrire des principes sans implications | Ils sont approuvés par tous et ne changent rien | Pour chaque principe, ce qu'une équipe n'a plus le droit de faire |
| Laisser vieillir le référentiel | Il ne sert plus au régulateur, qui obtient ses réponses d'un tableur parallèle | Des owners par objet, une fraîcheur mesurée, des mises à jour liées aux projets |
| Accorder des dérogations sans échéance | La dette du portefeuille devient invisible | Échéance, plan de remédiation, registre suivi en comité |
| Descendre dans la conception des solutions | Il prend la place de l'architecte solution et perd la vue du portefeuille | Fixer les garde-fous, revoir les décisions transverses seulement |
| Promettre un ROI chiffré | Les preuves académiques sont minces | Montrer des résultats concrets : applications retirées, délais de réponse réglementaire |
| Citer une prévision comme un fait | Les chiffres Gartner sur l'IA sont des prévisions ou des enquêtes déclaratives | Dire « prévision », dater, citer la source |

## Questions d'entretien

1. **Quelle différence entre un architecte d'entreprise et un architecte solution ?** Répondre par le périmètre (portefeuille ou initiative), l'horizon (3 à 5 ans ou durée du projet) et les leviers (règles et cartes ou conception).
2. **Quelle application avez-vous fait retirer, et comment ?** Montrer l'analyse (adéquation fonctionnelle et technique), l'arbitrage et la transition.
3. **À quoi sert une carte des capacités ?** Un langage stable entre direction et DSI, sur lequel on projette applications, coûts et investissements.
4. **Que demande DORA à une banque, et quel lien avec l'architecture d'entreprise ?** Inventaires, cartes de dépendances, registre des prestataires ; le texte ne nomme pas l'architecte, mais son référentiel en devient la source.
5. **Comment évitez-vous la tour d'ivoire ?** Des livrables choisis pour une décision, une présence dans les initiatives, des résultats mesurables.
6. **TOGAF est-il appliqué tel quel dans votre organisation ?** Une réponse honnête parle d'un sous-ensemble adapté ; les travaux de Kotusev donnent l'argument.
7. **Qu'est-ce qui doit être mutualisé quand trois équipes lancent des agents IA ?** Model gateway, control plane, registre ; et ce qui peut justifier une exception.
8. **Le rôle existe-t-il dans un référentiel ?** TOGAF G249, SFIA STPL, CWA 16458, Cigref ; le rôle est nommé partout, mais aucun cadre ne suffit seul.

## Voir aussi

- [Architecte solution](architecte-solution.md) : le rôle voisin, à l'échelle d'une initiative.
- [Architecte logiciel](architecte-logiciel.md) : le rôle voisin, à l'échelle d'un système.
- [TOGAF](togaf.md) : la méthode, l'ADM, les principes et le comité d'architecture.
- [ADR](adr.md) : le format des décisions, utile aussi pour les décisions de portefeuille.
- [Le modèle C4](c4.md) et [arc42](arc42.md) : les vues et le gabarit des dossiers de solution.
- [Gouvernance, audit et multi-tenancy des agents](../securite-identite/gouvernance-audit-multitenancy.md) : le control plane que l'architecte d'entreprise pousse à mutualiser.
- [Agents : du pilote à la production](../veille/agents-pilote-production.md) : le passage à l'échelle vu par des praticiens.

## Sources

Les sources ont été consultées le 12 décembre 2026, par recherche web. Les sites de l'Open Group, de SFIA, du Cigref, de l'APEC, de Gartner et d'EUR-Lex n'étaient pas accessibles directement : leur contenu a été lu par extraits de moteur de recherche, sans le contexte complet de la page. Les études Gartner et Forrester citées sont payantes : seuls leurs résumés publics ont été lus. Le site du Club Urba-EA (urba-ea.org) n'a pas été consulté.

**Cadres et référentiels**

- The Open Group, *Architecture Roles and Skills*, TOGAF Series Guide G249, septembre 2024 (consulté par extraits) : <https://pubs.opengroup.org/togaf-standard/architecture-roles-and-skills/>
- The Open Group, *Architecture Skills Framework*, G198 (consulté par extraits) : <https://pubs.opengroup.org/togaf-standard/architecture-skills-framework/>
- The Open Group, *Open Certified Architect (Open CA)* : <https://www.opengroup.org/certifications/certified-architect-open-ca>
- IASA Global, CITA Professional : <https://www.iasaglobal.org/iasa-professional/>
- SFIA Foundation, SFIA 9, compétence STPL, 30 octobre 2024 (consulté par extraits) : <https://sfia-online.org/en/skillcode/9/STPL>
- SFIA Foundation, demande de changement SFIA 10 sur STPL (en attente) : <https://sfia-online.org/en/sfia-10/change-requests/separate-enterprise-and-business-architecture-stpl-into-2-disctinc-skills>
- CEN, CWA 16458-1:2018, profils européens de rôles TIC (copie de travail) : <https://www.myecole.it/biblio/wp-content/uploads/2020/11/CWA_Part_1_EU_ICT_PROFESSIONAL_ROLE_PROFILES.pdf>
- Scaled Agile, *Enterprise Architect* (SAFe 6.0) : <https://scaledagileframework.com/enterprise-architect>
- The Open Group, ArchiMate 3.2, octobre 2022 : <https://digital-portfolio.opengroup.org/archimate-specs/latest/00-front-matter/copyright.html>

**France**

- Cigref, *Nomenclature des profils métiers du SI*, édition 2024 : <https://www.cigref.fr/wp/wp-content/uploads/2024/10/Cigref_Nomenclature_des_profils_metiers_SI_version_2024.pdf>
- Cigref, *Nomenclature des profils métiers du SI*, octobre 2025 (non lue en entier) : <https://www.cigref.fr/wp/wp-content/uploads/2025/10/Cigref_Nomenclature_des_profils_metiers_SI-octobre-2025.pdf>
- APEC, fiche « Urbaniste du système d'information » (non datée, consultée par extraits) : <https://www.apec.fr/tous-nos-metiers/informatique/urbaniste-du-systeme-dinformation.html>
- Choisir le service public, fiche « Urbaniste des systèmes d'information » : <https://choisirleservicepublic.gouv.fr/metiers/numerique/urbaniste-des-systemes-dinformation/>
- Le Monde Informatique, « Ordre et chaos du SI » (Club Urba-EA), juillet 2010 : <https://www.lemondeinformatique.fr/donnees-ia/2010-07-07-ordre-et-chaos-du-si>
- Le Monde Informatique, « L'École Centrale a son CEISAR », août 2008 : <https://www.lemondeinformatique.fr/it-direction/2008-08-01-l-ecole-centrale-a-son-ceisar>
- Dunod, *Urbanisme des SI et gouvernance* : <https://www.dunod.com/sciences-techniques/urbanisme-si-et-gouvernance-bonnes-pratiques-lrsquoarchitecture-drsquoentreprise>

**Réglementation**

- DORA, article 8, texte lu via un miroir (EUR-Lex inaccessible) : <https://advisera.com/dora-regulation/identification/>
- BCI, *DORA and mapping of information assets* : <https://www.thebci.org/news/dora-and-mapping-of-information-assets.html>
- BDO Malta, *DORA asset and dependency mapping* (commentaire de cabinet) : <https://www.bdo.com.mt/en-gb/insights/dora-insights/dora-asset-and-dependency-mapping-operational-resilience>
- EBA, Single Rulebook, DORA article 28 : <https://www.eba.europa.eu/regulation-and-policy/single-rulebook/interactive-single-rulebook/17753>
- EBA, FAQ sur le reporting du registre d'information DORA, 14 février 2025 : <https://www.eba.europa.eu/sites/default/files/2025-02/5276b0df-4711-443f-a900-61b8a680ff67/20250214%20-%20DORA%20RoI%20reporting%20FAQ.pdf>
- EBA, modification des orientations sur le risque TIC dans le contexte de DORA, 11 février 2025 : <https://eba.europa.eu/publications-and-media/press-releases/eba-amends-its-guidelines-ict-and-security-risk-management-measures-context-dora-application>
- BCE, *Guide on effective risk data aggregation and risk reporting*, mai 2024 : <https://www.ssm.europa.eu/ecb/pub/pdf/ssm.supervisory_guides240503_riskreporting.en.pdf>
- BCE, Supervision Newsletter, 19 février 2025 : <https://www.bankingsupervision.europa.eu/press/publications/newsletter/2025/html/ssm.nl250219.en.html>
- Gibson Dunn, accord Digital Omnibus sur l'AI Act : <https://www.gibsondunn.com/eu-ai-act-omnibus-agreement>

**Pratique, valeur et critiques**

- Svyatoslav Kotusev, *The Practice of Enterprise Architecture*, 2e éd., 2021 ; synthèse CSVLOD (BCS) : <https://www.bcs.org/media/3787/csvlod.pdf>
- BCS, « Enterprise architecture is not TOGAF » (Kotusev) : <https://www.bcs.org/articles-opinion-and-research/enterprise-architecture-is-not-togaf>
- Kotusev, Kurnia, Dilnutt, *Aslib Journal of Information Management*, 2022 : <https://emerald.com/insight/content/doi/10.1108/AJIM-05-2021-0130/full/html>
- Tamm et al., « How does enterprise architecture add value to organisations? », 2011 : <https://uio.no/studier/emner/matnat/ifi/ITLED4260/litteratur/how-does-enterprise-architecture-add-value-to-organisations.pdf>
- *Business & Information Systems Engineering*, 2019 : <https://link.springer.com/article/10.1007/s12599-019-00605-3>
- Gregor Hohpe, « Enterprise Architects: From Cartographers to Scouts » : <https://architectelevator.com/architecture/enterprise-architects-cartographers-scouts/>
- Forrester, « Enterprise Architects Have Stepped Out Of The Ivory Tower », 12 février 2026 : <https://www.forrester.com/blogs/enterprise-architects-have-stepped-out-of-the-ivory-tower/>
- Forrester, *Companies Where EA Reports To The CEO Have Better Revenue Growth*, 2024 (résumé) : <https://www.forrester.com/report/companies-where-ea-reports-to-the-ceo-have-better-revenue-growth/RES182402>
- Forrester, *Enterprise Architecture Continues To Solidify Its Role*, 2025 (résumé) : <https://www.forrester.com/report/enterprise-architecture-continues-to-solidify-its-role-in-modern-organizations-2025/RES190512>
- Gartner, communiqué de 2017 sur l'EA orientée résultats et plateformes : <https://www.gartner.com/en/newsroom/press-releases/2017-03-30-gartner-says-that-by-2018-half-of-ea-business-architecture-initiatives-will-focus-on-defining-and-enabling-digital-business-platform-strategies>
- LeanIX, *Gartner TIME model* (source éditeur) : <https://www.leanix.net/en/wiki/ea/gartner-time-model>

**Outils et IA**

- Bizzdesign, acquisition d'Alfabet, 9 janvier 2025 : <https://bizzdesign.com/news/news-bizzdesign-adds-alfabet>
- Latham & Watkins, acquisition de MEGA International par Bizzdesign, novembre 2024 : <https://www.lw.com/en/news/2024/11/latham-advises-bizzdesign-on-acquisition-of-mega-international>
- Gartner, *Predict 2026: AI Agents Will Redefine How EA Works* (résumé, prévision) : <https://www.gartner.com/en/documents/7173730>
- Gartner, prévision sur les agents dans les applications d'entreprise, 26 août 2025 : <https://www.gartner.com/en/newsroom/press-releases/2025-08-26-gartner-predicts-40-percent-of-enterprise-apps-will-feature-task-specific-ai-agents-by-2026-up-from-less-than-5-percent-in-2025>
- Gartner, communiqué sur la gouvernance des agents d'IA, 26 mai 2026 : <https://www.gartner.com/en/newsroom/press-releases/2026-05-26-gartner-says-applying-uniform-governance-across-ai-agents-will-lead-to-enterprise-ai-agent-failure>
- Gartner, communiqué sur la phase pilote de l'IA, 9 décembre 2026 : <https://gartner.com/en/newsroom/press-releases/2026-12-09-gartner-says-35-percent-of-organizations-remain-locked-in-the-ai-pilot-phase>
- BOC Group, référentiel de systèmes d'IA en ArchiMate pour l'AI Act (source éditeur) : <https://www.boc-group.com/en/blog/ea/building-an-ai-system-repository-for-the-eu-ai-act-using-archimate>
- SANS, « Readiness gap: most organisations don't know what AI they're running » : <https://www.sans.org/blog/readiness-gap-most-organisations-dont-know-what-ai-theyre-running>
- Information Age, « The AI inventory is the EU AI Act artefact most teams underestimate » : <https://www.information-age.com/the-ai-inventory-is-the-eu-ai-act-artefact-most-teams-underestimate-123516820/>

Non consultés directement et cités seulement par leur résumé ou par des tiers : les résumés Gartner de 2025 et 2026 sur le rattachement au CEO, le modèle opérationnel distribué, la gouvernance par comité et le Heads of EA Agenda Report 2026 (adresses exactes non établies) ; le billet Forrester « Still Federating After All These Years » (titre seul) ; le texte d'ArchiMate « Snapshot 1 ».
