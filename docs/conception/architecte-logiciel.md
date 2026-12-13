---
title: "L'architecte logiciel en entreprise"
sidebar_label: Architecte logiciel
sidebar_position: 12
description: "Le rôle d'architecte logiciel dans un ART SAFe : sa place (System Architect ou architecte d'équipe), sa frontière avec l'architecte solution du produit, son workflow en diagrammes (enablers, NFR exécutables, dette technique) et ses livrables."
---

# L'architecte logiciel en entreprise : sa place dans un ART et son workflow

L'architecte logiciel est le rôle d'architecture le plus proche du code. En grande entreprise, il travaille souvent dans un **Agile Release Train** (ART) de SAFe, rattaché à un produit.

:::tip En bref
- SAFe est **le cadre d'agilité à l'échelle le plus répandu en grande entreprise, souvent adapté, rarement appliqué en entier**.
- L'architecte logiciel répond de **la structure interne d'un système**, jusqu'au guidage du code.
- Dans un ART, il est **System Architect** (seul ou en équipe) ou **architecte d'une équipe agile**. L'[architecte solution](architecte-solution.md) porte le produit.
- Son travail se planifie : **enablers**, **architectural runway**, **NFR**, capacity allocation.
- Ses livrables vivent dans le code : [ADR](adr.md), scénarios de qualité, **fitness functions** dans le pipeline.
:::

:::note Niveau de preuve
Les sources ont été consultées les 12 et 13 décembre 2026, par extraits de moteur de recherche seulement. Les faits connus par un simple résumé sont marqués **(à vérifier)**.
:::

## Le rôle en une phrase

L'architecte logiciel conçoit **comment un système est organisé de l'intérieur** pour tenir ses attributs de qualité. PI après PI, il veille à ce que le code reste fidèle à cette conception.

Pour Martin Fowler, qui reprend Ralph Johnson, l'architecture est la **compréhension partagée** du design par les développeurs experts. Le rôle se joue donc avec l'équipe, pas au-dessus d'elle.

## Sa place dans un ART

SAFe nomme un **System Architect** au niveau de l'ART. Le rôle peut être tenu par une personne ou par une petite équipe **(à vérifier : formulation de SAFe 4.x et 5)**. En pratique, l'architecte logiciel se trouve dans l'une de trois situations.

| Situation | Ce qu'il fait |
| --- | --- |
| **System Architect seul** | Porte la vision d'architecture de l'ART, négocie la capacité avec Product Management |
| **Membre d'une équipe System Architect** | Porte un ou deux systèmes et leurs enablers |
| **Architecte ou tech lead d'une équipe agile** | Conçoit le système de l'équipe, découpe les enablers, tient ADR et fitness functions |

La frontière avec ses voisins tient en un tableau.

| | Architecte solution du produit | **Architecte logiciel** | Tech lead |
| --- | --- | --- | --- |
| Objet | Le produit et ses échanges avec les autres produits | Un système du produit, de l'intérieur | Le code d'une équipe |
| Binôme | Product Manager | Product Owner et équipe | L'équipe |
| Backlog | Features et enablers de l'ART | Enabler stories | Stories |
| Niveau C4 | Contexte et containers | Containers et components | Components et code |
| NFR | Les fixe pour le produit | Les décline en scénarios et fitness functions | Les respecte dans le code |

Le critère de partage est **le rayon d'impact**. Une décision qui reste dans un système appartient à l'architecte logiciel. Une décision qui engage plusieurs équipes ou un autre produit remonte à l'architecte solution. Dans une petite équipe, architecte logiciel et tech lead sont souvent la même personne.

[![L'architecte logiciel dans un ART : en haut, le produit (Product Manager et architecte solution : vision et roadmap, ART Backlog priorisé, capacity allocation, NFR du produit, contrats entre systèmes) transmet features, enablers, NFR et contrats à l'architecte logiciel (System Architect ou architecte d'équipe, un système, C4 niveaux 2 et 3) ; l'architecte logiciel décide et consigne ses choix dans des ADR versionnés, outillés par des fitness functions (NFR exécutables en CI) qui contrôlent chaque build, aux côtés des revues de design, de code et de dette, le tout dans le Continuous Delivery Pipeline ; il guide, revoit et mentore les équipes agiles de l'ART, qui portent stories et enabler stories et construisent, testent et opèrent le système ; le système contient des containers (interface API ou MCP server, service, données) et des components (domaine, application, adaptateurs) ; à droite, les qualités (NFR) arbitrées par trade-offs, dont évaluabilité, coût par requête et non-déterminisme pour un système à base de LLM ; en bas, la cadence d'un PI : PI Planning (vision d'architecture, enablers), itérations (enabler stories, ateliers), ART Sync (obstacles, features, enablers), System Demo (fondations techniques), Inspect & Adapt (problèmes du PI, dette)](/img/schemas/role-architecte-logiciel.drawio.svg)](pathname:///img/schemas/role-architecte-logiciel.drawio.svg)

*Le périmètre : un système, ses qualités, ses garde-fous dans le pipeline, au rythme des PI.*

## Le workflow de l'architecte logiciel

Trois boucles occupent l'essentiel de son temps : faire passer un enabler jusqu'à la production, rendre une NFR exécutable, rendre la dette négociable.

### D'un enabler à la production

[![D'un enabler à la production, en huit étapes numérotées sur deux rangées : 1 enabler reçu de l'architecte solution du produit avec ses NFR ; partage vers 2 atelier de conception avec l'équipe agile, options et trade-offs ; découpe vers 3 découpage en enabler stories tenables dans une itération ; consigne vers 4 ADR si la décision est structurante ; guide vers 5 développement, l'équipe construit et l'architecte revoit ; outille vers 6 fitness function ajoutée au pipeline, la décision devient un contrôle ; prouve vers 7 System Demo, ce que l'enabler rend possible ; étend vers 8 runway disponible pour les prochaines features sans refonte. Note : à l'étape 4, une décision interne au système devient un ADR de système, une décision qui engage d'autres équipes remonte à l'architecte solution.](/img/schemas/role-architecte-logiciel-enabler.drawio.svg)](pathname:///img/schemas/role-architecte-logiciel-enabler.drawio.svg)

*Un enabler d'architecture n'est fini que lorsqu'un contrôle du pipeline protège ce qu'il a construit.*

1. **Enabler reçu.** L'architecte solution du produit l'inscrit à l'ART Backlog, avec ses NFR et ses contrats.
2. **Atelier de conception.** L'architecte facilite plutôt qu'il ne prescrit. SAFe 6.0 parle de « Specification and Design Workshops » ; [Event Storming](event-storming.md) et [Example Mapping](example-mapping-bdd.md) s'y prêtent.
3. **Découpage.** L'enabler feature devient des enabler stories qu'une équipe tient dans une itération. Le système reste en marche sur l'ancienne architecture pendant la transition.
4. **ADR.** Une décision structurante s'écrit dans le dépôt : contexte, options, décision, conséquences.
5. **Développement.** L'équipe construit ; l'architecte revoit le design et le code.
6. **Fitness function.** La décision devient un contrôle automatique dans le Continuous Delivery Pipeline.
7. **System Demo.** L'architecte montre ce que l'enabler rend possible, souvent aux côtés de Product Management.
8. **Runway.** Les prochaines features se livrent sans refonte. Un PI sans enabler d'architecture use le runway sans le renouveler.

### Une NFR qui devient exécutable

[![Une NFR qui devient exécutable, en sept étapes numérotées : 1 attribut de qualité (performance, sécurité, modifiabilité) ; précise vers 2 scénario (source, stimulus, réponse, mesure) ; chiffre vers 3 seuil, un chiffre vérifiable comme un p95, un couplage ou des CVE ; automatise vers 4 fitness function en CI, contrôle à chaque build ; détecte un écart vers 5 alerte ou blocage ; bloque vers 6 correction du code par l'équipe, qui relance la fitness function ; ou, en pointillé, 5 remet en cause le seuil vers 7 révision de la NFR avec l'architecte solution si la NFR est celle du produit, qui réécrit le scénario de l'étape 2. Note : « être maintenable » ne se teste pas, « complexité cyclomatique inférieure à cinq » se teste.](/img/schemas/role-architecte-logiciel-nfr.drawio.svg)](pathname:///img/schemas/role-architecte-logiciel-nfr.drawio.svg)

*Une NFR non chiffrée reste un vœu ; chiffrée et automatisée, elle devient un contrôle Built-in Quality.*

1. **Attribut de qualité.** SAFe définit les NFR comme des « system qualities that guide the design of the solution ».
2. **Scénario.** Bass, Clements et Kazman en font l'outil central : un stimulus, une réponse, une mesure.
3. **Seuil.** « Le système doit être disponible » ne se vérifie pas. « Sur la perte d'un nœud, les réservations en cours reprennent sans doublon » se vérifie.
4. **Fitness function.** Ford, Parsons et Kua la définissent comme une évaluation objective d'une caractéristique d'architecture : l'équivalent architectural d'un test unitaire.
5. **Alerte ou blocage.** Le build échoue, ou le tableau de bord signale l'écart.
6. **Correction.** Le plus souvent, le code a dérivé : l'équipe corrige et le contrôle repasse.
7. **Révision.** Parfois le seuil est irréaliste : la NFR se réécrit, avec l'architecte solution si elle engage le produit.

### La dette technique, du constat à la capacité

[![La dette technique, du constat à la capacité, en six étapes numérotées : 1 dette repérée (revues, incidents, PoC passé en production) ; consigne vers 2 dette chiffrée dans un registre avec un coût de portage estimé ; traduit vers 3 proposée comme enabler avec un bénéfice attendu (délai, incidents, coût) ; défend vers 4 arbitrée avec le PM par la capacity allocation, avant le PI Planning ; planifie vers 5 traitée en enabler stories pendant les itérations ; vérifie vers 6 mesurée, montrée en System Demo, coût de portage revu ; en pointillé, 6 met à jour le registre de l'étape 1. Note : SAFe ne fixe aucun pourcentage de capacité pour la dette.](/img/schemas/role-architecte-logiciel-dette.drawio.svg)](pathname:///img/schemas/role-architecte-logiciel-dette.drawio.svg)

*La dette se finance comme le reste : chiffrée, proposée en enabler, défendue avant le PI Planning.*

1. **Repérée.** En revue, en incident, en Inspect & Adapt. Source fréquente : le PoC passé en production sans décision.
2. **Chiffrée.** Un registre, avec un coût de portage estimé.
3. **Proposée.** Un enabler, avec un bénéfice attendu : délai de livraison, incidents, coût.
4. **Arbitrée.** La capacity allocation équilibre « new features, enablers, and technical debt ». Product Management et les System Architects la négocient, avant le PI Planning et pas pendant.
5. **Traitée.** En enabler stories, pendant les itérations.
6. **Mesurée.** Montrée en System Demo ; le registre est mis à jour.

SAFe **ne fixe pas de seuil chiffré** pour la dette. Software Improvement Group note que Built-in Quality « stops short of defining what to measure, how to measure it ».

## Livrables

| Livrable | Contenu | Rôle dans l'ART |
| --- | --- | --- |
| NFR en scénarios | Stimulus, réponse, mesure, seuil | La forme vérifiable des NFR |
| [ADR](adr.md) du système | Contexte, options, décision, conséquences ; dans le dépôt | Trace des ateliers et des enabler stories |
| Fitness functions | Contrôles automatiques d'une propriété d'architecture | Built-in Quality dans le pipeline |
| Runway | Enablers livrés, vues [C4](c4.md) 2 et 3 à jour, registre de dette | Support de la vision d'architecture au PI Planning |

## Ce que disent les références classiques

| Référence | Idée utile à l'architecte logiciel |
| --- | --- |
| Richards et Ford | Tout est un trade-off ; le pourquoi compte plus que le comment |
| Fowler | L'*Architectus Oryzus* fait monter l'équipe au lieu de décider seul **(à vérifier : texte non lu)** |
| Team Topologies | Loi de Conway ; toutes les équipes n'ont pas besoin d'un architecte dédié ; l'architecte agit souvent comme une équipe **enabling** |
| Will Larson, *Staff Engineer* | Archétypes **Tech Lead** et **Architect** : le titre n'existe pas partout, le rôle si |
| Faut-il coder ? | Oui, hors du chemin critique : enabler stories, PoC, fitness functions. Red Hat conseille de ne coder que les tâches critiques |

## Pièges

| Piège | À la place |
| --- | --- |
| Présenter au PI Planning une architecture que les équipes découvrent | Ateliers pendant le PI, vision construite avec elles |
| Ne planifier aucun enabler d'architecture | Une part de capacité négociée avant chaque PI |
| Écrire des NFR qui ne se vérifient pas | Scénarios chiffrés, puis fitness functions |
| Citer un pourcentage « SAFe » pour la dette | Partir des coûts de portage mesurés |
| Prendre du code sur le chemin critique | Enabler stories, outillage, fitness functions |

## Questions d'entretien

1. **Où se situe l'architecte logiciel dans un ART ?** System Architect, seul ou en équipe, ou architecte d'une équipe ; frontière avec l'architecte solution par le rayon d'impact.
2. **Que faites-vous au PI Planning ?** Préparer enablers et capacité en amont, présenter la vision d'architecture et les NFR, aider au découpage.
3. **Comment un NFR devient-il vérifiable ?** Un scénario chiffré, puis une fitness function dans le pipeline.
4. **Comment financez-vous la dette technique ?** Registre chiffré, enablers avec bénéfice attendu, capacity allocation négociée avec le Product Manager.
5. **Codez-vous encore ?** Oui, hors du chemin critique.

## Application : le MCP server voyage

Le [PoC du MCP server de réservation](../portfolio/poc-travel-mcp-server.md) devient, par hypothèse, le système d'une équipe Réservation dans un ART « plateforme de voyage ». L'architecte logiciel est l'architecte de cette équipe.

| Décision | Niveau |
| --- | --- |
| Approval hors MCP ([ADR-003](../portfolio/adr-003-approval-hors-modele.md)), workflow durable ([ADR-004](../portfolio/adr-004-orchestration-durable.md)) | Solution : plusieurs équipes engagées |
| MCP et REST sur un même noyau [hexagonal](architecture-hexagonale.md) ([ADR-002](../portfolio/adr-002-exposition-mcp-rest-a2a.md)) | Solution, avec l'architecte logiciel |
| Le protocole MCP reste un adaptateur ; la validation se fait dans le domaine | **Logiciel** : ADR de système |

Un enabler typique : remplacer l'idempotency store en mémoire par une base. Il se démontre par vingt rappels concurrents qui ne produisent qu'une réservation. La fitness function associée : domaine et application ne dépendent ni du framework ni du protocole MCP.

## Voir aussi

- [Architecte solution](architecte-solution.md) : l'architecte du produit, binôme du Product Manager.
- [Architecte d'entreprise](architecte-entreprise.md) : le rôle voisin, à l'échelle du portefeuille.
- [Glossaire](../glossaire.md) : ART, PI, enabler, architectural runway.
- [Le modèle C4](c4.md) et [ADR](adr.md) : les vues et les décisions du système.

## Sources

**SAFe**

- Scaled Agile, « What's new in SAFe 6.0 », 2023 : <https://scaledagileframework.com/whats-new-in-safe-6-0>
- Scaled Agile, « System Architect », s.d. : <https://scaledagileframework.com/system-architect>
- Scaled Agile, « Architectural Runway », s.d. : <https://www.scaledagileframework.com/architectural-runway>
- Scaled Agile, « Enablers », s.d. : <https://scaledagileframework.com/enablers>
- Scaled Agile, « Nonfunctional Requirements », s.d. : <https://scaledagileframework.com/nonfunctional-requirements>
- Scaled Agile, « Built-in Quality », s.d. : <https://scaledagileframework.com/built-in-quality>
- Scaled Agile, glossaire (capacity allocation) : <https://scaledagileframework.com/glossary>
- Scaled Agile, « System Demo », s.d. : <https://scaledagileframework.com/system-demo/>
- Software Improvement Group, sur SAFe et la qualité du code : <https://softwareimprovementgroup.com/blog/safe-agile-framework/>
- Scrum.org, « 18th State of Agile Report » : <https://www.scrum.org/resources/blog/18th-state-agile-report>
- Société Générale Securities Services, 2023 : <https://securities-services.societegenerale.com/en/insights/views/news/safe-agile-framework-enabling-group-societe-generalees-teams-aligned-common-approach>

**Références sur le rôle**

- Mark Richards, Neal Ford, *Fundamentals of Software Architecture*, 2e éd., O'Reilly, 2025 : <https://www.oreilly.com/library/view/fundamentals-of-software/9781098175504/>
- Len Bass, Paul Clements, Rick Kazman, *Software Architecture in Practice*, 4e éd., 2021 : <https://sei.cmu.edu/library/software-architecture-in-practice-fourth-edition/>
- Martin Fowler, « Who Needs an Architect? », *IEEE Software*, 2003 : <https://martinfowler.com/ieeeSoftware/whoNeedsArchitect.pdf>
- Neal Ford, Rebecca Parsons, Patrick Kua, *Building Evolutionary Architectures*, 2e éd., chapitre 2 : <https://oreilly.com/library/view/building-evolutionary-architectures/9781492097532/ch02.html>
- InfoQ, podcast avec Matthew Skelton : <https://www.infoq.com/podcasts/software-architecture-team-topologies>
- Will Larson, *Staff engineer archetypes* : <https://lethain.com/staff-engineer-archetypes/>
- Red Hat, du développeur à l'architecte : <https://www.redhat.com/en/blog/it-career-developer-architect-lessons>
