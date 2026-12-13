---
title: Fiches patterns
sidebar_label: Carte des patterns
description: "Carte des patterns d'architecture, groupés par famille, avec leur lien aux cas d'usage et l'état de chaque fiche : écrite ou à écrire."
---

# Fiches patterns

Une fiche présente un pattern d'architecture en 5 minutes : le problème, un schéma, ce que le pattern garantit et ne garantit pas, quand l'utiliser, les pièges, et ce qui change avec des agents. Elle sert à comprendre un pattern ou à se le remettre en tête.

Cette page est la carte : tous les patterns prévus, groupés par famille. Les patterns retenus sont ceux qui servent les cas d'usage du site ([voyage](../cas-usage-voyage/index.md), [e-commerce](../cas-usage-ecommerce/index.md), [pré-consultation](../cas-usage-pre-consultation/index.md)) ou les systèmes agentiques en général.

[![Carte des patterns en six familles. Cohérence et publication : transactional outbox, listen to yourself et event sourcing, fiches écrites ; CQRS, idempotent consumer, inbox, change data capture, verrou optimiste, à écrire. Transactions et processus longs : saga, orchestration ou chorégraphie, exécution durable, idempotency key, réservation provisoire. Résilience : retry avec backoff, timeout, circuit breaker, bulkhead, dead letter queue, rate limiting et quotas, backpressure, fallback. Intégration et legacy : anti-corruption layer, API gateway, strangler fig, event-carried state transfer, competing consumers, claim check, sidecar. Agents : LLM propose code décide, human-in-the-loop, router, orchestrateur-workers, evaluator-optimizer, guardrails, model gateway, checkpoint et reprise. Sécurité : token exchange, dual LLM, isolation par tenant. Trois fiches écrites sur 39.](/img/schemas/fiche-carte-patterns.drawio.svg)](pathname:///img/schemas/fiche-carte-patterns.drawio.svg)

*En vert, les fiches écrites ; en blanc, les fiches à écrire.*

**Légende des tableaux.** Statut : ✅ fiche écrite, ⬜ à écrire. Lien aux cas : **direct** quand le pattern est au cœur d'un cas d'usage, **indirect** quand il sert en arrière-plan ou dans une variante.

## Cohérence et publication

Changer un état et le faire savoir, sans perte et sans divergence.

| Pattern | En une ligne | Lien aux cas | Statut |
| --- | --- | --- | --- |
| [Transactional outbox](./outbox.md) | L'événement est écrit dans la même transaction que l'état, puis relayé | **Direct** : réactions de la [pré-consultation](../conception/outbox-idempotence.md), [agents sur Kafka](../integration/agents-kafka.md) | ✅ |
| [Listen to yourself](./listen-to-yourself.md) | Publier d'abord, puis se mettre à jour en lisant son propre événement | Indirect : alternative à l'outbox quand Kafka est la colonne vertébrale | ✅ |
| [Event sourcing](./event-sourcing.md) | Le journal d'événements est la source, l'état se recalcule | Indirect : journal des décisions d'un agent, [DDD tactique](../conception/ddd-tactique.md) | ✅ |
| CQRS | Séparer le modèle d'écriture des vues de lecture | Indirect : vues de [recherche produits](../cas-usage-ecommerce/recherche-produits.md), read models | ⬜ |
| Idempotent consumer | Traiter deux fois le même message sans effet de plus | **Direct** : les trois cas, partout où la livraison est *at-least-once* | ⬜ |
| Inbox | Enregistrer chaque message reçu avant de le traiter | Indirect : pendant de l'outbox côté consommateur | ⬜ |
| Change data capture | Lire le journal de la base pour publier les changements | Indirect : relais de l'outbox, legacy vers Kafka | ⬜ |
| Verrou optimiste | Refuser une écriture calculée sur une version périmée | **Direct** : agrégat de la [pré-consultation](../conception/outbox-idempotence.md) | ⬜ |

## Transactions et processus longs

Enchaîner plusieurs services, sans transaction distribuée.

| Pattern | En une ligne | Lien aux cas | Statut |
| --- | --- | --- | --- |
| Saga | Une suite de transactions locales, avec une compensation par étape | **Direct** : [booking saga](../cas-usage-voyage/booking-saga.md), [checkout saga](../cas-usage-ecommerce/checkout-saga.md) | ⬜ |
| Orchestration ou chorégraphie | Un chef d'orchestre qui pilote, ou des services qui réagissent aux événements | **Direct** : [ADR-004](../portfolio/adr-004-orchestration-durable.md), [agents sur Kafka](../integration/agents-kafka.md) | ⬜ |
| Exécution durable | Un workflow qui reprend où il s'était arrêté après une panne | **Direct** : [Temporal](../integration/execution-durable-temporal.md), booking saga | ⬜ |
| Idempotency key | Une clé fournie par l'appelant pour qu'un rejeu ne paie pas deux fois | **Direct** : réservation, paiement, [UCP](../protocoles/ucp.md) et [ACP](../protocoles/acp.md) | ⬜ |
| Réservation provisoire | Bloquer une ressource (siège, stock), puis confirmer ou relâcher | **Direct** : siège et chambre du voyage, stock de l'e-commerce | ⬜ |

## Résilience

Tenir quand une dépendance ralentit, échoue ou sature.

| Pattern | En une ligne | Lien aux cas | Statut |
| --- | --- | --- | --- |
| Retry avec backoff | Réessayer en espaçant les tentatives, avec une part d'aléatoire | **Direct** : appels d'outils, [MCP server](../protocoles/integration-mcp-server.md) | ⬜ |
| Timeout | Borner chaque appel, y compris celui du modèle | **Direct** : appels de modèle et d'outils dans les trois cas | ⬜ |
| Circuit breaker | Couper les appels vers une dépendance en échec, puis retester | **Direct** : [MCP server](../protocoles/integration-mcp-server.md), [quotas d'un agent](../fiabilite-evals/observabilite-agents.md) | ⬜ |
| Bulkhead | Cloisonner les ressources pour qu'une file pleine n'en bloque pas une autre | **Direct** : un red flag ne doit pas attendre derrière les synthèses | ⬜ |
| Dead letter queue | Mettre de côté un message qui échoue toujours, et alerter | **Direct** : [pré-consultation](../cas-usage-pre-consultation/architecture.md), [Kafka](../integration/agents-kafka.md) | ⬜ |
| Rate limiting et quotas | Limiter le débit et le budget par appelant, y compris par agent | **Direct** : [gouvernance](../securite-identite/gouvernance-audit-multitenancy.md), coût des modèles | ⬜ |
| Backpressure | Ralentir la source quand le consommateur ne suit plus | Indirect : [agents sur Kafka](../integration/agents-kafka.md) | ⬜ |
| Fallback | Une réponse dégradée mais sûre quand la dépendance est indisponible | Indirect : modèle de secours, escalade vers un humain | ⬜ |

## Intégration et legacy

Brancher des agents sur des systèmes qui n'ont pas été conçus pour eux.

| Pattern | En une ligne | Lien aux cas | Statut |
| --- | --- | --- | --- |
| Anti-corruption layer | Traduire le modèle d'un système externe pour ne pas polluer le sien | **Direct** : [MCP server devant le legacy](../protocoles/integration-mcp-server.md), [ADR-002](../portfolio/adr-002-exposition-mcp-rest-a2a.md) | ⬜ |
| API gateway | Un point d'entrée unique : authentification, quotas, routage | **Direct** : architectures [voyage](../cas-usage-voyage/architecture.md) et [e-commerce](../cas-usage-ecommerce/architecture.md) | ⬜ |
| Strangler fig | Remplacer un système legacy morceau par morceau | Indirect : exposer TIBCO, MQ ou le batch à des agents | ⬜ |
| Event-carried state transfer | L'événement transporte l'état utile, le consommateur n'a pas à rappeler | Indirect : [agents sur Kafka](../integration/agents-kafka.md) | ⬜ |
| Competing consumers | Plusieurs instances se partagent une file | Indirect : passage à l'échelle des agents consommateurs | ⬜ |
| Claim check | Mettre le gros contenu à part, ne faire circuler qu'une référence | Indirect : [Temporal](../integration/execution-durable-temporal.md), documents volumineux | ⬜ |
| Sidecar | Une fonction transverse déployée à côté du service | Indirect : [collecteur OpenTelemetry](../fiabilite-evals/opentelemetry.md), politiques | ⬜ |

## Agents

Les patterns propres aux systèmes agentiques. Plusieurs ont déjà un article de fond ; la fiche en sera la version courte.

| Pattern | En une ligne | Lien aux cas | Statut |
| --- | --- | --- | --- |
| LLM propose, code décide | Le modèle propose, une règle déterministe valide | **Direct** : les trois cas ; [article](../fondamentaux/llm-propose-code-decide.md) | ⬜ |
| Human-in-the-loop | Une validation humaine avant une action irréversible | **Direct** : confirmation de réservation, [ADR-003](../portfolio/adr-003-approval-hors-modele.md), escalade médicale | ⬜ |
| Router | Classer la demande, puis l'envoyer au bon traitement | **Direct** : [patterns multi-agent](../fondamentaux/patterns-multi-agent.md) | ⬜ |
| Orchestrateur-workers | Un agent découpe la tâche et la distribue à des sous-agents | **Direct** : [assistant de voyage multi-agent](../fondamentaux/patterns-multi-agent.md) | ⬜ |
| Evaluator-optimizer | Un agent produit, un autre évalue, jusqu'au seuil | Indirect : [evals et LLM-as-judge](../fiabilite-evals/evals-llm-as-judge.md) | ⬜ |
| Guardrails | Des contrôles en entrée et en sortie du modèle | **Direct** : [guardrails et escalade](../securite-identite/guardrails-et-escalade.md) | ⬜ |
| Model gateway | Un point unique devant les modèles : routage, quotas, traces | **Direct** : [architecture de la pré-consultation](../cas-usage-pre-consultation/architecture.md) | ⬜ |
| Checkpoint et reprise | Sauvegarder l'état de l'agent à chaque étape pour reprendre | **Direct** : [state graphs](../fondamentaux/state-graphs-langgraph.md), pré-consultation | ⬜ |

## Sécurité

Agir au nom de quelqu'un, sans élargir ses droits.

| Pattern | En une ligne | Lien aux cas | Statut |
| --- | --- | --- | --- |
| Token exchange | Échanger le jeton de l'utilisateur contre un jeton réduit pour l'agent | **Direct** : sécurité [voyage](../cas-usage-voyage/securite.md) et [e-commerce](../cas-usage-ecommerce/securite.md) | ⬜ |
| Dual LLM | Un modèle isolé lit le contenu non fiable, sans accès aux outils | Indirect : piste contre l'injection par les avis de l'[e-commerce](../cas-usage-ecommerce/securite.md), voir [prompt injection](../securite-identite/prompt-injection.md) | ⬜ |
| Isolation par tenant | Cloisonner données, quotas et traces par client | Indirect : [gouvernance et multi-tenancy](../securite-identite/gouvernance-audit-multitenancy.md) | ⬜ |

## Prochaines fiches

Ordre proposé, du plus lié aux cas d'usage au moins lié : **CQRS** (il complète l'event sourcing), **saga**, **idempotent consumer**, **circuit breaker**, **human-in-the-loop**.
