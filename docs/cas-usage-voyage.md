---
slug: /cas-usage-voyage
sidebar_position: 3
title: Cas d'usage voyage
---

# Cas d'usage fil rouge : un assistant de voyage IA

Les sujets du parcours sont appliqués à un même système : un **assistant de voyage IA** de niveau entreprise. Ce domaine concentre presque toutes les difficultés de l'agentique : offres périssables, prix en temps réel, transactions engageantes, paiement, données personnelles et coût des requêtes.

**Le principe directeur :** l'agent interprète et propose, le système de référence décide, exécute et enregistre. Un humain reste dans la boucle pour les actions sensibles.

## Le domaine en bref

| Notion | Ce qu'il faut savoir |
| --- | --- |
| Chaîne de distribution | Fournisseurs (compagnies, hôtels), GDS et agrégateurs, agences en ligne (OTA), agences de voyage d'affaires (TMC), et maintenant les assistants IA. |
| NDC, EDIFACT | Deux standards d'échange avec les compagnies : EDIFACT, historique, et NDC, basé sur XML et des offres plus riches. |
| PNR | Le dossier de réservation : voyageurs, segments, billets, historique des modifications. |
| Offre périssable | Pas de produit fixe : l'offre est calculée à la volée (dates, famille tarifaire, ancillaries) et expire. |
| Servicing | L'après-vente : modifications, annulations, remboursements, gestion des perturbations. Un sujet de premier rang, pas un ajout. |
| Look-to-book | Le ratio entre recherches et réservations. Des agents qui interrogent tout le marché le font exploser, ainsi que le coût des LLM. |

**MCP simplifie la connexion, pas la complexité du voyage.** Exposer un outil MCP à un agent ne règle ni l'agrégation du contenu, ni les règles tarifaires, ni le servicing, ni le coût des recherches. Cette logique reste dans les systèmes de référence.

## Le scénario de référence

1. Un assistant IA externe reçoit une demande du voyageur.
2. Il découvre les capacités exposées par la plateforme de voyage.
3. Il appelle des outils pour rechercher des options.
4. Il obtient des prix et vérifie leur validité.
5. Il engage une réservation après les validations nécessaires, dont la confirmation explicite du voyageur.
6. Il gère les erreurs, les modifications et les annulations.
7. La plateforme garde le contrôle des règles métier, des autorisations et des opérations sensibles.

**Déploiement progressif :** la lecture d'abord (recherche, prix), les opérations engageantes ensuite.

[![C4 niveau 1 : le voyageur parle à un assistant IA externe, qui appelle la plateforme de voyage par MCP, A2A ou REST ; la plateforme s'appuie sur les fournisseurs, le paiement et l'identité, et escalade les cas limites vers un conseiller](/img/schemas/voyage-c4-contexte.drawio.svg)](pathname:///img/schemas/voyage-c4-contexte.drawio.svg)

*Le contexte : l'assistant converse et propose, la plateforme décide, exécute et enregistre.*

## Les composants

1. **Assistant externe** : interface conversationnelle et agent qui dialogue avec le voyageur.
2. **Couche d'exposition agentique** : découverte des outils, contrats et capacités (MCP, A2A, REST).
3. **Passerelle API et sécurité** : authentification, autorisation, quotas, contrôle des accès.
4. **Orchestration** : coordination des appels, état, enchaînement des étapes, reprise.
5. **Services métier** : recherche, tarification, réservation, modification, annulation, paiement.
6. **Systèmes de référence** : sources de vérité de l'inventaire, des tarifs et des dossiers.
7. **Observabilité et gouvernance** : traces, métriques, audit, évaluation, supervision.

[![C4 niveau 2 : passerelle API, exposition agentique, orchestrateur, cache de recherche, services métier, systèmes de référence, et une couche d'observabilité et de gouvernance transverse](/img/schemas/voyage-c4-conteneurs.drawio.svg)](pathname:///img/schemas/voyage-c4-conteneurs.drawio.svg)

*Les conteneurs : la lecture passe d'abord par le cache, les écritures passent par l'orchestrateur.*

## Les questions d'architecture

### Interfaces agent-ready

- Qu'est-ce qui rend une API réellement utilisable par un agent, au-delà de l'accès HTTP ?
- Comment décrire paramètres, résultats, erreurs et effets de bord d'un outil ?
- Une bonne description d'outil dit aussi **quand ne pas l'utiliser**, et cache le routage entre plusieurs API derrière une seule capacité métier.
- Comment versionner les contrats sans casser les clients ?
- Quand exposer une API directement, quand passer par un serveur MCP, quand envisager A2A ? Voir l'article [A2A](/protocole-a2a).

### Parcours de réservation fiable

Recherche → tarification → revalidation → réservation → modification → annulation.

- Idempotence et gestion des doublons : une clé par intention de réservation.
- Expiration des offres et revalidation du prix avant confirmation.
- Saga et compensation, par exemple si le paiement échoue après la réservation.
- Timeouts, reprises, erreurs partielles.
- Confirmation explicite pour toute action engageante, puis audit et traçabilité.

Un agent conversationnel ne doit jamais transformer une intention ambiguë en opération irréversible.

[![Saga de réservation : rechercher, tarifer, revalider le prix et obtenir l'accord du voyageur en lecture seule, puis réserver, payer et émettre le billet, avec annulation et remboursement en compensation](/img/schemas/voyage-saga-reservation.drawio.svg)](pathname:///img/schemas/voyage-saga-reservation.drawio.svg)

*Lecture d'abord, saga ensuite : chaque écriture a sa clé d'idempotence et sa compensation.*

### Sécurité des agents externes

- Distinguer l'identité de l'assistant, celle de l'application cliente et celle du voyageur.
- Propager l'autorisation de bout en bout : OAuth2/OIDC, token exchange, scopes par outil, moindre privilège.
- Consentement et confirmation hors du modèle pour le paiement et la réservation.
- Prompt injection : tout contenu venant du voyageur, d'un document ou d'un outil est une donnée, jamais une consigne.
- Données personnelles et paiement : minimisation, isolation, secrets.

[![Délégation d'identité : le voyageur consent auprès du fournisseur d'identité, l'assistant reçoit un jeton délégué, l'échange contre un jeton court restreint à l'outil « réserver », et la plateforme demande une confirmation explicite hors du modèle](/img/schemas/voyage-delegation.drawio.svg)](pathname:///img/schemas/voyage-delegation.drawio.svg)

*Un jeton plus étroit à chaque saut : aucun agent ne reçoit le jeton complet du voyageur.*

### Exigences non fonctionnelles

- SLO pour un parcours à la fois conversationnel et transactionnel.
- Quotas, cache et budgets de requêtes pour tenir le look-to-book.
- Pannes d'un modèle, d'un outil ou d'un service : quels appels peut-on réessayer sans risque ?
- Coût des tokens et des appels d'outils, choix des modèles par tâche.
- Traçabilité d'une requête à travers l'agent, la passerelle et les services.
- Qualité fonctionnelle de l'agent en production : jeux d'évaluation, taux de parcours aboutis, part d'intervention humaine.

## Les livrables

- **Vues C4** : contexte, conteneurs, composants clés.
- **Trois ADR** pour commencer :
  1. *Exposition des capacités* : API directe, MCP ou les deux.
  2. *Sécurité et délégation* : modèle d'identité et d'autorisation entre l'assistant externe et la plateforme.
  3. *Fiabilité transactionnelle* : orchestration, idempotence et compensation des réservations.

Chaque ADR suit le même plan : contexte, décision, options, avantages et inconvénients, risques, conséquences, conditions de réexamen.

## Les billets de la série

Tous les billets qui appliquent un concept à cet assistant sont regroupés sous le sujet [Cas d'usage voyage](/tags/voyage).
