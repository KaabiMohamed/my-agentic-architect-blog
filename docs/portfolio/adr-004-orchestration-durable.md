---
title: "ADR-004 : saga orchestrée par un moteur durable ou chorégraphie par événements"
sidebar_label: "ADR-004 : orchestration durable"
sidebar_position: 5
description: "Proposition : la booking saga est orchestrée par Temporal, workflowId égal à l'idempotency key ; Kafka publie les événements à la frontière."
---

# ADR-004 : saga orchestrée par un moteur durable ou chorégraphie par événements

Cet ADR décide comment la booking saga (booking, paiement, ticketing, compensations) est coordonnée : par un moteur de workflow durable qui orchestre, ou par une chorégraphie d'événements sur Kafka.

| En-tête | |
| --- | --- |
| Statut | Proposé |
| Date | 2026-12-08 |
| Décideurs | Architecte solution |
| ADR liés | [ADR-001](./adr-001-agent-ou-workflow.md) (fonde), [ADR-003](./adr-003-approval-hors-modele.md) (fournit la clé et l'approval) |

:::tip En bref
- **Proposition** : une saga orchestrée par Temporal, un workflow par intention de réserver, `workflowId` = idempotency key.
- Kafka reste le canal des **événements de domaine à la frontière** (réservation confirmée, annulée), pas le moteur de la saga.
- Raison principale : l'état d'une réservation et ses compensations se lisent et se testent en un seul endroit.
- Coût accepté : un cluster à opérer (ou un service managé) et un modèle de programmation déterministe à apprendre.
- Statut « Proposé » : acceptation après les mesures du PoC.
:::

## Contexte et forces en présence

L'[ADR-001](./adr-001-agent-ou-workflow.md) confie les écritures à un workflow côté plateforme. L'[ADR-003](./adr-003-approval-hors-modele.md) fournit une idempotency key K et une approval liée à cette clé. La saga enchaîne des systèmes qui ne partagent aucune transaction.

| Étape | Système | Compensation si une étape suivante échoue |
| --- | --- | --- |
| Réservation (PNR) | Booking, via l'agrégateur | Annulation du PNR |
| Autorisation du paiement | PSP | Annulation de l'autorisation |
| Émission du billet | Ticketing | Annulation ou remboursement selon les fare rules |
| Capture du paiement | PSP | Remboursement |

[![Diagramme dynamique C4 de la booking saga, en style séquence. Participants : Voyageur (personne), Agent interface, Search, Pricing, Orchestrator, Booking, Payment et Ticketing (containers). Préparation en lecture seule : 1. l'agent interface cherche les offres auprès de Search ; 2. il tarifie l'offre auprès de Pricing ; 3. il revalide le prix (repricing), car l'offre expire ; 4. Pricing répond si le prix a changé ou si l'offre a expiré, et l'on revient au pricing ; 5. l'agent interface demande au voyageur un consentement explicite, out-of-band ; 6. le voyageur donne son accord à l'orchestrator. Saga d'écritures, chacune avec son idempotency key : 7. l'orchestrator réserve auprès de Booking ; 8. il paie auprès de Payment ; 9. il fait émettre le billet par Ticketing ; 10. il marque le voyage confirmé. Compensations : 11. remboursement auprès de Payment si l'émission échoue ; 12. annulation de la réservation auprès de Booking si le paiement ou l'émission échoue](/img/schemas/voyage-saga-reservation.drawio.svg)](pathname:///img/schemas/voyage-saga-reservation.drawio.svg)

*Diagramme dynamique C4 : la saga à coordonner, trois écritures, chacune avec sa compensation.*

| Force | Conséquence pour la décision |
| --- | --- |
| Une saga peut durer plus longtemps qu'un tool call (ticketing lent, fournisseur qui répond tard) | L'état doit survivre au processus qui l'a lancée, et être interrogeable (`IN_PROGRESS`) |
| Un PNR non payé ou un paiement sans billet a un coût réel | Les compensations doivent s'exécuter même après une panne |
| Le support et l'audit demandent « où en est la réservation K ? » | L'état global d'une saga doit être lisible en un point |
| Des délais métier existent (expiration d'un PNR non émis, expiration de l'approval) | Il faut des timers fiables, pas des tâches planifiées ad hoc |
| L'équipe connaît Java, Spring et Kafka ; Kafka est déjà opéré | La chorégraphie est accessible immédiatement ; un moteur nouveau demande un apprentissage |
| La garantie contre le double traitement est la clé K | Le mécanisme de coordination doit pouvoir s'indexer sur K |

## Options considérées

### Option A : saga orchestrée par Temporal (retenue, sous réserve du PoC)

Un workflow Temporal par intention, `workflowId` = K. Chaque étape est une activity avec sa politique de retry ; les compensations sont du code du workflow.

| Avantages | Inconvénients |
| --- | --- |
| État durable : le workflow reprend sur un autre worker après une panne | Cluster à opérer (avec une base de persistance), ou dépendance à un service managé |
| Un second démarrage avec un `workflowId` déjà ouvert est refusé : seconde barrière contre le double traitement | Le code de workflow doit être déterministe (rejeu de l'historique) : contrainte nouvelle pour l'équipe |
| Timers durables pour les délais métier | Le versionnement du code de workflow est délicat pour les sagas en cours |
| Historique complet par réservation : support, audit et débogage | Un composant de plus sur le chemin critique des écritures |
| Compensations écrites et testées en un seul endroit | Les activities sont exécutées au moins une fois : chaque appel backend doit rester idempotent |

### Option B : chorégraphie par événements sur Kafka

Chaque service réagit aux événements du précédent (`BookingHeld` → paiement, `PaymentAuthorized` → ticketing) et publie son résultat ; les compensations réagissent aux événements d'échec.

| Avantages | Inconvénients |
| --- | --- |
| Kafka est déjà maîtrisé et opéré | Aucun point ne connaît l'état global : « où en est K ? » demande de recomposer plusieurs topics |
| Services découplés, chacun autonome | Les compensations sont dispersées entre services ; un oubli ne se voit qu'en production |
| Débit élevé, rejouabilité des topics | Les délais (« pas de réponse du ticketing depuis N minutes ») demandent un mécanisme en plus |
| | Chaque service a besoin d'une outbox et d'un consumer idempotent |
| | Le flux réel est difficile à lire et à faire évoluer quand les étapes se multiplient |

### Option C : orchestrateur maison (Spring, Postgres, outbox)

Une machine à états persistée dans Postgres, avancée par des commandes, avec une outbox pour les appels et un scheduler pour les délais.

| Avantages | Inconvénients |
| --- | --- |
| Aucune nouvelle brique d'infrastructure | Reprise, timers, retries et visibilité sont à écrire et à maintenir |
| Contrôle total, compétences existantes | Les cas difficiles (panne entre deux étapes, double exécution) sont ceux qu'on teste le moins |
| | Ce code n'est pas différenciant pour le métier du voyage |

### Option D : moteur de processus BPMN

Le processus est modélisé en BPMN et exécuté par un moteur de workflow (Camunda, par exemple).

| Avantages | Inconvénients |
| --- | --- |
| Le processus est lisible par le métier sous forme de diagramme | Un moteur à opérer, comme l'option A |
| Visibilité de l'état et des incidents | Le modèle et le code vivent dans deux artefacts à synchroniser |
| | Expressivité moindre que du code pour des compensations conditionnelles (selon les fare rules) |

## Tableau de décision

Notes de 1 (mauvais) à 5 (bon). Pour l'exploitation, les compétences et le coût, 5 signifie « simple » ou « faible ».

| Critère | Poids | A. Temporal | B. Kafka | C. Maison | D. BPMN |
| --- | --- | --- | --- | --- | --- |
| Fiabilité : reprise et compensations garanties | 30 % | 5 | 3 | 3 | 4 |
| Observabilité de l'état d'une saga | 20 % | 5 | 2 | 3 | 5 |
| Simplicité d'exploitation | 15 % | 2 | 4 | 4 | 2 |
| Compétences et time-to-market | 15 % | 3 | 5 | 4 | 3 |
| Couplage et évolutivité du processus | 10 % | 4 | 4 | 3 | 3 |
| Coût | 10 % | 3 | 4 | 4 | 2 |
| **Score pondéré (sur 5)** | | **3,95** | **3,45** | **3,40** | **3,45** |

Lecture : Kafka gagne sur l'exploitation et les compétences, et c'est un argument sérieux. Temporal l'emporte sur les deux critères les plus lourds : une réservation à moitié faite coûte plus cher qu'un cluster de plus. L'orchestrateur maison obtient une note de fiabilité moyenne non parce qu'il est impossible à fiabiliser, mais parce que la fiabilité y dépend entièrement du code écrit et testé par l'équipe.

## Décision

La booking saga est **orchestrée par Temporal** : un workflow par intention de réserver, démarré après l'approval, avec `workflowId` = idempotency key K. Chaque étape est une activity idempotente vers un adapter backend ; les compensations sont codées dans le workflow. **Kafka reste le canal des événements de domaine** publiés à la frontière (réservation confirmée, annulée, remboursée) pour les consommateurs aval (notifications, analytics), avec des consommateurs idempotents.

Cette décision reste **proposée** jusqu'aux mesures du PoC ([PoC : MCP server de réservation de voyage](./poc-travel-mcp-server.md)) :

1. arrêt d'un worker au milieu de la saga : reprise sans second PNR ;
2. paiement refusé après réservation : PNR annulé par compensation ;
3. timeout du tool call : `IN_PROGRESS`, puis l'état réel renvoyé par un rappel avec la même clé ;
4. surcoût de latence du chemin d'écriture mesuré et jugé acceptable par le produit.

## Conséquences

**Positives**

- « Où en est la réservation K ? » a une réponse unique : l'historique du workflow K.
- Une panne d'instance du MCP server ou d'un worker ne laisse pas de saga orpheline.
- Les compensations se testent comme du code, y compris en simulation (voir [Deterministic simulation testing](../fiabilite-evals/deterministic-simulation-testing.md)).
- La clé K protège trois fois : idempotency store, approval, `workflowId`.

**Négatives**

- Une brique d'infrastructure nouvelle, avec sa persistance, sa supervision et ses montées de version, ou une dépendance à un service managé.
- Une contrainte de programmation : pas d'horloge, d'aléa ni d'appel réseau direct dans le code de workflow.
- Le versionnement des workflows en cours doit être pensé dès la première évolution du processus.

**Risques**

| Risque | Mitigation |
| --- | --- |
| Une activity ré-exécutée appelle deux fois un backend | Chaque appel backend porte une clé dérivée de K et de l'étape ; adapters idempotents |
| Le cluster Temporal devient un point de défaillance des écritures | Les lectures n'en dépendent pas ; supervision dédiée ; mode dégradé documenté (réservations suspendues, lectures maintenues) |
| Une évolution du workflow casse le rejeu des sagas en cours | Versionnement du workflow, tests de rejeu sur des historiques réels avant déploiement |
| Double publication d'un événement de domaine vers Kafka | Identifiant d'événement déterministe et consommateurs idempotents ([Outbox et idempotence](../conception/outbox-idempotence.md)) |

## Conditions de réexamen

- Si le PoC échoue sur l'un des quatre critères ci-dessus, réévaluer l'option C ou B avant toute mise en production.
- Si l'organisation adopte déjà un autre moteur de workflow durable pour d'autres domaines, réexaminer pour mutualiser l'exploitation.
- Si le nombre d'étapes et de variantes de saga reste faible et stable après un an d'exploitation, réévaluer le rapport entre le coût du cluster et le bénéfice.

## Voir aussi

- [Booking saga](../cas-usage-voyage/booking-saga.md)
- [Intégrer un MCP server aux systèmes existants](../protocoles/integration-mcp-server.md) : l'orchestrator et la correspondance avec les backends.
- [Outbox et idempotence](../conception/outbox-idempotence.md)
- [Checkout saga](../cas-usage-ecommerce/checkout-saga.md) : la même décision côté e-commerce.
- [Deterministic simulation testing](../fiabilite-evals/deterministic-simulation-testing.md)
- [Portfolio](./index.md)

## Sources

- Chris Richardson, pattern Saga (orchestration et chorégraphie) : <https://microservices.io/patterns/data/saga.html>
- Documentation Temporal : <https://docs.temporal.io>
- Documentation Apache Kafka : <https://kafka.apache.org/documentation/>
