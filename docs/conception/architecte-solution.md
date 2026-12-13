---
title: "L'architecte solution en grande entreprise"
sidebar_label: Architecte solution
sidebar_position: 11
description: "Le rôle d'architecte solution tel qu'il se pratique en grande entreprise : un architecte rattaché à un produit, en binôme avec le Product Manager, dans une organisation SAFe. Roadmap et enablers, PI Planning, suivi du run (FinOps, résilience, obsolescence), trajectoire du patrimoine, variante projet et ARB, référentiels."
---

# L'architecte solution en grande entreprise : l'architecte d'un produit, en SAFe

L'architecte solution est l'un des postes d'architecture les plus recrutés en grande entreprise. En France, les offres des grandes DSI organisées en produits décrivent de plus en plus le même poste : l'architecte **définit, documente et pilote l'architecture cible d'un produit**, aide le Product Manager à bâtir la roadmap annuelle, cadre les chantiers d'architecture avec les équipes, participe aux instances SAFe et suit la performance, l'obsolescence, les coûts et la résilience du produit en production.

Cette fiche décrit ce poste-là : un architecte rattaché à un produit pérenne, dans une organisation agile à l'échelle. Le modèle plus ancien, où l'architecte conçoit un projet et le défend devant un comité, reste décrit comme une variante.

:::tip En bref
- Dans la plupart des grandes DSI organisées en produits, l'architecte solution est **rattaché à un produit**, pas à un projet. Il en porte l'architecture cible et la trajectoire, dans la durée.
- Il travaille **en binôme avec le Product Manager** : le PM porte la valeur et la roadmap, l'architecte porte les **enablers**, le **runway** et les exigences non fonctionnelles (NFR), et les deux négocient la part de capacité de chaque PI.
- En SAFe, ce poste correspond au **System Architect** d'un ART. Le **Solution Architect** de SAFe opère un cran au-dessus, sur un Solution Train. Même mot, autre niveau.
- Son quotidien suit le PI : préparation des enablers, vision d'architecture le jour 1 du PI Planning, revue des plans et des risques, ART Sync, System Demo, Inspect & Adapt.
- Il suit aussi le produit en production : **FinOps, résilience, obsolescence, trajectoire du patrimoine**. SAFe ne prescrit presque rien sur ces sujets : c'est de la pratique de terrain, que les offres d'emploi demandent.
- Le modèle **projet + ARB** subsiste dans les organisations encore en mode projet et dans les secteurs régulés. Il se combine souvent avec le modèle produit.
:::

:::note Niveau de preuve
Les sources ont été consultées en décembre 2026, surtout par extraits et résumés de recherche : les pages de Scaled Agile, de l'Open Group, de SFIA et du gouvernement britannique n'ont pas pu être lues en entier. Les définitions sont paraphrasées. Un fait rapporté sans extrait de la source est marqué **(à vérifier)**.
:::

## Le rôle en une phrase

L'architecte solution d'un produit **définit l'architecture cible de ce produit, organise le chemin pour y aller sous forme de chantiers planifiables, et en répond du delivery jusqu'au run**.

| Mot | Ce qu'il signifie | Ce qu'il exclut |
| --- | --- | --- |
| **Un produit** | Un périmètre pérenne, financé dans la durée, avec une roadmap annuelle et plusieurs équipes | Le portefeuille entier, qui relève de l'[architecture d'entreprise](architecte-entreprise.md) |
| **Architecture cible** | Les systèmes du produit, leurs responsabilités, leurs flux, leurs NFR, et l'écart avec l'existant | L'organisation interne d'un composant, qui relève de l'[architecte logiciel](architecte-logiciel.md) |
| **Chantiers planifiables** | Des enablers cadrés, estimés, priorisés avec le Product Manager | Une cible décrite sans chemin, ou un chemin hors backlog |
| **Du delivery au run** | Revues, arbitrages, puis suivi des coûts, des incidents et des versions en production | Le dossier remis puis abandonné |

## Ce que l'architecte du produit porte

Ces offres énumèrent typiquement une dizaine de responsabilités. Elles se regroupent en cinq blocs. La dernière colonne dit si SAFe décrit l'activité ou si elle relève de la pratique.

| Bloc | Responsabilités attendues | Dans SAFe ? |
| --- | --- | --- |
| Cible et trajectoire | Définir, documenter et piloter l'architecture cible ; formaliser la trajectoire de transformation du patrimoine applicatif | La vision d'architecture, oui ; la trajectoire du patrimoine, non |
| Roadmap et chantiers | Aider le PM à bâtir la roadmap annuelle ; identifier et cadrer les chantiers (enablers plateforme, études, évolutions structurantes) | Oui : enablers, capacity allocation, runway |
| Delivery | Participer aux instances de suivi SAFe ; soutenir les développeurs (arbitrages, revues, cadre de conception) ; travailler avec Produit, Dev, Test, Run, Plateforme | Oui pour les événements ; les revues de conception sont de la pratique |
| Standards | Diffuser les standards et exigences transverses ; évaluer technologies et patterns d'industrialisation | En partie : NFR, Built-in Quality |
| Run | Identifier les risques ; suivre performance, obsolescence, FinOps, résilience ; proposer des chantiers d'amélioration | Très peu : télémétrie de Release on Demand, NFR |

Les offres publiques qui réunissent explicitement FinOps, obsolescence et résilience restent rares. D'autres citent le travail « en mode produit avec SAFe » (architecte solutions d'un SI bancaire) ou la contribution aux enablers du prochain PI Planning (System Architect au Luxembourg) **(à vérifier)**.

## Le vocabulaire : quel « architecte solution » ?

SAFe définit trois rôles d'architecte, un par niveau **(à vérifier pour la liste complète)** :

| Rôle SAFe | Niveau | Ce que dit SAFe | Équivalent courant en entreprise |
| --- | --- | --- | --- |
| Enterprise Architect | Portefeuille | Établit « the portfolio's technology vision, strategy, and roadmap » ; souvent Epic Owner des enabler epics | Architecte d'entreprise |
| Solution Architect | Solution Train (plusieurs ARTs) | « defines and communicates a shared technical and architectural vision for a Solution Train » ; coordonne les System Architects | Architecte d'un très grand programme multi-trains |
| **System Architect** | ART (un produit ou une famille de produits) | Vision technique partagée de l'ART, runway, NFR, pipeline de livraison, en pilotage avec Product Management et le RTE **(à vérifier)** | **L'architecte solution d'un produit** |

:::warning Piège de vocabulaire
L'architecte solution d'un produit correspond le plus souvent au **System Architect** de SAFe. Le Solution Architect de SAFe n'existe que lorsqu'une très grande solution mobilise plusieurs trains. Avant de comparer deux postes, il faut demander : un ART ou un Solution Train ?
:::

Trois précisions :

- SAFe 6.0 **(à vérifier : mars 2023)** a séparé plus nettement les deux rôles, avec un article propre au Solution Architect pour les responsabilités de grande échelle. Le travail de spécification, de décomposition et de gestion des interfaces se fait désormais « more collaboratively in Specification and Design Workshops ».
- Le System Architect peut être une personne ou une petite équipe d'architecture **(à vérifier dans la version actuelle)**.
- **AI-Native SAFe**, publié en juin 2026 **(à vérifier)**, « does not replace Core SAFe » et ajoute un rôle d'**AI Value Architect**, présenté comme « a critical new role ». Sa relation avec le System Architect n'est décrite que par des analyses tierces.

Un autre homonyme circule : le « Solutions Architect » des éditeurs cloud (AWS, Microsoft, Google) est un rôle d'avant-vente et de succès client chez l'éditeur. Il représente une plateforme, alors que l'architecte d'entreprise utilisatrice arbitre entre plusieurs fournisseurs.

## Sa place parmi les rôles voisins

[![Où se situe l'architecte de produit : le portefeuille (LPM, architecture d'entreprise) transmet garde-fous et priorités au produit, un ART où le Product Manager et l'architecte du produit (System Architect en SAFe) échangent features et enablers ; l'architecte transmet vision, runway, NFR et revues aux équipes de dev, de test et de plateforme, reçoit du run les coûts, incidents et signaux d'obsolescence, et remonte risques et dépendances au RTE et aux Business Owners ; à droite, l'ARB ou design authority comme variante du mode projet, et le Solution Architect de SAFe qui coordonne plusieurs ARTs](/img/schemas/role-architecte-solution.drawio.svg)](pathname:///img/schemas/role-architecte-solution.drawio.svg)

*L'architecte du produit forme un binôme avec le Product Manager ; il reçoit des garde-fous du portefeuille, outille les équipes et écoute le run.*

### Qui fait quoi

| Rôle | Périmètre | Question | Livrables typiques | Horizon |
| --- | --- | --- | --- | --- |
| [Architecte d'entreprise](architecte-entreprise.md) | Le portefeuille | Quel SI pour quelle stratégie ? | Principes, cartographie, cible, enabler epics | 3 à 5 ans |
| **Architecte du produit** | Un produit, plusieurs équipes et systèmes | Quelle cible pour ce produit, et par quels chantiers y aller ? | Vision d'architecture, enablers, NFR, ADR, trajectoire, suivi du run | Roadmap annuelle, PI par PI |
| Product Manager | Le produit, sa valeur | Quoi livrer, dans quel ordre ? | Vision produit, roadmap, ART Backlog priorisé par WSJF | Année, PI |
| RTE | Le train | Le train livre-t-il au rythme prévu ? | Événements du PI, suivi des risques et dépendances | PI |
| [Architecte logiciel](architecte-logiciel.md), tech lead | Un système ou un composant | Comment organiser ce système ? | Conception détaillée, contrats d'API, revues de code | Vie du composant |
| Équipes Plateforme et Run | Le socle, la production | Sur quoi l'exécuter, comment l'opérer ? | Socle, outillage, supervision, astreinte | Continu |

### Le binôme avec le Product Manager

Le Product Manager possède l'ART Backlog et le priorise par **WSJF** (Weighted Shortest Job First) avant chaque PI Planning. L'architecte ne possède pas de backlog séparé : ses enablers entrent dans le même backlog et se battent pour la même capacité. Selon SAFe, Product Management et les System Architects « negotiate capacity allocations that balance the concentration of business and enabler features ».

| Le PM attend de l'architecte | L'architecte attend du PM |
| --- | --- |
| Des enablers justifiés par ce qu'ils débloquent ou par le risque qu'ils réduisent | Une roadmap lisible à un an, pour anticiper le runway |
| Des estimations et des options chiffrées, pas un verdict | Une part de capacité protégée pour les enablers et la dette |
| Un avis sur la faisabilité et le coût des features | Des arbitrages explicites quand une feature passe devant un enabler |

SAFe ne recommande **aucun pourcentage** de capacité pour les enablers : la capacity allocation est un garde-fou qui équilibre « new features, enablers, and technical debt », fixé par l'organisation. Les chiffres qui circulent viennent de blogs, pas du framework.

### La frontière avec l'architecte logiciel

Le critère utile est le **rayon d'impact** d'une décision, pas sa taille. Une décision qui engage plusieurs systèmes ou plusieurs équipes du produit, ou qui coûte cher à défaire, remonte à l'architecte du produit. Une décision qui reste dans un composant appartient à l'équipe. Dans le vocabulaire projet, c'est la frontière entre HLD (conception générale) et LLD (conception détaillée).

## Le quotidien sur un PI

Le PI (Planning Interval, appelé Program Increment avant SAFe 6.0) est le cycle de 8 à 12 semaines d'un ART (voir le [glossaire](../glossaire.md)). L'architecte du produit y a une place à chaque événement.

[![Un PI vu par l'architecte du produit : six étapes enchaînées, pré-PI (enablers cadrés, runway, NFR, capacité avec le PM), PI Planning jour 1 (vision d'architecture, enablers, NFR du PI), revue des plans (dépendances, risques), itérations (ART Sync, revues de conception, arbitrages), System Demo (fondations techniques montrées), Inspect & Adapt (bilan, prochains enablers), puis retour au PI suivant ; en dessous, un cadre « en continu, hors SAFe » contient le suivi de la trajectoire du patrimoine, du FinOps, de la résilience et de l'obsolescence](/img/schemas/role-architecte-solution-pi.drawio.svg)](pathname:///img/schemas/role-architecte-solution-pi.drawio.svg)

*Les événements du PI rythment le travail visible ; le suivi continu du run alimente les enablers du PI suivant.*

| Moment | Ce que fait l'architecte | Ce que dit SAFe |
| --- | --- | --- |
| **Pré-PI** | Cadre les enablers candidats ; vérifie que le runway couvre les features de la roadmap ; met à jour les NFR ; négocie la capacité avec le PM | Le System Architect travaille avec Product Management pour allouer la capacité au travail d'architecture ; la vision d'architecture est mise à jour avant chaque fin de PI |
| **PI Planning, jour 1** | Présente la vision d'architecture : architecture actuelle et cible, nouveaux enablers, NFR du PI, pratiques de développement | Point d'agenda « Architecture vision and development practices » présenté par le System Architect |
| **PI Planning, revue des plans** | Lit les plans brouillons des équipes, signale les dépendances techniques et les risques, aide à ajuster | Personne clé de la Management Review and Problem Solving, selon un manuel tiers |
| **Itérations** | Participe à l'ART Sync, lève les obstacles techniques, tient les revues de conception, écrit les ADR, arbitre | Participation active à l'ART Sync, selon le même manuel |
| **System Demo** | Montre ce que les enablers ont rendu possible, complète le PM sur les fondations techniques | Participation à la PI System Demo, animée par le RTE |
| **Inspect & Adapt** | Fait le bilan du runway et des NFR, porte les problèmes techniques en atelier, prépare les enablers du PI suivant | Le rôle de l'architecte à l'I&A n'est pas décrit dans les sources trouvées |

### Les enablers, outil principal

SAFe distingue **quatre types d'enablers**. Ils existent à tous les niveaux du backlog, de l'epic à la story.

| Type | Objet | Exemple pour un produit de données énergétiques |
| --- | --- | --- |
| Exploration | Découvrir exigences et options de conception | Étude comparative de deux moteurs de séries temporelles |
| Architecture | Construire le runway | Découpler l'ingestion du calcul par un journal d'événements |
| Infrastructure | Outillage CI/CD, environnements | Environnement de test de charge reproductible |
| Compliance | Vérification, validation, documentation, exigences réglementaires | Traçabilité des accès aux données de consommation |

Le **runway** est l'avance d'architecture qui permet de livrer les prochaines features sans refonte. Pour SAFe, l'emergent design des équipes et l'intentional architecture de l'architecte « continuously develop and extend the architectural runway » : c'est un investissement continu, pas un chantier ponctuel. SAFe conseille aussi d'organiser les enablers pour que le système continue de fonctionner « for most of the time on the old architecture or infrastructure ».

Un enabler bien cadré tient sur une page : problème, ce qu'il débloque (features de la roadmap, risque réduit), critère d'acceptation mesurable, estimation, équipe porteuse, date au plus tard.

## Le suivi dans la durée : ce que SAFe ne prescrit pas

:::info Hors du framework
SAFe couvre la vision, le runway, les NFR et la livraison. Sur le patrimoine, les coûts d'exploitation et l'obsolescence, il dit peu ou rien. Un livre blanc hébergé par Scaled Agile reconnaît que SAFe « identifies the need for, but does not prescribe an enterprise technology strategy ». Les seuls points d'appui sont la télémétrie de Release on Demand, qui vise à « preserve the stability and ongoing value of solutions long after release », et l'exigence d'une approche technique qui soutient l'exploitation dès la Continuous Exploration. Ce qui suit est de la **pratique de terrain**, observée dans les offres d'emploi, pas du SAFe.
:::

| Sujet | Ce que l'architecte suit | Indicateurs possibles | Ce qui en sort |
| --- | --- | --- | --- |
| **Trajectoire du patrimoine** | L'écart entre l'existant et la cible, les irritants remontés par les équipes et le run, les opportunités de modernisation | Part des flux sur la cible, composants hors standard, irritants ouverts | Une trajectoire en étapes datées, déclinée en enabler epics et en enablers |
| **FinOps** | Le coût du run du produit, sa dérive, le coût par unité métier | Coût mensuel par environnement, coût par traitement ou par utilisateur, écart au budget | Enablers d'optimisation, arbitrages de dimensionnement avec le PM |
| **Résilience** | La tenue des NFR de disponibilité et de reprise, les incidents et leurs causes | Disponibilité mesurée, durée de rétablissement, incidents par cause, tests de reprise réalisés | Enablers de robustesse, mises à jour des NFR |
| **Obsolescence** | Les fins de support des langages, frameworks, bases, systèmes et services managés | Composants en fin de support à 6 et 12 mois, retard de version | Montées de version planifiées comme enablers d'infrastructure |
| **Performance** | Latence et débit des parcours critiques, tendance sous charge | Percentiles de latence, saturation | Enablers ciblés, tests de charge |
| **Dette technique** | Ce qui ralentit les équipes | Irritants, temps perdu déclaré | Part de capacité négociée avec le PM |

Sur la dette, SAFe s'arrête aussi à mi-chemin : Software Improvement Group note que Built-in Quality reconnaît l'importance de la qualité du code mais « stops short of defining what to measure, how to measure it ».

Le livrable qui fait le lien est un **tableau de suivi du run**, revu à chaque pré-PI. Un indicateur qui ne produit jamais d'enabler est un indicateur à supprimer.

## Variante : le modèle projet et l'ARB

Toutes les organisations ne sont pas en mode produit. Dans une DSI encore en mode projet, ou pour une initiative transverse à plusieurs produits, l'architecte solution conçoit **une solution sur plusieurs systèmes, avec un début et une fin**, et défend son dossier (HLD) devant un Architecture Review Board ou une design authority. Ce modèle reste fréquent dans les secteurs régulés : des offres bancaires de 2025 et 2026 demandent la participation aux revues du comité d'architecture et le guidage des équipes « pour garantir l'alignement avec l'architecture approuvée ».

| Décision | Qui décide | Ce que l'architecte apporte |
| --- | --- | --- |
| Choix de conception dans les standards | L'architecte | Un ADR, visible du comité |
| Choix qui touche un principe ou un standard | L'ARB | Options, analyse de risque, recommandation |
| Dérogation (waiver) à un standard | L'ARB | Le risque accepté, un plan de remédiation, une échéance |
| Choix stratégique (nouveau fournisseur, nouvelle plateforme) | L'ARB, parfois au-delà | Le dossier complet, coûts compris |

Ce partage est l'usage décrit par les praticiens ; aucune charte d'ARB d'une entreprise nommée n'a pu être lue.

Les deux modèles coexistent souvent : l'architecte du produit passe en ARB les décisions qui engagent le portefeuille (nouvelle plateforme, dérogation), et garde le reste dans ses ADR. L'**advice process** d'Andrew Harmel-Law pousse plus loin : n'importe qui décide, après avoir consulté les personnes concernées et les experts, et l'architecte facilite.

| | ARB formel | Advice process |
| --- | --- | --- |
| Qui décide | Le comité | Celui qui porte la décision, après consultation |
| Rôle de l'architecte | Présenter, défendre, appliquer | Faciliter, conseiller, tenir le journal |
| Risque | Goulot d'étranglement, contournement | Décisions hétérogènes, consultation de façade |
| Terrain naturel | Secteurs régulés, décisions irréversibles | Organisations produit, décisions réversibles |

L'[ADR](adr.md) traverse les deux modèles. Le Technology Radar de Thoughtworks l'a placé en Adopt dès 2017–2018, en recommandant de le garder dans le dépôt de code. Une remarque récente du même Radar ajoute que des ADR obsolètes peuvent induire en erreur les agents de code : il faut marquer les ADR remplacés.

## SAFe en grande entreprise : ce que disent les chiffres

SAFe est le **cadre d'agilité à l'échelle le plus répandu en grande entreprise**, en France comme ailleurs. Il est aussi **souvent adapté et rarement appliqué en entier**. Les chiffres publics invitent à la prudence.

| Source | Ce qu'elle dit | Limite |
| --- | --- | --- |
| Digital.ai, State of Agile | SAFe en tête des frameworks de passage à l'échelle : 37 % (2021), 53 % (2022), 26 % (2024, **à vérifier**), 44 % (2025, « down from 53% at its peak ») | Répondants auto-sélectionnés, enquête d'un éditeur d'outils ; écarts forts d'une édition à l'autre |
| Scaled Agile | SAFe chez « 70 of the Fortune 100 » ; ailleurs, « 70% of Fortune 100 companies have certified SAFe professionals » | Source intéressée ; deux mesures différentes ; aucune vérification indépendante |
| Le Monde Informatique, 2020 | Entreprises françaises revendiquant SAFe ou certains de ses concepts : 34 en mai 2018, 73 en avril 2020 | Comptage déclaratif et ancien |
| Table ronde Ippon, 2021 | « Plus de 85 grandes entreprises françaises » ; témoignages de BNP Paribas et Société Générale | Chiffre d'un cabinet de conseil |
| Société Générale | SAFe comme cadre commun d'alignement, mais aussi « a patchwork of proven practices » | Illustre l'adoption partielle |

Les critiques sont anciennes et visibles. Le Technology Radar de Thoughtworks classe SAFe en **Hold** depuis 2015, avec une reprise en avril 2025 (rigidité, contrôle descendant). Marty Cagan juge que « SAFe is pretty much the antithesis of the product model ». Pour l'architecte, la conséquence est pratique : il faut lire **le SAFe de l'entreprise**, pas celui du site de Scaled Agile. Les noms des événements sont souvent repris, leur contenu varie.

## Les livrables

| Livrable | Contenu | Pour qui | Rythme |
| --- | --- | --- | --- |
| Vision et architecture cible | Vues [C4](c4.md) de contexte et de containers, écart avec l'existant | Équipes, PM, architecture d'entreprise | Mise à jour chaque PI |
| Roadmap d'architecture | Enablers placés sur l'année, alignés sur la roadmap produit | PM, RTE, Business Owners | Annuelle, revue chaque PI |
| Enablers cadrés | Problème, ce qu'ils débloquent, critère d'acceptation, estimation | Équipes, PM | Avant chaque PI Planning |
| État du runway | Ce qui est prêt, ce qui manque pour les features à venir | PM, équipes | Chaque PI |
| NFR | Exigences chiffrées, testées si possible automatiquement | Équipes, test, run | Continu |
| Registre de décisions | [ADR](adr.md) des choix structurants | Équipes, successeurs, agents de code | À chaque décision |
| Trajectoire du patrimoine | Étapes datées de l'existant vers la cible | Architecture d'entreprise, PM | Annuelle |
| Tableau de suivi du run | Coûts, résilience, obsolescence, performance | PM, run, plateforme | Revu chaque pré-PI |
| Registre des risques | Probabilité, impact, propriétaire, mitigation | RTE, Business Owners | Chaque PI |
| Cadre de conception | Standards, patterns d'industrialisation, technologies évaluées | Développeurs | Continu |

En variante projet s'ajoutent le dossier d'architecture (HLD), le plan de transition et le dossier de passage en ARB. Un gabarit comme [arc42](arc42.md) couvre l'essentiel du dossier.

## Compétences et échelle de carrière

| Bloc | Contenu | Évolution avec l'ancienneté |
| --- | --- | --- |
| Technique | Intégration, cloud, données, sécurité, NFR, coût du run | Devient plus large que profond |
| Produit et métier | Domaine, roadmap, arbitrage valeur contre coût, FinOps | Croît |
| Relationnel | Négociation avec le PM, facilitation en PI Planning, lecture des jeux de pouvoir | Croît fortement |

Gregor Hohpe résume la dernière ligne par l'« Architect Elevator » : la valeur de l'architecte tient au nombre d'étages qu'il sait parcourir entre la salle des machines et la direction.

Aucune échelle n'est standardisée. La référence publique la plus claire est le **Government Digital and Data Profession Capability Framework** britannique (ex-DDaT, renommé le 1er décembre 2023), croisé avec **SFIA 9** (30 octobre 2024), où la compétence « Solution architecture » (ARCH) n'existe qu'aux niveaux 4 à 6.

| Niveau (cadre britannique) | Périmètre | Correspondance SFIA indicative |
| --- | --- | --- |
| Associate solution architect | Assiste d'autres architectes | DESN 3–4 |
| Solution architect | Une solution | ARCH 4 |
| Senior solution architect | Une solution plus complexe | ARCH 5 |
| Lead solution architect | Un groupe de projets ou un domaine | ARCH 5–6 |
| Principal solution architect | Un grand programme ou un domaine critique | ARCH 6, souvent STPL 6 |

La correspondance SFIA est une lecture indicative, pas une table officielle. Il n'y a pas de niveau 7 en ARCH : le plus haut niveau suppose de basculer vers l'architecture d'entreprise (STPL). Les intitulés britanniques et les descriptions de niveau SFIA viennent d'extraits **(à vérifier)**.

## Existe-t-il un framework pour ce rôle ?

**Non, pas un seul.** Plusieurs cadres le nomment, chacun sous un angle.

| Cadre | Ce qu'il apporte | Vérification |
| --- | --- | --- |
| **SAFe** (6.0 et AI-Native SAFe) | **Le fonctionnement** dans une organisation à l'échelle : System Architect, enablers, runway, événements | Par extraits ; détail des responsabilités non lu |
| **TOGAF G249** « Architecture Roles and Skills », septembre 2024 | **La place** parmi les rôles d'architecte, avec un profil de compétences | Liste des rôles par extraits **(à vérifier)** |
| **SFIA 9**, compétence ARCH | **La compétence** et ses niveaux 4 à 6 | Définition par extrait |
| **Cadre britannique** (ex-DDaT) | **La carrière** en cinq niveaux | Par extraits **(à vérifier)** |
| **Open CA** (Open Group), **IASA CITA** | **La certification** : par l'expérience et un entretien de pairs, ou par le corpus BTABoK | Intitulés confirmés |
| Certifications des éditeurs cloud | La conception **sur une plateforme** donnée | Guides d'examen |
| **Cigref**, nomenclature 2025 | Pas de profil « architecte solution » trouvé | Absence non confirmée **(à vérifier)** |

Aucun de ces cadres ne décrit le suivi du run d'un produit. En France, l'architecte solution semble rester un **intitulé d'usage des grandes entreprises**, sans fiche normalisée. Une erreur courante affirme que l'Open Group ne reconnaît pas le rôle : c'était vrai de TOGAF 9.x, plus depuis G198 puis G249.

## Les dérives connues et leur cause

| Dérive | Symptôme | Cause | Remède |
| --- | --- | --- | --- |
| Architecte absent du PI Planning | Les équipes planifient sans runway, les dépendances techniques surgissent en cours de PI | Rôle vu comme transverse, hors du train | Présence au jour 1 et à la revue des plans, enablers prêts avant |
| Enablers sacrifiés | Le runway s'épuise, les features ralentissent PI après PI | Aucune capacité protégée, enablers mal justifiés | Capacity allocation explicite, enablers reliés aux features qu'ils débloquent |
| Architecte du delivery seulement | Coûts et incidents découverts par la direction | Personne ne regarde le run | Tableau de suivi du run, revu chaque pré-PI |
| Tour d'ivoire (Hohpe) | Règles abstraites qui ralentissent les équipes | Architecte loin du delivery | Rattachement au produit, présence aux revues |
| Architecte PowerPoint | Arrive, laisse des diagrammes, repart | Évaluation sur les livrables | Responsabilité du runway et des NFR tenues |
| Architectus Reloadus (Fowler, 2003) | Décide tout, seul, en amont | Confusion entre architecte et décideur unique | Viser l'Architectus Oryzus, qui fait monter l'équipe |
| ARB goulot | Les équipes attendent ou contournent | Toutes les décisions passent par le comité | Revues hiérarchisées par risque, ADR pour le reste |
| SAFe de façade | Événements tenus, contenu inchangé | Cadre appliqué sans le modèle produit | Juger sur le runway et les enablers livrés, pas sur les cérémonies |

## Ce qui fait évoluer le rôle

- **Du projet au produit.** Gartner écrivait vers 2021, dans une note payante dont seul le résumé est public, que l'architecte solution traditionnel serait remplacé par un **product architect** dans les organisations produit. Les offres de 2026 vont dans ce sens.
- **Des standards aux outils.** Les standards deviennent des capacités de plateforme (golden paths, gabarits, policy-as-code) et des **fitness functions**, contrôles automatiques décrits dans *Building Evolutionary Architectures* (O'Reilly, 2e éd., 2022). L'architecte passe de gardien à concepteur de garde-fous.
- **Hors SAFe, pas d'architecte central.** Disciplined Agile place un Architecture Owner dans l'équipe ; LeSS s'appuie sur des communautés de pratique ; Team Topologies décrit des équipes enabling.
- **L'IA élargit le périmètre.** RAG et systèmes agentiques deviennent des briques à intégrer (InfoQ 2025) ; la gouvernance des agents devient un livrable, graduée selon le risque (Gartner, mai 2026) ; les obligations « haut risque » de l'AI Act sont repoussées à décembre 2027 et août 2028 par l'accord Digital Omnibus (publication au Journal officiel non vérifiée). AWS a remplacé l'examen SAP-C02 par **SAP-C03** le 17 novembre 2026 en invoquant cet élargissement.

## Application : l'architecte du produit « plateforme de voyage agent-ready »

Le [cas voyage](../cas-usage-voyage/index.md) se lit bien comme un produit : une plateforme de voyage qui s'ouvre aux assistants IA externes, avec des écritures irréversibles et des données personnelles. Le produit a son ART, son Product Manager et son architecte.

### Le périmètre

| Dans le périmètre de l'architecte du produit | Hors de son périmètre |
| --- | --- |
| La cible du produit : API gateway, agent interface (MCP server), orchestrator, services métier, systems of record, paiement, identity provider, observabilité | La décision d'ouvrir ce canal de distribution : portefeuille et direction |
| Les responsabilités entre systèmes : l'agent propose, le system of record décide | L'organisation interne du MCP server : architectes logiciel |
| Les NFR : latence, quotas, coût par recherche, traçabilité | Le dimensionnement du cluster : équipe plateforme |
| Les enablers et leur place dans la roadmap | L'ordre des features : Product Manager |

### Un PI

| Moment | Ce que fait l'architecte |
| --- | --- |
| Pré-PI | Cadre trois enablers avec le PM : orchestration durable (architecture), environnement de test des approvals (infrastructure), journal d'audit des actions d'agent (compliance). Négocie leur part de capacité face à la feature « réservation par assistant » |
| PI Planning, jour 1 | Présente la cible C4, la séquence lecture d'abord puis écritures, les NFR du PI (latence de recherche, coût par recherche) |
| Revue des plans | Signale que la réservation dépend de l'orchestration durable ; le risque est porté au tableau du train |
| Itérations | Revue de conception du MCP server ; ADR-004 maintenu « Proposé » tant que les mesures du PoC manquent |
| System Demo | Montre une réservation interrompue puis reprise sans doublon |
| Inspect & Adapt | Constate un coût par recherche au-dessus de la cible : un enabler de cache entre dans le PI suivant |

### Les livrables

| Livrable | Dans le blog |
| --- | --- |
| Vision et cible | [Architecture C4 du cas voyage](../cas-usage-voyage/architecture.md) |
| ADR des choix structurants | [ADR-001 à ADR-004 du portfolio](../portfolio/index.md) |
| NFR | [Exigences du cas voyage](../cas-usage-voyage/exigences.md) |
| Enabler de compliance | [Threat model du cas voyage](../portfolio/threat-model-voyage.md) |
| Enabler d'exploration | [PoC du MCP server](../portfolio/poc-travel-mcp-server.md) |
| Suivi du run | Coût par recherche, taux d'approvals refusés, versions du SDK MCP à surveiller |

### Qui il consulte

| Interlocuteur | Sujet | Ce qu'il en attend |
| --- | --- | --- |
| Product Manager | Roadmap, seuil d'approval acceptable, capacité | Arbitrages entre features et enablers |
| Architecte d'entreprise | Principes, standards d'intégration | Garde-fous, avis sur toute dérogation |
| Sécurité, DPO | Délégation d'identité, prompt injection, données du voyageur | Validation du threat model, contraintes légales |
| Architectes logiciel | MCP server, orchestrator | Conception détaillée, faisabilité des contrats |
| Plateforme, run | Cluster, gateway, observabilité, astreinte | Coût d'exploitation, conditions de mise en production |

## Pièges

| Piège | Pourquoi c'est un problème | À la place |
| --- | --- | --- |
| Arriver au PI Planning sans enablers cadrés | Ils passent après les features, ou sont refusés faute d'estimation | Cadrer et estimer en pré-PI avec le PM |
| Justifier un enabler par la technique seule | Le PM ne peut pas le comparer à une feature | Dire ce qu'il débloque ou quel risque il réduit |
| Confondre System Architect et Solution Architect | Postes et attentes mal comparés | Demander : ART ou Solution Train ? |
| Croire que SAFe couvre le run | FinOps, obsolescence et résilience restent orphelins | Un tableau de suivi du run, revu chaque PI |
| Décrire une cible sans trajectoire | La cible est juste, le chemin impossible | Étapes datées, déclinées en enablers |
| Descendre dans la conception de chaque composant | Il prend la place des équipes | Fixer les contrats entre systèmes, laisser l'intérieur |
| Faire de l'ARB un guichet unique | Goulot, contournement | ARB pour l'irréversible, ADR pour le reste |
| Laisser des ADR obsolètes | Ils trompent les équipes et les agents de code | Marquer les ADR remplacés |
| Citer SAFe de mémoire | Les rôles et le nom du PI ont changé en 6.0 | Citer la version et le niveau |

## Questions d'entretien

1. **Quelle différence entre un architecte d'entreprise, un architecte de produit et un architecte logiciel ?** Le périmètre (portefeuille, produit, composant), puis le rayon d'impact des décisions.
2. **Que présentez-vous le jour 1 du PI Planning ?** Architecture actuelle et cible, enablers du PI, NFR, pratiques de développement, et ce que chaque enabler débloque.
3. **Comment obtenez-vous de la capacité pour un enabler face à une feature ?** Le relier aux features ou au risque, l'estimer, le soumettre au WSJF, et accepter l'arbitrage du PM.
4. **Comment savez-vous que le runway s'épuise ?** Features bloquées par la technique, estimations qui gonflent, contournements dans le code.
5. **Que suivez-vous en production ?** Coût du run, incidents et reprise, fins de support, performance : et quel enabler chaque indicateur a produit.
6. **Comment avez-vous construit une trajectoire de modernisation ?** État existant, cible, étapes datées, coexistence, et comment elles sont entrées dans les PI.
7. **System Architect ou Solution Architect ?** ART contre Solution Train ; l'architecte d'un produit est un System Architect.
8. **SAFe vous convainc-t-il ?** Un avis nuancé : utile pour aligner les équipes et donner une place aux enablers, muet sur le run, souvent appliqué en partie.
9. **ARB ou advice process ?** Un dosage : comité pour l'irréversible et le régulé, ADR et conseil pour le reste.

## Voir aussi

- [Architecte d'entreprise](architecte-entreprise.md) : le rôle voisin, à l'échelle du portefeuille.
- [Architecte logiciel](architecte-logiciel.md) : le rôle voisin, à l'échelle d'un système.
- [Glossaire](../glossaire.md) : PI, ART, enabler, architectural runway.
- [TOGAF](togaf.md) : le cadre d'architecture d'entreprise et le comité d'architecture.
- [ADR](adr.md), [C4](c4.md) et [arc42](arc42.md) : décisions, vues et gabarit.
- [Portfolio](../portfolio/index.md) : quatre ADR, un threat model et un PoC sur le cas voyage.
- [Gouvernance, audit et multi-tenancy des agents](../securite-identite/gouvernance-audit-multitenancy.md) : la gouvernance appliquée aux agents.

## Sources

Les sources ont été consultées en décembre 2026. Les sites de Scaled Agile, de l'Open Group, de SFIA, du Cigref, du gouvernement britannique et martinfowler.com n'étaient pas accessibles directement : leur contenu a été lu par extraits et résumés de moteur de recherche. Les citations anglaises sont à revérifier dans la page d'origine.

**SAFe : rôles, architecture, événements**

- Scaled Agile, *What's new in SAFe 6.0*, 2023 : <https://scaledagileframework.com/whats-new-in-safe-6-0>
- Scaled Agile, *Say hello to SAFe 6.0*, 2023 (résumé seulement) : <https://scaledagileframework.com/blog/say-hello-to-safe-6-0/>
- Scaled Agile, *System Architect*, s.d. (résumé seulement) : <https://scaledagileframework.com/system-architect>
- Scaled Agile, *Solution Architect*, s.d. : <https://www.scaledagileframework.com/solution-architect>
- Scaled Agile, *Enterprise Architect*, s.d. : <https://scaledagileframework.com/enterprise-architect>
- Scaled Agile, *PI Planning*, s.d. : <https://scaledagileframework.com/pi-planning>
- Scaled Agile, *ART and Solution Train Backlogs*, s.d. : <https://scaledagileframework.com/ART-and-solution-train-backlogs>
- Scaled Agile, *Enablers*, s.d. : <https://scaledagileframework.com/enablers>
- Scaled Agile, *Architectural Runway*, s.d. : <https://www.scaledagileframework.com/architectural-runway>
- Scaled Agile, *Agile Architecture*, s.d. : <https://www.scaledagileframework.com/agile-architecture/>
- Scaled Agile, *Nonfunctional Requirements*, s.d. : <https://scaledagileframework.com/nonfunctional-requirements>
- Scaled Agile, *Glossary* (capacity allocation), s.d. : <https://scaledagileframework.com/glossary>
- Scaled Agile, *Continuous Delivery Pipeline*, s.d. : <https://scaledagileframework.com/continuous-delivery-pipeline>
- Scaled Agile, *Release on Demand*, s.d. : <https://scaledagileframework.com/release-on-demand/>
- Scaled Agile, *System Demo*, s.d. : <https://scaledagileframework.com/system-demo/>
- Scaled Agile, *Inspect and Adapt*, s.d. : <https://scaledagileframework.com/inspect-and-adapt>
- *SAFe Coaches Handbook*, Packt, 2021, chapitre « Day-to-Day – System Architect » : <https://packtpub.com/en-in/product/safe-coaches-handbook-9781839210457/chapter/chapter-7-release-trains-day-to-day-9/section/day-to-day-system-architect-ch09lvl1sec53>
- Seibert Group, *System Architect Using Scaled Agile Framework (SAFe)*, s.d. (résumé seulement) : <https://seibert.group/blog/en/system-architect-using-scaled-agile-framework-safe/>
- Scaled Agile, *New Release: AI-Native SAFe is the Operating Model for the AI-Native Organization*, 2026 : <https://framework.scaledagile.com/blog/ai-native-safe-is-the-operating-model-for-the-ai-native-organization>
- vmblog.com, *Scaled Agile releases AI-Native SAFe*, 23 juin 2026 (résumé seulement) : <https://vmblog.com/news/scaled-agile-releases-ai-native-safe-a-new-version-of-the-worlds-most-trusted-framework-to-provide-governance-for-the-ai-era/>
- Scaled Agile, *AI-Native SAFe Session 3: AI-Native Teams, Roles, and ARTs*, 2026 : <https://framework.scaledagile.com/blog/ai-native-safe-session-3-ai-native-teams-roles-and-arts>

**Ce que SAFe ne couvre pas**

- The Feld Group Institute et Scaled Agile, *TFGI and SAI White Paper*, 2020 : <https://v45.scaledagileframework.com/wp-content/uploads/delightful-downloads/2020/02/TFGI-and-SAI-White-Paper-FINAL.pdf>
- Software Improvement Group, billet sur SAFe et la qualité du code, s.d. : <https://softwareimprovementgroup.com/blog/safe-agile-framework/>

**Adoption et critiques**

- Scrum.org, *18th State of Agile Report*, 2025 : <https://www.scrum.org/resources/blog/18th-state-agile-report>
- Scrum.org, *How State of Agile has evolved over 17 reports* (chiffre 2024, à vérifier) : <https://www.scrum.org/resources/blog/how-state-agile-has-evolved-over-17-reports>
- Agility PR, *2022 State of Agile* : <https://www.agilitypr.com/pr-news/public-relations/2022-state-of-agile-adoption-spreads-to-marketing-but-lack-of-leadership-is-limiting-its-success/>
- Business Wire, communiqué du 18e State of Agile, 28 octobre 2025 : <https://www.businesswire.com/news/home/20251028047166/en>
- Scaled Agile, *Why SAFe* : <https://scaledagile.com/what-is-safe/why-safe>
- Le Monde Informatique, *SAFe poursuit son déploiement au sein des entreprises françaises*, 2020 : <https://www.lemondeinformatique.fr/actualites/lire-safe-poursuit-son-deploiement-au-sein-des-entreprises-francaises-78840.html>
- Le Monde Informatique, *Framework SAFe : deux banques françaises témoignent*, 2021 : <https://www.lemondeinformatique.fr/actualites/lire-framework-safe-deux-banques-francaises-temoignent-83184.html>
- Société Générale Securities Services, article sur SAFe, 2023 : <https://securities-services.societegenerale.com/en/insights/views/news/safe-agile-framework-enabling-group-societe-generalees-teams-aligned-common-approach>
- Thoughtworks Technology Radar, *SAFe* : <https://www.thoughtworks.com/radar/techniques/safe>
- SVPG, *Agile and the product model* : <https://www.svpg.com/agile-the-product-model>

**Offres d'emploi citées**

- Free-Work, *Architecte solutions SI bancaire* (résumé seulement) : <https://www.free-work.com/fr/tech-it/job-mission/architecte-solutions/architecte-solutions-si-bancaire>
- Moovijob, *System architect*, Hays Luxembourg (résumé seulement) : <https://www.moovijob.com/offres-emploi/hays-luxembourg/system-architect-mf-76624>

**Cadres et référentiels**

- The Open Group, *Architecture Roles and Skills*, TOGAF Series Guide G249, septembre 2024 (par extraits) : <https://pubs.opengroup.org/togaf-standard/architecture-roles-and-skills/>
- The Open Group, *Architecture Skills Framework*, G198, vers 2019 (par extraits) : <https://pubs.opengroup.org/togaf-standard/architecture-skills-framework/>
- The Open Group, TOGAF 9.2, chapitre 46 : <https://pubs.opengroup.org/architecture/togaf92-doc/m/chap46.html>
- The Open Group, *Open Certified Architect (Open CA)* : <https://www.opengroup.org/certifications/certified-architect-open-ca>
- SFIA Foundation, SFIA 9, compétence ARCH, 30 octobre 2024 (par extraits) : <https://sfia-online.org/en/skillcode/9/ARCH>
- UK Government, *Solution architect*, Government Digital and Data Profession Capability Framework (par extraits) : <https://understand-digital-data-roles-skills.service.gov.uk/role/solution-architect/>
- UK Government, *Redesigning the DDaT Capability Framework*, septembre 2023 : <https://digitalpeople.blog.gov.uk/2023/09/18/redesigning-the-ddat-capability-framework/>
- IASA Global, CITA : <https://www.iasaglobal.org/iasa-associate/>
- Cigref, *Nomenclature des profils métiers du SI*, octobre 2025 (non lue en entier) : <https://www.cigref.fr/wp/wp-content/uploads/2025/10/Cigref_Nomenclature_des_profils_metiers_SI-octobre-2025.pdf>

**Pratique du rôle et évolution**

- AWS Training and Certification, *Engaging a Solutions Architect* : <https://aws.amazon.com/blogs/training-and-certification/engaging-a-solutions-architect>
- AWS Training and Certification, nouveautés de septembre 2026 (SAP-C03) : <https://aws.amazon.com/blogs/training-and-certification/september-2026-new-offerings/>
- Thoughtworks Technology Radar, *Lightweight Architecture Decision Records* : <https://www.thoughtworks.com/en-us/radar/techniques/lightweight-architecture-decision-records>
- InfoQ, *Software architecture advice process*, janvier 2022 : <https://www.infoq.com/news/2022/01/software-architecture-advice/>
- Andrew Harmel-Law, *Facilitating Software Architecture*, O'Reilly, décembre 2024 : <https://www.oreilly.com/library/view/facilitating-software-architecture/9781098151850/>
- Gregor Hohpe, *The Software Architect Elevator*, O'Reilly, 2020, et « Keeping architecture out of the ivory tower » : <https://www.linkedin.com/pulse/keeping-architecture-out-ivory-tower-gregor-hohpe>
- Martin Fowler, « Who Needs an Architect? », IEEE Software, 2003 (lu via résumés) : <https://martinfowler.com/ieeeSoftware/whoNeedsArchitect.pdf>
- Agile Modeling, *Architecture Owner* : <https://agilemodeling.com/essays/architectureOwner.htm>
- Martin Fowler, *Team Topologies* : <https://martinfowler.com/bliki/TeamTopologies.html>
- Gartner, Quick Answer sur le product architect, vers 2021 (résumé public, note payante) : <https://www.gartner.com/en/documents/4011170>
- Neal Ford et al., *Building Evolutionary Architectures*, 2e éd., O'Reilly, 2022 : <https://www.thoughtworks.com/en-us/insights/books/building-evolutionaryarchitectures-second-edition>
- InfoQ, *Software Architecture and Design Trends Report 2025* : <https://www.infoq.com/articles/architecture-trends-2025/>
- Gartner, communiqué sur la gouvernance des agents d'IA, 26 mai 2026 : <https://www.gartner.com/en/newsroom/press-releases/2026-05-26-gartner-says-applying-uniform-governance-across-ai-agents-will-lead-to-enterprise-ai-agent-failure>
- Gibson Dunn, accord Digital Omnibus sur l'AI Act : <https://www.gibsondunn.com/eu-ai-act-omnibus-agreement>
