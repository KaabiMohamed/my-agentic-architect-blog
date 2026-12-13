---
title: Fiches patterns
sidebar_label: Carte des patterns
description: "Carte des patterns d'architecture, groupés par famille, avec leur référence, leur lien aux cas d'usage et l'état de chaque fiche : écrite ou à écrire."
---

# Fiches patterns

Une fiche présente un pattern d'architecture en 5 minutes : le problème, un schéma, ce que le pattern garantit et ne garantit pas, quand l'utiliser, les pièges, et ce qui change avec des agents. Elle sert à comprendre un pattern ou à se le remettre en tête.

Cette page est la carte : tous les patterns prévus, groupés par famille. Les patterns retenus sont ceux qui servent les cas d'usage du site ([voyage](../cas-usage-voyage/index.md), [e-commerce](../cas-usage-ecommerce/index.md), [pré-consultation](../cas-usage-pre-consultation/index.md)) ou les systèmes agentiques en général. Chacun porte le nom sous lequel il est documenté, avec sa référence.

[![Carte des patterns en six familles. Données et événements : transactional outbox, listen to yourself, event sourcing et idempotent consumer, fiches écrites ; CQRS, transactional inbox, transaction log tailing, optimistic offline lock, à écrire. Transactions et processus longs : saga, compensating transaction, process manager, try-confirm/cancel. Résilience : idempotency key, fiche écrite ; retry, timeout, circuit breaker, bulkhead, rate limiting, queue-based load leveling, fallback. Intégration et messagerie : anti-corruption layer, API gateway, strangler fig, event-carried state transfer, competing consumers, claim check, dead letter channel, sidecar. Agents : prompt chaining, routing, parallelization, orchestrator-workers, evaluator-optimizer, human-in-the-loop, guardrails, AI gateway, checkpoint et reprise. Sécurité : on-behalf-of (token exchange), dual LLM, plan-then-execute, isolation des tenants. Cinq fiches écrites sur 41.](/img/schemas/fiche-carte-patterns.drawio.svg)](pathname:///img/schemas/fiche-carte-patterns.drawio.svg)

*En vert, les fiches écrites ; en blanc, les fiches à écrire.*

**Légende des tableaux.**

- Statut : ✅ fiche écrite, ⬜ à écrire.
- Lien aux cas : **direct** quand le pattern est au cœur d'un cas d'usage, **indirect** quand il sert en arrière-plan ou dans une variante.
- Référence : le catalogue ou l'auteur qui a nommé le pattern. *Terme d'usage* signale une pratique répandue, nommée dans les produits et les articles, mais absente des catalogues classiques.

## Données et événements

Changer un état et le faire savoir, sans perte et sans divergence.

| Pattern | En une ligne | Référence | Lien aux cas | Statut |
| --- | --- | --- | --- | --- |
| [Transactional outbox](./outbox.md) | L'événement est écrit dans la même transaction que l'état, puis relayé | Richardson, microservices.io | **Direct** : réactions de la [pré-consultation](../conception/outbox-idempotence.md), [agents sur Kafka](../integration/agents-kafka.md) | ✅ |
| [Listen to yourself](./listen-to-yourself.md) | Publier d'abord, puis se mettre à jour en lisant son propre événement | Article Medium (2018), cours Confluent | Indirect : alternative à l'outbox quand Kafka est la colonne vertébrale | ✅ |
| [Event sourcing](./event-sourcing.md) | Le journal d'événements est la source, l'état se recalcule | Fowler (2005), Greg Young | Indirect : journal des décisions d'un agent, [DDD tactique](../conception/ddd-tactique.md) | ✅ |
| CQRS | Séparer le modèle d'écriture des vues de lecture | Greg Young, Fowler | Indirect : vues de [recherche produits](../cas-usage-ecommerce/recherche-produits.md), read models | ⬜ |
| [Idempotent consumer](./idempotent-consumer.md) | Traiter deux fois le même message sans effet de plus | microservices.io ; *Idempotent Receiver* chez Hohpe et Woolf | **Direct** : les trois cas, partout où la livraison est *at-least-once* | ✅ |
| Transactional inbox | Enregistrer chaque message reçu, dans la transaction du traitement, pour écarter les doublons | Terme d'usage (bibliothèques de messagerie) ; variante d'idempotent consumer | Indirect : pendant de l'outbox côté consommateur | ⬜ |
| Transaction log tailing | Lire le journal de la base (CDC) pour publier l'outbox | microservices.io | Indirect : relais de l'outbox, legacy vers Kafka | ⬜ |
| Optimistic offline lock | Refuser une écriture calculée sur une version périmée | Fowler, *Patterns of Enterprise Application Architecture* (2002) | **Direct** : agrégat de la [pré-consultation](../conception/outbox-idempotence.md) | ⬜ |

## Transactions et processus longs

Enchaîner plusieurs services, sans transaction distribuée.

| Pattern | En une ligne | Référence | Lien aux cas | Statut |
| --- | --- | --- | --- | --- |
| Saga | Une suite de transactions locales, orchestrée ou chorégraphiée | Garcia-Molina et Salem (1987), microservices.io | **Direct** : [booking saga](../cas-usage-voyage/booking-saga.md), [checkout saga](../cas-usage-ecommerce/checkout-saga.md) | ⬜ |
| Compensating transaction | Défaire une étape déjà validée par une action inverse | Azure Architecture Center | **Direct** : libérer le stock, annuler une réservation | ⬜ |
| Process manager | Un coordinateur qui garde l'état du processus et décide de l'étape suivante | Hohpe et Woolf, *Enterprise Integration Patterns* (2003) | **Direct** : [exécution durable avec Temporal](../integration/execution-durable-temporal.md), [ADR-004](../portfolio/adr-004-orchestration-durable.md) | ⬜ |
| Try-Confirm/Cancel | Réserver une ressource, puis confirmer ou annuler avant expiration | Pardon et Pautasso (2014) | **Direct** : réservation du stock dans la [checkout saga](../cas-usage-ecommerce/checkout-saga.md) | ⬜ |

## Résilience

Tenir quand une dépendance ralentit, échoue ou sature.

| Pattern | En une ligne | Référence | Lien aux cas | Statut |
| --- | --- | --- | --- | --- |
| Retry | Réessayer en espaçant les tentatives (backoff), avec une part d'aléatoire | Azure Architecture Center | **Direct** : appels d'outils, [MCP server](../protocoles/integration-mcp-server.md) | ⬜ |
| Timeout | Borner chaque appel, y compris celui du modèle | Nygard, *Release It!* | **Direct** : appels de modèle et d'outils dans les trois cas | ⬜ |
| Circuit breaker | Couper les appels vers une dépendance en échec, puis retester | Nygard, *Release It!* ; Fowler | **Direct** : [MCP server](../protocoles/integration-mcp-server.md), [quotas d'un agent](../fiabilite-evals/observabilite-agents.md) | ⬜ |
| Bulkhead | Cloisonner les ressources pour qu'une file pleine n'en bloque pas une autre | Nygard, *Release It!* ; Azure | **Direct** : un red flag ne doit pas attendre derrière les synthèses | ⬜ |
| [Idempotency key](./idempotency-key.md) | Une clé fournie par l'appelant pour qu'un rejeu ne paie pas deux fois | API Stripe ; brouillon IETF `Idempotency-Key` | **Direct** : [booking saga](../cas-usage-voyage/booking-saga.md), [UCP](../protocoles/ucp.md), [ACP](../protocoles/acp.md) | ✅ |
| Rate limiting | Limiter le débit et le budget par appelant, y compris par agent | Azure (*Rate Limiting*, *Throttling*) | **Direct** : [gouvernance](../securite-identite/gouvernance-audit-multitenancy.md), coût des modèles | ⬜ |
| Queue-based load leveling | Une file absorbe les pics ; le consommateur avance à son rythme (backpressure) | Azure Architecture Center | Indirect : [agents sur Kafka](../integration/agents-kafka.md) | ⬜ |
| Fallback | Une réponse dégradée mais sûre quand la dépendance est indisponible | Terme d'usage (Hystrix, Resilience4j) | Indirect : modèle de secours, escalade vers un humain | ⬜ |

## Intégration et messagerie

Brancher des agents sur des systèmes qui n'ont pas été conçus pour eux.

| Pattern | En une ligne | Référence | Lien aux cas | Statut |
| --- | --- | --- | --- | --- |
| Anti-corruption layer | Traduire le modèle d'un système externe pour ne pas polluer le sien | Evans, *Domain-Driven Design* (2003) | **Direct** : [MCP server devant le legacy](../protocoles/integration-mcp-server.md), [ADR-002](../portfolio/adr-002-exposition-mcp-rest-a2a.md) | ⬜ |
| API gateway | Un point d'entrée unique : authentification, quotas, routage | Richardson, microservices.io | **Direct** : architectures [voyage](../cas-usage-voyage/architecture.md) et [e-commerce](../cas-usage-ecommerce/architecture.md) | ⬜ |
| Strangler fig | Remplacer un système legacy morceau par morceau | Fowler (2004) | Indirect : exposer TIBCO, MQ ou le batch à des agents | ⬜ |
| Event-carried state transfer | L'événement transporte l'état utile, le consommateur n'a pas à rappeler | Fowler (2017) | Indirect : [agents sur Kafka](../integration/agents-kafka.md) | ⬜ |
| Competing consumers | Plusieurs instances se partagent une file | Hohpe et Woolf | Indirect : passage à l'échelle des agents consommateurs | ⬜ |
| Claim check | Mettre le gros contenu à part, ne faire circuler qu'une référence | Hohpe et Woolf | Indirect : [Temporal](../integration/execution-durable-temporal.md), documents volumineux | ⬜ |
| Dead letter channel | Mettre de côté un message qui échoue toujours, et alerter | Hohpe et Woolf | **Direct** : [pré-consultation](../cas-usage-pre-consultation/architecture.md), [Kafka](../integration/agents-kafka.md) | ⬜ |
| Sidecar | Une fonction transverse déployée à côté du service | Azure Architecture Center ; Burns | Indirect : [collecteur OpenTelemetry](../fiabilite-evals/opentelemetry.md), politiques | ⬜ |

## Agents

Les patterns propres aux systèmes agentiques. Les cinq premiers viennent de *Building effective agents* (Anthropic, 2024). Les patterns propres au blog (« le LLM propose, le code décide », slots avec preuves…) restent dans [Patterns de conception d'agents](/docs/patterns-agents).

| Pattern | En une ligne | Référence | Lien aux cas | Statut |
| --- | --- | --- | --- | --- |
| Prompt chaining | Découper une tâche en appels successifs, un rôle par appel | Anthropic (2024) | **Direct** : [extraction puis rédaction](../fondamentaux/extraction-puis-redaction.md) de la pré-consultation | ⬜ |
| Routing | Classer la demande, puis l'envoyer au bon traitement | Anthropic (2024) | **Direct** : [patterns multi-agent](../fondamentaux/patterns-multi-agent.md) | ⬜ |
| Parallelization | Lancer plusieurs appels en parallèle, puis agréger ou voter | Anthropic (2024) | Indirect : recherche de vols et d'hôtels en parallèle | ⬜ |
| Orchestrator-workers | Un agent découpe la tâche et la distribue à des sous-agents | Anthropic (2024) | **Direct** : [assistant de voyage multi-agent](../fondamentaux/patterns-multi-agent.md) | ⬜ |
| Evaluator-optimizer | Un appel produit, un autre évalue, jusqu'au seuil | Anthropic (2024) | Indirect : [evals et LLM-as-judge](../fiabilite-evals/evals-llm-as-judge.md) | ⬜ |
| Human-in-the-loop | Une validation humaine avant une action irréversible | Terme d'usage | **Direct** : confirmation de réservation, [ADR-003](../portfolio/adr-003-approval-hors-modele.md), escalade médicale | ⬜ |
| Guardrails | Des contrôles en entrée et en sortie du modèle | Terme d'usage (SDK d'agents, NeMo Guardrails) | **Direct** : [guardrails et escalade](../securite-identite/guardrails-et-escalade.md) | ⬜ |
| AI gateway | Un point unique devant les modèles : routage, quotas, traces | Terme d'usage ; proche de *Gateway Routing* (Azure) | **Direct** : model gateway de la [pré-consultation](../cas-usage-pre-consultation/architecture.md) | ⬜ |
| Checkpoint et reprise | Sauvegarder l'état de l'agent à chaque étape pour reprendre | Checkpoint/restart (tolérance aux pannes) | **Direct** : [state graphs](../fondamentaux/state-graphs-langgraph.md), pré-consultation | ⬜ |

## Sécurité

Agir au nom de quelqu'un, sans élargir ses droits, et résister au contenu non fiable.

| Pattern | En une ligne | Référence | Lien aux cas | Statut |
| --- | --- | --- | --- | --- |
| On-behalf-of (token exchange) | Échanger le jeton de l'utilisateur contre un jeton réduit pour l'agent | RFC 8693 ; flux *on-behalf-of* d'OAuth | **Direct** : sécurité [voyage](../cas-usage-voyage/securite.md) et [e-commerce](../cas-usage-ecommerce/securite.md) | ⬜ |
| Dual LLM | Un modèle isolé lit le contenu non fiable, sans accès aux outils | Willison (2023) ; Beurer-Kellner et al. (2025) | Indirect : piste contre l'injection par les avis de l'[e-commerce](../cas-usage-ecommerce/securite.md), voir [prompt injection](../securite-identite/prompt-injection.md) | ⬜ |
| Plan-then-execute | Fixer la liste des appels d'outils avant de lire le contenu non fiable | Beurer-Kellner et al. (2025) | Indirect : agents qui lisent des pages, des e-mails ou des avis | ⬜ |
| Isolation des tenants | Cloisonner données, quotas et traces par client (silo, pool) | AWS, SaaS Lens | Indirect : [gouvernance et multi-tenancy](../securite-identite/gouvernance-audit-multitenancy.md) | ⬜ |

## Prochaines fiches

Ordre proposé, du plus lié aux cas d'usage au moins lié : **CQRS** (il complète l'event sourcing), **saga**, **circuit breaker**, **human-in-the-loop**.
