---
title: Architecture C4
sidebar_label: Architecture C4
sidebar_position: 2
description: "Vues C4 de l'assistant de voyage IA : contexte, containers et composants, interfaces agent-ready et livrables d'architecture (vues C4, ADR)."
---

# Architecture C4

L'architecture de l'assistant de voyage IA se décrit en vues C4 : le contexte du système, puis ses containers et leurs responsabilités.

:::tip En bref
- L'assistant converse et propose, la plateforme décide, exécute et enregistre.
- La lecture passe d'abord par le Search cache, les écritures passent par l'Orchestrator.
- Une interface agent-ready décrit aussi les erreurs, les effets de bord et quand ne pas utiliser un outil.
- Trois ADR pour commencer : exposition des capacités, sécurité et délégation, fiabilité transactionnelle.
:::

## Contexte (C4 niveau 1)

[![Diagramme de contexte C4 de l'assistant de voyage IA. Éléments : Voyageur et Agent humain (personnes), Plateforme de voyage agent-ready (le système qu'on conçoit), Assistant IA externe, Suppliers (compagnies, hôtels via GDS ou NDC), Payment (PSP) et Identity provider (systèmes externes). Relations : le voyageur fait une demande à l'assistant ; l'assistant appelle les capacités de la plateforme par MCP, A2A ou REST ; la plateforme réserve auprès des suppliers, paie via Payment, valide les tokens auprès de l'identity provider et escalade les edge cases vers l'agent humain ; l'assistant obtient le consentement du voyageur auprès de l'identity provider par OAuth2 / OIDC](/img/schemas/voyage-c4-contexte.drawio.svg)](pathname:///img/schemas/voyage-c4-contexte.drawio.svg)

*Diagramme de contexte C4 : l'assistant converse et propose, la plateforme décide, exécute et enregistre.*

## Les composants

1. **Assistant externe** : interface conversationnelle et agent qui dialogue avec le voyageur.
2. **Agent interface** : découverte des outils, contrats et capacités (MCP, A2A, REST).
3. **API gateway et sécurité** : authentification, autorisation, quotas, contrôle des accès.
4. **Orchestrator** : coordination des appels, état, enchaînement des étapes, reprise.
5. **Services métier** : search, pricing, booking, change, cancel, payment.
6. **Systems of record** : sources de vérité de l'inventaire, des tarifs et des dossiers.
7. **Observabilité et gouvernance** : traces, métriques, audit, evals, supervision.

[![Diagramme de containers C4 de la plateforme de voyage agent-ready. Éléments : l'Assistant IA externe (système externe) ; dans la plateforme, API gateway, Agent interface (MCP server, A2A server, tool registry), Orchestrator, les services Search, Pricing, Booking, Payment et Servicing, Observabilité et gouvernance (containers), Search cache et Systems of record (stockages). Relations : l'assistant appelle les outils de la gateway par MCP ou A2A ; la gateway transmet l'appel authentifié à l'agent interface ; l'agent interface lit d'abord le Search cache et confie les écritures à l'orchestrator ; l'orchestrator appelle chacun des cinq services ; Servicing s'appuie sur les Systems of record, source de vérité ; la gateway, l'agent interface et l'orchestrator émettent traces et audit vers Observabilité et gouvernance](/img/schemas/voyage-c4-conteneurs.drawio.svg)](pathname:///img/schemas/voyage-c4-conteneurs.drawio.svg)

*Diagramme de containers C4 : la lecture passe d'abord par le Search cache, les écritures passent par l'Orchestrator.*

## Interfaces agent-ready

- Qu'est-ce qui rend une API réellement utilisable par un agent, au-delà de l'accès HTTP ?
- Comment décrire paramètres, résultats, erreurs et effets de bord d'un outil ?
- Une bonne description d'outil dit aussi **quand ne pas l'utiliser**, et cache le routage entre plusieurs API derrière une seule capacité métier.
- Comment versionner les contrats sans casser les clients ?
- Quand exposer une API directement, quand passer par un serveur MCP, quand envisager A2A ? Voir la fiche [A2A](../protocoles/a2a.md).

## Les livrables

- **Vues C4** : system context, containers, components clés.
- **Trois ADR** pour commencer :
  1. *Exposition des capacités* : API directe, MCP ou les deux.
  2. *Sécurité et délégation* : modèle d'identité et d'autorisation entre l'assistant externe et la plateforme.
  3. *Fiabilité transactionnelle* : orchestration, idempotence et compensation des réservations.

Chaque ADR suit le même plan : contexte, décision, options, avantages et inconvénients, risques, conséquences, conditions de réexamen.

## Voir aussi

- [Portfolio](../portfolio/index.md) : les ADR du cas voyage.
- [Patterns multi-agent](../fondamentaux/patterns-multi-agent.md).
- [Vue d'ensemble du cas d'usage](./index.md)
- [Booking saga](./booking-saga.md)
- [Sécurité et délégation](./securite.md)
- [Exigences non fonctionnelles](./exigences.md)
- [A2A](../protocoles/a2a.md)
- [mTLS](../securite-identite/mtls.md)
- [Deterministic simulation testing](../fiabilite-evals/deterministic-simulation-testing.md)
