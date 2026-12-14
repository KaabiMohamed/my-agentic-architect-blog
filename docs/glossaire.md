---
title: Glossaire
sidebar_position: 1
description: Les termes de l'architecture agentique et de l'intégration utilisés sur le site, avec une définition courte et la fiche qui les détaille.
---

# Glossaire

Les termes techniques restent en anglais sur ce site (voir les conventions de la [vue d'ensemble](index.md)). Chaque entrée donne une définition courte et renvoie à la fiche qui détaille le terme.

## A

- **A2A (Agent2Agent)** : Protocole ouvert d'échange entre agents de systèmes différents : un agent publie une Agent Card qui décrit ses capacités, un autre lui délègue une tâche et en suit l'avancement. Voir [A2A](protocoles/a2a.md).
- **ACP (Agentic Commerce Protocol)** : Protocole ouvert maintenu par OpenAI et Stripe qui standardise l'achat mené par un agent IA chez un marchand : checkout session (create, update, complete, cancel) et paiement délégué par un token à usage unique, borné par une allowance. Le marchand reste merchant of record. À ne pas confondre avec l'Agent Communication Protocol d'IBM, fusionné dans A2A. Voir [ACP](protocoles/acp.md).
- **ADR (Architecture Decision Record)** : Document court qui consigne une décision d'architecture : contexte, options, décision, conséquences. Voir [ADR](conception/adr.md) et le [portfolio](portfolio/index.md).
- **Agent** : Système où un LLM décide lui-même, à chaque tour, de l'étape suivante (appeler un outil, répondre, s'arrêter) dans une boucle. S'oppose au workflow, où le code fixe l'enchaînement. Voir [agent ou workflow](fondamentaux/agent-ou-workflow.md).
- **Agent loop** : La boucle d'un agent : appel au modèle, exécution des tool calls demandés, réinjection des résultats, jusqu'à une réponse finale ou une limite. Voir [agent loop et harness](fondamentaux/agent-loop-et-harness.md).
- **Approval out-of-band** : Accord de l'utilisateur obtenu hors de la conversation avec le modèle (notification, écran de confirmation), pour qu'un modèle ne puisse pas s'auto-approuver. Voir [intégration d'un MCP server](protocoles/integration-mcp-server.md).
- **arc42** : Gabarit de documentation d'architecture en 12 sections, des objectifs aux risques. Voir [arc42](conception/arc42.md).
- **Architecte d'entreprise (enterprise architect)** : Architecte qui répond de la cohérence du portefeuille de l'entreprise (capacités, applications, données, technologies) sur 3 à 5 ans. Il fixe les principes, les standards, les cartographies et la feuille de route, et cadre les initiatives confiées aux architectes solution. En France, on parle aussi d'urbaniste du SI. Voir [Architecte d'entreprise](conception/architecte-entreprise.md).
- **Architecte logiciel (software architect)** : Architecte d'un système : sa structure interne, ses attributs de qualité et ses décisions techniques, au plus près du code (ADR, vues C4 de niveaux 2 et 3, fitness functions). Le rôle est souvent tenu par un staff ou principal engineer. Voir [Architecte logiciel](conception/architecte-logiciel.md).
- **Architecte solution (solution architect)** : Architecte d'une solution qui traverse plusieurs systèmes, entre les garde-fous de l'architecture d'entreprise et la conception détaillée des équipes ; il présente ses choix à l'architecture board et les consigne en ADR. Voir [Architecte solution](conception/architecte-solution.md).
- **Architecte technique** : En France, architecte du socle sur lequel tournent les systèmes : hébergement ou cloud, réseau, middleware, sécurité, haute disponibilité et reprise. Voisin de l'architecte logiciel, qui conçoit la structure interne d'un système, mais pas synonyme. Voir l'encadré de la fiche [Architecte logiciel](conception/architecte-logiciel.md).
- **Architectural runway** : Dans SAFe, l'avance d'architecture et d'infrastructure (code, composants, plateforme) qui permet de livrer les prochaines features sans refonte. Elle s'étend par des enablers et s'use à chaque livraison.
- **ART (Agile Release Train)** : Dans SAFe, un train de 5 à 12 équipes agiles qui planifient, livrent et font la démo ensemble, au rythme d'un PI. Son architecte est le System Architect.
- **AsyncAPI** : Spécification qui décrit les API événementielles (canaux, messages, schémas), l'équivalent d'OpenAPI pour Kafka et les brokers. Voir [agents et Kafka](integration/agents-kafka.md).

## C

- **C4 (modèle)** : Quatre niveaux de schémas d'architecture logicielle : contexte, containers, components, code. Voir [C4](conception/c4.md).
- **CIBA (Client-Initiated Backchannel Authentication)** : Flux OpenID où le client demande l'authentification ou le consentement de l'utilisateur sur un autre appareil, sans redirection. Utile pour une approval out-of-band. Voir [identité des agents](securite-identite/identite-agents-delegation.md).
- **Compensation** : Action métier qui annule l'effet d'une étape déjà réussie d'une saga (annuler une réservation, rembourser). Voir [booking saga](cas-usage-voyage/booking-saga.md).
- **Confused deputy** : Un composant avec des droits élevés est amené à les utiliser pour le compte de quelqu'un qui ne les a pas. Risque central pour un MCP server. Voir [sécurité et autorisation MCP](securite-identite/mcp-authorization.md).
- **Context engineering** : Choisir ce qui entre dans la context window du modèle à chaque appel (instructions, outils, historique, documents, résultats) et dans quel budget. Voir [context engineering et RAG](fondamentaux/rag-context-engineering.md).
- **Context window** : Quantité de tokens qu'un modèle peut lire en un appel : instructions, historique, outils et documents compris.

## D

- **DDD (Domain-Driven Design)** : Approche de conception centrée sur le domaine métier : bounded contexts, langage omniprésent, agrégats. Voir [DDD stratégique](conception/ddd-strategique.md) et [DDD tactique](conception/ddd-tactique.md).
- **Dead letter topic** : Topic où l'on range les messages qu'un consommateur n'a pas pu traiter après ses retries, pour analyse et rejeu. Voir [agents et Kafka](integration/agents-kafka.md).
- **Deterministic simulation testing** : Tester un système en simulant son environnement de façon reproductible (horloge, réseau, pannes) pour rejouer exactement un scénario. Voir la [fiche](fiabilite-evals/deterministic-simulation-testing.md).

## E

- **Evals** : Jeux de test et mesures de la qualité d'un système à base de LLM : assertions déterministes, LLM-as-judge, métriques métier. Voir [evals et LLM-as-judge](fiabilite-evals/evals-llm-as-judge.md).
- **Event sourcing** : Stocker la suite des événements d'un agrégat plutôt que son état courant ; l'état se recalcule en les rejouant. Voir la [fiche event sourcing](fiches-patterns/event-sourcing.md).
- **Event storming** : Atelier collaboratif qui reconstitue un processus métier à partir de ses événements de domaine. Voir la [fiche](conception/event-storming.md).
- **Enabler** : Dans SAFe, un élément de backlog qui ne livre pas de fonctionnalité au client mais prépare les suivantes : exploration, architecture, infrastructure ou conformité. Il existe au niveau epic, capability, feature et story.
- **Excessive agency** : Un agent dispose de plus d'outils, de droits ou d'autonomie que sa tâche ne l'exige. Voir le [threat model voyage](portfolio/threat-model-voyage.md).

## F

- **Facets** : Dimensions de filtrage d'un catalogue (marque, taille, prix) avec le nombre de résultats par valeur, utilisées par un agent pour guider la recherche. Voir [recherche de produits](cas-usage-ecommerce/recherche-produits.md).

## G

- **Guardrails** : Contrôles autour du modèle (validation d'entrée et de sortie, règles métier, escalade) qui bornent ce qu'il peut faire. Voir [guardrails et escalade](securite-identite/guardrails-et-escalade.md).

## H

- **Harness** : Le code autour du modèle qui exécute l'agent loop : appels au modèle, exécution des outils, gestion du contexte, limites. Voir [agent loop et harness](fondamentaux/agent-loop-et-harness.md).
- **Human in the loop** : Une personne valide, corrige ou prend le relais à un point précis du processus (approval, escalade).

## I

- **Idempotency key** : Identifiant fourni par l'appelant pour qu'une même requête rejouée ne produise l'effet qu'une seule fois. Voir [outbox et idempotence](conception/outbox-idempotence.md) et [interfaces agent-ready](protocoles/interfaces-agent-ready.md).

## L

- **Listen to yourself** : Un service publie l'événement d'abord, puis met à jour sa propre base en le consommant lui-même : une seule écriture, au prix du read-your-writes. Voir la [fiche](fiches-patterns/listen-to-yourself.md).
- **LLM-as-judge** : Utiliser un modèle pour noter les sorties d'un autre selon une rubrique. Utile mais biaisé : à calibrer sur des annotations humaines. Voir [evals et LLM-as-judge](fiabilite-evals/evals-llm-as-judge.md).

## M

- **MCP (Model Context Protocol)** : Protocole ouvert qui permet à une application à base de LLM de découvrir et d'appeler des outils, ressources et prompts exposés par un MCP server. Voir [interfaces agent-ready](protocoles/interfaces-agent-ready.md) et [intégration d'un MCP server](protocoles/integration-mcp-server.md).
- **mTLS (mutual TLS)** : TLS où le client présente aussi un certificat : les deux parties s'authentifient. Voir [mTLS](securite-identite/mtls.md).
- **Multi-tenancy** : Un même système sert plusieurs clients (tenants) en isolant leurs données, quotas et configurations. Voir [gouvernance, audit et multi-tenancy](securite-identite/gouvernance-audit-multitenancy.md).

## O

- **Observabilité** : Capacité à comprendre l'état d'un système à partir de ses traces, métriques et logs. Pour un agent : spans par appel au modèle et par tool call, coût et tokens. Voir [observabilité des agents](fiabilite-evals/observabilite-agents.md).
- **OpenTelemetry** : Standard ouvert de production et de transport des traces, métriques et logs (API, SDK, protocole OTLP, Collector), avec des conventions sémantiques, dont certaines dédiées à l'IA générative. Voir [OpenTelemetry](fiabilite-evals/opentelemetry.md) et [observabilité des agents](fiabilite-evals/observabilite-agents.md).
- **Orchestration et chorégraphie** : Orchestration : un coordinateur central pilote les étapes. Chorégraphie : chaque service réagit aux événements des autres, sans chef d'orchestre. Voir l'[ADR-004](portfolio/adr-004-orchestration-durable.md).
- **Outbox (pattern)** : Écrire l'événement à publier dans la même transaction que la donnée métier, puis le publier de façon asynchrone, pour ne jamais perdre ni inventer d'événement. Voir la [fiche transactional outbox](fiches-patterns/outbox.md) et sa [mise en œuvre](conception/outbox-idempotence.md).

## P

- **Prompt injection** : Des instructions cachées dans une entrée (message, page web, email, résultat d'outil) détournent le comportement du modèle. Indirecte quand elles viennent d'un contenu tiers. Voir [prompt injection et exfiltration](securite-identite/prompt-injection.md).
- **Prompt registry** : Référentiel versionné des prompts, avec revue et déploiement comme du code. Voir la [fiche](fondamentaux/prompt-registry.md).
- **PI (Planning Interval) et PI Planning** : Dans SAFe, le PI (Program Increment avant la version 6.0) est le cycle de 8 à 12 semaines d'un ART. Le PI Planning est l'événement de deux jours où toutes les équipes planifient ensemble ; l'architecte y présente la vision d'architecture le premier jour.

## R

- **RAG (Retrieval-Augmented Generation)** : Récupérer des documents pertinents et les placer dans le contexte du modèle pour qu'il réponde à partir d'eux. Voir [context engineering et RAG](fondamentaux/rag-context-engineering.md).
- **Reranking** : Second tri, plus précis et plus coûteux, des documents remontés par une première recherche.

## S

- **Saga** : Transaction longue découpée en étapes locales, chacune avec sa compensation en cas d'échec d'une étape suivante. Voir [booking saga](cas-usage-voyage/booking-saga.md) et [checkout saga](cas-usage-ecommerce/checkout-saga.md).
- **Schema registry** : Référentiel des schémas de messages (Avro, Protobuf, JSON Schema) qui contrôle leur compatibilité entre versions.
- **Signal (Temporal)** : Message envoyé de l'extérieur à un workflow en cours, par exemple l'approval d'un utilisateur. Voir [exécution durable](integration/execution-durable-temporal.md).
- **Span** : Une unité de travail chronométrée dans une trace distribuée (un appel au modèle, un tool call, une requête HTTP).
- **STRIDE** : Classification des menaces : Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege. Voir le [threat model voyage](portfolio/threat-model-voyage.md).
- **Structured outputs** : Contraindre la sortie du modèle à un schéma (JSON Schema) pour qu'elle soit lisible par le code. Voir la [fiche](fondamentaux/structured-outputs.md).
- **Subagent** : Agent lancé par un autre agent avec son propre contexte, pour une sous-tâche. Voir [sessions et subagents](fondamentaux/sessions-et-subagents.md).

## T

- **TOGAF** : Cadre d'architecture d'entreprise de l'Open Group, organisé autour d'un cycle (ADM) et de la gouvernance d'architecture. Voir [TOGAF](conception/togaf.md).
- **Temporal** : Moteur d'exécution durable : le code d'un workflow est rejoué à partir de son historique d'événements après une panne. Voir [exécution durable](integration/execution-durable-temporal.md).
- **Threat model** : Analyse structurée de ce qu'il faut protéger, contre qui, par quels chemins, et des contrôles en place. Voir le [threat model voyage](portfolio/threat-model-voyage.md).
- **Token** : Selon le contexte, unité de texte lue par un modèle (le coût et la context window se comptent en tokens), ou jeton d'accès OAuth.
- **Token exchange (RFC 8693)** : Échanger un token contre un autre, plus étroit (audience et scopes réduits), en gardant la trace de l'acteur qui agit pour l'utilisateur. Voir [identité des agents](securite-identite/identite-agents-delegation.md).
- **TOM (target operating model)** : Description de la façon dont l'entreprise délivrera sa valeur à un horizon daté, sur six dimensions : processus, organisation, localisations, information, fournisseurs, système de pilotage. Voir [Target operating model](conception/target-operating-model.md).
- **Tool call** : Demande structurée du modèle d'exécuter un outil avec des arguments ; c'est le harness, pas le modèle, qui l'exécute.
- **Tool contract** : Description d'un outil exposé à un agent : nom, description, schéma d'entrée et de sortie, erreurs, garanties (idempotence, approval). Voir [interfaces agent-ready](protocoles/interfaces-agent-ready.md).
- **Tool poisoning** : Une description d'outil malveillante contient des instructions qui détournent le modèle. Voir [sécurité et autorisation MCP](securite-identite/mcp-authorization.md).
- **Trust boundary** : Frontière entre deux zones de confiance différentes ; chaque donnée qui la traverse doit être authentifiée et validée. Voir le [threat model voyage](portfolio/threat-model-voyage.md).

## U

- **UCP (Universal Commerce Protocol)** : Standard ouvert de commerce agentique : le marchand publie un profil sur `/.well-known/ucp`, la platform (agent, app) négocie les capabilities (catalog, cart, checkout, order) et passe commande sans intégration dédiée ; le paiement passe par des payment handlers, la reprise par l'humain par un `continue_url`. Voir [UCP](protocoles/ucp.md).

## W

- **Workflow** : Enchaînement d'étapes fixé par le code, même si certaines étapes appellent un LLM. Prévisible et testable. Voir [agent ou workflow](fondamentaux/agent-ou-workflow.md).
- **Workload identity** : Identité propre à un service ou un agent (et non à une personne), prouvée par un certificat ou un token émis par la plateforme. Voir [identité des agents](securite-identite/identite-agents-delegation.md).
