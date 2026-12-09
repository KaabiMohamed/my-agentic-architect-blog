---
title: "OpenTelemetry : instrumenter, collecter, propager"
sidebar_label: OpenTelemetry
sidebar_position: 4
description: "Le standard ouvert des traces, métriques et logs : API, SDK, OTLP, Collector, propagation HTTP et Kafka, sampling, et sa mise en œuvre en Java et Spring."
---

# OpenTelemetry : instrumenter, collecter, propager

OpenTelemetry (OTel) est le standard ouvert, porté par la CNCF, qui définit comment une application produit, enrichit et transporte sa télémétrie (traces, métriques, logs) jusqu'à l'outil d'analyse de son choix.

:::tip En bref
- OTel produit et transporte la télémétrie ; il ne la stocke pas et ne l'affiche pas. Le backend (Tempo, Jaeger, Prometheus, Elastic, un APM du marché) reste un choix séparé.
- Les pièces : une **API** neutre dans le code, un **SDK** qui échantillonne et exporte, de l'**instrumentation** automatique ou manuelle, le protocole **OTLP**, et le **Collector** qui reçoit, transforme et route.
- La valeur vient de la **corrélation** : un même `trace_id` relie les spans de tous les services, les logs émis pendant la requête et les exemplars des métriques.
- La **propagation de contexte** (W3C `traceparent` en HTTP, headers en Kafka) est le point le plus fragile : un seul maillon qui ne la transmet pas coupe la trace.
- Les vraies décisions d'architecte sont dans le Collector : topologie agent et gateway, **tail sampling**, masquage des PII, routage par tenant, maîtrise du coût.
:::

## Le concept

### Les signaux

| Signal | Question à laquelle il répond | Exemple dans le cas voyage |
| --- | --- | --- |
| Traces | Où le temps est-il passé pour **cette** requête, et où a-t-elle échoué ? | Une réservation qui traverse API gateway, MCP server, orchestrator et GDS |
| Métriques | Comment se porte le système **en agrégé** ? | Latence p95 de `create_booking`, taux d'erreur par backend, lag du consumer Kafka |
| Logs | Que s'est-il passé exactement, avec quel détail ? | « `PRICE_CHANGED` sur l'offre X, écart de 12 EUR » |

Une **trace** est un arbre de **spans**. Un span représente une opération chronométrée : un nom, un début, une durée, un statut, un span parent, des attributs, et éventuellement des événements (une exception, un retry) et des **links** vers d'autres spans.

| Terme | Sens |
| --- | --- |
| `trace_id` | identifiant de 16 octets commun à tous les spans d'une même requête |
| `span_id` | identifiant de 8 octets d'un span ; le span suivant le reçoit comme parent |
| span kind | rôle du span : `SERVER`, `CLIENT`, `PRODUCER`, `CONSUMER`, `INTERNAL` |
| resource | ce qui émet la télémétrie : `service.name`, `service.version`, environnement, hôte, pod |
| attribut | paire clé-valeur portée par un span, une métrique ou un log |
| span link | lien vers un span d'une autre trace, utilisé quand une opération a plusieurs causes (un batch de messages) |
| exemplar | référence, portée par un point de métrique, vers une trace représentative |
| semantic conventions | les noms standard des attributs et des spans (`http.request.method`, `db.system`, `messaging.system`, `gen_ai.request.model`…) |

### Les pièces

| Pièce | Rôle | Point d'architecture |
| --- | --- | --- |
| API | interface appelée par le code pour créer spans et métriques | sans SDK installé, elle ne fait rien : une bibliothèque peut s'instrumenter sans imposer de choix |
| SDK | implémentation : sampler, processors, batching, exporters | configuré par variables d'environnement standard (`OTEL_SERVICE_NAME`, `OTEL_EXPORTER_OTLP_ENDPOINT`…) |
| Instrumentation automatique | agent ou bibliothèques qui instrumentent les frameworks sans toucher au code | couvre HTTP, JDBC, clients Kafka, gRPC ; ne voit rien du métier |
| Instrumentation manuelle | spans et attributs écrits dans le code | là où se trouve la valeur métier : étape de saga, décision, règle tarifaire |
| OTLP | protocole de transport standard, en gRPC (port 4317) ou HTTP/protobuf (port 4318) | un seul format pour les trois signaux, compris par la plupart des backends |
| Collector | processus qui reçoit, transforme et exporte la télémétrie | un pipeline `receivers` → `processors` → `exporters` par signal |

## Le problème résolu

Avant OTel, chaque APM avait son agent, son format et ses en-têtes de propagation. Trois conséquences :

1. **Verrouillage** : changer d'outil supposait de réinstrumenter tout le parc.
2. **Traces coupées** : deux services instrumentés par deux outils différents ne se comprenaient pas, et la trace s'arrêtait à la frontière.
3. **Corrélation manuelle** : chaque équipe inventait son identifiant de corrélation dans les logs, rarement propagé jusqu'au bout.

OTel règle les trois par la standardisation : une API commune, un protocole commun (OTLP), un format de propagation commun (W3C Trace Context), des noms d'attributs communs (semantic conventions). Le choix du backend devient une décision de configuration, réversible.

## Comment ça marche

### Le pipeline, de l'application au backend

[![Pipeline OpenTelemetry : trois applications instrumentées (booking-service avec l'agent Java, MCP server avec Spring Boot et Micrometer, disruption-agent avec le SDK et des spans manuels) envoient en OTLP vers un Collector agent par nœud, qui transmet en OTLP à un Collector gateway central (load balancing par trace_id, tail sampling, masquage des PII, routage par tenant, quotas), lequel exporte vers les backends : traces (Tempo, Jaeger), métriques (Prometheus, Mimir), logs (Loki, Elastic) et un APM du marché.](/img/schemas/otel-pipeline.drawio.svg)](pathname:///img/schemas/otel-pipeline.drawio.svg)

*Le code ne dépend que de l'API ; la politique (échantillonnage, masquage, destination) vit dans les Collectors.*

1. **Dans l'application**, le SDK crée les spans, les métriques et les logs, les regroupe en lots et les exporte en OTLP.
2. **Le Collector agent**, au plus près des applications (un par nœud Kubernetes en DaemonSet, ou en sidecar), absorbe les pics, ajoute les attributs de l'infrastructure (pod, namespace, nœud) et relaie.
3. **Le Collector gateway**, central, applique les règles d'entreprise : échantillonnage en fin de trace, masquage, routage, quotas.
4. **Les backends** stockent et affichent. Le même flux peut partir vers plusieurs destinations, ce qui facilite une migration d'outil.

Un Collector se configure en YAML. Exemple de gateway qui garde toutes les erreurs, toutes les traces lentes et un échantillon du reste :

```yaml
receivers:
  otlp:
    protocols:
      grpc:
        endpoint: 0.0.0.0:4317
      http:
        endpoint: 0.0.0.0:4318

processors:
  memory_limiter:
    check_interval: 1s
    limit_percentage: 80
    spike_limit_percentage: 20
  tail_sampling:
    decision_wait: 10s
    policies:
      - name: erreurs
        type: status_code
        status_code: {status_codes: [ERROR]}
      - name: lentes
        type: latency
        latency: {threshold_ms: 2000}
      - name: echantillon
        type: probabilistic
        probabilistic: {sampling_percentage: 5}
  batch: {}

exporters:
  otlp/traces:
    endpoint: tempo:4317

service:
  pipelines:
    traces:
      receivers: [otlp]
      processors: [memory_limiter, tail_sampling, batch]
      exporters: [otlp/traces]
```

Les seuils (2 s, 5 %, 10 s d'attente) sont des points de départ à calibrer sur le trafic réel. Le processor `tail_sampling` fait partie de la distribution *contrib* du Collector, pas de la distribution *core*.

### La propagation du contexte

[![Propagation du contexte : l'assistant appelle l'API gateway puis booking-service avec l'en-tête traceparent ; booking-service publie sur le topic Kafka booking.confirmed en mettant le contexte dans un header ; le consumer notification le relit au poll. Le format traceparent contient version, trace_id, span parent et flags. Pour un message unitaire, le span du consumer est enfant du span producer ; pour un traitement par lot, un span par batch est relié à chaque message par un span link. Un maillon qui ne propage pas (MQ legacy, batch, ETL) coupe la trace en deux.](/img/schemas/otel-propagation.drawio.svg)](pathname:///img/schemas/otel-propagation.drawio.svg)

*Chaque saut extrait le contexte entrant, crée son span, puis injecte le contexte sortant.*

| Transport | Où voyage le contexte | Qui s'en charge |
| --- | --- | --- |
| HTTP, gRPC | en-tête W3C `traceparent` (et `tracestate`) | instrumentation automatique des clients et serveurs |
| Kafka | headers du record | instrumentation des clients Kafka : injection au `send`, extraction au `poll` |
| JMS, MQ | propriétés du message, si le broker et le client les transportent | à vérifier composant par composant ; souvent à ajouter dans le bridge |
| Batch, fichiers | aucun support natif | identifiant de corrélation métier, ou span link reconstruit à partir d'un identifiant stocké |

Côté consumer, deux modèles :

- **Span enfant** du span producer quand un message déclenche un traitement : la trace reste continue du clic à la notification.
- **Span link** quand un traitement regroupe plusieurs messages (batch, agrégation) : un span ne peut avoir qu'un parent, mais il peut porter plusieurs links.

Le **baggage** (W3C Baggage) transporte en plus des paires clé-valeur métier, comme `tenant=acme`. Il voyage en clair dans les en-têtes, y compris vers des tiers : jamais de donnée sensible, et le filtrer à la sortie du système d'information.

### L'échantillonnage

| Stratégie | Où se prend la décision | Avantage | Limite |
| --- | --- | --- | --- |
| Head sampling | au début de la trace, dans le SDK (`parentbased_traceidratio`) | simple, ne coûte rien en aval | décide avant de savoir si la requête échoue : les erreurs rares se perdent |
| Tail sampling | dans le Collector gateway, une fois la trace complète | garde 100 % des erreurs et des traces lentes | tous les spans d'une trace doivent atteindre la même instance : load balancing par `trace_id`, mémoire tampon |
| Les deux | head large (par exemple 50 %) puis tail | réduit le volume avant la gateway | réglage en deux endroits |

Le sampler `ParentBased` est indispensable : un service respecte la décision prise en amont, sinon une trace est gardée à moitié.

### En Java et Spring

**Agent Java, sans modifier le code :**

```bash
java -javaagent:opentelemetry-javaagent.jar \
     -Dotel.service.name=booking-service \
     -Dotel.exporter.otlp.endpoint=http://otel-collector:4318 \
     -Dotel.traces.sampler=parentbased_traceidratio \
     -Dotel.traces.sampler.arg=0.5 \
     -jar booking-service.jar
```

L'agent instrumente Spring MVC, les clients HTTP, JDBC et les clients Kafka, avec propagation dans les headers. Les mêmes réglages existent en variables d'environnement (`OTEL_SERVICE_NAME`…), plus pratiques en GitOps.

**Spring Boot 3**, deux voies :

| Voie | Principe | Quand la choisir |
| --- | --- | --- |
| Micrometer Tracing + bridge OTel + exporter OTLP | l'API d'observation de Spring, exportée au format OTel | équipe déjà sur Micrometer et Actuator, instrumentation native de Spring |
| Starter Spring Boot d'OpenTelemetry | l'instrumentation OTel configurée comme un starter | parc multi-frameworks à homogénéiser, sans agent |

**Spans métier manuels**, là où l'automatique ne voit rien :

```java
Span span = tracer.spanBuilder("booking.reprice")
    .setAttribute("offer.id", offerId)
    .setAttribute("pricing.source", "ndc")
    .startSpan();
try (Scope scope = span.makeCurrent()) {
    return pricing.reprice(offerId);
} catch (PriceChangedException e) {
    span.addEvent("price_changed");
    throw e;
} catch (Exception e) {
    span.recordException(e);
    span.setStatus(StatusCode.ERROR);
    throw e;
} finally {
    span.end();
}
```

Un `PRICE_CHANGED` est un résultat métier attendu, pas une erreur technique : il se trace en événement, sans statut `ERROR`. Sinon le tail sampling garde toutes ces traces et les alertes d'erreur deviennent du bruit.

## Application : la plateforme de voyage

### Le parcours tracé

| Étape | Span | Attributs utiles |
| --- | --- | --- |
| Appel de l'assistant | `SERVER` sur le MCP server (`tools/call create_booking`) | outil, tenant, statut du contrat (`PENDING_APPROVAL`, `CONFIRMED`) |
| Contrôle d'idempotence | `CLIENT` vers Postgres | `db.system`, hit ou miss (pas la clé elle-même en métrique) |
| Repricing | `CLIENT` HTTP vers le pricing, puis span métier `booking.reprice` | source tarifaire, écart de prix en événement |
| Saga | un span par étape de workflow (hold, paiement, ticketing) | étape, tentative, compensation déclenchée |
| Publication | `PRODUCER` vers `booking.confirmed` | `messaging.system=kafka`, `messaging.destination.name` |
| Notification | `CONSUMER` enfant du producer | délai entre publication et traitement |

La partie propre aux appels de modèle et aux tool calls (spans `chat` et `execute_tool`, tokens, coût par tâche) est détaillée dans [Observabilité des agents](./observabilite-agents.md).

### Les décisions

| Sujet | Décision | Justification |
| --- | --- | --- |
| Topologie | Collector agent par nœud, gateway centrale en pool | l'agent absorbe les pics ; la gateway porte les règles communes et le tail sampling |
| Échantillonnage | tail : 100 % des erreurs, 100 % des traces au-delà de 2 s, 100 % des écritures (`create_booking`), 5 % du reste | une réservation est rare et coûteuse à diagnostiquer ; une recherche est fréquente et peu risquée |
| PII | masquage dans la gateway : nom du passager, email, numéro de passeport, moyen de paiement | défense en profondeur : même si une équipe trace trop, la donnée ne quitte pas la gateway |
| Multi-tenant | `tenant` en attribut de resource, routage et quotas par tenant dans la gateway | un client bruyant ne sature pas le budget des autres |
| Legacy TIBCO EMS | le bridge recopie `traceparent` dans une propriété du message ; à défaut, span link reconstruit à partir du numéro de réservation | sans cela, la trace s'arrête au premier système existant |
| Rétention | traces : quelques jours ; métriques : longues ; audit des écritures : hors OTel, dans un journal dédié | la télémétrie sert au diagnostic, pas à la preuve |

## Compromis et alternatives

| Option | Avantages | Inconvénients | Quand la choisir |
| --- | --- | --- | --- |
| OTel + Collector + backends open source | pas de verrouillage, coût maîtrisé, un seul standard | plusieurs composants à opérer (Collector, stockage, Grafana) | parc hétérogène, équipe plateforme en place |
| OTel + APM du marché en backend | instrumentation standard, analyse clé en main | coût à l'ingestion à surveiller | besoin d'outillage avancé sans opérer le stockage |
| Agent propriétaire d'un APM | mise en route la plus rapide, fonctions exclusives | verrouillage, propagation propre à l'outil aux frontières | périmètre restreint, contrat déjà en place |
| Micrometer seul (métriques) + logs corrélés | simple, natif Spring | pas de trace distribuée : on voit qu'il y a un problème, pas où | petit système, peu de sauts réseau |
| Export direct de l'application vers le backend, sans Collector | moins de composants | politique (masquage, sampling, routage) dispersée dans chaque service, redéploiement à chaque changement | prototype, PoC |

## Pièges

| Piège | Conséquence | Correction |
| --- | --- | --- |
| Identifiant unique en label de métrique (`user_id`, `pnr`, `idempotency_key`) | explosion de la cardinalité, coût et lenteur du backend de métriques | identifiants dans les attributs de spans ; métriques sur des dimensions bornées |
| Un maillon qui ne propage pas (bridge MQ, thread pool, appel asynchrone) | trace coupée, diagnostic impossible au-delà | tester la propagation de bout en bout en recette ; propager le contexte dans les exécuteurs asynchrones |
| Tail sampling sans load balancing par `trace_id` | chaque instance de gateway voit une partie de la trace et décide au hasard | `loadbalancing` exporter devant les gateways, routé par `trace_id` |
| Erreurs métier attendues marquées `ERROR` | bruit dans les alertes, traces inutiles conservées | statut `ERROR` pour les erreurs techniques ; événement ou attribut pour les résultats métier |
| PII dans les attributs et les logs | fuite vers un outil tiers, sujet RGPD | règles de nommage, masquage dans la gateway, revue des attributs |
| Baggage utilisé comme un contexte métier riche | données en clair dans les en-têtes, propagées vers des tiers | baggage minimal et filtré en sortie |
| Versions des semantic conventions non épinglées | dashboards cassés après une mise à jour qui renomme un attribut | épingler les versions, migrer de façon planifiée |
| Collector sans `memory_limiter` | arrêt brutal du Collector lors d'un pic | `memory_limiter` en premier processor, dimensionnement et autoscaling |

## Questions d'architecte

1. **Quelle différence entre OpenTelemetry et Jaeger ou Prometheus ?** OTel instrumente et transporte ; Jaeger, Tempo et Prometheus stockent et affichent. OTel rend le backend interchangeable.
2. **Comment suivre une requête à travers Kafka ?** Le producer injecte `traceparent` dans les headers du record, le consumer l'extrait : span enfant pour un message unitaire, span link pour un batch.
3. **Head ou tail sampling ?** Tail pour garder toutes les erreurs et les traces lentes, au prix d'une gateway avec load balancing par `trace_id` ; head pour réduire le volume en amont.
4. **Pourquoi un Collector plutôt qu'un export direct ?** Découplage du backend, masquage centralisé, sampling, routage par tenant, résilience (batch, retry, mémoire tampon), changement de politique sans redéployer les applications.
5. **Comment éviter que l'observabilité devienne une fuite de données ?** Règles de nommage des attributs, masquage dans la gateway, baggage minimal, rétention courte des traces, audit des écritures hors de la télémétrie.

## Voir aussi

- [Observabilité des agents](./observabilite-agents.md) : conventions GenAI, tokens, coût par tâche, SLO d'un système agentique.
- [Agents et Kafka](../integration/agents-kafka.md) : headers, outbox et audit dans une architecture événementielle.
- [Exécution durable avec Temporal](../integration/execution-durable-temporal.md) : tracer les étapes d'une saga.
- [Intégration d'un MCP server](../protocoles/integration-mcp-server.md) : une seule trace de l'appel MCP au backend.
- [Gouvernance, audit et multi-tenancy](../securite-identite/gouvernance-audit-multitenancy.md) : la différence entre télémétrie et audit.

## Sources

- [Documentation OpenTelemetry](https://opentelemetry.io/docs/)
- [Spécification OpenTelemetry](https://opentelemetry.io/docs/specs/otel/)
- [Semantic conventions](https://opentelemetry.io/docs/specs/semconv/)
- [OpenTelemetry Collector](https://opentelemetry.io/docs/collector/)
- [Agent Java OpenTelemetry](https://opentelemetry.io/docs/zero-code/java/agent/)
- [Tail sampling processor (collector-contrib)](https://github.com/open-telemetry/opentelemetry-collector-contrib/tree/main/processor/tailsamplingprocessor)
- [W3C Trace Context](https://www.w3.org/TR/trace-context/)
- [W3C Baggage](https://www.w3.org/TR/baggage/)
