---
slug: /cas-usage-voyage
sidebar_position: 3
title: Cas d'usage voyage
---

# Cas d'usage fil rouge : un assistant de voyage IA

Les sujets du parcours sont appliqués à un même système : un **assistant de voyage IA** de niveau entreprise. Ce domaine concentre presque toutes les difficultés de l'agentique : offres périssables, prix en temps réel, transactions engageantes, paiement, données personnelles et coût des requêtes.

**Le principe directeur :** l'agent interprète et propose, le system of record décide, exécute et enregistre. Un humain reste dans la boucle pour les actions sensibles.

## Le domaine en bref

| Notion | Ce qu'il faut savoir |
| --- | --- |
| Chaîne de distribution | Fournisseurs (compagnies, hôtels), GDS et agrégateurs, agences en ligne (OTA), agences de voyage d'affaires (TMC), et maintenant les assistants IA. |
| NDC, EDIFACT | Deux standards d'échange avec les compagnies : EDIFACT, historique, et NDC, basé sur XML et des offres plus riches. |
| PNR | Le dossier de réservation : voyageurs, segments, billets, historique des modifications. |
| Offre périssable | Pas de produit fixe : l'offre est calculée à la volée (dates, fare family, ancillaries) et expire. |
| Servicing | L'après-vente : modifications, annulations, remboursements, gestion des perturbations. Un sujet de premier rang, pas un ajout. |
| Look-to-book | Le ratio entre recherches et réservations. Des agents qui interrogent tout le marché le font exploser, ainsi que le coût des LLM. |

**MCP simplifie la connexion, pas la complexité du voyage.** Exposer un outil MCP à un agent ne règle ni l'agrégation du contenu, ni les règles tarifaires, ni le servicing, ni le coût des recherches. Cette logique reste dans les systems of record.

## Le scénario de référence

1. Un assistant IA externe reçoit une demande du voyageur.
2. Il découvre les capacités exposées par la plateforme de voyage.
3. Il appelle des outils pour rechercher des options.
4. Il obtient des prix et vérifie leur validité.
5. Il engage une réservation après les validations nécessaires, dont la confirmation explicite du voyageur.
6. Il gère les erreurs, les modifications et les annulations.
7. La plateforme garde le contrôle des règles métier, des autorisations et des opérations sensibles.

**Déploiement progressif :** la lecture d'abord (search, pricing), les opérations engageantes ensuite.

[![C4 niveau 1 : le voyageur parle à un assistant IA externe, qui appelle la plateforme de voyage par MCP, A2A ou REST ; la plateforme s'appuie sur les fournisseurs, le paiement et l'identity provider, et escalade les edge cases vers un conseiller](/img/schemas/voyage-c4-contexte.drawio.svg)](pathname:///img/schemas/voyage-c4-contexte.drawio.svg)

*Le contexte : l'assistant converse et propose, la plateforme décide, exécute et enregistre.*

## Les composants

1. **Assistant externe** : interface conversationnelle et agent qui dialogue avec le voyageur.
2. **Agent interface** : découverte des outils, contrats et capacités (MCP, A2A, REST).
3. **API gateway et sécurité** : authentification, autorisation, quotas, contrôle des accès.
4. **Orchestrator** : coordination des appels, état, enchaînement des étapes, reprise.
5. **Services métier** : search, pricing, booking, change, cancel, payment.
6. **Systems of record** : sources de vérité de l'inventaire, des tarifs et des dossiers.
7. **Observabilité et gouvernance** : traces, métriques, audit, evals, supervision.

[![C4 niveau 2 : API gateway, Agent interface, Orchestrator, Search cache, services métier, Systems of record, et une couche d'observabilité et de gouvernance transverse](/img/schemas/voyage-c4-conteneurs.drawio.svg)](pathname:///img/schemas/voyage-c4-conteneurs.drawio.svg)

*Les containers : la lecture passe d'abord par le Search cache, les écritures passent par l'Orchestrator.*

## Les questions d'architecture

### Interfaces agent-ready

- Qu'est-ce qui rend une API réellement utilisable par un agent, au-delà de l'accès HTTP ?
- Comment décrire paramètres, résultats, erreurs et effets de bord d'un outil ?
- Une bonne description d'outil dit aussi **quand ne pas l'utiliser**, et cache le routage entre plusieurs API derrière une seule capacité métier.
- Comment versionner les contrats sans casser les clients ?
- Quand exposer une API directement, quand passer par un serveur MCP, quand envisager A2A ? Voir l'article [A2A](/protocole-a2a).

### Parcours de réservation fiable

Search → pricing → repricing → booking → change → cancel.

- Idempotence et gestion des doublons : une idempotency key par intention de réservation.
- Expiration des offres et repricing avant confirmation.
- Saga et compensation, par exemple si le paiement échoue après la réservation.
- Timeouts, retries, erreurs partielles.
- Confirmation explicite pour toute action engageante, puis audit et traçabilité.

Un agent conversationnel ne doit jamais transformer une intention ambiguë en opération irréversible.

[![Saga de booking : Search, Pricing, Repricing et Traveler consent en lecture seule, puis Book, Pay et Ticketing, avec Cancel booking et Refund en compensation](/img/schemas/voyage-saga-reservation.drawio.svg)](pathname:///img/schemas/voyage-saga-reservation.drawio.svg)

*Lecture d'abord, saga ensuite : chaque écriture a son idempotency key et sa compensation.*

### Sécurité des agents externes

- Distinguer l'identité de l'assistant, celle de l'application cliente et celle du voyageur.
- Propager l'autorisation de bout en bout : OAuth2/OIDC, token exchange, scopes par outil, least privilege.
- Consentement et confirmation hors du modèle pour le paiement et la réservation.
- Prompt injection : tout contenu venant du voyageur, d'un document ou d'un outil est une donnée, jamais une instruction.
- Données personnelles et paiement : minimisation, isolation, secrets.

[![Délégation d'identité : le voyageur consent auprès de l'identity provider, l'assistant reçoit un delegated token, l'échange par token exchange auprès du Security Token Service contre un short-lived token restreint à l'outil « book », et la plateforme demande une confirmation explicite hors du modèle](/img/schemas/voyage-delegation.drawio.svg)](pathname:///img/schemas/voyage-delegation.drawio.svg)

*Un token plus étroit à chaque hop : aucun agent ne reçoit le token complet du voyageur.*

### Exigences non fonctionnelles

- SLO pour un parcours à la fois conversationnel et transactionnel.
- Quotas, cache et budgets de requêtes pour tenir le look-to-book.
- Pannes d'un modèle, d'un outil ou d'un service : quels appels peut-on réessayer sans risque ?
- Coût des tokens et des tool calls, choix des modèles par tâche.
- Traçabilité d'une requête à travers l'agent, l'API gateway et les services.
- Qualité fonctionnelle de l'agent en production : eval sets, taux de parcours aboutis, part d'intervention humaine.

## Les livrables

- **Vues C4** : system context, containers, components clés.
- **Trois ADR** pour commencer :
  1. *Exposition des capacités* : API directe, MCP ou les deux.
  2. *Sécurité et délégation* : modèle d'identité et d'autorisation entre l'assistant externe et la plateforme.
  3. *Fiabilité transactionnelle* : orchestration, idempotence et compensation des réservations.

Chaque ADR suit le même plan : contexte, décision, options, avantages et inconvénients, risques, conséquences, conditions de réexamen.

## Les billets de la série

Tous les billets qui appliquent un concept à cet assistant sont regroupés sous le sujet [Cas d'usage voyage](/tags/voyage).
