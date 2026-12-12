---
title: "L'architecte logiciel en entreprise"
sidebar_label: Architecte logiciel
sidebar_position: 12
description: "Le rôle d'architecte logiciel en entreprise : son périmètre (un système), sa frontière avec l'architecte solution et l'architecte d'entreprise, ses livrables (ADR, C4, attributs de qualité, fitness functions), le débat rôle ou titre, et les cadres qui le nomment (ESCO, SFIA, IASA, SAFe, e-CF, APEC)."
---

# L'architecte logiciel en entreprise : périmètre, livrables et référentiels

L'architecte logiciel est le rôle d'architecture le plus proche du code, et le moins normalisé. Dans une DSI, il porte la conception détaillée d'un système sous le dossier d'un architecte solution. Chez un éditeur, il est le garant technique d'un produit. Dans une big tech, le titre a souvent disparu : le rôle est tenu par des staff ou principal engineers. Cette fiche décrit ce que le rôle recouvre, ce qu'il produit, et les cadres qui le nomment.

:::tip En bref
- L'architecte logiciel répond de **la structure interne d'un système** : son découpage en containers et components, ses styles et patterns, ses **attributs de qualité** et ses décisions techniques structurantes, jusqu'au guidage du code.
- Sa frontière avec l'[architecte solution](architecte-solution.md) est le passage du **HLD** (plusieurs systèmes) au **LLD** (un système). En [C4](c4.md), il travaille surtout aux niveaux 2 et 3.
- Ses livrables sont proches du code : [ADR](adr.md) versionnés dans le dépôt, vues C4, scénarios d'attributs de qualité, **fitness functions** dans la CI, gestion de la dette technique, revues.
- Le corpus de référence converge : tout est **trade-off**, le **pourquoi** compte plus que le comment (Richards & Ford), l'architecture est une **compréhension partagée** avec l'équipe (Fowler, Brown).
- **Aucun cadre de rôle dédié** : ESCO nomme le métier (2512.3), SFIA 9 en fait une compétence (SWDN), IASA une spécialisation de certification. Le cadre britannique, l'e-CF et le Cigref ne le nomment pas.
- Avec les agents de codage, ADR et fitness functions deviennent aussi des **garde-fous et du contexte pour le code généré**, et les systèmes à base de LLM ajoutent des attributs de qualité : évaluabilité, coût par requête, non-déterminisme.
:::

:::note Niveau de preuve
Les sources de cette fiche ont été consultées le 12 décembre 2026, uniquement par extraits de recherche : aucune page (O'Reilly, martinfowler.com, staffeng.com, APEC, cadre britannique, ESCO) n'a pu être lue en entier. Les définitions sont paraphrasées. Les points qui n'ont pas été relus dans la source primaire sont marqués **(à vérifier)**.
:::

## Le rôle en une phrase

L'architecte logiciel conçoit **comment un système est organisé de l'intérieur** pour tenir ses attributs de qualité, et il veille à ce que le code reste fidèle à cette conception pendant toute la vie du produit.

| Mot | Ce qu'il signifie | Ce qu'il exclut |
| --- | --- | --- |
| **Un** système | Une application, un produit, ou un ensemble de services qui forment un système | Les flux entre plusieurs systèmes, qui relèvent de l'architecte solution |
| De l'**intérieur** | Containers, components, patterns, contrats internes, modèle de données | Le paysage applicatif et le portefeuille, qui relèvent de l'architecture d'entreprise |
| Attributs de **qualité** | Performance, disponibilité, sécurité, modifiabilité, testabilité, coût | Le périmètre fonctionnel, qui revient au product owner |
| **Fidèle** au code | ADR, fitness functions, revues, accompagnement | Le dossier remis puis oublié |

Deux définitions anciennes éclairent ce périmètre. Martin Fowler, dans « Who Needs an Architect? » (*IEEE Software*, 2003), reprend Ralph Johnson : l'architecture est la **compréhension partagée** du design du système par les développeurs experts, ou encore l'ensemble des **décisions qu'on voudrait prendre justes tôt** dans un projet. Les deux définitions rattachent l'architecture au système et à l'équipe qui le construit, pas au portefeuille.

## Le périmètre

[![Le périmètre de l'architecte logiciel : en haut, l'architecte solution (HLD d'une solution sur plusieurs systèmes, C4 contexte et containers du paysage, ADR de solution) transmet HLD, exigences non fonctionnelles et contrats entre systèmes à l'architecte logiciel (un système, LLD, C4 niveaux 2 et 3) ; l'architecte logiciel décide et consigne ses choix dans des ADR versionnés, outillés par des fitness functions qui contrôlent chaque build du système, aux côtés des revues de design, de code et de dette technique ; il guide, revoit et mentore l'équipe de développement, qui construit, teste, opère le système et propose des ADR ; le système contient des containers (interface API ou MCP server, service, données) et, pour un container, des components (domaine, application, adaptateurs) ; à droite, les attributs de qualité arbitrés par trade-offs : performance, disponibilité, sécurité, modifiabilité, testabilité, déployabilité, coût, et pour un système à base de LLM évaluabilité, coût par requête et non-déterminisme](/img/schemas/role-architecte-logiciel.drawio.svg)](pathname:///img/schemas/role-architecte-logiciel.drawio.svg)

*L'architecte logiciel répond d'un système : il arbitre ses qualités, consigne ses décisions et les rend vérifiables dans le code.*

Quatre responsabilités reviennent dans le corpus de référence et dans les fiches de recruteurs.

| Responsabilité | En pratique |
| --- | --- |
| Structurer le système | Découpage en containers et components, style d'architecture (couches, [hexagonale](architecture-hexagonale.md), modular monolith, microservices, event-driven) |
| Arbitrer les attributs de qualité | Identifier les quelques qualités qui comptent, les chiffrer en scénarios, choisir les tactiques qui les servent et accepter ce qu'elles coûtent |
| Prendre et tracer les décisions techniques | Options, décision, conséquences, condition de réexamen, dans le dépôt |
| Guider jusqu'au code | Revues, preuves de concept, gabarits de projet, règles d'architecture automatisées, accompagnement des développeurs |

Les fiches métier des cabinets de recrutement insistent sur le dernier point : l'architecte logiciel travaille en étroite collaboration avec les développeurs, qui construisent à partir de son architecture. Elles notent aussi que ses missions dépendent beaucoup de la structure de l'entreprise.

## La frontière avec les autres architectes

### Qui fait quoi

| | [Architecte d'entreprise](architecte-entreprise.md) | [Architecte solution](architecte-solution.md) | **Architecte logiciel** |
| --- | --- | --- | --- |
| Objet | Portefeuille, capacités, stratégie du SI | Une solution métier qui traverse plusieurs systèmes | Un système ou un produit |
| Horizon | 3 à 5 ans | Durée du projet ou du programme | Vie du produit |
| Niveau C4 dominant | Paysage, au-dessus du contexte | Contexte et containers (HLD) | Containers et components, guidage du code (LLD) |
| Livrables typiques | Principes, cartographies, feuille de route | HLD, exigences non fonctionnelles, intégrations, ADR de solution | ADR du système, vues C4 2–3, scénarios de qualité, fitness functions |
| Revue | Comité d'architecture, direction | ARB ou design authority | Revue d'équipe, revue de code |
| Proximité du code | Faible | Moyenne | Forte |

Ce tableau est une **synthèse de pratique**. Aucun texte normatif (ISO/IEC/IEEE 42010, TOGAF) n'assigne explicitement le LLD à l'architecte logiciel. La frontière HLD / LLD est une convention des grandes entreprises (banques, assurances, DSI). Dans une petite équipe produit, un même architecte ou tech lead couvre les deux.

:::info Architecte technique : un voisin, pas un synonyme

Les deux intitulés se recouvrent, mais ne désignent pas le même métier dans la plupart des grandes entreprises françaises.

| | Architecte logiciel | Architecte technique |
| --- | --- | --- |
| Ce qu'il conçoit | La structure interne d'un système : découpage, couches, API, données, patterns | Le socle sur lequel il tourne : hébergement ou cloud, réseau, middleware, bases de données, sécurité, supervision |
| Ses questions | Comment découper, quels attributs de qualité privilégier, quelles décisions techniques structurantes | Dimensionnement, haute disponibilité, reprise après sinistre, segmentation réseau, socle technique de référence |
| Interlocuteurs proches | Les développeurs | La production, l'exploitation, les équipes plateforme |
| Livrables typiques | ADR, vues C4 de niveaux 2 et 3, fitness functions | Dossier d'architecture technique, schémas réseau, plans de déploiement et de reprise, socles de référence |

D'où vient la confusion :

- **En France**, « architecte technique » désigne surtout le versant infrastructure et plateforme. L'APEC sépare « Architecte infrastructures » et « Architecte développement », ce dernier étant le plus proche de l'architecte logiciel ; le Cigref n'a pas de profil « architecte logiciel » et range les compétences voisines sous « Architecte technique ».
- **Dans le monde anglophone**, *technical architect* est souvent plus large : le cadre public britannique l'emploie pour la conception technique d'un système, logiciel compris.
- **En pratique**, une petite équipe confie souvent les deux casquettes à la même personne. Dans une grande organisation, ce sont deux rôles qui travaillent côte à côte sous l'architecte solution, comme le montre le schéma de la fiche [Architecte solution](architecte-solution.md).

:::

### Ce que dit le modèle C4

La FAQ du modèle C4 répartit les niveaux par auteur : le diagramme de contexte est souvent dessiné par un business analyst, le diagramme de containers par l'architecte, et les développeurs s'occupent des niveaux plus détaillés. Le niveau 4 (code) est optionnel et souvent omis, parce que le code en donne déjà une image très proche.

| Niveau C4 | Question | Qui le porte, en grande entreprise |
| --- | --- | --- |
| 1. Contexte | Qui utilise le système, avec quoi parle-t-il ? | Architecte solution, analyste |
| 2. Containers | Quelles unités déployables, quelles technologies, quels échanges ? | Architecte solution pour le paysage ; **architecte logiciel** pour l'intérieur d'un système |
| 3. Components | Comment un container est-il organisé ? | **Architecte logiciel**, avec l'équipe |
| 4. Code | Classes, modules | Développeurs, sous le guidage de l'architecte logiciel |

Le critère de partage reste celui de la fiche architecte solution : **le rayon d'impact**. Une décision qui reste dans un système appartient à l'architecte logiciel ; une décision qui engage plusieurs systèmes ou plusieurs équipes remonte au niveau solution.

### Le vocabulaire des éditeurs

Chez un éditeur de logiciels, les mots ne recouvrent pas les mêmes rôles qu'en DSI. L'architecte solution y est souvent un rôle d'avant-vente ou d'intégration chez le client, tandis que l'architecte logiciel est interne au produit. SAP, par exemple, affiche une échelle Development Architect, Lead Development Architect, Chief Development Architect : le premier définit, gouverne et met en œuvre l'architecture d'une application ou d'un produit ; le dernier porte une vision d'architecture sur un portefeuille de produits.

## Le quotidien et les livrables

| Livrable | Contenu | Pour qui | Fiche du blog |
| --- | --- | --- | --- |
| ADR du système | Contexte, options, décision, conséquences ; versionnés dans le dépôt | Équipe, successeurs, architecte solution | [ADR](adr.md) |
| Vues C4 niveaux 2 et 3 | Containers du système, components des containers critiques, vues dynamiques des flux sensibles | Équipe, exploitation, sécurité | [C4](c4.md) |
| Scénarios d'attributs de qualité | Stimulus, environnement, réponse attendue, mesure ; priorisés dans un utility tree | Product owner, équipe, tests | [arc42](arc42.md), section 10 |
| Fitness functions | Contrôles automatiques d'une propriété d'architecture, exécutés en CI | Équipe, pipeline | Ci-dessous |
| Registre de dette technique | Dette connue, coût de portage, échéance de remboursement | Product owner, équipe | — |
| Revues de design et de code | Écart entre conception et réalisation, respect des ADR | Équipe | — |
| Gabarits et squelettes | Structure de projet, règles de dépendances, conventions | Nouveaux services, nouvelles équipes | — |

### Attributs de qualité et scénarios

Bass, Clements et Kazman (*Software Architecture in Practice*, 4e éd., 2021) consacrent un chapitre à chaque attribut de qualité, avec ses tactiques : performance, modifiabilité, sécurité, disponibilité, interopérabilité, testabilité, usabilité, déployabilité. L'outil central est le **scénario** : un stimulus, une réponse attendue, une mesure. Une exigence comme « le système doit être disponible » ne se vérifie pas ; « sur la perte d'un nœud, les réservations en cours reprennent sans doublon » se vérifie.

L'**ATAM** (Architecture Tradeoff Analysis Method) du SEI évalue une architecture par rapport à ses objectifs de qualité. Son **utility tree** part de l'utilité globale, se divise en attributs de qualité, puis en scénarios priorisés. Ses sorties sont des risques, des non-risques, des points de sensibilité et des trade-offs. Le **Quality Attribute Workshop** (QAW) se tient en amont pour faire émerger les scénarios avec les parties prenantes. Une évaluation ATAM complète est lourde ; sa version légère, un atelier de scénarios et une revue des trade-offs, reste à la portée d'une équipe produit.

Richards et Ford parlent de **caractéristiques d'architecture** plutôt que d'exigences non fonctionnelles, et recommandent d'en retenir peu : chaque caractéristique ajoutée complique la conception. Le but n'est pas la meilleure architecture, mais la « moins mauvaise » au regard des priorités **(à vérifier sur le texte de la 2e édition)**.

### Fitness functions : la gouvernance devient exécutable

*Building Evolutionary Architectures* (Ford, Parsons, Kua) définit une fitness function d'architecture comme une évaluation objective de l'intégrité d'une ou plusieurs caractéristiques d'architecture. La 2e édition la présente comme l'équivalent architectural d'un test unitaire, utile à la fois pour faire évoluer le système et pour **automatiser la gouvernance**. Une propriété comme « être maintenable » ne peut pas être une fitness function ; une complexité cyclomatique inférieure à cinq, oui.

| Type de contrôle | Exemple de règle | Ce qu'il protège |
| --- | --- | --- |
| Dépendances | Le domaine ne dépend d'aucun framework ni d'aucun protocole | Modifiabilité, testabilité |
| Contrats | Tout contrat publié respecte le format d'erreur commun | Interopérabilité |
| Performance | Le p95 d'un parcours critique reste sous le budget en test de charge | Performance |
| Sécurité | Aucune dépendance avec une vulnérabilité critique connue | Sécurité |
| Complexité | Aucun module ne dépasse un seuil de couplage | Modifiabilité |

C'est ici que le rôle se distingue le plus de celui de l'architecte solution. L'architecte solution produit des artefacts de **cadrage** (HLD, exigences, intégrations) ; l'architecte logiciel produit des artefacts **exécutables ou proches du code** : fitness functions, ADR dans le dépôt, diagrammes as code, gabarits de projet, règles d'architecture vérifiées à chaque build. La gouvernance passe du comité à l'automatisation.

### La dette technique

Thoughtworks décrit la dette technique comme le goulot d'étranglement le plus fréquent des scale-ups, tout en notant qu'une dette **prudente** est saine en début de vie d'un produit. Le travail de l'architecte logiciel n'est pas de l'éviter, mais de la rendre visible, de la chiffrer et de négocier son remboursement avec le product owner. Une source récurrente de dette est la preuve de concept passée en production sans être reprise : décider explicitement du sort d'un PoC fait partie du rôle.

## Ce que disent les références classiques

| Référence | Date | Ce qu'elle apporte au rôle |
| --- | --- | --- |
| Richards & Ford, *Fundamentals of Software Architecture*, O'Reilly | 1re éd. 2020 ; **2e éd. mars 2025** | Les lois de l'architecture logicielle ; les attentes envers un architecte ; les caractéristiques d'architecture ; la largeur technique |
| Bass, Clements, Kazman, *Software Architecture in Practice*, Addison-Wesley | **4e éd. 2021** | Un chapitre par attribut de qualité, avec tactiques ; un chapitre sur la compétence d'architecte ; le rôle face au chef de projet |
| SEI, ATAM et QAW | Rapports techniques 2000–2005 | L'évaluation d'une architecture par scénarios de qualité |
| Fowler, « Who Needs an Architect? », *IEEE Software* | 2003 | L'architecture comme compréhension partagée ; l'architecte qui fait monter l'équipe |
| Hohpe, *The Software Architect Elevator*, O'Reilly | Avril 2020 | L'architecte relie la salle des machines et la direction |
| Rozanski & Woods, *Software Systems Architecture*, Addison-Wesley | 2e éd. 2011 | Parties prenantes multiples ; viewpoints et perspectives de qualité transverses |
| Simon Brown, *Software Architecture for Developers*, Leanpub ; modèle C4 | Mises à jour continues | Le leadership technique dans l'équipe ; le « just enough » up-front design |

### Richards et Ford : trade-offs et pourquoi

La **première loi** de l'architecture logicielle : tout est un trade-off. La **deuxième** : le pourquoi est plus important que le comment. Les deux sont confirmées par plusieurs sources. La 2e édition (2025) ajoute cinq chapitres et, selon l'éditeur, une **troisième loi** découverte pendant la rédaction.

Le premier chapitre liste **huit attentes** envers un architecte. La prise de décisions d'architecture en fait partie, et la capacité à comprendre et à naviguer le climat politique de l'entreprise la conclut.

:::caution À vérifier
- **Troisième loi** : sa formulation n'a pas été lue. Elle est généralement rapportée comme « la plupart des décisions d'architecture ne sont pas binaires, mais se situent sur un spectre entre deux extrêmes ». C'est un souvenir, non confirmé par une source.
- **Huit attentes** : seules la première (prendre des décisions) et la dernière (naviguer la politique) sont confirmées par extrait. La liste généralement citée (analyser l'architecture en continu, rester à jour, faire respecter les décisions, expérience variée, connaissance du domaine métier, compétences relationnelles) vient de la 1re édition et n'a pas été relue dans la 2e.
:::

Mark Richards ajoute la **pyramide de connaissance** : pour un architecte, la largeur technique compte plus que la profondeur. Savoir qu'une option existe, et ce qu'elle coûte, sert davantage que la maîtrise d'un seul outil.

### Fowler : l'architecte qui fait monter l'équipe

Dans le même article de 2003, Fowler oppose deux figures. L'*Architectus Reloadus* prend seul toutes les décisions importantes. L'*Architectus Oryzus* travaille avec l'équipe, mentore les développeurs et s'attaque aux problèmes difficiles ; son activité la plus importante est d'élever le niveau de l'équipe pour qu'elle traite elle-même ces problèmes **(à vérifier : texte de l'article non lu, opposition connue par des résumés)**.

### Hohpe, Rozanski & Woods, Brown

Hohpe décrit l'architecte comme un ascenseur entre la salle des machines et la direction. Une organisation plate n'a pas besoin d'ascenseur : quelques volées de marches suffisent. Il note aussi que certaines tâches, comme automatiser la production logicielle, sont mieux faites par l'équipe et l'outillage que par un individu.

Rozanski et Woods rappellent que les parties prenantes d'un système ne se limitent pas aux utilisateurs : ceux qui le construisent, l'exploitent, le réparent, le font évoluer et le financent en font partie. Leurs **perspectives** (sécurité, performance, disponibilité, évolution) traversent toutes les vues : c'est la même idée que les attributs de qualité, appliquée à la description d'architecture.

Simon Brown définit le rôle comme l'introduction d'un **leadership technique** dans une équipe logicielle. Son « just enough » up-front design consiste à poser la structure initiale, traiter les risques majeurs et donner une vision avec laquelle le reste de l'équipe peut travailler, puis à faire évoluer ce design pendant la livraison. Selon un résumé d'InfoQ, il estime que la plupart des équipes fonctionnent mieux avec une seule personne qui porte l'architecture, et que les équipes matures peuvent répartir le rôle.

## Rôle ou titre ?

Le titre d'architecte logiciel n'a pas la même présence partout.

| Modèle | Où on le trouve | Comment le rôle s'exerce |
| --- | --- | --- |
| **Titre explicite** | DSI de grandes entreprises, éditeurs (échelle Development Architect chez SAP), industrie, ESN et conseil | Un architecte rattaché à une ligne de produits, un ART ou un domaine |
| **Rôle sans titre** | Big tech, scale-ups | Des staff et principal engineers, sur une échelle de carrière technique (IC) |
| **Responsabilité d'équipe** | Équipes produit matures | Architecture partagée, facilitée par ADR, advice process, enabling teams |

### Le staff engineer comme architecte

Will Larson (*Staff Engineer*, staffeng.com) décrit quatre archétypes de staff engineer : Tech Lead, **Architect**, Solver et Right Hand. Le Tech Lead est le plus fréquent ; l'Architect est responsable de la direction d'un domaine critique, comme une couche mince à travers plusieurs équipes. Dropbox a repris une logique d'archétypes dans son career framework. L'idée est critiquée : certains praticiens y voient des anti-patterns qui figent les personnes dans une case.

Tanya Reilly (*The Staff Engineer's Path*, O'Reilly, septembre 2022) structure le rôle en trois piliers : la vision d'ensemble, l'exécution et la montée en compétence des autres. Les trois recouvrent largement ce que la littérature d'architecture attend d'un architecte logiciel.

Gergely Orosz (*The Pragmatic Engineer*, juillet 2023) consacre un article aux archétypes d'architecte logiciel, avec une section « architect ou staff+ engineer ». Une traduction de la série rapporte que les big tech établies et beaucoup de startups ont abandonné le titre d'architecte au profit d'« engineer » et des niveaux staff+ **(à vérifier : article partiellement payant, formulation originale non lue)**.

En lecture croisée, l'archétype Architect de Larson correspond plutôt à l'architecte logiciel d'un **ensemble de services** ; le Tech Lead, à l'architecte logiciel d'**une application**. C'est une interprétation, pas une correspondance publiée.

### L'architecture partagée

Team Topologies (Skelton et Pais) part de la loi de Conway : la structure des équipes et celle du système se façonnent mutuellement, d'où l'idée de concevoir les deux ensemble. Matthew Skelton précise que toutes les équipes n'ont pas besoin d'un architecte dédié, et que les architectes peuvent orienter la conception en façonnant les structures d'équipes. SAFe prévoit un **System Architect** par ART, éventuellement tenu par plusieurs personnes pour éviter le goulot d'étranglement. L'advice process d'Andrew Harmel-Law (*Facilitating Software Architecture*, O'Reilly, décembre 2024) laisse la décision à qui la porte, après consultation.

Ces trois modèles coexistent en 2026. Le choix dépend de la taille de l'organisation, de sa culture produit et de l'existence d'une échelle de carrière technique. Aucune enquête ne mesure la part d'entreprises qui gardent le titre.

## Faut-il coder ?

Le débat est ancien et n'est pas tranché. Les positions se répartissent ainsi.

| Position | Argument | Risque |
| --- | --- | --- |
| Coder sur le chemin critique | Crédibilité, connaissance fine du système | L'architecte devient un goulot : les fonctionnalités attendent sa disponibilité |
| Coder à côté du chemin critique | PoC, stories de dette, petites fonctionnalités, outillage, fitness functions | Demande du temps, souvent pris sur la coordination |
| Ne plus coder | Temps consacré à la coordination et aux parties prenantes | Perte de contact avec le système, décisions déconnectées (tour d'ivoire) |

Simon Brown se décrit comme un développeur qui comprend l'architecture, ou un architecte qui code ; le sous-titre de son livre cite le code et le coaching avant l'architecture. Un article de Red Hat note qu'un développeur n'a pas le choix d'être hands-on et qu'un architecte, si ; il propose de ne coder que les tâches critiques (structure du code, frameworks cœur, failles de sécurité), au prix du temps.

On attribue souvent à Mark Richards une position médiane : rester hands-on sans prendre de code sur le chemin critique, et coder plutôt des preuves de concept, des stories de dette, des revues et des contrôles automatiques de conformité **(à vérifier : aucune source primaire de Richards n'a été lue)**.

La position la plus défendable est donc la deuxième ligne du tableau. Elle a un effet secondaire utile : les fitness functions et les gabarits que l'architecte code sont exactement les artefacts qui rendent ses décisions durables.

## Compétences et parcours

### Un profil en T

| Bloc | Contenu | Évolution avec l'ancienneté |
| --- | --- | --- |
| Profondeur technique | Un ou deux écosystèmes maîtrisés, assez pour rester crédible en revue de code | Reste nécessaire, cesse de croître |
| Largeur technique | Styles d'architecture, persistance, intégration, sécurité, cloud, et désormais l'écosystème IA | Croît (pyramide de Richards) |
| Conception | Penser en composants et en interactions plutôt qu'en classes et méthodes ; raisonner en trade-offs | Croît |
| Relationnel | Expliquer, convaincre, faciliter, lire les jeux de pouvoir | Croît fortement |

Red Hat résume le passage de développeur à architecte en deux réflexes : penser en composants et en interactions, et résister à l'envie d'écrire du code immédiatement.

### Le parcours

Le parcours usuel va de **développeur** à développeur senior ou **tech lead**, puis à **architecte logiciel**. Ensuite, trois voies s'ouvrent.

| Voie | Ce qui change | Ce qui se perd |
| --- | --- | --- |
| Staff, principal, distinguished engineer | Plus d'influence, sur un périmètre technique plus large, sans management | Peu de chose, si l'organisation a une échelle IC |
| [Architecte solution](architecte-solution.md) | Plusieurs systèmes, intégration, coûts, fournisseurs, ARB | Une grande partie de la proximité au code |
| [Architecte d'entreprise](architecte-entreprise.md) | Portefeuille, stratégie, horizon long | Presque tout contact avec le code |

La progression se fait donc soit en **largeur de périmètre** (un système, plusieurs systèmes, un portefeuille), soit en **profondeur d'influence** sur une échelle technique. Dans SFIA 9, la compétence de conception logicielle (SWDN) culmine au niveau 6, comme l'architecture solution (ARCH) ; seul l'architecture d'entreprise (STPL) atteint le niveau 7.

Les échelles publiques sont rares. Le cadre du gouvernement britannique gradue le **technical architect** sur cinq niveaux, de l'associate, qui travaille généralement sous supervision, au principal ; le senior prend des chantiers larges, multiples, complexes ou risqués. Chez les éditeurs, l'échelle SAP Development Architect, Lead, Chief va jusqu'à un statut de cadre dirigeant.

## Les cadres qui définissent le rôle

| Cadre | Version, date | Ce qu'il dit du rôle | Statut de vérification |
| --- | --- | --- | --- |
| **ESCO** (classification européenne des métiers) | Version 1.2.x | Une occupation « software architect », code **2512.3**, rangée chez les développeurs logiciels (ISCO 2512) ; elle crée le design technique et le modèle fonctionnel d'un système logiciel à partir de spécifications. Distincte d'« ICT system architect » (2511.14, analystes systèmes) | Codes confirmés par le crosswalk ESCO–ECSF de l'ENISA (déc. 2024) ; définition lue via un miroir finlandais **(à vérifier sur le portail ESCO)** |
| **SFIA 9**, compétence SWDN « Software design » | 30 octobre 2024 ; SFIA 10 visé fin 2027 | Réécrite pour inclure l'architecture logicielle (« architecting and designing software »), niveaux 2 à 6 ; voisine de DESN (conception de systèmes) et d'ARCH (architecture solution) | Définition et ajout confirmés par extrait ; textes des niveaux 3 à 6 non lus |
| **IASA**, cours Software Architecture et CITA-A | Date non confirmée | « Software » est l'une des cinq spécialisations du CITA-A (avec Business, Information, Infrastructure, Solution) ; le cours couvre styles, DDD, TDD et l'IA dans la livraison | Confirmé par les pages IASA |
| **SAFe** | 6.0, mars 2023 | **System Architect** au niveau d'un ART : aligne les équipes sur une direction technique commune ; rôle partageable | Confirmé par des résumés ; aucune version 7 trouvée |
| **Cadre britannique** (Government Digital and Data) | Page du rôle vers 2024 | Pas de « software architect » ; le plus proche est le **technical architect**, cinq niveaux | Confirmé par extraits ; noms des niveaux intermédiaires non confirmés **(à vérifier)** |
| **e-CF** (EN 16234-1) et profils CWA 16458-1 | 2019 ; 2018 | Pas de profil « Software Architect » ; le plus proche est le **Systems Architect** (profil n° 21) | Texte du profil issu d'une copie de travail |
| **ISO/IEC/IEEE 42010** | 2022 | Le vocabulaire de la description d'architecture (parties prenantes, préoccupations, vues) ; aucun rôle | Portée confirmée |
| **APEC** (France) | Fiche non datée | Pas de fiche « architecte logiciel » ; la fiche **« Architecte développement »** couvre l'industrialisation logicielle, l'architecture logicielle, les processus techniques et les frameworks, en cabinet ou en entreprise | Confirmé par extrait ; missions détaillées non lues |
| **Cigref**, nomenclature des profils métiers du SI | Octobre 2025 | Pas de profil « architecte logiciel » trouvé ; le plus proche est **« Architecte technique »** | Absence non confirmée dans le PDF complet **(à vérifier)** |
| Observatoire de la métallurgie (France) | Non daté | Une fiche « Architecte logiciel (H/F) », orientée logiciel embarqué et industriel | Confirmé par extrait |

**Existe-t-il un framework pour ce rôle ? Non.** L'architecte logiciel est moins normalisé que l'architecte solution, à qui TOGAF consacre au moins une place dans son guide des rôles. Aucun cadre ne décrit le rôle d'architecte logiciel de bout en bout. Trois sources suffisent pourtant à le définir proprement :

- **ESCO 2512.3** pour le **métier** : c'est la seule nomenclature européenne qui le nomme, et elle le range du côté du développement, pas de l'analyse des systèmes ;
- **SFIA 9 SWDN** pour la **compétence** : depuis 2024, la conception logicielle inclut explicitement l'architecture, typiquement exercée aux niveaux 5 et 6 (lecture indicative, pas une table officielle) ;
- **IASA CITA-A Software** pour la **certification**.

Le contenu du métier, lui, vient du corpus : Richards & Ford, Bass et al., le SEI. En France, « architecte logiciel » est surtout un **intitulé de recrutement** (cabinets, éditeurs, industrie, ESN) ; les nomenclatures institutionnelles le rangent sous « architecte technique » (Cigref) ou « architecte développement » (APEC).

## Ce que l'IA change

### Ce que disent les sources

| Constat | Source | Nature |
| --- | --- | --- |
| La valeur de l'ingénieur se déplace vers la conception des systèmes, la coordination d'agents, l'évaluation de la qualité et la décomposition des problèmes | Rapport de tendances 2026 sur le codage agentique d'un éditeur d'outils d'IA | Source éditeur, intérêt commercial |
| Les architectures évolutives prennent de l'importance pour moderniser l'existant ; les architectes doivent suivre des protocoles comme MCP. Ailleurs : l'IA n'a pas changé ce qui fait un bon logiciel | O'Reilly Radar, « Signals for 2026 » et « Software in the age of AI » | Analyse d'éditeur technique |
| Les ingénieurs se déplacent vers la supervision ; un « context store » versionné peut garder durable le pilotage humain d'une architecture évolutive | InfoQ, tendances Culture & Methods 2026 et articles sur les agents de codage | Presse spécialisée |
| Des ADR obsolètes ou contradictoires dans un dépôt peuvent induire en erreur les agents de code | Thoughtworks Technology Radar | Praticiens |
| L'IA dans la livraison d'architecture logicielle entre dans le cours Software Architecture | IASA | Organisme de certification |

Aucune enquête à large échantillon ne mesure encore comment les architectes logiciels utilisent les agents de codage, ni l'effet sur les effectifs ou les titres.

### Ce qu'on peut en inférer

Les points suivants sont des **inférences** tirées de ces sources et des pratiques décrites plus haut, pas des constats mesurés.

| Effet | Ce qui change pour l'architecte logiciel |
| --- | --- |
| Les garde-fous deviennent des garde-fous pour agents | ADR, fitness functions et règles d'architecture as code vérifient aussi le code généré. Ils servent de **contexte lisible par machine** : un ADR à jour oriente l'agent, un ADR obsolète l'égare |
| Le volume de code augmente | La revue d'architecture et la détection automatique de dérive prennent de la valeur ; le risque de dette aussi |
| Les systèmes contiennent des LLM et des agents | De nouveaux attributs de qualité entrent dans l'utility tree : évaluabilité ([evals](../fiabilite-evals/evals-llm-as-judge.md)), coût par requête, latence, non-déterminisme, résistance à la [prompt injection](../securite-identite/prompt-injection.md), [observabilité](../fiabilite-evals/observabilite-agents.md) |
| La largeur technique s'étend | Protocoles d'agents (MCP), frameworks d'orchestration, choix et routage de modèles |
| La question du hands-on se déplace | Écrire du code à la main pèse moins ; savoir spécifier, décomposer et évaluer le code produit par des agents pèse plus |

Les fondamentaux ne bougent pas : trade-offs, attributs de qualité, décisions tracées. Ils deviennent simplement plus faciles à vérifier automatiquement, et plus coûteux à négliger.

## Application : l'architecte logiciel du MCP server voyage

Le [PoC du MCP server de réservation](../portfolio/poc-travel-mcp-server.md) est un bon terrain : un seul système, avec des écritures irréversibles, un client non déterministe (un agent) et une architecture [hexagonale](architecture-hexagonale.md) où le MCP server n'est qu'un adaptateur d'entrée.

### Ce qui relève de lui, ce qui remonte

| Décision | Niveau | Pourquoi |
| --- | --- | --- |
| L'approval passe par un canal hors MCP ([ADR-003](../portfolio/adr-003-approval-hors-modele.md)) | Solution | Engage l'application du voyageur, l'identity provider et le MCP server |
| Un workflow durable conduit les écritures ([ADR-004](../portfolio/adr-004-orchestration-durable.md)) | Solution | Introduit un moteur d'orchestration partagé, exploité par une autre équipe |
| Exposer MCP et REST sur le même noyau ([ADR-002](../portfolio/adr-002-exposition-mcp-rest-a2a.md)) | Solution, avec l'architecte logiciel | Touche les partenaires, mais structure aussi l'intérieur du système |
| Le protocole MCP reste un adaptateur ; aucune règle métier dans l'adaptateur | **Logiciel** | Reste dans le système ; protège testabilité et modifiabilité |
| La validation se fait dans le domaine, pas dans le schéma annoncé au client | **Logiciel** | Le serveur ne fait jamais confiance aux arguments |
| Le prix est revalidé avant l'insertion de l'idempotency key | **Logiciel** | Un `PRICE_CHANGED` ne bloque pas la clé ; écart assumé avec la fiche d'intégration |
| Un échec est mémorisé sur la clé | **Logiciel** | Un rappel ne retente jamais une réservation refusée |
| Une erreur métier sort en résultat d'outil, pas en erreur de protocole | **Logiciel** | Le modèle lit le code, le caractère retryable et le hint |

Les quatre dernières lignes sont des ADR de système : elles n'ont pas à passer en ARB, mais elles doivent être écrites, parce qu'un développeur ou un agent de codage qui ne les connaît pas les défera.

### Les attributs de qualité, en scénarios

| Attribut | Étant donné | Quand | Alors |
| --- | --- | --- | --- |
| Exactitude des écritures | Une intention approuvée | Vingt rappels concurrents arrivent avec la même clé | Une seule réservation est faite |
| Sécurité | Un agent sous prompt injection | Il tente d'approuver sa propre réservation | Aucun outil ne le permet ; l'accord ne naît que sur le canal du voyageur |
| Intégrité | Une clé déjà utilisée | Elle revient avec un autre payload | `IDEMPOTENCY_CONFLICT`, rien n'est rejoué |
| Disponibilité perçue | Une réservation plus lente que le timeout de l'outil | L'agent attend | `IN_PROGRESS`, puis l'état réel au rappel avec la même clé |
| Interopérabilité | Un client MCP standard | Il liste les outils | Les annotations (`readOnlyHint`, `destructiveHint`) sont présentes et exactes |
| Modifiabilité | Le passage du PoC à la production | L'idempotency store en mémoire est remplacé par une base | Le domaine et l'application ne changent pas |

Le PoC prouve les cinq premiers par des tests, certains seulement en mémoire et dans un seul processus. Le sixième est une propriété de structure : c'est le terrain des fitness functions.

### Les fitness functions proposées

| Règle | Effet | Pourquoi |
| --- | --- | --- |
| Le domaine et l'application ne dépendent ni du framework ni du protocole MCP | Le build échoue sur une dépendance interdite | Garder l'adaptateur remplaçable et le cœur testable sans framework |
| Tout outil qui écrit porte `destructiveHint` | Le build échoue sur un outil d'écriture mal annoté | Le harness du client ne doit jamais auto-approuver une écriture |
| Le catalogue d'outils ne contient aucun outil d'approval | Le build échoue si un tel outil apparaît | Protéger l'ADR-003 contre une régression, humaine ou générée |
| Toute erreur métier a un code, un caractère retryable et un hint | Le build échoue sur une erreur incomplète | Un agent ne sait pas récupérer d'une erreur muette |
| Le test de concurrence sur une même clé reste vert | Bloquant en CI | L'exactitude des écritures est l'attribut qui coûte le plus cher |
| Le p95 du chemin d'écriture reste sous le budget produit | Mesuré en continu une fois l'orchestration durable en place | Quatrième critère d'acceptation de l'ADR-004 |

Ces contrôles ne sont pas tous implémentés dans le PoC : ce sont ceux qu'un architecte logiciel ajouterait avant d'ouvrir le système à d'autres développeurs, ou à des agents de codage. Le même raisonnement s'applique au service de l'[assistant de pré-consultation](../cas-usage-pre-consultation/architecture.md), dont les attributs dominants sont la sécurité des données de santé et l'évaluabilité des réponses.

## Pièges

| Piège | Pourquoi c'est un problème | À la place |
| --- | --- | --- |
| Lister toutes les qualités comme prioritaires | Rien n'est arbitré, l'architecture n'en sert aucune | Trois à cinq attributs, chiffrés en scénarios |
| Décider seul, en amont (Architectus Reloadus) | L'équipe subit les décisions et les contourne | ADR discutés, advice process, mentorat |
| Prendre du code sur le chemin critique | L'architecte devient le goulot | Coder les PoC, l'outillage, les fitness functions |
| Laisser les ADR dans un wiki | Ils divergent du code et personne ne les lit | Les versionner dans le dépôt, marquer les ADR remplacés |
| Gouverner par la revue seule | La revue ne passe pas à l'échelle, surtout avec du code généré | Automatiser ce qui peut l'être en fitness functions |
| Monter au niveau solution sans le dire | Décisions multi-systèmes prises sans l'architecte solution | Appliquer le critère du rayon d'impact, faire remonter |
| Laisser un PoC partir en production | Dette non choisie, souvent la plus coûteuse | Décider explicitement : jeter, reprendre ou durcir |
| Traiter un système à base de LLM comme un système classique | Évaluabilité, coût et non-déterminisme oubliés | Les ajouter à l'utility tree dès le départ |
| Citer Richards & Ford de mémoire | La 2e édition (2025) a changé le contenu (troisième loi, nouveaux chapitres) | Citer l'édition et vérifier le texte |

## Questions d'entretien

1. **Quelle différence entre un architecte logiciel, un architecte solution et un architecte d'entreprise ?** Un système, une solution sur plusieurs systèmes, un portefeuille ; puis la frontière HLD / LLD et les niveaux C4.
2. **Citez un trade-off que vous avez fait sur un attribut de qualité.** Nommer les deux attributs en tension, le scénario chiffré, ce qui a été sacrifié et pourquoi.
3. **Comment vous assurez-vous que le code respecte vos décisions ?** ADR dans le dépôt, fitness functions en CI, revues ciblées ; pas un document seul.
4. **Quelle décision avez-vous fait remonter à l'architecte solution ?** Le critère : rayon d'impact et réversibilité.
5. **Codez-vous encore ?** Oui, hors du chemin critique : PoC, outillage, contrôles automatiques, revues.
6. **Comment gérez-vous la dette technique ?** Visible, chiffrée, négociée avec le product owner, avec une échéance.
7. **Le rôle existe-t-il dans un référentiel ?** ESCO 2512.3, SFIA 9 SWDN, IASA CITA-A Software ; pas de profil dans l'e-CF ni dans le cadre britannique.
8. **Qu'est-ce qui change quand le système contient un LLM ?** De nouveaux attributs (évaluabilité, coût par requête, non-déterminisme, prompt injection) et des garde-fous qui servent aussi aux agents de codage.

## Voir aussi

- [Architecte solution](architecte-solution.md) : le rôle voisin, à l'échelle d'une solution sur plusieurs systèmes.
- [Architecte d'entreprise](architecte-entreprise.md) : le rôle voisin, à l'échelle du portefeuille.
- [Le modèle C4](c4.md) : les niveaux de vues, dont les containers et components du MCP server voyage.
- [ADR](adr.md) : le format des décisions du système.
- [Architecture hexagonale](architecture-hexagonale.md) : la structure qui rend le cœur testable et les adaptateurs remplaçables.
- [arc42](arc42.md) : le gabarit qui accueille scénarios de qualité et décisions.
- [PoC du MCP server voyage](../portfolio/poc-travel-mcp-server.md) : le système qui sert d'application à cette fiche.
- [Evals par LLM-as-judge](../fiabilite-evals/evals-llm-as-judge.md) et [observabilité des agents](../fiabilite-evals/observabilite-agents.md) : les attributs de qualité propres aux systèmes à base de LLM.

## Sources

Les sources ont été consultées le 12 décembre 2026. Aucune n'a pu être lue en entier : oreilly.com, martinfowler.com, staffeng.com, lethain.com, newsletter.pragmaticengineer.com, apec.fr, le site du cadre britannique et le portail ESCO n'étaient pas accessibles directement. Leur contenu a été lu par extraits de moteur de recherche, sans le contexte complet de la page.

**Références sur le rôle**

- Mark Richards, Neal Ford, *Fundamentals of Software Architecture*, 2e éd., O'Reilly, mars 2025 (consulté par extraits) : <https://www.oreilly.com/library/view/fundamentals-of-software/9781098175504/>
- Mark Richards, la pyramide de connaissance, O'Reilly Radar (extrait) : <https://www.oreilly.com/radar/?p=1450>
- Len Bass, Paul Clements, Rick Kazman, *Software Architecture in Practice*, 4e éd., Addison-Wesley, 2021 : <https://sei.cmu.edu/library/software-architecture-in-practice-fourth-edition/>
- SEI, *Architecture Tradeoff Analysis Method* : <https://sei.cmu.edu/library/architecture-tradeoff-analysis-method-collection/>
- Martin Fowler, « Who Needs an Architect? », *IEEE Software*, vol. 20, n° 5, 2003 (lu via extraits et une traduction) : <https://martinfowler.com/ieeeSoftware/whoNeedsArchitect.pdf>
- Gregor Hohpe, *The Software Architect Elevator*, O'Reilly, avril 2020 : <https://www.oreilly.com/library/view/-/9781492077534>
- Nick Rozanski, Eóin Woods, *Software Systems Architecture*, 2e éd., Addison-Wesley, 2011 : <https://www.pearson.com/store/en-us/p/software-systems-architecture-working-with-stakeholders-using-viewpoints-and-perspectives/P200000000580/9780321718334>
- Simon Brown, propos rapportés par InfoQ, 2014 : <https://www.infoq.com/news/2014/05/minimal-architecture-design/>
- Modèle C4, FAQ : <https://c4model.com/faq>
- Neal Ford, Rebecca Parsons, Patrick Kua, *Building Evolutionary Architectures*, 2e éd., O'Reilly (chapitre 2, extrait) : <https://oreilly.com/library/view/building-evolutionary-architectures/9781492097532/ch02.html>
- Tim Cochran, « Bottleneck #01: Tech Debt », martinfowler.com : <https://www.martinfowler.com/articles/bottlenecks-of-scaleups/01-tech-debt.html>
- Red Hat, leçons du passage de développeur à architecte : <https://www.redhat.com/en/blog/it-career-developer-architect-lessons>

**Rôle ou titre**

- Will Larson, *Staff engineer archetypes* (extraits) : <https://lethain.com/staff-engineer-archetypes/>
- Tanya Reilly, *The Staff Engineer's Path*, O'Reilly, septembre 2022 : <https://www.oreilly.com/library/view/the-staff-engineers/9781098118723/>
- Gergely Orosz, « Software Architect Archetypes », *The Pragmatic Engineer*, 11 juillet 2023 (non lu ; connu par une traduction) : <https://newsletter.pragmaticengineer.com/p/software-architect-archetypes>
- Dropbox, career framework, archétypes : <https://dropbox.github.io/dbx-career-framework/archetypes_behaviors.html>
- InfoQ, podcast avec Matthew Skelton sur Team Topologies et l'architecture : <https://www.infoq.com/podcasts/software-architecture-team-topologies>
- Andrew Harmel-Law, *Facilitating Software Architecture*, O'Reilly, décembre 2024 : <https://www.oreilly.com/library/view/facilitating-software-architecture/9781098151850/>
- SAP, offre Development Architect : <https://jobs.sap.com/en/jobs/744000159172030/development-architect-multiple-positions-available/>

**Cadres et référentiels**

- ENISA, crosswalk ESCO–ECSF, décembre 2024 : <https://www.enisa.europa.eu/sites/default/files/2024-12/esco-ecsf-crosswalk.pdf>
- Työmarkkinatori, fiche software architect citant ESCO 1.2.1 : <https://tyomarkkinatori.fi/en/personal-customers/professional-information/professions/software-architect>
- SFIA Foundation, SFIA 9, compétence SWDN, 30 octobre 2024 (extraits) : <https://sfia-online.org/en/skillcode/9/SWDN>
- IASA Global, Software Architecture : <https://www.iasaglobal.org/software-architecture>
- UK Government, *Technical architect*, Government Digital and Data Profession Capability Framework (extraits) : <https://ddat-capability-framework.service.gov.uk/role/technical-architect>
- CEN, CWA 16458-1:2018, profils européens de rôles TIC (copie de travail) : <https://www.myecole.it/biblio/wp-content/uploads/2020/11/CWA_Part_1_EU_ICT_PROFESSIONAL_ROLE_PROFILES.pdf>
- APEC, fiche « Architecte développement » (extrait) : <https://www.apec.fr/tous-nos-metiers/informatique/architecte-developpement.html>
- Cigref, *Nomenclature des profils métiers du SI*, octobre 2025 (non lue en entier) : <https://www.cigref.fr/wp/wp-content/uploads/2025/10/Cigref_Nomenclature_des_profils_metiers_SI-octobre-2025.pdf>
- Observatoire de la métallurgie, fiche « Architecte logiciel (H/F) » : <https://www.observatoire-metallurgie.fr/print/pdf/node/2348>

**Évolution avec l'IA**

- Anthropic, *2026 Agentic Coding Trends Report* (source éditeur) : <https://claude.com/resources/guides/2026-agentic-coding-trends-report/foundation-trends-the-tectonic-shift>
- O'Reilly Radar, « Signals for 2026 » : <https://www.oreilly.com/radar/signals-for-2026/>
- InfoQ, *Culture & Methods Trends 2026* : <https://infoq.com/articles/culture-trends-2026>
- Thoughtworks Technology Radar, *Lightweight Architecture Decision Records* : <https://www.thoughtworks.com/en-us/radar/techniques/lightweight-architecture-decision-records>
