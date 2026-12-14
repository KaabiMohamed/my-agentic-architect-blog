---
title: "Target operating model"
sidebar_label: Target operating model
description: "Le target operating model (TOM) : décrire comment l'entreprise délivrera sa valeur demain, sur six dimensions, puis tracer la trajectoire. Définition, POLISM, les quatre operating models du MIT CISR, le workflow de conception et le TOM d'une DSI qui passe en mode produit."
---

# Target operating model : décrire comment l'entreprise fonctionnera demain

Le *target operating model* (TOM) est l'un des livrables les plus demandés dans les transformations, et l'un des plus mal compris. Il est souvent réduit à un nouvel organigramme. C'est en réalité la description de **la façon dont l'entreprise délivrera sa valeur** : par quels processus, avec quelles équipes, quelles données, quels fournisseurs et quel système de pilotage.

:::tip En bref
- L'**operating model** décrit *comment* l'entreprise délivre sa proposition de valeur. Le *business model* décrit *ce qui* crée la valeur. Le TOM est l'operating model **cible**.
- Un TOM couvre **six dimensions** (POLISM) : processus, organisation, sites, information, fournisseurs, système de pilotage. L'organigramme n'en est qu'une.
- Le MIT CISR distingue **quatre operating models** selon deux axes, standardisation et intégration des processus. Le choix du quadrant dicte l'architecture cible.
- Un TOM utile tient en peu de pages, il est **chiffré**, et il est suivi d'une **trajectoire en vagues** et d'indicateurs.
- Dans une DSI, le TOM le plus fréquent aujourd'hui décrit le passage **du mode projet au mode produit**, souvent avec SAFe.
:::

## Ce qu'est un operating model, et ce qu'il n'est pas

| Notion | Question | Exemple de livrable |
| --- | --- | --- |
| Stratégie | Où aller, contre qui, avec quel avantage ? | Ambition à 3 à 5 ans, strategic themes |
| Business model | Comment l'entreprise gagne-t-elle de l'argent ? | Business Model Canvas |
| **Operating model** | **Comment l'entreprise s'organise-t-elle pour délivrer cette valeur ?** | **Operating Model Canvas, TOM** |
| Architecture cible du SI | Quels systèmes et quelles données supportent l'operating model ? | Cartographie cible, [C4](c4.md), feuille de route |
| Organigramme | Qui rend compte à qui ? | Une des six dimensions du TOM |

Le *current operating model* (ou *as-is*) décrit l'existant. Le TOM décrit la cible, à un horizon daté. L'écart entre les deux est le contenu de la transformation.

## Les six dimensions : POLISM

L'*Operating Model Canvas* d'Andrew Campbell, Mikel Gutierrez et Mark Lancelott (Van Haren, 2017) structure un operating model autour de la chaîne de valeur et de six dimensions, résumées par l'acronyme **POLISM**.

| Dimension | Ce qu'elle décrit | Question type |
| --- | --- | --- |
| **P**rocessus | La chaîne de valeur et les processus qui la portent | Quels processus créent la valeur, de bout en bout ? |
| **O**rganisation | Équipes, rôles, responsabilités, compétences | Qui fait quoi, avec quelles décisions ? |
| **L**ocalisations | Sites, pays, présence physique ou distante | Où le travail se fait-il ? |
| **I**nformation | Systèmes, données, outils | Quelles données et quels systèmes sont nécessaires ? |
| **S**uppliers (fournisseurs) | Ce qui est fait en interne ou acheté | Qui fait quoi à l'extérieur, sous quel contrat ? |
| **M**anagement system | Gouvernance, budget, indicateurs, pilotage | Comment décide-t-on, finance-t-on et mesure-t-on ? |

La dimension la plus oubliée est la dernière. Une organisation en produits pilotée avec des budgets par projet retombe vite dans le mode projet.

## Quatre operating models : la matrice du MIT CISR

Dans *Enterprise Architecture as Strategy* (Harvard Business School Press, 2006), Jeanne Ross, Peter Weill et David Robertson (MIT CISR) proposent de choisir d'abord un operating model selon deux questions. Les unités de l'entreprise doivent-elles **partager leurs données** (intégration) ? Doivent-elles **travailler de la même façon** (standardisation) ?

[![Matrice à quatre cases. En abscisse, la standardisation des processus, basse ou haute ; en ordonnée, l'intégration des processus (données partagées), basse ou haute. Coordination : données partagées, processus libres, vue client unique et systèmes locaux, par exemple une banque de détail multi-produits. Unification : données partagées et processus standard, ERP ou plateforme unique, contrôle central, par exemple une compagnie aérienne. Diversification : unités autonomes, peu en commun, services partagés minimaux, par exemple un conglomérat. Réplication : processus standard et données locales, même modèle copié par unité, par exemple une franchise ou un réseau d'agences. Le quadrant dicte l'architecture cible.](/img/schemas/tom-ross-weill.drawio.svg)](pathname:///img/schemas/tom-ross-weill.drawio.svg)

*Schéma conceptuel : les quatre operating models de Ross, Weill et Robertson. Les exemples sont illustratifs.*

L'intérêt pour l'architecte : le quadrant tranche des débats qui, sinon, reviennent à chaque projet.

| Operating model | Conséquence pour l'architecture |
| --- | --- |
| Unification | Plateforme ou ERP unique, données maîtres centrales, peu de variantes locales |
| Coordination | Référentiels partagés (client, produit), API d'intégration, systèmes locaux tolérés |
| Réplication | Gabarits et solutions réutilisables, déployés unité par unité, données séparées |
| Diversification | Autonomie des unités, quelques services partagés (identité, paie), pas de cible commune imposée |

## Le workflow de conception d'un TOM

[![Workflow en huit étapes numérotées, sur deux rangées. En haut : 1, ambition stratégique, ce que l'entreprise veut mieux faire ; 2, diagnostic as-is : capacités, irritants, coûts, maturité ; 3, principes de conception, les choix qui guideront toutes les options ; 4, options de TOM, deux ou trois modèles comparés et chiffrés. En bas, de droite à gauche : 5, TOM retenu sur les six dimensions POLISM, chiffré et daté ; 6, analyse d'écarts : ce qui change, pour qui, à quel coût ; 7, trajectoire en vagues, paliers stables, quick wins d'abord ; 8, pilotage et mesure par des indicateurs de résultat et une revue annuelle, qui révise l'ambition.](/img/schemas/tom-workflow.drawio.svg)](pathname:///img/schemas/tom-workflow.drawio.svg)

*Schéma conceptuel : de l'ambition à la trajectoire, puis la mesure qui réinterroge l'ambition.*

1. **Ambition stratégique.** Ce que l'entreprise veut mieux faire : délai de mise sur le marché, coût, expérience client, conformité. Sans ambition mesurable, le TOM devient un exercice de style.
2. **Diagnostic as-is.** Carte des capacités, irritants des équipes et des clients, coûts, maturité. Il s'appuie sur les livrables de l'[architecte d'entreprise](architecte-entreprise.md).
3. **Principes de conception.** Une dizaine de choix explicites qui départagent les options : « organiser par flux de valeur », « un produit, un propriétaire », « acheter le non-différenciant ».
4. **Options de TOM.** Deux ou trois modèles crédibles, comparés sur les principes, le coût et le risque. Une seule option présentée n'est pas un choix.
5. **TOM retenu.** Décrit sur les six dimensions, chiffré (effectifs, budget, sourcing) et daté.
6. **Analyse d'écarts.** Pour chaque dimension : ce qui change, qui est touché, ce que cela coûte.
7. **Trajectoire en vagues.** Des paliers stables, chacun utile par lui-même, avec des gains rapides au début pour financer la suite.
8. **Pilotage et mesure.** Des indicateurs de résultat (délai, coût, satisfaction), pas d'activité, et une revue annuelle qui peut réviser l'ambition.

## Le cas le plus fréquent : la DSI qui passe en mode produit

Dans les grandes DSI françaises, le TOM le plus souvent écrit ces dernières années décrit le passage du mode projet au mode produit, fréquemment avec SAFe.

| Dimension | As-is typique | TOM typique |
| --- | --- | --- |
| Processus | Projets avec un début et une fin, cycle en V, run séparé | Produits pérennes, livraison continue, *you build it, you run it* |
| Organisation | MOA et MOE, équipes montées par projet | Équipes stables par produit, regroupées en ART ; Product Manager et architecte en binôme |
| Localisations | Centres de services par technologie | Équipes complètes, en partie distribuées |
| Information | Applications en silos, données copiées | Plateformes communes, données exposées par API |
| Sourcing | Forfaits et régie par projet | Partenaires intégrés aux équipes, socle cloud acheté |
| Management system | Budget par projet, comité d'investissement, jalons | Budget par flux de valeur (Lean budgets), revue trimestrielle (PI), indicateurs de flux et FinOps |

Deux références décrivent bien ce mouvement : *Project to Product* de Mik Kersten (IT Revolution, 2018), sur le pilotage par flux de valeur, et *Team Topologies* de Matthew Skelton et Manuel Pais (IT Revolution, 2019), sur les types d'équipes (stream-aligned, plateforme, enabling, complicated subsystem). Les rôles d'architecte qui en découlent sont décrits dans les pages [architecte d'entreprise](architecte-entreprise.md), [architecte solution](architecte-solution.md) et [architecte logiciel](architecte-logiciel.md).

## Qui porte le TOM

| Acteur | Rôle |
| --- | --- |
| Direction générale ou DSI | Sponsor : fixe l'ambition, arbitre les options |
| Architecte d'entreprise | Diagnostic des capacités, principes, cohérence avec l'architecture cible du SI |
| Ressources humaines | Rôles, compétences, accompagnement du changement |
| Finance | Modèle de financement, budget cible |
| Architectes produit et équipes | Testent le TOM sur le terrain, remontent les irritants, ajustent la trajectoire |
| Cabinet de conseil (souvent) | Méthode et parangonnage ; à condition que l'entreprise garde la plume sur les choix |

## Pièges

- **Le TOM organigramme.** Seule la dimension Organisation est traitée. Les processus, le financement et les données restent ceux d'avant, et l'ancien fonctionnement revient.
- **Le big bang.** Tout change à une date. Une trajectoire en vagues, avec des paliers stables, limite le risque et permet d'apprendre.
- **Copier un modèle.** Le « modèle Spotify » ou SAFe appliqués tels quels, sans partir de l'ambition ni du quadrant de l'entreprise. Un modèle se choisit, puis s'adapte.
- **Oublier le management system.** Des équipes produit financées par projet, ou évaluées sur des jalons, retombent en mode projet.
- **Pas d'indicateur de résultat.** Mesurer le nombre d'équipes réorganisées au lieu du délai de livraison ou du coût ne dit pas si le TOM marche.

## Application : un TOM pour les agents d'IA

Une entreprise qui déploie des assistants comme ceux des cas [voyage](../cas-usage-voyage/architecture.md), [e-commerce](../cas-usage-ecommerce/architecture.md) et [pré-consultation](../cas-usage-pre-consultation/architecture.md) doit compléter son TOM, faute de quoi chaque équipe invente sa propre gouvernance.

| Dimension | Ce que le TOM doit trancher |
| --- | --- |
| Processus | Qui valide un nouvel agent, qui approuve un changement de prompt ou de modèle |
| Organisation | Une équipe plateforme IA (model gateway, evals, observabilité) au service des équipes produit |
| Information | Registre des agents et des outils, données autorisées par agent |
| Sourcing | Fournisseurs de modèles, clauses de réversibilité |
| Management system | Budget des tokens par produit, indicateurs de qualité (evals), revue des incidents |

## Questions d'entretien

1. **Quelle différence entre business model et operating model ?** Le premier dit ce qui crée la valeur, le second comment l'entreprise s'organise pour la délivrer.
2. **Quelles dimensions couvre un TOM ?** Les six de POLISM : processus, organisation, localisations, information, fournisseurs (suppliers), management system.
3. **Comment l'operating model influence-t-il l'architecture ?** Par le quadrant du MIT CISR : unification, coordination, réplication ou diversification n'appellent pas la même cible.
4. **Pourquoi un TOM échoue-t-il souvent ?** Il se limite à l'organigramme, change tout d'un coup, ou laisse le financement et les indicateurs inchangés.
5. **Quel est le rôle de l'architecte dans un TOM ?** Diagnostic des capacités, principes de conception, cohérence entre le TOM et l'architecture cible, puis suivi de la trajectoire.

## Voir aussi

- [Architecte d'entreprise](architecte-entreprise.md) : capacités, principes, portefeuille.
- [Architecte solution](architecte-solution.md) : l'architecte d'un produit dans un TOM en mode produit.
- [TOGAF](togaf.md) : l'ADM, qui part de la vision et planifie la transition par paliers.
- [ADR](adr.md) : consigner les choix de conception du TOM.

## Sources

- Andrew Campbell, Mikel Gutierrez, Mark Lancelott, *Operating Model Canvas*, Van Haren Publishing, 2017.
- Jeanne W. Ross, Peter Weill, David C. Robertson, *Enterprise Architecture as Strategy: Creating a Foundation for Business Execution*, Harvard Business School Press, 2006.
- Mik Kersten, *Project to Product*, IT Revolution, 2018.
- Matthew Skelton, Manuel Pais, *Team Topologies*, IT Revolution, 2019.
