---
title: "L'architecte solution en grande entreprise"
sidebar_label: Architecte solution
sidebar_position: 11
description: "Le rôle d'architecte solution dans les grandes entreprises : son périmètre, sa place entre architecture d'entreprise et architecture logicielle, sa gouvernance, ses livrables, sa carrière, et les référentiels qui le définissent (TOGAF G249, SFIA, cadre britannique, Open CA, IASA, SAFe)."
---

# L'architecte solution en grande entreprise : rôle, gouvernance et référentiels

L'architecte solution est l'un des postes d'architecture les plus recrutés dans les grandes entreprises, et l'un des plus mal définis. L'intitulé recouvre un rôle interne de conception, un rôle d'avant-vente chez les éditeurs cloud et un rôle d'agilité à l'échelle dans SAFe. Cette fiche décrit le rôle tel qu'il se pratique dans une entreprise utilisatrice, puis passe en revue les cadres qui le nomment.

:::tip En bref
- L'architecte solution porte la conception d'**une solution qui traverse plusieurs systèmes**, sous les garde-fous de l'architecture d'entreprise et au-dessus de la conception détaillée de chaque système.
- Sa frontière opérationnelle est le passage du **HLD** (conception générale) au **LLD** (conception détaillée), qui revient aux architectes logiciel et techniques.
- Il défend son dossier devant un **ARB** ou une design authority, consigne ses arbitrages en **ADR** et reste impliqué jusqu'à la mise en œuvre.
- **Aucun cadre unique ne définit le rôle.** Plusieurs cadres le nomment, chacun sous un angle : TOGAF G249 (la place), SFIA (la compétence), le cadre britannique (la carrière), Open CA et IASA (la certification).
- Le « Solutions Architect » des éditeurs cloud et le « Solution Architect » de SAFe sont des **homonymes** : même intitulé, autre rôle.
- Le rôle se déplace du contrôle vers la facilitation : advice process, garde-fous intégrés aux plateformes, gouvernance des agents d'IA.
:::

:::note Niveau de preuve
Les sources de cette fiche ont été consultées le 11 décembre 2026, surtout par extraits de recherche : les sites de l'Open Group, de SFIA, du Cigref et du gouvernement britannique n'ont pas pu être lus en entier. Les définitions sont donc paraphrasées, et les points qui n'ont pas été relus dans la source primaire sont marqués **(à vérifier)**.
:::

## Le rôle en une phrase

L'architecte solution conçoit **comment une initiative métier se réalise à travers plusieurs systèmes**, en respectant les principes de l'entreprise, et il répond de cette conception jusqu'à la mise en service.

Trois mots portent la définition :

| Mot | Ce qu'il signifie | Ce qu'il exclut |
| --- | --- | --- |
| **Une** solution | Un projet, un programme ou une initiative, avec un début et une fin | Le portefeuille entier, qui relève de l'architecture d'entreprise |
| **Plusieurs** systèmes | Intégration, flux de données, responsabilités entre applications | L'organisation interne d'un seul système, qui relève de l'architecte logiciel |
| **Répond** de | Arbitrages tracés, conformité, suivi en livraison | Le dossier remis puis abandonné |

## Ce que l'architecte solution porte

Les offres d'emploi des grandes entreprises, notamment bancaires, et les descriptions publiques du rôle convergent sur cinq responsabilités.

| Responsabilité | En pratique |
| --- | --- |
| Concevoir une solution qui couvre plusieurs systèmes | Découpage en systèmes et en responsabilités, flux, intégrations, données |
| Traduire le besoin en conception | Exigences fonctionnelles **et** non fonctionnelles : disponibilité, sécurité, coût, réversibilité |
| Décider et documenter les arbitrages | Options comparées, décision, conséquences, condition de réexamen |
| Garantir la conformité | Standards d'entreprise, sécurité, réglementation du secteur |
| Rester impliqué jusqu'à la mise en œuvre | Accompagnement des équipes, contrôle de l'écart entre conception et réalisation |

Le cadre de carrière du gouvernement britannique gradue le rôle par son périmètre : l'associate assiste d'autres architectes, l'architecte solution est responsable d'une solution, le senior d'une solution plus complexe, le lead d'un groupe de projets ou d'un domaine, le principal d'un grand programme ou d'un domaine critique. Le même cadre associe au rôle une **perspective commerciale** : coûts, fournisseurs, contrats.

Dans les secteurs régulés, la conformité pèse plus lourd. Des offres bancaires de 2025 et 2026 demandent l'alignement sur les standards de sécurité, réglementaires et d'entreprise, la participation aux revues du comité d'architecture et le guidage des équipes « pour garantir l'alignement avec l'architecture approuvée ».

## Sa place parmi les rôles voisins

Le découpage habituel des grandes entreprises va du portefeuille au code. Il n'est écrit tel quel dans aucun standard, mais il est cohérent avec TOGAF, qui décrit l'architecte solution comme plus centré sur les SI que l'architecte d'entreprise, tout en devant comprendre l'environnement métier où la solution sera livrée.

[![Où se situe l'architecte solution : l'architecture d'entreprise (portefeuille, principes, standards, cartographie, cible) transmet des garde-fous à l'architecte solution (une solution, plusieurs systèmes ; HLD, ADR, exigences non fonctionnelles, transition) ; sous une frontière HLD / LLD, l'architecte solution transmet HLD et ADR aux architectes logiciel (LLD d'un système) et aux architectes techniques (LLD de plateforme et d'infrastructure), qui guident les équipes produit et plateforme ; à droite, l'architecte solution présente son dossier à l'ARB ou design authority, où siège l'architecture d'entreprise, et échange options, coûts et besoin avec le product owner et le métier](/img/schemas/role-architecte-solution.drawio.svg)](pathname:///img/schemas/role-architecte-solution.drawio.svg)

*Chaque couche reçoit des garde-fous de celle du dessus ; l'architecte solution répond d'une solution entière, pas du détail de chaque système.*

### Qui fait quoi

| Rôle | Périmètre | Question | Livrables typiques | Horizon |
| --- | --- | --- | --- | --- |
| [Architecte d'entreprise](architecte-entreprise.md) | Le portefeuille, l'entreprise | Quel SI pour quelle stratégie ? | Principes, cartographie des capacités, cible, feuille de route | 3 à 5 ans |
| **Architecte solution** | Une solution, plusieurs systèmes | Comment réaliser cette initiative dans le respect de la cible ? | HLD, vues C4 de contexte et de containers, ADR, exigences non fonctionnelles, plan de transition | Durée du projet ou du programme |
| [Architecte logiciel](architecte-logiciel.md) | Un système ou un produit | Comment organiser ce système ? | LLD, modules, patterns, contrats d'API | Vie du produit |
| Architecte technique | Une plateforme, une infrastructure | Sur quoi et comment l'exécuter ? | Topologie, dimensionnement, exploitation | Vie de la plateforme |
| Product owner | Un produit, sa valeur | Quoi construire, dans quel ordre ? | Backlog, priorités, critères d'acceptation | Itération, trimestre |
| Équipes de livraison | Leur périmètre de code | Comment le construire et l'opérer ? | Code, tests, déploiements | Sprint |

La phrase qui résume le partage vient des éditeurs d'outils d'architecture d'entreprise : l'architecte d'entreprise fixe le **pourquoi** et le **quoi** avec les garde-fous, l'architecte solution en tire le **comment** au niveau de la solution. En aval, l'architecte technique ou logiciel rend la conception constructible.

### La frontière HLD / LLD

| | HLD (High-Level Design) | LLD (Low-Level Design) |
| --- | --- | --- |
| Porté par | L'architecte solution | Les architectes logiciel et techniques, les tech leads |
| Contenu | Systèmes impliqués, responsabilités, flux, intégrations, choix structurants, exigences non fonctionnelles chiffrées | Composants internes, modèles de données détaillés, contrats précis, configuration |
| Granularité | La solution | Un système |
| Décisions | Celles qui engagent plusieurs systèmes ou sont coûteuses à défaire | Celles qui restent dans un système |
| Revue | ARB ou design authority | Revue d'équipe, revue de code, tech lead |

Le critère utile n'est pas la taille de la décision, mais **son rayon d'impact** : une décision qui touche plusieurs systèmes ou plusieurs équipes remonte au niveau solution.

### Le product owner n'est pas un client de l'architecte

L'architecte solution et le product owner négocient en permanence : le product owner porte la valeur et les priorités, l'architecte porte la faisabilité, le coût et le risque. L'architecte lui rend des **options chiffrées** plutôt qu'un verdict. Quand l'architecte décide seul du périmètre fonctionnel, ou quand le product owner tranche un choix structurant sans éclairage, l'un des deux sort de son rôle.

## Organisation centrale ou embarquée

| Modèle | Fonctionnement | Avantages | Risques |
| --- | --- | --- | --- |
| Pool central | Les architectes appartiennent à une direction de l'architecture et sont affectés aux programmes | Cohérence, partage des standards, mobilité entre projets | Distance au terrain, dossiers livrés sans suivi |
| Embarqué | L'architecte est à plein temps dans un programme ou une ligne de produits, relié à la communauté d'architecture par une chapter | Proximité, responsabilité de livraison | Dérive locale, standards contournés, isolement |
| Hybride | Rattachement hiérarchique central, affectation longue à un flux de valeur | Équilibre entre les deux | Double allégeance à gérer |

Des praticiens rapportent que, dans les transformations numériques, l'architecte solution est le plus souvent embarqué à plein temps dans le projet, tandis que l'architecte d'entreprise intervient au besoin. Aucune donnée chiffrée sur la proportion des deux modèles n'a été trouvée.

## Deux homonymes à écarter

### L'architecte solution des éditeurs cloud

Chez AWS, Microsoft ou Google, « Solutions Architect » désigne d'abord un **rôle tourné vers le client** : avant-vente, conseil technique, succès client, adoption de la plateforme. Chez AWS, le SA travaille avec les équipes commerciales pour accélérer l'adoption des services ; chez Microsoft, le Cloud Solution Architect appartient à l'organisation Customer Success.

| | Architecte solution d'entreprise | Solutions Architect d'éditeur |
| --- | --- | --- |
| Employeur | L'entreprise utilisatrice | L'éditeur |
| Client | Le métier interne | L'entreprise cliente |
| Objectif | Une solution conforme, durable, au juste coût | L'adoption et la consommation de la plateforme |
| Fournisseurs | Arbitre entre plusieurs | En représente un |
| Gouvernance | Passe en ARB, applique les standards internes | Hors de la gouvernance du client |

Les certifications éditeurs (AWS Solutions Architect, Azure Solutions Architect Expert, Google Professional Cloud Architect) valident la conception **sur une plateforme donnée**. Elles ne couvrent ni la gouvernance, ni l'arbitrage entre fournisseurs, ni l'alignement sur l'architecture d'entreprise. Elles restent utiles, mais ne décrivent pas le rôle.

### Le Solution Architect de SAFe

SAFe 6.0 (mars 2023) conserve trois rôles d'architecte : l'Enterprise Architect au niveau du portefeuille, le **Solution Architect** au niveau du Solution Train, qui coordonne plusieurs ARTs, et le **System Architect** au niveau d'un ART. La version 6.0 a renommé l'ancien « Solution Arch/Eng » en « Solution Architect ».

:::warning Piège de vocabulaire
Dans une entreprise organisée en SAFe, l'architecte solution au sens courant (un programme, plusieurs systèmes) correspond souvent au **System Architect** d'un ART. Le Solution Architect de SAFe opère un cran au-dessus, sur une très grande solution qui mobilise plusieurs trains. Avant de comparer deux postes, il faut demander à quel niveau SAFe ils se situent.
:::

## La gouvernance : ARB, design authority, ADR

### L'architecte présente, le comité décide sur l'exception

Dans le modèle classique, l'architecte solution **prépare et présente** son dossier à un Architecture Review Board (ARB) ou à une design authority. Il en assume ensuite la conformité pendant la livraison. Aux niveaux élevés, il change de côté : des offres bancaires décrivent des principal architects qui conduisent eux-mêmes les revues ARB des conceptions proposées. TOGAF 10 range l'Architecture Board dans son volume consacré au contenu, à la capacité et à la gouvernance.

| Décision | Qui décide | Ce que l'architecte solution apporte |
| --- | --- | --- |
| Choix de conception dans les standards | L'architecte solution | Un ADR, visible du comité |
| Choix qui touche un principe ou un standard | L'ARB | Options, analyse de risque, recommandation |
| Dérogation (waiver) à un standard | L'ARB | La demande, le risque accepté, un plan de remédiation et une échéance |
| Choix à impact stratégique (nouveau fournisseur, nouvelle plateforme) | L'ARB, parfois au-delà | Le dossier complet, coûts compris |

Ce partage est l'usage décrit par les praticiens. Aucune charte d'ARB ni procédure de dérogation d'une entreprise nommée n'a pu être lue : le rôle de l'architecte dans les dérogations est une pratique courante, pas une règle publiée.

### L'ADR, l'outil qui a traversé les modèles

L'[ADR](adr.md) (Architecture Decision Record) remonte au billet de Michael Nygard (2011) : titre, contexte, décision, statut, conséquences. Le Technology Radar de Thoughtworks l'a placé en **Adopt** dès 2017–2018, en recommandant de le conserver dans le gestionnaire de sources plutôt que dans un wiki, puis l'a retiré du Radar, la pratique étant jugée acquise.

Une remarque récente du même Radar change le statut de l'ADR : des ADR obsolètes ou contradictoires dans un dépôt peuvent induire en erreur les agents de code. Le journal de décisions devient aussi un **contexte pour l'IA**, ce qui impose de marquer les ADR remplacés.

### Le modèle concurrent : l'advice process

Dans l'advice process d'Andrew Harmel-Law (Thoughtworks), n'importe qui peut prendre une décision d'architecture, à condition d'avoir consulté les personnes concernées et les experts. La décision appartient à celui qui la prend. L'architecte passe **du décider au faciliter** : ADR, forum consultatif ouvert, principes partagés. L'approche est détaillée dans *Facilitating Software Architecture* (O'Reilly, décembre 2024).

| | ARB formel | Advice process |
| --- | --- | --- |
| Qui décide | Le comité | Celui qui porte la décision, après consultation |
| Rôle de l'architecte | Présenter, défendre, appliquer | Faciliter, conseiller, tenir le journal |
| Force | Traçabilité, conformité démontrable | Vitesse, responsabilisation des équipes |
| Risque | Goulot d'étranglement, contournement | Décisions hétérogènes, consultation de façade |
| Terrain naturel | Secteurs régulés, décisions irréversibles | Organisations produit, décisions réversibles |

Pour une banque ou un assureur, les deux modèles se dosent plus qu'ils ne s'opposent : un ARB réservé aux décisions à fort risque ou irréversibles, l'advice process pour le reste.

## Les livrables

| Livrable | Contenu | Pour qui |
| --- | --- | --- |
| Dossier d'architecture de solution (SAD) ou HLD | Contexte, existant, cible, systèmes impliqués, flux | ARB, équipes, exploitation |
| Vues d'architecture | [C4](c4.md) contexte et containers, ou vues ArchiMate selon l'entreprise | Tous les lecteurs |
| Registre de décisions | [ADR](adr.md) des choix structurants | Équipes, ARB, successeurs |
| Exigences non fonctionnelles | Exigences chiffrées avec critères d'acceptation | Équipes, tests, exploitation |
| Registre des risques | Probabilité, impact, propriétaire, mitigation | ARB, direction de projet |
| Estimation des coûts | Construction, exploitation, licences | Sponsor, achats |
| Plan de transition | Coexistence, migration de données, bascule, retour arrière | Équipes, exploitation, métier |
| Dossier de passage en ARB | Synthèse, décisions demandées, dérogations | ARB |

Un gabarit comme [arc42](arc42.md) couvre la plupart de ces rubriques. Deux livrables pourtant attendus sont mal représentés dans les gabarits publics : le **plan de transition** et le **dossier de passage en ARB**. Ce sont souvent eux qui distinguent un architecte solution expérimenté.

## Compétences et échelle de carrière

### Trois blocs de compétences

| Bloc | Contenu | Évolution avec l'ancienneté |
| --- | --- | --- |
| Technique | Intégration, cloud, sécurité, données, exigences non fonctionnelles | Reste nécessaire, devient plus large que profond |
| Métier et commercial | Connaissance du domaine, coûts, fournisseurs, contrats | Croît |
| Relationnel | Communication, facilitation, négociation, lecture des jeux de pouvoir | Croît fortement |

Mark Richards et Neal Ford comptent la capacité à comprendre et à naviguer le climat politique de l'entreprise parmi les attentes fondamentales envers un architecte. Gregor Hohpe la résume par l'image de l'« Architect Elevator » : la valeur de l'architecte tient au nombre d'étages qu'il sait parcourir entre la salle des machines et la direction, pas à l'étage où il siège.

### Une échelle publique : le cadre britannique croisé avec SFIA

Aucune échelle n'est standardisée dans l'industrie. La référence publique la plus claire est le **Government Digital and Data Profession Capability Framework** britannique, ex-« DDaT Capability Framework », renommé le 1er décembre 2023. Il distingue cinq niveaux d'architecte solution et sépare la famille solution des familles enterprise, technical, security, network et business architect. Chaque compétence y est notée sur quatre niveaux : awareness, working, practitioner, expert.

**SFIA 9**, publié le 30 octobre 2024 et toujours en vigueur fin 2026, définit la compétence « Solution architecture » (code ARCH) comme le développement et la communication d'une architecture de solution multidimensionnelle au service de résultats métier convenus. Elle n'existe qu'aux **niveaux 4, 5 et 6**. Elle est bornée en dessous par « Systems design » (DESN, niveaux 2 à 6) et au-dessus par « Enterprise and business architecture » (STPL, niveaux 5 à 7).

| Niveau (cadre britannique) | Périmètre | Correspondance SFIA indicative |
| --- | --- | --- |
| Associate solution architect | Assiste d'autres architectes solution | DESN 3–4, sous la plage ARCH |
| Solution architect | Une solution | ARCH 4 |
| Senior solution architect | Une solution plus complexe, peut encadrer | ARCH 5 |
| Lead solution architect | Un groupe de projets ou un domaine complexe | ARCH 5–6 |
| Principal solution architect | Un grand programme ou un domaine critique | ARCH 6, souvent STPL 6 |
| Au-delà : architecte d'entreprise, head of architecture, CTO | Portefeuille, stratégie | STPL 6–7 |

La correspondance SFIA de ce tableau est une **lecture indicative**, pas une table officielle. Elle fait apparaître un fait utile : il n'y a pas de niveau 7 en architecture solution dans SFIA 9. Atteindre le plus haut niveau de responsabilité suppose de basculer vers l'architecture d'entreprise.

:::caution À vérifier
- **Cadre britannique** : les intitulés des cinq niveaux et leurs périmètres viennent d'extraits de la page officielle du rôle (mise à jour vers début 2024). Le texte complet, en particulier pour les niveaux lead et principal, n'a pas été relu.
- **SFIA 9, ARCH** : la définition et la plage de niveaux 4 à 6 sont confirmées par extrait ; les descriptions détaillées de chaque niveau n'ont pas été lues.
- **SFIA 10** est en consultation, avec une publication visée fin 2027 : la plage de niveaux et le découpage de STPL pourraient changer.
:::

## Les dérives connues et leur cause

Les critiques du rôle sont anciennes et constantes. Chacune a une cause d'organisation, et donc un remède d'organisation.

| Dérive | Symptôme | Cause structurelle | Remède |
| --- | --- | --- | --- |
| Tour d'ivoire (Hohpe) | Une équipe centrale qui ne traite que des sujets abstraits et impose des règles qui ralentissent les projets | Pool central sans responsabilité de livraison | Embarquer l'architecte, le rendre comptable de la mise en service |
| Architecte PowerPoint (la « mouette » de Johanna Rothman) | Arrive, laisse des diagrammes, repart | Évaluation sur les livrables plutôt que sur le résultat | Suivi en livraison, revue de l'écart entre conception et réalisation |
| Architecture astronaut (Spolsky, 2001) | Abstraction sans fin, cadres génériques jamais utilisés | Absence de problème concret à résoudre | Partir d'un cas, d'une exigence chiffrée |
| Architectus Reloadus (Fowler, 2003) | Décide tout en amont, seul | Confusion entre architecte et décideur unique | Viser l'Architectus Oryzus, qui fait monter l'équipe en compétence |
| ARB goulot d'étranglement | Les équipes attendent ou contournent le comité | Toutes les décisions passent par le comité, sans hiérarchie | Revues hiérarchisées par risque, délai cible, ADR pour le reste |
| Confusion des rôles | Chevauchement avec l'architecte d'entreprise, le tech lead, le product manager ou le SA de l'éditeur | Périmètres non écrits | Un tableau « qui fait quoi » comme celui de cette fiche, validé par la direction |

## Ce qui fait évoluer le rôle

### L'agile à l'échelle dissout le rôle central

Hors SAFe, les cadres d'agilité à l'échelle ne prévoient pas d'architecte central. Disciplined Agile place un **Architecture Owner** dans l'équipe, explicitement non hiérarchique, chargé de faciliter l'architecture plutôt que de l'imposer. LeSS s'appuie sur des communautés de pratique. Team Topologies décrit des équipes **enabling** qui transmettent des compétences par l'accompagnement. Lire l'architecte comme une enabling team est une interprétation répandue, que le livre ne formule pas lui-même.

### Le modèle produit et plateforme transforme les standards en outils

Dans un modèle d'équipes pérennes organisées par produit ou par plateforme, l'architecte solution est rattaché à un flux de valeur plutôt qu'à un projet. Gartner a écrit, dans une note payante d'environ 2021, que l'architecte solution traditionnel serait remplacé par un **product architect** dans ces organisations ; seul le résumé est public.

Les standards changent de forme : au lieu d'un document que l'ARB fait respecter, ils deviennent des capacités de plateforme (golden paths, gabarits, policy-as-code) et des **fitness functions**, des contrôles automatiques de propriétés d'architecture décrits dans *Building Evolutionary Architectures* (O'Reilly, 2e éd., 2022). L'architecte passe de **gardien** à **concepteur de garde-fous**. Ce déplacement est une tendance documentée par les praticiens ; aucune mesure ne quantifie encore le recul des ARB.

### L'IA élargit le périmètre et automatise une partie du travail

| Effet | Ce qui change pour l'architecte solution | Exemples |
| --- | --- | --- |
| Le périmètre s'élargit | Les composants d'IA deviennent des briques de solution à intégrer : RAG, systèmes agentiques, modèles spécialisés | Le rapport de tendances InfoQ 2025 en fait des patterns courants |
| La gouvernance des agents devient un livrable | Qui autorise quoi, quelle traçabilité, quel niveau de contrôle selon le risque | Gartner (mai 2026) juge qu'une gouvernance uniforme de tous les agents mène à l'échec |
| La réglementation garde le sujet ouvert | Traçabilité et contrôle humain des systèmes à haut risque | Les obligations « haut risque » de l'AI Act sont repoussées à décembre 2027 et août 2028 par l'accord Digital Omnibus (publication au Journal officiel non vérifiée) |
| Une partie du travail s'automatise | Premiers jets d'ADR, détection de dérive d'architecture | Retours de praticiens et prépublications : le gain existe sur les brouillons, la validation reste humaine |

Les éditeurs suivent : AWS a remplacé l'examen Solutions Architect Professional SAP-C02 par **SAP-C03**, disponible le 17 novembre 2026, en invoquant l'élargissement du rôle.

## Existe-t-il un framework pour ce rôle ?

**Non, pas un seul. Oui, plusieurs partiels qui se complètent.** Aucun cadre ne joue pour l'architecte solution le rôle que joue le PMBOK pour le chef de projet. En revanche, une demi-douzaine de cadres nomment le rôle, chacun sous un angle différent.

| Cadre | Version, date | Ce qu'il apporte au rôle | Statut de vérification |
| --- | --- | --- | --- |
| **TOGAF G249** « Architecture Roles and Skills » (The Open Group) | Septembre 2024, remplace G198 ; TOGAF 10 (2022, « 2025 Update ») | **La place** : l'architecte solution parmi les rôles d'architecte, au niveau « capability » du paysage, avec un profil de compétences | Existence et date confirmées ; liste des rôles et définitions par extraits seulement **(à vérifier)** |
| **SFIA 9**, compétence ARCH | 30 octobre 2024 ; SFIA 10 visé fin 2027 | **La compétence** : définition et niveaux 4 à 6, bornés par DESN et STPL | Définition et niveaux confirmés par extrait ; descriptions de niveau non lues **(à vérifier)** |
| **Cadre du gouvernement britannique** (ex-DDaT) | Renommé le 1er déc. 2023 ; page du rôle vers début 2024 | **La carrière** : cinq niveaux gradués par le périmètre, compétences notées sur quatre niveaux | Confirmé par extraits ; texte complet non lu **(à vérifier)** |
| **Open CA** (The Open Group) | Exigences v4.0, février 2021 ; actif en 2026 | **La certification par l'expérience** : spécialisation « Solution Architect », trois niveaux, entretien de pairs | Intitulés confirmés ; définitions par extraits |
| **IASA BTABoK / CITA** | BTABoK v3.x, date non confirmée | **La certification par le corpus** : spécialisation Solution de CITA-A ; CITA-P devant un jury | Spécialisation confirmée ; détail des piliers partiellement non vérifié |
| **BCS** (Royaume-Uni) | Syllabus Solution Architecture, 2023 (date non vérifiée) | **L'examen** : le candidat doit savoir définir le rôle et le situer par rapport aux autres domaines | Confirmé par extrait du syllabus |
| **SAFe** | 6.0, mars 2023 | Un rôle **homonyme**, au niveau du Solution Train | Renommage confirmé ; pages de rôle lues via résumés |
| Éditeurs cloud (AWS, Microsoft, Google) | SAA-C03 ; SAP-C03 (17 nov. 2026) ; AZ-305 (guide du 17 avr. 2026) | La conception **sur une plateforme**, au sens éditeur | Confirmé par extraits des guides d'examen |
| ISO/IEC/IEEE 42010, 42020, 42030 | 2022, 2019, 2019 | **Le vocabulaire** : parties prenantes, préoccupations, points de vue, vues ; aucun rôle défini | Portée confirmée |
| Zachman | v3.0, 2011 | Une perspective « Architect », pas un rôle | Secondaire |
| TOGAF 9.x, chapitre 46 | Remplacé | Aucun rôle Solution Architect : c'est l'origine de l'idée, fausse aujourd'hui, que TOGAF ne le reconnaît pas | Confirmé par extrait |
| e-CF (EN 16234-1) et profils CWA 16458 | 2019 ; 2018 | Pas d'architecte solution ; le plus proche est le **Solution Designer** | Texte du profil issu d'une copie de travail |
| ESCO | Version non vérifiée | Pas d'architecte solution ; le plus proche est « ICT system architect » | Via miroirs tiers |
| **Cigref**, nomenclature des profils métiers du SI | Octobre 2025, 52 profils ; version anglaise juillet 2026 | Pas de profil « architecte solution » trouvé ; « Architecte d'entreprise » et « Architecte technique » existent | Absence non confirmée **(à vérifier)** |
| APEC | Fiches non datées | Pas de fiche dédiée ; métiers voisins (urbaniste SI, architecte système) | Recherche négative |

Pour définir le rôle de façon solide, il suffit d'empiler quatre sources datées : **TOGAF G249** pour la place dans la hiérarchie, **SFIA 9 ARCH** pour la compétence, le **cadre britannique** pour la carrière, **Open CA ou IASA** pour la certification. SAFe et les éditeurs cloud se citent à part, comme homonymes.

:::caution À vérifier avant de s'en servir comme référence
- **TOGAF G249** : la liste des rôles (Solution, Enterprise, Segment, Chief Architect) et le positionnement de la conception « au niveau système ou sous-système » viennent d'extraits. Le texte du guide n'a pas été relu.
- **Cigref 2025** : l'absence de profil « architecte solution » repose sur une recherche dans les extraits ; le PDF complet n'a pas pu être lu. En France, l'architecte solution semble être un **intitulé d'usage des grandes entreprises, sans fiche normalisée**, placé de fait entre l'architecte d'entreprise et l'architecte technique.
:::

Une erreur courante, présente notamment sur Wikipédia, affirme que l'Open Group ne reconnaît pas le rôle d'architecte solution. C'était vrai de TOGAF 9.x. Ce ne l'est plus depuis G198, puis G249.

## Application : l'architecte solution sur l'assistant de voyage

Le [cas voyage](../cas-usage-voyage/index.md) est un bon terrain : ouvrir une plateforme de voyage aux assistants IA externes est une initiative qui traverse plusieurs systèmes, avec des écritures irréversibles et des données personnelles.

### Le périmètre

| Dans le périmètre de l'architecte solution | Hors de son périmètre |
| --- | --- |
| La solution « réservation par assistant IA » de bout en bout : API gateway, agent interface (MCP server), orchestrator, services métier, systems of record, paiement, identity provider, observabilité | La stratégie de distribution de l'entreprise et le choix d'ouvrir ce canal : architecture d'entreprise et direction |
| Les responsabilités entre ces systèmes : l'agent propose, le system of record décide | L'organisation interne du MCP server ou de l'orchestrator : architectes logiciel |
| Les exigences non fonctionnelles de la solution : latence, quotas, coût par recherche, traçabilité | Le dimensionnement du cluster d'orchestration : architecte technique et plateforme |
| La séquence de mise en service : lecture d'abord, écritures ensuite | Le backlog et l'ordre des fonctionnalités : product owner |

### Les livrables

| Livrable | Dans le blog |
| --- | --- |
| Vues C4 de contexte et de containers | [Architecture C4 du cas voyage](../cas-usage-voyage/architecture.md) |
| ADR des choix structurants | [ADR-001 à ADR-004 du portfolio](../portfolio/index.md) : agent ou workflow, exposition, approval hors du modèle, orchestration durable |
| Exigences non fonctionnelles | [Exigences du cas voyage](../cas-usage-voyage/exigences.md) |
| Analyse des menaces | [Threat model du cas voyage](../portfolio/threat-model-voyage.md) |
| Preuve des choix risqués | [PoC du MCP server](../portfolio/poc-travel-mcp-server.md) |
| Plan de transition | Le déploiement progressif : recherche et prix d'abord, réservation ensuite, avec un critère de passage |
| Dossier ARB | Synthèse des quatre ADR, risques résiduels, dérogations éventuelles |

L'ADR-004 du portfolio, resté « Proposé » tant que les mesures manquent, illustre la posture attendue : l'architecte solution ne fait pas accepter une décision avant d'avoir la preuve qui la soutient.

### Qui il consulte

| Interlocuteur | Sujet | Ce que l'architecte solution en attend |
| --- | --- | --- |
| Architecte d'entreprise | Principes (le system of record décide), cible du SI, standards d'intégration | Les garde-fous, et un avis sur toute dérogation |
| Sécurité | Délégation d'identité, prompt injection, trust boundaries | La validation du threat model |
| DPO, juridique | Données personnelles du voyageur, consentement | Les contraintes de conservation et de base légale |
| Product owner | Parcours prioritaires, seuil d'approval acceptable pour le voyageur | Les arbitrages entre friction et sécurité |
| Architectes logiciel | MCP server, orchestrator, services de réservation | Le LLD et la faisabilité des contrats |
| Architecte technique, plateforme | Cluster d'orchestration, gateway, observabilité | Coût d'exploitation, topologie, reprise |
| Exploitation | Supervision, astreinte, gestion des incidents | Les conditions de mise en production |
| ARB | Les quatre ADR, le threat model, la transition | La décision, et les réserves éventuelles |

## Pièges

| Piège | Pourquoi c'est un problème | À la place |
| --- | --- | --- |
| Descendre dans le LLD de chaque système | Il prend la place de l'architecte logiciel et perd la vue d'ensemble | Fixer les contrats entre systèmes, laisser l'intérieur aux équipes |
| Rester au niveau des principes | Le dossier ne tranche rien et les équipes décident à sa place sans le dire | Chiffrer les exigences, écrire les décisions |
| Confondre le poste avec celui de l'éditeur | Recrutement et attentes faussés | Lire le rattachement : métier interne ou équipe commerciale |
| Comparer des postes SAFe sans vérifier le niveau | Le Solution Architect de SAFe n'est pas l'architecte solution courant | Demander : ART ou Solution Train ? |
| Faire de l'ARB un guichet unique | Goulot, contournement | Hiérarchiser par risque, ADR pour le reste |
| Livrer le dossier et partir | Écart croissant entre conception et réalisation | Suivi en livraison jusqu'à la mise en service |
| Oublier le plan de transition | La cible est juste, mais le chemin pour y aller est risqué ou impossible | Coexistence, migration, bascule, retour arrière |
| Laisser des ADR obsolètes dans le dépôt | Ils trompent les équipes et les agents de code | Marquer les ADR remplacés, relier le nouveau à l'ancien |
| Citer un référentiel de mémoire | Les versions ont changé (TOGAF 9.x vers G249, DDaT renommé) | Citer la version et la date |

## Questions d'entretien

1. **Quelle différence entre un architecte d'entreprise, un architecte solution et un architecte logiciel ?** Répondre par le périmètre (portefeuille, une solution sur plusieurs systèmes, un système), puis par la frontière HLD / LLD.
2. **Quelle décision avez-vous fait remonter à l'ARB, et laquelle avez-vous gardée ?** Montrer le critère : le rayon d'impact et la réversibilité, pas l'importance ressentie.
3. **Comment avez-vous géré une dérogation à un standard ?** Le risque accepté, le plan de remédiation, l'échéance, et qui l'a validée.
4. **Votre conception a-t-elle survécu à la livraison ?** Citer un écart constaté et comment il a été traité.
5. **Comment un product owner et vous tranchez-vous un désaccord ?** Options chiffrées, critères explicites, escalade seulement si un principe est en jeu.
6. **Le rôle existe-t-il dans un référentiel ?** TOGAF G249, SFIA ARCH, le cadre britannique, Open CA ; aucun ne suffit seul ; homonymes SAFe et éditeurs.
7. **Que change l'IA pour votre rôle ?** De nouvelles briques à intégrer, une gouvernance graduée des agents, des ADR qui servent aussi de contexte aux agents de code.
8. **ARB ou advice process ?** Un dosage : comité pour l'irréversible et le régulé, conseil pour le reste.

## Voir aussi

- [Architecte d'entreprise](architecte-entreprise.md) : le rôle voisin, à l'échelle du portefeuille.
- [Architecte logiciel](architecte-logiciel.md) : le rôle voisin, à l'échelle d'un système.
- [TOGAF](togaf.md) : le cadre d'architecture d'entreprise, l'ADM et le comité d'architecture.
- [ADR](adr.md) : le format des décisions que l'architecte solution défend en revue.
- [Le modèle C4](c4.md) et [arc42](arc42.md) : les vues et le gabarit du dossier d'architecture.
- [Portfolio](../portfolio/index.md) : quatre ADR, un threat model et un PoC sur le cas voyage.
- [Gouvernance, audit et multi-tenancy des agents](../securite-identite/gouvernance-audit-multitenancy.md) : la gouvernance appliquée aux agents.

## Sources

Les sources ont été consultées le 11 décembre 2026. Les sites de l'Open Group, de SFIA, du Cigref, du gouvernement britannique et martinfowler.com n'étaient pas accessibles directement : leur contenu a été lu par extraits de moteur de recherche, sans le contexte complet de la page.

**Cadres et référentiels**

- The Open Group, *Architecture Roles and Skills*, TOGAF Series Guide G249, septembre 2024 (consulté par extraits) : <https://pubs.opengroup.org/togaf-standard/architecture-roles-and-skills/>
- The Open Group, *Architecture Skills Framework*, G198, vers 2019 (consulté par extraits) : <https://pubs.opengroup.org/togaf-standard/architecture-skills-framework/>
- The Open Group, TOGAF 9.2, chapitre 46, *Architecture Skills Framework* : <https://pubs.opengroup.org/architecture/togaf92-doc/m/chap46.html>
- The Open Group, *Open Certified Architect (Open CA)*, exigences de conformité v4.0, février 2021 : <https://www.opengroup.org/certifications/certified-architect-open-ca>
- SFIA Foundation, SFIA 9, compétence ARCH, 30 octobre 2024 (consulté par extraits) : <https://sfia-online.org/en/skillcode/9/ARCH>
- SFIA Foundation, point d'étape SFIA 10, juin 2026 : <https://sfia-online.org/en/news/june-2026-sfia-update>
- UK Government, *Solution architect*, Government Digital and Data Profession Capability Framework, vers début 2024 (consulté par extraits) : <https://understand-digital-data-roles-skills.service.gov.uk/role/solution-architect/>
- UK Government, *Redesigning the DDaT Capability Framework*, septembre 2023 : <https://digitalpeople.blog.gov.uk/2023/09/18/redesigning-the-ddat-capability-framework/>
- IASA Global, CITA Associate et CITA Professional : <https://www.iasaglobal.org/iasa-associate/>
- BCS, syllabus *Solution Architecture*, 2023 : <https://www.bcs.org/media/10829/ita-solution-architecture-syllabus.pdf>
- ISO/IEC/IEEE 42010:2022, novembre 2022 : <https://www.iso.org/standard/74393.html>
- CEN, CWA 16458-1:2018, profils européens de rôles TIC (copie de travail) : <https://www.myecole.it/biblio/wp-content/uploads/2020/11/CWA_Part_1_EU_ICT_PROFESSIONAL_ROLE_PROFILES.pdf>
- Cigref, *Nomenclature des profils métiers du SI*, octobre 2025 (non lue en entier) : <https://www.cigref.fr/wp/wp-content/uploads/2025/10/Cigref_Nomenclature_des_profils_metiers_SI-octobre-2025.pdf>
- Scaled Agile, *What's new in SAFe 6.0*, mars 2023 : <https://framework.scaledagile.com/ja/whats-new-in-safe-6-0>

**Pratique du rôle et gouvernance**

- LeanIX, *Enterprise architect vs solution architect vs technical architect* (source éditeur) : <https://www.leanix.net/en/wiki/ea/enterprise-architect-vs-solution-architect-vs-technical-architect-whats-the-difference>
- AWS Training and Certification, *Engaging a Solutions Architect* : <https://aws.amazon.com/blogs/training-and-certification/engaging-a-solutions-architect>
- AWS Training and Certification, nouveautés de septembre 2026 (SAP-C03) : <https://aws.amazon.com/blogs/training-and-certification/september-2026-new-offerings/>
- Thoughtworks Technology Radar, *Lightweight Architecture Decision Records* : <https://www.thoughtworks.com/en-us/radar/techniques/lightweight-architecture-decision-records>
- InfoQ, *Software architecture advice process*, janvier 2022 : <https://www.infoq.com/news/2022/01/software-architecture-advice/>
- Andrew Harmel-Law, *Facilitating Software Architecture*, O'Reilly, décembre 2024 : <https://www.oreilly.com/library/view/facilitating-software-architecture/9781098151850/>
- Mark Richards, Neal Ford, *Fundamentals of Software Architecture*, O'Reilly, chapitre 23 : <https://www.oreilly.com/library/view/fundamentals-of-software/9781492043447/ch23.html>
- Gregor Hohpe, *The Software Architect Elevator*, O'Reilly, 2020, et « Keeping architecture out of the ivory tower » : <https://www.linkedin.com/pulse/keeping-architecture-out-ivory-tower-gregor-hohpe>
- Martin Fowler, « Who Needs an Architect? », IEEE Software, 2003 (lu via résumés) : <https://martinfowler.com/ieeeSoftware/whoNeedsArchitect.pdf>
- Joel Spolsky, « Don't Let Architecture Astronauts Scare You », avril 2001 : <https://www.joelonsoftware.com/2001/04/21/dont-let-architect>

**Évolution du rôle**

- Agile Modeling, *Architecture Owner* : <https://agilemodeling.com/essays/architectureOwner.htm>
- Martin Fowler, *Team Topologies* : <https://martinfowler.com/bliki/TeamTopologies.html>
- Gartner, Quick Answer sur le product architect, vers 2021 (résumé public, note payante) : <https://www.gartner.com/en/documents/4011170>
- Neal Ford et al., *Building Evolutionary Architectures*, 2e éd., O'Reilly, 2022 : <https://www.thoughtworks.com/en-us/insights/books/building-evolutionaryarchitectures-second-edition>
- InfoQ, *Software Architecture and Design Trends Report 2025* : <https://www.infoq.com/articles/architecture-trends-2025/>
- Gartner, communiqué sur la gouvernance des agents d'IA, 26 mai 2026 : <https://www.gartner.com/en/newsroom/press-releases/2026-05-26-gartner-says-applying-uniform-governance-across-ai-agents-will-lead-to-enterprise-ai-agent-failure>
- Gibson Dunn, accord Digital Omnibus sur l'AI Act : <https://www.gibsondunn.com/eu-ai-act-omnibus-agreement>
