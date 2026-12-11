---
title: "OpenTelemetry, de zéro à hero, avec un lab Grafana LGTM"
authors: mohamed
tags: [fiabilite, integration]
---

La fiche [OpenTelemetry, de zéro à hero](/docs/fiabilite-evals/opentelemetry) monte en neuf niveaux, des concepts jusqu'aux décisions d'architecture. Elle s'appuie sur un lab qui tourne : trois services Spring Boot instrumentés par l'agent Java, un topic Kafka et l'image `grafana/otel-lgtm`.

<!-- truncate -->

Au programme, avec les captures Grafana du lab : une trace sur trois services à travers HTTP et Kafka, un span métier en erreur, un prix modifié tracé en événement, un compteur métier dans Prometheus, des logs Loki reliés à leur trace, des requêtes TraceQL, la service map et le dashboard RED. Puis le Collector en production : tail sampling, masquage des PII, trois voies d'instrumentation (agent, Micrometer, starter Spring) et gouvernance des noms d'attributs. Le code du lab est dans [labs/otel-lgtm](https://github.com/KaabiMohamed/my-agentic-architect-blog/tree/main/labs/otel-lgtm).
