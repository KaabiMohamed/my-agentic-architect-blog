---
title: "PoC : MCP server de réservation de voyage"
sidebar_label: PoC MCP server voyage
sidebar_position: 7
description: "Un MCP server qui implémente search_offers, reprice_offer et create_booking : ce qu'il prouve (idempotency store, approval hors du modèle, erreurs actionnables), ses écarts assumés et ce qui manque pour accepter l'ADR-004."
---

# PoC : MCP server de réservation de voyage

Le PoC `travel-mcp-server` implémente les trois tool contracts du cas voyage et prouve, par des tests qui tournent, les mécanismes d'écriture décrits dans les fiches de protocole. Il est écrit en Java avec Spring AI : le choix et son coût figurent dans le tableau des compromis.

:::tip En bref
- Trois outils exposés en Streamable HTTP : `search_offers`, `reprice_offer` (lecture seule) et `create_booking` (écriture irréversible).
- L'**idempotency key** indexe l'intention de réserver ; l'**empreinte du payload** détecte une clé réutilisée pour autre chose (`IDEMPOTENCY_CONFLICT`).
- L'**approval** arrive par un canal hors MCP : aucun outil ne permet au modèle de s'approuver.
- Les erreurs sortent en résultat `isError: true` avec `code`, `retryable` et `hint` ; `PRICE_CHANGED` au reprice est un `status`, pas une erreur.
- 27 tests, dont un test de bout en bout avec un vrai client MCP. Tout est en mémoire : le PoC ne valide pas Temporal, et l'ADR-004 reste « Proposé ».
:::

Code source et instructions de lancement : [poc/travel-mcp-server](https://github.com/KaabiMohamed/my-agentic-architect-blog/tree/main/poc/travel-mcp-server).

## Ce que le PoC démontre

Le PoC répond à une question : **les tool contracts de la fiche [Interfaces agent-ready](../protocoles/interfaces-agent-ready.md) tiennent-ils dans du code ?** Il vise les mécanismes où une erreur coûte une double réservation ou un débit non approuvé.

| Mécanisme | Fiche de référence | Démontré |
| --- | --- | --- |
| `PRICE_CHANGED` comme statut de `reprice_offer` | [Interfaces agent-ready](../protocoles/interfaces-agent-ready.md) | Oui |
| `create_booking` en deux appels avec la même clé, approval entre les deux | [ADR-003](./adr-003-approval-hors-modele.md) | Oui |
| Approval liée à (clé, empreinte du payload) | [ADR-003](./adr-003-approval-hors-modele.md) | Oui |
| Idempotency store : une clé, une intention, un seul effet | [Intégration d'un MCP server](../protocoles/integration-mcp-server.md) | Oui, en mémoire |
| `IN_PROGRESS` au-delà du timeout, puis état réel avec la même clé | [ADR-004](./adr-004-orchestration-durable.md), critère 3 | Oui, sans Temporal |
| Annotations MCP (`readOnlyHint`, `destructiveHint`…) dans `tools/list` | [Interfaces agent-ready](../protocoles/interfaces-agent-ready.md) | Oui |
| Reprise après panne d'un worker, compensations de saga, latence | [ADR-004](./adr-004-orchestration-durable.md), critères 1, 2 et 4 | **Non** |

## Choix et compromis

| Choix | Pourquoi | Compromis |
| --- | --- | --- |
| Java et Spring AI, outils déclarés par annotation | Java d'abord, comme dans la fiche d'intégration ; schéma dérivé des types, annotations MCP déclarées avec l'outil | Le schéma généré ne porte ni `pattern`, ni `enum`, ni `minItems`, ni `format: uuid`, ni `additionalProperties: false` |
| Validation dans le domaine | Le serveur ne fait jamais confiance aux arguments, quel que soit le schéma annoncé | Le modèle découvre certaines contraintes à l'erreur plutôt qu'à la lecture du schéma |
| Prix revalidé avant l'insertion de la clé | Un `PRICE_CHANGED` ne bloque pas la clé et ne dérange pas le voyageur | Deux appels concurrents revalident tous deux le prix ; l'insertion atomique tranche ensuite |
| Échec mémorisé sur la clé | Un rappel ne retente jamais une réservation refusée | Après un échec, l'agent doit créer une nouvelle intention, donc une nouvelle clé |
| Attente bornée en mémoire au lieu de Temporal | Montre le contrat `IN_PROGRESS` sans infrastructure | Aucune reprise après redémarrage : l'état vit dans le processus |
| Endpoint REST de simulation pour l'approval | Rend visible la séparation des canaux : l'approval n'est pas un outil | Non authentifié ; en production, c'est l'application du voyageur ou CIBA |

### Écarts assumés

- **Avec la fiche d'intégration** : le prix est revalidé *avant* l'insertion de la clé, pas après. Un écart de prix ne crée donc ni intention ni demande d'approval, et l'agent repart de `reprice_offer` sans clé bloquée.
- **Avec le contrat** : le schéma d'entrée annoncé est moins strict que celui de la fiche. La validation complète est faite côté serveur ; un argument inconnu n'est pas rejeté.
- **Avec la cible de production** : tout est en mémoire, la réservation est une étape unique et il n'y a ni sécurité ni observabilité (voir [Limites et suite](#limites-et-suite)).

## Architecture

[![Diagramme de composants C4 du container travel-mcp-server (Spring Boot 3.5, Spring AI 1.1), en architecture hexagonale. Éléments : Agent (système externe, client MCP) et Voyageur (personne) hors du serveur ; adaptateurs d'entrée Adapter MCP (Spring AI, @McpTool, /mcp) et Simulation d'approval (REST hors MCP) ; cœur sans Spring ni MCP avec l'Application TravelBookingService, le Domaine (BookingIntent, ErrorCode, Money) et trois ports, OfferProvider, IdempotencyStore et ApprovalService ; adaptateurs de sortie SimulatedOfferProvider, InMemoryIdempotencyStore et SimulatedApprovalService, dont les équivalents de production sont l'agrégateur GDS / NDC, Postgres et le push ou CIBA. Relations : l'agent appelle tools/call sur l'adapter MCP, qui appelle l'application ; l'application appelle le domaine et les trois ports ; chaque adaptateur de sortie implémente son port ; le voyageur approuve par REST via la simulation d'approval, qui appelle approve(key) ou deny(key) sur SimulatedApprovalService](/img/schemas/poc-travel-mcp-server.drawio.svg)](pathname:///img/schemas/poc-travel-mcp-server.drawio.svg)

*Diagramme de composants C4 : le MCP server n'est qu'un adaptateur d'entrée ; le cœur se teste sans framework, et chaque adaptateur en mémoire a un équivalent de production.*

| Couche | Responsabilité / équivalent en production | Pourquoi |
| --- | --- | --- |
| Domaine | Offres, montants, demande de réservation, intention, catalogue d'erreurs ; valide les arguments | Les règles vivent ici, pas dans le schéma annoncé au client. |
| Ports | Fournisseur d'offres, idempotency store, service d'approval | Les trois dépendances qui changent entre PoC et production. |
| Application | Les trois cas d'usage et l'empreinte du payload, sans framework ni MCP | Tests rapides et déterministes, horloge injectée. |
| Adaptateur MCP | Traduction pure : arguments MCP vers le domaine, résultats et erreurs vers le résultat d'outil | Aucune règle métier dans le protocole. |
| Adaptateur web | Le canal du voyageur, volontairement hors du catalogue MCP ; en production, l'application du voyageur ou CIBA | L'accord ne passe jamais par un outil. |
| Adaptateurs de sortie | En mémoire dans le PoC ; en production, l'agrégateur GDS / NDC, Postgres et le push ou CIBA | Remplaçables sans toucher au cœur. |

## Les points clés dans le code

### Déclarer un outil et ses annotations

La description de `create_booking` reprend mot pour mot celle du contrat, et l'adaptateur MCP ne contient aucune règle : il construit une demande de réservation, que le domaine valide. Voir [TravelMcpTools.java](https://github.com/KaabiMohamed/my-agentic-architect-blog/tree/main/poc/travel-mcp-server/src/main/java/io/github/kaabimohamed/travelmcp/adapter/in/mcp/TravelMcpTools.java).

- La description est le seul texte que le modèle lit : elle dit d'attendre l'approval et de ne jamais générer une nouvelle clé pour réessayer.
- `destructiveHint = true` : le harness ne doit jamais auto-approuver l'appel.
- La validation ne dépend pas du schéma annoncé : elle a lieu dans le domaine.

### Idempotence et approval : l'intention de réservation

[![Machine à états de l'intention de réservation : un appel create_booking vérifie d'abord si la clé est connue ; si oui avec une autre empreinte, IDEMPOTENCY_CONFLICT ; si oui avec la même empreinte, l'état connu est relu sans rien rejouer ; si la clé est nouvelle, le prix est revalidé, un écart donne PRICE_CHANGED sans intention ni approval ; sinon l'intention est insérée de façon atomique en AWAITING_APPROVAL avec réponse PENDING_APPROVAL ; l'approval APPROVED la fait passer en IN_PROGRESS par compare-and-set ; DENIED ou EXPIRED mènent à FAILED ; depuis IN_PROGRESS, la réservation faite mène à CONFIRMED avec un PNR, un refus fournisseur à FAILED ; au-delà du timeout, la réponse est IN_PROGRESS et l'agent rappelle avec la même clé](/img/schemas/poc-booking-intent.drawio.svg)](pathname:///img/schemas/poc-booking-intent.drawio.svg)

*Une clé, une intention, un seul effet : chaque rappel relit l'état connu, et seul le compare-and-set autorise la réservation.*

Le cas d'usage est dans [TravelBookingService.java](https://github.com/KaabiMohamed/my-agentic-architect-blog/tree/main/poc/travel-mcp-server/src/main/java/io/github/kaabimohamed/travelmcp/application/TravelBookingService.java).

- **L'empreinte** est un SHA-256 d'une forme canonique : montant sans zéros inutiles (`450` et `450.00` sont égaux), passagers triés. Sans forme canonique, un agent qui reformule le même payload déclencherait un faux conflit.
- **Un échec est mémorisé** (`FAILED`) : un rappel avec la même clé renvoie la même erreur, au lieu de retenter une réservation refusée.
- **L'insertion de l'intention est atomique** : si un appel concurrent a gagné, on reprend son état. C'est l'équivalent d'une contrainte d'unicité en base.
- L'approval est cherchée par (clé, empreinte) : un accord donné pour un autre payload ne vaut pas.
- Le passage `AWAITING_APPROVAL` → `IN_PROGRESS` est un **compare-and-set**. Vingt appels concurrents après l'approval produisent une seule réservation. En production, ce rôle revient à une mise à jour conditionnelle (compare-and-set) en base, puis au `workflowId` Temporal.
- Le texte présenté au voyageur est construit par la plateforme à partir de l'offre et du payload, jamais à partir d'un résumé du modèle.
- Le fournisseur revérifie le prix au moment de réserver : un prix modifié entre l'approval et la réservation donne `PRICE_CHANGED`, sans débit.
- Au-delà du timeout de l'outil, la réponse est `IN_PROGRESS` ; un rappel ultérieur avec la même clé renvoie l'état réel sans rien relancer.

### Erreurs actionnables

Chaque code d'erreur porte son caractère retryable et un hint qui dit au modèle quoi faire ensuite. Le catalogue suit les règles de la fiche [Interfaces agent-ready](../protocoles/interfaces-agent-ready.md) : seul le timeout laisse le résultat incertain.

| Code | Retryable | Hint donné au modèle |
| --- | --- | --- |
| `INVALID_ARGUMENT`, `INVALID_AIRPORT` | non | Corriger l'argument ; demander au voyageur l'information manquante ou le code IATA exact. |
| `NO_AVAILABILITY` | non | Proposer d'autres dates ou d'autres aéroports. |
| `OFFER_NOT_FOUND`, `OFFER_EXPIRED` | non | Relancer `search_offers`. |
| `PRICE_CHANGED` | non | Relancer `reprice_offer` et redemander l'accord du voyageur sur le nouveau prix. |
| `APPROVAL_DENIED`, `APPROVAL_EXPIRED` | non | S'arrêter et informer le voyageur ; ne pas réessayer. |
| `PAYMENT_DECLINED` | non | Proposer un autre moyen de paiement du profil. |
| `IDEMPOTENCY_CONFLICT` | non | Bug côté agent ; ne pas réessayer avec cette clé. |
| `BOOKING_FAILED` | non | Informer le voyageur : aucune réservation n'a été confirmée. |
| `UPSTREAM_TIMEOUT` | oui | Rappeler avec les mêmes arguments ; pour une écriture, avec la même clé. |

L'adaptateur MCP transforme une erreur métier en résultat d'outil `isError: true`, pas en erreur JSON-RPC : le modèle lit l'erreur et le hint dans le contenu du résultat.

```json
{"isError": true, "content": {"error": {"code": "IDEMPOTENCY_CONFLICT", "retryable": false,
  "hint": "Même idempotencyKey, autre payload : bug côté agent. Ne pas réessayer avec cette clé."}}}
```

Les résultats non terminaux portent aussi un `nextStep`, par exemple pour `PENDING_APPROVAL` : « Rappeler create_booking avec la même idempotencyKey et les mêmes arguments une fois l'approval donnée. »

## Contrat → preuve

Les tests du cas d'usage sont dans [TravelBookingServiceTest.java](https://github.com/KaabiMohamed/my-agentic-architect-blog/tree/main/poc/travel-mcp-server/src/test/java/io/github/kaabimohamed/travelmcp/application/TravelBookingServiceTest.java) et [PayloadFingerprintTest.java](https://github.com/KaabiMohamed/my-agentic-architect-blog/tree/main/poc/travel-mcp-server/src/test/java/io/github/kaabimohamed/travelmcp/application/PayloadFingerprintTest.java) ; ceux qui passent par un vrai client MCP, dans [McpServerIntegrationTest.java](https://github.com/KaabiMohamed/my-agentic-architect-blog/tree/main/poc/travel-mcp-server/src/test/java/io/github/kaabimohamed/travelmcp/adapter/in/mcp/McpServerIntegrationTest.java).

| Contrat | Prouvé | Où |
| --- | --- | --- |
| `reprice_offer` : un prix modifié sort en `status: PRICE_CHANGED`, avec `previousPrice` | oui | cas d'usage |
| `reprice_offer` : offre expirée → `EXPIRED` ; offre inconnue → `OFFER_NOT_FOUND` | oui | cas d'usage |
| Premier `create_booking` → `PENDING_APPROVAL`, rien de réservé | oui | cas d'usage |
| Rappel avant l'approval → toujours `PENDING_APPROVAL`, une seule demande | oui | cas d'usage |
| Même clé après l'approval → `CONFIRMED` avec un PNR | oui | cas d'usage |
| Même clé, autre payload → `IDEMPOTENCY_CONFLICT` | oui | cas d'usage |
| Rappel après succès → même résultat, une seule réservation | oui | cas d'usage |
| `expectedPrice` différent du prix réel → `PRICE_CHANGED`, ni intention ni approval | oui | cas d'usage |
| Prix modifié entre l'approval et la réservation → `PRICE_CHANGED`, sans débit | oui | cas d'usage |
| Forme canonique : `450` = `450.00`, ordre des passagers indifférent | oui | cas d'usage, empreinte |
| Approval refusée → `APPROVAL_DENIED` ; jamais donnée → `APPROVAL_EXPIRED` | oui | cas d'usage |
| `PAYMENT_DECLINED`, `OFFER_EXPIRED` | oui | cas d'usage |
| Réservation plus lente que le timeout → `IN_PROGRESS`, puis `CONFIRMED` avec la même clé | partiel : en mémoire, sans redémarrage ni Temporal | cas d'usage |
| Appels concurrents avec la même clé → une seule réservation | partiel : dans un seul processus, pas entre instances | cas d'usage |
| Validation serveur : IATA, UUID | oui | cas d'usage |
| `tools/list` : trois outils, annotations, champs `required` | oui | client MCP |
| Parcours complet par un vrai client MCP, approval hors MCP | oui | client MCP |
| Erreur métier → `isError: true` avec `code`, `retryable`, `hint` | oui | client MCP |
| Reprise après panne d'un worker, compensation après paiement refusé, latence | non | à faire avec Temporal |

Les commandes pour lancer les tests et le serveur, la simulation de l'approval et les versions retenues sont dans le [README du PoC](https://github.com/KaabiMohamed/my-agentic-architect-blog/tree/main/poc/travel-mcp-server/README.md).

## Limites et suite

**Limites**

- Tout est en mémoire : un redémarrage perd intentions, approvals et réservations en cours. Le serveur n'est pas sans état.
- Pas de saga : la réservation est une étape unique simulée, sans PNR, paiement, émission et compensations distincts.
- Pas de sécurité : ni OAuth 2.1, ni scope par outil (`trips.read`, `trips.book`), ni token exchange.
- Pas d'expiration des clés, ni de search cache, ni de rate limiting, ni d'observabilité.

**Ce qui manque pour accepter l'ADR-004**

L'[ADR-004](./adr-004-orchestration-durable.md) fixe quatre critères. Le PoC n'en prouve qu'un, le troisième (`IN_PROGRESS` puis état réel avec la même clé), et sans moteur durable. Restent :

1. un worker arrêté au milieu de la saga reprend sans second PNR ;
2. un paiement refusé après réservation annule le PNR par compensation ;
3. le surcoût de latence du chemin d'écriture est mesuré et jugé acceptable par le produit.

**Suite, par ordre de valeur**

1. **Postgres** pour l'idempotency store et les approvals (contrainte d'unicité, mise à jour conditionnelle), avec des tests sur une vraie base : le serveur devient sans état.
2. **Temporal** pour la saga (`workflowId` = idempotency key), avec les tests des critères 1, 2 et 4 de l'ADR-004.
3. **Resource server OAuth 2.1** avec contrôle de scope par outil.
4. **Schéma d'entrée strict** : compléter le schéma généré (`pattern`, `additionalProperties: false`) ou le déclarer à la main.
5. **OpenTelemetry** : une trace de l'appel MCP jusqu'à l'adaptateur, et un audit des écritures.

## Questions d'architecte

1. **Pourquoi une empreinte du payload, et pas seulement la clé ?** Sans empreinte, une clé réutilisée par erreur pour une autre offre renverrait le résultat de la première réservation ; l'empreinte transforme ce bug silencieux en `IDEMPOTENCY_CONFLICT`.
2. **Que garantit le compare-and-set sur l'état de l'intention ?** Qu'un seul appel déclenche la réservation, même si plusieurs rappels arrivent après l'approval ; en base, c'est une mise à jour conditionnelle.
3. **Pourquoi `PRICE_CHANGED` est-il un statut au reprice et une erreur à la réservation ?** Au reprice, c'est une information à présenter ; à la réservation, c'est un refus de débiter un montant non approuvé.
4. **Que manque-t-il pour passer l'ADR-004 en « Accepté » ?** Temporal, une saga en plusieurs étapes avec compensations, et les mesures de reprise et de latence ; le PoC ne prouve que le contrat `IN_PROGRESS`.
5. **Pourquoi l'approval n'est-elle pas un outil MCP ?** Un outil serait appelable par le modèle, y compris sous prompt injection ; l'accord doit naître sur un canal que le modèle ne contrôle pas.

## Voir aussi

- [Interfaces agent-ready](../protocoles/interfaces-agent-ready.md) : les tool contracts implémentés ici.
- [Intégrer un MCP server aux systèmes existants](../protocoles/integration-mcp-server.md) : l'architecture cible dont le PoC simule les composants.
- [ADR-003 : approval hors du modèle](./adr-003-approval-hors-modele.md) et [ADR-004 : orchestration durable](./adr-004-orchestration-durable.md)
- [Threat model du cas voyage](./threat-model-voyage.md)
- [Booking saga](../cas-usage-voyage/booking-saga.md)

## Sources

- Spécification MCP (tools, annotations, transports) : <https://modelcontextprotocol.io>
- Documentation Spring AI, MCP server : <https://docs.spring.io/spring-ai/reference/>
- Alistair Cockburn, *Hexagonal architecture* : <https://alistair.cockburn.us/hexagonal-architecture/>
