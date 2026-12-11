---
title: Portfolio
sidebar_label: Vue d'ensemble
sidebar_position: 1
description: "Le portfolio d'architecture du cas voyage : quatre ADR, un threat model et un PoC, ce qu'ils prouvent et comment les lire et les défendre en revue."
---

# Portfolio

Le portfolio d'architecture rassemble les livrables qui montrent comment l'assistant de voyage IA a été conçu : les décisions (ADR), l'analyse des menaces (threat model) et la preuve par le code (PoC).

:::tip En bref
- Quatre ADR couvrent les décisions structurantes du cas voyage : agent ou workflow, exposition, approval, orchestration.
- Chaque ADR compare au moins trois options sur des critères pondérés, et écrit ses inconvénients.
- Le threat model dit ce qui peut mal tourner ; le PoC prouve que les décisions tiennent dans du code qui tourne.
- Un ADR « Proposé » attend une preuve : il passe « Accepté » après la mesure, jamais avant.
- Les quatre décisions sont liées par un même objet : l'idempotency key de l'intention de réserver.
:::

## Ce que contient le portfolio

| Livrable | Question à laquelle il répond | Statut |
| --- | --- | --- |
| [ADR-001 : agent, workflow ou hybride](./adr-001-agent-ou-workflow.md) | Qui conduit la réservation : le modèle, le code, ou les deux ? | Accepté |
| [ADR-002 : exposition MCP, REST ou A2A](./adr-002-exposition-mcp-rest-a2a.md) | Par quel protocole les assistants accèdent-ils à la recherche et à la réservation ? | Accepté |
| [ADR-003 : approval hors du modèle](./adr-003-approval-hors-modele.md) | Comment obtenir un accord du voyageur que le modèle ne peut pas fabriquer ? | Accepté |
| [ADR-004 : orchestration durable](./adr-004-orchestration-durable.md) | Saga orchestrée par un moteur durable, ou chorégraphie par événements ? | Proposé |
| [Threat model du cas voyage](./threat-model-voyage.md) | Quelles menaces, sur quelles trust boundaries, avec quelles mesures ? | |
| [PoC : MCP server de réservation de voyage](./poc-travel-mcp-server.md) | Les décisions tiennent-elles dans du code qui tourne ? | |

L'ADR-004 reste « Proposé » : le choix de Temporal doit être confirmé par des mesures (reprise après panne d'un worker, compensations, latence du chemin d'écriture). Le PoC actuel n'embarque pas Temporal : il prouve seulement le contrat côté MCP server (`IN_PROGRESS` au-delà du timeout, puis l'état réel rejoué avec la même clé).

## Pourquoi ces livrables

Un dossier d'architecture qui ne contient que des vues C4 montre **ce qui est construit**, pas **pourquoi**. Les trois livrables du portfolio comblent chacun un manque.

| Livrable | Ce qu'il apporte | Ce qui casse sans lui |
| --- | --- | --- |
| ADR | La trace des décisions, des options écartées et des conditions de réexamen | On rejoue les débats ; une condition qui change passe inaperçue |
| Threat model | Les menaces rattachées aux composants et aux flux réels | La sécurité se réduit à une liste de contrôles génériques |
| PoC | Une preuve exécutable des choix risqués (idempotence, approval, reprise) | Les ADR restent des hypothèses défendues à l'oral |

Les trois se répondent : un ADR cite une menace du threat model dans son contexte, et le PoC fournit la mesure qui fait passer un ADR de « Proposé » à « Accepté ».

## Comment les décisions s'articulent

[![Carte des décisions : le voyageur parle à un assistant IA externe (zone agent de l'ADR-001), qui appelle le MCP server (ADR-002) ; les écritures passent à l'orchestrator Temporal puis aux systems of record en saga (zone workflow de l'ADR-001, ADR-004) ; le MCP server renvoie PENDING_APPROVAL et l'approval service obtient l'accord du voyageur hors du modèle (ADR-003)](/img/schemas/portfolio-carte-decisions.drawio.svg)](pathname:///img/schemas/portfolio-carte-decisions.drawio.svg)

*Chaque ADR gouverne une partie de l'architecture ; l'idempotency key K les relie.*

| ADR | Dépend de | Contraint |
| --- | --- | --- |
| ADR-001 | les exigences (écritures irréversibles, offres périssables) | ADR-003 et ADR-004 : les écritures sortent du modèle |
| ADR-002 | ADR-001 : exposer des capacités métier, pas un workflow piloté par le modèle | ADR-003 : l'approval doit fonctionner quel que soit le protocole |
| ADR-003 | ADR-001, ADR-002 | ADR-004 : le workflow ne démarre qu'après une approval liée à K |
| ADR-004 | ADR-001, ADR-003 | le PoC et l'exploitation (cluster Temporal, workers) |

Correspondance avec les trois ADR annoncés dans l'[architecture du cas d'usage](../cas-usage-voyage/architecture.md) : l'exposition des capacités est l'ADR-002, la fiabilité transactionnelle est l'ADR-004. La partie « sécurité et délégation » est couverte pour le consentement par l'ADR-003 ; la délégation d'identité (token exchange, scopes par outil) reste à formaliser dans un ADR dédié.

## Le format ADR utilisé

Le format reprend Michael Nygard (contexte, décision, conséquences) et lui ajoute ce que demande une revue d'architecture : les options, des critères explicites et une condition de réexamen. Les principes sont détaillés dans la fiche [ADR](../conception/adr.md).

| Rubrique | Contenu | Règle |
| --- | --- | --- |
| En-tête | Statut, date, décideurs, ADR liés | Statut parmi Proposé, Accepté, Remplacé par ADR-n |
| Contexte et forces en présence | Contraintes, faits, tensions | Des faits vérifiables ; les hypothèses sont nommées comme telles |
| Options considérées | Au moins trois, chacune avec avantages et inconvénients | Une option « ne rien faire » ou « la plus simple » figure si elle est crédible |
| Tableau de décision | Options × critères pondérés, notes de 1 à 5 | Les poids sont fixés avant les notes ; les notes sont un jugement argumenté, pas une mesure |
| Décision | Ce qui est fait, à la voix active | Une phrase qui se cite seule |
| Conséquences | Positives, négatives, risques | Un ADR sans conséquence négative est une plaidoirie |
| Conditions de réexamen | Ce qui rouvrirait la décision | Un seuil ou un événement observable |
| Voir aussi | Fiches et ADR liés | |

:::note Lire un tableau de décision
Le score pondéré est la somme des notes multipliées par les poids, ramenée sur 5. Il rend les compromis visibles, il ne décide pas seul. Quand deux options sont proches, l'ADR le dit et explique ce qui fait pencher la balance.
:::

## Comment lire le portfolio

1. **Commencer par le cas d'usage** : [vue d'ensemble](../cas-usage-voyage/index.md), [architecture C4](../cas-usage-voyage/architecture.md) et [booking saga](../cas-usage-voyage/booking-saga.md). Les ADR supposent ce contexte.
2. **Lire les ADR dans l'ordre** : l'ADR-001 fixe le principe (l'agent conseille, le workflow écrit), les trois autres en découlent.
3. **Lire le threat model** pour voir quelles menaces chaque décision traite, et lesquelles restent ouvertes.
4. **Finir par le PoC** : il montre le chemin d'écriture côté MCP server (deux appels, même clé, erreurs actionnables, `IN_PROGRESS`) avec 27 tests ; la saga durable et les mesures qui feront accepter l'ADR-004 sont la prochaine étape.

## Questions d'architecte

Ces questions servent à préparer la défense d'un ADR en revue ou en entretien.

1. **Pourquoi cette option et pas la plus simple ?** Montrer l'option la plus simple dans le tableau, ses notes, et le critère précis sur lequel elle échoue (par exemple la sécurité des écritures pour l'agent ouvert).
2. **Qui a fixé les poids, et quand ?** Les poids viennent des exigences (sécurité et fiabilité des écritures d'abord) et sont fixés avant de noter les options ; sinon le tableau est construit pour justifier un choix déjà fait.
3. **Quel est le pire inconvénient de la décision, et comment est-il traité ?** Le citer sans détour (friction de l'approval, cluster Temporal à opérer) et nommer la mesure de mitigation et son responsable.
4. **Qu'est-ce qui vous ferait changer d'avis ?** Répondre par la condition de réexamen : un seuil observable, pas « si le contexte change ».
5. **Comment savez-vous que ça marche ?** Renvoyer au PoC et aux tests : rejeu d'un timeout avec la même idempotency key, panne d'un worker pendant la saga, approval expirée. Un ADR « Proposé » le reste tant que la preuve manque.

## Voir aussi

- [ADR (Architecture Decision Records)](../conception/adr.md) : le format et ses règles.
- [Cas d'usage : assistant de voyage IA](../cas-usage-voyage/index.md)
- [Interfaces agent-ready](../protocoles/interfaces-agent-ready.md)
- [Intégrer un MCP server aux systèmes existants](../protocoles/integration-mcp-server.md)
- [Agent ou workflow](../fondamentaux/agent-ou-workflow.md)

## Sources

- Michael Nygard, « Documenting Architecture Decisions » (2011) : <https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions>
- MADR, *Markdown Any Decision Records* : <https://adr.github.io/madr/>
