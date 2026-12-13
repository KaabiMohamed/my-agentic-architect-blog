---
title: "L'architecte d'entreprise en grande organisation SAFe"
sidebar_label: Architecte d'entreprise
sidebar_position: 10.5
description: "L'Enterprise Architect de SAFe au niveau du portefeuille : strategic themes, portfolio Kanban, enabler epics, guardrails, lien avec les architectes produit, ce que SAFe ne couvre pas, en trois workflows."
---

# L'architecte d'entreprise en grande organisation SAFe : portefeuille, epics et guardrails

L'architecte d'entreprise ne conçoit pas de produits. Il décide de ce que le patrimoine technique du portefeuille doit devenir et fixe les règles que les trains respectent. Cette fiche complète [Architecte solution](architecte-solution.md) et [Architecte logiciel](architecte-logiciel.md). La méthode est sur la page [TOGAF](togaf.md), les termes SAFe dans le [glossaire](../glossaire.md).

:::tip En bref
- L'**Enterprise Architect** de SAFe porte la vision, la stratégie et la feuille de route technologiques du **portefeuille**, pas la livraison d'un produit.
- Ses leviers SAFe : **strategic themes**, **enabler epics** dont il est souvent l'Epic Owner, **architectural runway**, **guardrails** du Lean budget.
- Ses leviers hors SAFe : **carte des capacités**, rationalisation **TIME**, **principes et standards**, référentiel EA.
- Il outille les architectes produit : standards devenus **capacités de plateforme**, trajectoires consolidées.
- SAFe ne prescrit **pas de stratégie technologique** : FinOps, obsolescence et modernisation restent à sa charge.
:::

:::note Niveau de preuve
Sources consultées en décembre 2026, surtout par extraits de recherche : les sites de Scaled Agile, de l'Open Group, du Cigref, de Gartner et d'EUR-Lex n'ont pas été lus directement. Les points non relus dans la source primaire sont marqués **(à vérifier)**.
:::

SAFe est **le cadre d'agilité à l'échelle le plus répandu en grande entreprise, souvent adapté, rarement appliqué en entier**. Le State of Agile le place en tête (53 % en 2022, 44 % en 2025, enquête d'éditeur) ; Société Générale le décrit comme un cadre commun complété par « a patchwork of proven practices ».

## Le rôle en une phrase

Selon SAFe, l'Enterprise Architect est « responsible for establishing the portfolio's technology vision, strategy, and roadmap ». En pratique, il **relie les strategic themes au patrimoine technique** : ce que le portefeuille doit savoir faire, ce qui le réalise, ce que cela doit devenir.

## Sa place : trois architectes, trois niveaux

| | Enterprise Architect | Solution Architect | System Architect |
| --- | --- | --- | --- |
| Niveau SAFe | Portefeuille | Solution Train | ART |
| Backlog d'influence | Portfolio Kanban : enabler epics | Solution Train Backlog | ART Backlog |
| Partenaires | Lean Portfolio Management, Epic Owners | Solution Management | Product Management et RTE **(à vérifier)** |
| Horizon | 3 à 5 ans | Plusieurs PI | Le PI suivant |

En France, le System Architect d'un ART est souvent appelé **architecte produit**. Il répond de son produit ; l'architecte d'entreprise répond de ce que les produits partagent.

[![L'architecte d'entreprise dans un portefeuille SAFe, en quatre bandes : les strategic themes traduits en carte des capacités ; le portfolio Kanban avec business epics, enabler epics et Lean budgets ; l'architectural runway et la trajectoire du patrimoine ; les trains et leurs architectes, qui reçoivent principes, NFR et runway et font remonter leurs trajectoires. À droite, les garde-fous : principes et standards, plateformes communes, référentiel EA, revue d'architecture](/img/schemas/role-architecte-entreprise.drawio.svg)](pathname:///img/schemas/role-architecte-entreprise.drawio.svg)

*Vue d'ensemble : l'architecte d'entreprise tient la chaîne des strategic themes aux trains, sous des garde-fous communs.*

## Le workflow de l'architecte d'entreprise

### 1. D'un strategic theme à un enabler epic livré

[![Workflow en huit étapes numérotées : un strategic theme fixé avec le LPM inspire une idée d'epic dans le portfolio Kanban, instruite en Lean business case avec une hypothèse mesurable, soumise à la revue LPM qui décide go ou no-go ; en cas de go, l'epic se découpe en features dans les ART, qui construisent le runway, ce qui permet de mesurer l'hypothèse et de décider la fin de l'epic, terminé ou retiré](/img/schemas/role-architecte-entreprise-epic.drawio.svg)](pathname:///img/schemas/role-architecte-entreprise-epic.drawio.svg)

*Un enabler epic suit le même flux qu'un business epic ; l'architecte d'entreprise en est souvent l'Epic Owner.*

1. Le LPM fixe un **strategic theme**, par exemple « ouvrir nos offres aux agents IA ».
2. L'architecte d'entreprise en tire une **idée d'epic** et l'inscrit dans le portfolio Kanban.
3. Il rédige le **Lean business case** avec une hypothèse mesurable : « retirer l'ancien moteur de tarification réduit le délai de mise en marché », pas « moderniser la tarification ».
4. La **revue LPM** décide go ou no-go, dans les guardrails du budget.
5. L'epic se découpe en **features** dans les ART ; la capacity allocation réserve leur part aux enablers.
6. Le **runway** devient disponible par transitions stables : SAFe veut un système qui tourne « for most of the time on the old architecture ».
7. L'indicateur du Lean business case **mesure l'hypothèse**.
8. L'epic se **termine** ou le LPM le **retire** du Kanban.

Les guardrails où il pèse le plus : l'**investissement par horizon** et la **capacity allocation**, qui équilibre « new features, enablers, and technical debt ».

### 2. Le cycle principes, standards, plateformes

[![Cycle en six étapes numérotées : les principes d'entreprise sont déclinés en standards, qui deviennent des capacités de plateforme (golden paths, policy-as-code) ; elles outillent les architectes produit, qui signalent irritants, dérogations et trajectoires ; ces remontées alimentent la consolidation, qui fait réviser les principes](/img/schemas/role-architecte-entreprise-principes.drawio.svg)](pathname:///img/schemas/role-architecte-entreprise-principes.drawio.svg)

*Un standard que chaque train doit réimplémenter sera contourné ; une plateforme en fait le chemin le plus court.*

1. Les **principes** valent par leurs implications : ce qu'un train n'a pas le droit de faire.
2. Ils se déclinent en **standards** et en cycle de vie technologique : adopter, contenir, retirer.
3. Les standards deviennent des **capacités de plateforme** : pipeline CI/CD avec contrôles, passerelle d'API, model gateway. C'est une pratique d'architecture, pas une prescription SAFe.
4. Les **architectes produit** les appliquent dans leur ART, ou demandent une dérogation avec échéance et plan de remédiation.
5. Ils **signalent** les irritants, les principes qui ne tiennent plus et la trajectoire de leur patrimoine.
6. L'architecte d'entreprise **consolide** : deux trains qui migrent la même base doivent le savoir. La revue de portefeuille fait réviser les principes.

### 3. La rationalisation TIME

[![Workflow en quatre étapes numérotées : le paysage applicatif du référentiel EA alimente l'évaluation de l'adéquation fonctionnelle et technique, qui classe chaque application en Tolerate (maintien minimal), Invest (features du train porteur), Migrate (enabler epic de migration) ou Eliminate (enabler epic de décommissionnement) ; la décision planifie la trajectoire du patrimoine par PI, qui met à jour le paysage à chaque revue](/img/schemas/role-architecte-entreprise-time.drawio.svg)](pathname:///img/schemas/role-architecte-entreprise-time.drawio.svg)

*Le modèle TIME de Gartner, traduit en mécanismes SAFe.*

1. Le **paysage applicatif** dit quelles applications réalisent quelles capacités.
2. Chaque application est **évaluée** sur son adéquation fonctionnelle et technique ; les praticiens ajoutent souvent sécurité et éligibilité au cloud.
3. La **décision TIME** a une traduction SAFe : Migrate et Eliminate deviennent des enabler epics.
4. La **trajectoire** planifie les transitions par PI et met à jour le référentiel.

## Ce qu'il produit

SAFe nomme le rôle sans lister ses livrables. Synthèse des pratiques courantes :

| Livrable | Question | Où il sert dans SAFe |
| --- | --- | --- |
| Carte des capacités | Que doit savoir faire l'entreprise ? | Strategic themes, découpage des ART |
| Rationalisation TIME | Que garder, faire évoluer, remplacer, retirer ? | Enabler epics, horizons d'investissement |
| Cible et trajectoires | Où va-t-on, par quels états stables ? | Architectural runway du portefeuille |
| Principes et standards | Quelles règles chaque train respecte-t-il ? | NFR transverses, Definition of Done |

## Ce que SAFe ne couvre pas

Un livre blanc hébergé par Scaled Agile le dit : SAFe « identifies the need for, but does not prescribe an enterprise technology strategy ».

| Sujet | Ce que dit SAFe | Comment le combler |
| --- | --- | --- |
| Modernisation | Rien de prescrit | Cible, TIME, enabler epics de migration |
| Obsolescence | Aucun article dédié | Cycle de vie dans le référentiel, part réservée de capacity allocation |
| FinOps | Lean budgets, rien sur le coût d'exploitation | Coût par produit rapporté en revue de portefeuille |
| Dette technique | Citée, sans seuil ni mesure | Registre des dérogations, indicateurs de qualité |

## Repères en bref

| Sujet | À retenir |
| --- | --- |
| **DORA** | Dans la finance de l'UE, l'art. 8 exige d'identifier les fonctions soutenues par les TIC et leurs dépendances, l'art. 28 un registre des prestataires : le référentiel EA en devient la source. Aucun texte ne nomme l'architecte d'entreprise. |
| **Urbanisation** | Nom français historique de l'architecture d'entreprise (Club Urba-EA, fiche APEC « Urbaniste du SI ») ; le Cigref décrit le profil « Architecte d'entreprise ». |
| **ArchiMate et outils EAM** | ArchiMate 3.2 sert au portefeuille, le [modèle C4](c4.md) aux produits. Outils cités : SAP LeanIX, Ardoq, Bizzdesign, BOC Group. |
| **Critiques** | Tour d'ivoire (Forrester), cartographe plutôt qu'éclaireur (Hohpe), preuves de valeur minces (Tamm et al.) ; SAFe classé Hold par Thoughtworks et jugé « the antithesis of the product model » par Marty Cagan. |

## Pièges

| Piège | À la place |
| --- | --- |
| Transformer le portfolio Kanban en comité d'approbation | Des guardrails, une revue réservée à l'irréversible, au transverse, au coûteux |
| Laisser les enablers au bon vouloir des trains | Enabler epics portés par l'architecte, capacity allocation négociée |
| Écrire des standards sans plateforme | Les livrer en capacités de plateforme |
| Accorder des dérogations sans échéance | Échéance, plan de remédiation, registre suivi |
| Modéliser tout le SI avant d'avoir une question | Partir d'une décision : un epic, une demande du régulateur |

## Questions d'entretien

1. **Quel est le rôle de l'Enterprise Architect dans SAFe ?** Vision technologique du portefeuille, strategic themes avec le LPM, Epic Owner des enabler epics, runway.
2. **Quelle différence avec le System Architect ?** Le portefeuille contre un train, plusieurs années contre le PI suivant, les règles contre la conception.
3. **Comment faire financer un travail d'architecture ?** Un enabler epic avec une hypothèse mesurable, et une capacity allocation défendue.
4. **Que ne couvre pas SAFe ?** La stratégie technologique : obsolescence, FinOps, modernisation.
5. **Comment vingt équipes appliquent-elles un standard ?** Il devient une capacité de plateforme et un contrôle automatique.

## Application aux trois assistants

Un même groupe porte l'[assistant de voyage](../cas-usage-voyage/index.md), l'[assistant e-commerce](../cas-usage-ecommerce/index.md) et l'[assistant de pré-consultation](../cas-usage-pre-consultation/index.md), un ART chacun. Strategic theme : « servir nos clients par des assistants IA, sans perte de contrôle ».

| Brique | Décision probable |
| --- | --- |
| Model gateway | Mutualiser en plateforme : quotas, budgets de tokens, FinOps de l'IA |
| Control plane, registre des agents | Mutualiser : condition de l'inventaire IA (voir [gouvernance des agents](../securite-identite/gouvernance-audit-multitenancy.md)) |
| Environnement du cas santé | Isoler, par dérogation documentée |

L'enabler epic « socle d'exécution d'agents » doit exister **avant** le deuxième cas, sinon chaque train construit le sien. Les principes deviennent des NFR transverses : [le LLM propose, le code décide](../fondamentaux/llm-propose-code-decide.md), [l'approval se fait hors du modèle](../portfolio/adr-003-approval-hors-modele.md).

## Voir aussi

- [Architecte solution](architecte-solution.md) et [Architecte logiciel](architecte-logiciel.md) : les rôles voisins, côté produit.
- [TOGAF](togaf.md) : la méthode, les principes, le comité d'architecture.
- [ADR](adr.md) : le format des décisions, aussi au niveau du portefeuille.
- [Glossaire](../glossaire.md) : PI, ART, enabler, architectural runway.

## Sources

Consultées en décembre 2026 par recherche web ; les pages SAFe sont vivantes et sans date.

- Scaled Agile, *Enterprise Architect* : <https://scaledagileframework.com/enterprise-architect> ; *Epic Owner* : <https://scaledagileframework.com/epic-owner>
- Scaled Agile, *Solution Architect* : <https://www.scaledagileframework.com/solution-architect> ; *System Architect* : <https://scaledagileframework.com/system-architect>
- Scaled Agile, *Portfolio Kanban* : <https://scaledagileframework.com/portfolio-kanban> ; *Enablers* : <https://scaledagileframework.com/enablers> ; *Architectural Runway* : <https://www.scaledagileframework.com/architectural-runway>
- The Feld Group Institute et Scaled Agile, livre blanc, 2020 : <https://v45.scaledagileframework.com/wp-content/uploads/delightful-downloads/2020/02/TFGI-and-SAI-White-Paper-FINAL.pdf>
- Agility PR, 16e State of Agile, 2022 : <https://www.agilitypr.com/pr-news/public-relations/2022-state-of-agile-adoption-spreads-to-marketing-but-lack-of-leadership-is-limiting-its-success/> ; Scrum.org, « 18th State of Agile Report » : <https://www.scrum.org/resources/blog/18th-state-agile-report>
- Société Générale Securities Services, 2023 : <https://securities-services.societegenerale.com/en/insights/views/news/safe-agile-framework-enabling-group-societe-generalees-teams-aligned-common-approach>
- Thoughtworks Technology Radar, « SAFe » : <https://www.thoughtworks.com/radar/techniques/safe> ; SVPG, « Agile and the product model » : <https://www.svpg.com/agile-the-product-model>
- LeanIX, *Gartner TIME model* (source éditeur) : <https://www.leanix.net/en/wiki/ea/gartner-time-model>
- DORA, article 8, via un miroir : <https://advisera.com/dora-regulation/identification/> ; EBA, DORA article 28 : <https://www.eba.europa.eu/regulation-and-policy/single-rulebook/interactive-single-rulebook/17753>
- The Open Group, ArchiMate 3.2 : <https://digital-portfolio.opengroup.org/archimate-specs/latest/00-front-matter/copyright.html>
- Cigref, *Nomenclature des profils métiers du SI*, 2024 : <https://www.cigref.fr/wp/wp-content/uploads/2024/10/Cigref_Nomenclature_des_profils_metiers_SI_version_2024.pdf> ; APEC, « Urbaniste du système d'information » : <https://www.apec.fr/tous-nos-metiers/informatique/urbaniste-du-systeme-dinformation.html> ; Le Monde Informatique, Club Urba-EA, 2010 : <https://www.lemondeinformatique.fr/donnees-ia/2010-07-07-ordre-et-chaos-du-si>
- Forrester, « Enterprise Architects Have Stepped Out Of The Ivory Tower », 2026 : <https://www.forrester.com/blogs/enterprise-architects-have-stepped-out-of-the-ivory-tower/>
- Gregor Hohpe, « Enterprise Architects: From Cartographers to Scouts » : <https://architectelevator.com/architecture/enterprise-architects-cartographers-scouts/>
- Tamm et al., 2011 : <https://uio.no/studier/emner/matnat/ifi/ITLED4260/litteratur/how-does-enterprise-architecture-add-value-to-organisations.pdf>
