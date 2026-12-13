---
title: "L'architecte solution en grande entreprise"
sidebar_label: Architecte solution
sidebar_position: 11
description: "Le rôle d'architecte solution en grande entreprise : l'architecte d'un produit, en binôme avec le Product Manager, dans une organisation SAFe. Son workflow de la roadmap au run, le cycle d'un PI, les décisions d'architecture, la variante projet et ARB."
---

# L'architecte solution en grande entreprise : l'architecte d'un produit, en SAFe

Les offres des grandes DSI organisées en produits décrivent de plus en plus le même poste : l'architecte **définit, documente et pilote l'architecture cible d'un produit**, aide le Product Manager à bâtir la roadmap, cadre les chantiers d'architecture, participe aux instances SAFe et suit le produit en production.

:::tip En bref
- L'architecte solution est **rattaché à un produit**, pas à un projet. Il porte la cible et la trajectoire dans la durée.
- Il forme un **binôme avec le Product Manager** : le PM porte la valeur, l'architecte porte les **enablers**, le **runway** et les NFR.
- En SAFe, ce poste correspond au **System Architect** d'un ART, pas au Solution Architect.
- Il suit le run (**FinOps, résilience, obsolescence, trajectoire**) : une pratique de terrain que SAFe ne prescrit pas.
- Le modèle **projet + ARB** reste une variante, fréquente dans les secteurs régulés.
:::

:::note Niveau de preuve
Sources consultées en décembre 2026, surtout par extraits. Les définitions sont paraphrasées. Un fait rapporté sans extrait de la source est marqué **(à vérifier)**.
:::

## Le rôle en une phrase

L'architecte solution d'un produit **définit la cible de ce produit, découpe le chemin en enablers planifiables, et en répond du delivery jusqu'au run**.

## Sa place

[![Où se situe l'architecte de produit : le portefeuille (LPM, architecture d'entreprise) transmet garde-fous et priorités au produit, un ART où le Product Manager et l'architecte du produit (System Architect en SAFe) échangent features et enablers ; l'architecte transmet vision, runway, NFR et revues aux équipes de dev, de test et de plateforme, reçoit du run les coûts, incidents et signaux d'obsolescence, et remonte risques et dépendances au RTE et aux Business Owners ; à droite, l'ARB ou design authority comme variante du mode projet, et le Solution Architect de SAFe qui coordonne plusieurs ARTs](/img/schemas/role-architecte-solution.drawio.svg)](pathname:///img/schemas/role-architecte-solution.drawio.svg)

*Le binôme Product Manager et architecte, entre le portefeuille et les équipes.*

| Rôle | Périmètre | Question |
| --- | --- | --- |
| [Architecte d'entreprise](architecte-entreprise.md) | Le portefeuille | Quel SI pour quelle stratégie ? |
| **Architecte du produit** | Un produit, plusieurs équipes | Quelle cible, et par quels enablers y aller ? |
| Product Manager | La valeur du produit | Quoi livrer, dans quel ordre ? |
| RTE | Le train | Le train livre-t-il au rythme prévu ? |
| [Architecte logiciel](architecte-logiciel.md), tech lead | Un système ou un composant | Comment organiser ce système ? |

La frontière avec l'architecte logiciel tient au **rayon d'impact** : une décision qui engage plusieurs systèmes ou coûte cher à défaire remonte à l'architecte du produit.

Le vocabulaire SAFe en trois lignes **(à vérifier pour la liste complète)** :

- **Enterprise Architect** : le portefeuille, « the portfolio's technology vision, strategy, and roadmap ».
- **Solution Architect** : un Solution Train de plusieurs ARTs, « a shared technical and architectural vision for a Solution Train ».
- **System Architect** : un ART, donc un produit. C'est l'architecte solution des offres d'emploi.

## Le workflow de l'architecte

### De la roadmap au run

[![Workflow en neuf étapes : 1 besoin métier, 2 cadrage avec le Product Manager, 3 enabler cadré (estimé, WSJF, part de capacité), 4 PI Planning, 5 itérations avec revues de conception et ADR, 6 System Demo, 7 mise en production, 8 suivi du run (FinOps, résilience, obsolescence), 9 nouvel enabler issu de la trajectoire du patrimoine, qui repart au cadrage avec le PM ; les étapes 8 et 9 sont encadrées comme hors SAFe](/img/schemas/role-architecte-solution-roadmap.drawio.svg)](pathname:///img/schemas/role-architecte-solution-roadmap.drawio.svg)

*Un besoin devient un enabler, traverse le PI, part en production ; le suivi du run fait naître l'enabler suivant.*

1. **Besoin métier.** Un objectif ou un irritant entre dans la roadmap annuelle du PM.
2. **Cadrage avec le PM.** L'architecte dit ce que le besoin exige du système et propose des options chiffrées.
3. **Enabler cadré.** Une page : problème, ce qu'il débloque, critère d'acceptation, estimation. Il entre dans l'ART Backlog, priorisé par **WSJF**.
4. **PI Planning.** L'architecte présente la vision d'architecture et revoit les plans des équipes.
5. **Itérations.** Revues de conception, ADR, arbitrages.
6. **System Demo.** L'architecte montre ce que les enablers ont rendu possible.
7. **Mise en production.** Les équipes livrent ; la télémétrie de Release on Demand vise à « preserve the stability and ongoing value of solutions long after release ».
8. **Suivi du run.** Coût, incidents, fins de support, écart à la cible.
9. **Nouvel enabler.** Ce que le suivi révèle repart au cadrage avec le PM.

Le PM et l'architecte négocient la part de capacité : Product Management et les System Architects « negotiate capacity allocations that balance the concentration of business and enabler features ». SAFe ne recommande **aucun pourcentage**.

### Le cycle d'un PI

Le PI (Planning Interval, appelé Program Increment avant SAFe 6.0) dure 8 à 12 semaines (voir le [glossaire](../glossaire.md)).

[![Un PI vu par l'architecte du produit : six étapes numérotées, 1 pré-PI (enablers cadrés, runway, NFR, capacité avec le PM), 2 PI Planning jour 1 (vision d'architecture, enablers, NFR du PI), 3 revue des plans (dépendances, risques), 4 itérations (ART Sync, revues de conception, arbitrages), 5 System Demo (fondations techniques montrées), 6 Inspect & Adapt (bilan, prochains enablers), puis retour au PI suivant ; en dessous, un cadre « en continu, hors SAFe » contient le suivi de la trajectoire du patrimoine, du FinOps, de la résilience et de l'obsolescence](/img/schemas/role-architecte-solution-pi.drawio.svg)](pathname:///img/schemas/role-architecte-solution-pi.drawio.svg)

*Les événements du PI rythment le travail visible ; le suivi continu alimente le PI suivant.*

1. **Pré-PI.** Cadrer les enablers, vérifier le runway, négocier la capacité avec le PM.
2. **Jour 1.** Présenter « Architecture vision and development practices » : cible, enablers, NFR du PI.
3. **Revue des plans.** Signaler dépendances et risques, selon un manuel tiers.
4. **Itérations.** ART Sync, revues de conception, ADR.
5. **System Demo.** Compléter le PM sur les fondations techniques.
6. **Inspect & Adapt.** Faire le bilan du runway et préparer les enablers suivants. Ce rôle n'est pas décrit dans les sources trouvées.

SAFe distingue quatre types d'enablers : **exploration, architecture, infrastructure, compliance**. Le **runway** est l'avance d'architecture qui permet de livrer les prochaines features sans refonte.

:::info Hors du framework
Un livre blanc hébergé par Scaled Agile reconnaît que SAFe « identifies the need for, but does not prescribe an enterprise technology strategy ». Le suivi du FinOps, de la résilience, de l'obsolescence et de la trajectoire est de la **pratique de terrain**, demandée par les offres.
:::

### Une décision d'architecture

[![Workflow d'une décision : 1 une équipe pose une question qui dépasse un composant, 2 l'architecte construit des options chiffrées (coût, risque, réversibilité), 3 il les consigne dans un ADR proposé, 4 la revue passe par l'advice process si la décision est réversible ou par l'ARB si elle est irréversible ou demande une dérogation, 5 mise en œuvre avec l'ADR accepté, 6 une fitness function contrôle automatiquement la décision dans le pipeline et signale une dérive qui rouvre une question](/img/schemas/role-architecte-solution-decision.drawio.svg)](pathname:///img/schemas/role-architecte-solution-decision.drawio.svg)

*Le rayon d'impact choisit la revue ; une fitness function garde la décision vivante.*

1. **Question.** Une équipe bute sur un choix qui engage plusieurs systèmes.
2. **Options chiffrées.** Coût, risque, réversibilité : pas un verdict.
3. **ADR proposé.** Contexte, options, recommandation, versionné dans le dépôt.
4. **Revue.** Advice process pour le réversible ; ARB pour l'irréversible ou la dérogation.
5. **Mise en œuvre.** L'ADR passe à « Accepté ».
6. **Fitness function.** Un contrôle automatique détecte la dérive et rouvre la question.

Dans l'**advice process** d'Andrew Harmel-Law, n'importe qui décide après avoir consulté les personnes concernées ; l'architecte facilite. En **mode projet**, l'architecte conçoit une solution avec un début et une fin, et défend son dossier (HLD) devant l'ARB. Les deux modèles coexistent souvent : l'ARB pour ce qui engage le portefeuille, l'ADR pour le reste.

| | ARB formel | Advice process |
| --- | --- | --- |
| Qui décide | Le comité | Celui qui porte la décision |
| Rôle de l'architecte | Présenter, défendre, appliquer | Faciliter, conseiller, tenir le journal |
| Terrain naturel | Secteurs régulés, décisions irréversibles | Organisations produit, décisions réversibles |

## SAFe en pratique

SAFe est le **cadre d'agilité à l'échelle le plus répandu en grande entreprise, souvent adapté, rarement appliqué en entier**. Le State of Agile 2025 le place en tête à 44 %, « down from 53% at its peak ». Le Technology Radar de Thoughtworks le classe en **Hold**. Il faut lire **le SAFe de l'entreprise** : les noms des événements sont repris, leur contenu varie.

## Livrables

| Livrable | Contenu | Rythme |
| --- | --- | --- |
| Vision et cible | Vues [C4](c4.md), écart avec l'existant | Chaque PI |
| Enablers cadrés | Problème, ce qu'ils débloquent, estimation | Avant chaque PI Planning |
| NFR | Exigences chiffrées, testées si possible | Continu |
| Registre de décisions | [ADR](adr.md) des choix structurants | À chaque décision |
| Trajectoire du patrimoine | Étapes datées vers la cible | Annuelle |
| Tableau de suivi du run | Coûts, résilience, obsolescence, performance | Chaque pré-PI |

En variante projet s'ajoutent le dossier d'architecture (HLD) et le dossier de passage en ARB ; [arc42](arc42.md) en couvre l'essentiel.

## Pièges

| Piège | À la place |
| --- | --- |
| Arriver au PI Planning sans enablers cadrés | Cadrer et estimer en pré-PI avec le PM |
| Justifier un enabler par la technique seule | Dire ce qu'il débloque ou quel risque il réduit |
| Confondre System Architect et Solution Architect | Demander : un ART ou un Solution Train ? |
| Croire que SAFe couvre le run | Un tableau de suivi du run, revu chaque PI |
| Faire de l'ARB un guichet unique | ARB pour l'irréversible, ADR pour le reste ; marquer les ADR remplacés |

## Questions d'entretien

1. **Architecte d'entreprise, de produit ou logiciel ?** Le périmètre (portefeuille, produit, composant), puis le rayon d'impact.
2. **Que présentez-vous le jour 1 du PI Planning ?** Cible, enablers du PI, NFR, et ce que chaque enabler débloque.
3. **Comment obtenez-vous de la capacité pour un enabler ?** Le relier aux features ou au risque, l'estimer, le soumettre au WSJF.
4. **Que suivez-vous en production ?** Coût, incidents, fins de support, performance, et l'enabler que chaque indicateur a produit.
5. **ARB ou advice process ?** Le comité pour l'irréversible et le régulé, l'ADR et le conseil pour le reste.

## Application au cas voyage

Le [cas voyage](../cas-usage-voyage/index.md) se lit comme un produit : une plateforme qui s'ouvre aux assistants IA, avec des écritures irréversibles.

| Étape | Ce que fait l'architecte |
| --- | --- |
| Pré-PI | Cadre trois enablers : orchestration durable, test des approvals, journal d'audit des actions d'agent |
| PI Planning | Présente la [cible C4](../cas-usage-voyage/architecture.md) et les [NFR](../cas-usage-voyage/exigences.md) : latence, coût par recherche |
| Itérations | Garde l'ADR-004 du [portfolio](../portfolio/index.md) « Proposé » tant que le [PoC](../portfolio/poc-travel-mcp-server.md) manque de mesures |
| System Demo | Montre une réservation interrompue puis reprise sans doublon |
| Suivi du run | Coût par recherche trop haut : un enabler de cache entre au PI suivant |

## Voir aussi

- [Architecte d'entreprise](architecte-entreprise.md) et [architecte logiciel](architecte-logiciel.md) : les rôles voisins.
- [Glossaire](../glossaire.md) : PI, ART, enabler, architectural runway.
- [ADR](adr.md), [C4](c4.md), [arc42](arc42.md) et [TOGAF](togaf.md).
- [Threat model du cas voyage](../portfolio/threat-model-voyage.md) : un enabler de compliance.

## Sources

Consultées en décembre 2026, souvent par extraits de moteur de recherche. Les citations anglaises sont à revérifier dans la page d'origine.

- Scaled Agile, *What's new in SAFe 6.0*, 2023 : <https://scaledagileframework.com/whats-new-in-safe-6-0>
- Scaled Agile, *System Architect*, *Solution Architect*, *Enterprise Architect*, s.d. : <https://scaledagileframework.com/system-architect>, <https://www.scaledagileframework.com/solution-architect>, <https://scaledagileframework.com/enterprise-architect>
- Scaled Agile, *PI Planning*, s.d. : <https://scaledagileframework.com/pi-planning>
- Scaled Agile, *ART and Solution Train Backlogs*, s.d. : <https://scaledagileframework.com/ART-and-solution-train-backlogs>
- Scaled Agile, *Enablers* et *Architectural Runway*, s.d. : <https://scaledagileframework.com/enablers>, <https://www.scaledagileframework.com/architectural-runway>
- Scaled Agile, *Glossary* (capacity allocation), s.d. : <https://scaledagileframework.com/glossary>
- Scaled Agile, *Release on Demand*, *System Demo*, *Inspect and Adapt*, s.d. : <https://scaledagileframework.com/release-on-demand/>, <https://scaledagileframework.com/system-demo/>, <https://scaledagileframework.com/inspect-and-adapt>
- *SAFe Coaches Handbook*, Packt, 2021, « Day-to-Day – System Architect » : <https://packtpub.com/en-in/product/safe-coaches-handbook-9781839210457/chapter/chapter-7-release-trains-day-to-day-9/section/day-to-day-system-architect-ch09lvl1sec53>
- The Feld Group Institute et Scaled Agile, *TFGI and SAI White Paper*, 2020 : <https://v45.scaledagileframework.com/wp-content/uploads/delightful-downloads/2020/02/TFGI-and-SAI-White-Paper-FINAL.pdf>
- Scrum.org, *18th State of Agile Report*, 2025 : <https://www.scrum.org/resources/blog/18th-state-agile-report>
- Thoughtworks Technology Radar, *SAFe* : <https://www.thoughtworks.com/radar/techniques/safe>
- Thoughtworks Technology Radar, *Lightweight Architecture Decision Records* : <https://www.thoughtworks.com/en-us/radar/techniques/lightweight-architecture-decision-records>
- Andrew Harmel-Law, *Facilitating Software Architecture*, O'Reilly, 2024 : <https://www.oreilly.com/library/view/facilitating-software-architecture/9781098151850/>
- Neal Ford et al., *Building Evolutionary Architectures*, 2e éd., O'Reilly, 2022 : <https://www.thoughtworks.com/en-us/insights/books/building-evolutionaryarchitectures-second-edition>
