---
title: "PoC : MCP server voyage en Java"
sidebar_label: PoC MCP server voyage
sidebar_position: 7
description: "Un MCP server Java (Spring AI) qui implémente search_offers, reprice_offer et create_booking : idempotency store, approval hors du modèle, erreurs actionnables."
---

# PoC : MCP server voyage en Java

Le PoC `travel-mcp-server` est un MCP server Java qui implémente les trois tool contracts du cas voyage et prouve, par des tests qui tournent, les mécanismes d'écriture décrits dans les fiches de protocole.

:::tip En bref
- Trois outils exposés en Streamable HTTP avec Spring AI : `search_offers`, `reprice_offer` (lecture seule) et `create_booking` (écriture irréversible).
- L'**idempotency key** indexe l'intention de réserver ; l'**empreinte du payload** détecte une clé réutilisée pour autre chose (`IDEMPOTENCY_CONFLICT`).
- L'**approval** arrive par un canal hors MCP : aucun outil ne permet au modèle de s'approuver.
- Les erreurs sortent en résultat `isError: true` avec `code`, `retryable` et `hint` ; `PRICE_CHANGED` au reprice est un `status`, pas une erreur.
- 27 tests JUnit 5, dont un test de bout en bout avec un vrai client MCP. Tout est en mémoire : le PoC ne valide pas Temporal.
:::

Code source : [poc/travel-mcp-server](https://github.com/KaabiMohamed/my-agentic-architect-blog/tree/main/poc/travel-mcp-server).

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

L'ADR-004 reste donc « Proposé » : le PoC ne contient ni Temporal ni saga en plusieurs étapes.

## Architecture

[![Architecture hexagonale du PoC : l'agent appelle l'adapter MCP (annotations @McpTool, endpoint /mcp) qui délègue à l'application TravelBookingService ; l'application s'appuie sur le domaine et sur trois ports, OfferProvider, IdempotencyStore et ApprovalService, implémentés par trois adaptateurs en mémoire ; le voyageur approuve par un endpoint REST de simulation, hors MCP, qui appelle SimulatedApprovalService](/img/schemas/poc-travel-mcp-server.drawio.svg)](pathname:///img/schemas/poc-travel-mcp-server.drawio.svg)

*Le MCP server n'est qu'un adaptateur d'entrée : le cœur se teste sans Spring, et chaque adaptateur en mémoire a un équivalent de production.*

| Couche | Contenu | Pourquoi |
| --- | --- | --- |
| `domain` | `Offer`, `Money`, `BookingRequest`, `BookingIntent`, `ErrorCode`, `ToolException` | Les règles et la validation des arguments vivent ici, pas dans le schéma annoncé au client. |
| `port` | `OfferProvider`, `IdempotencyStore`, `ApprovalService` | Les trois dépendances qui changent entre PoC et production. |
| `application` | `TravelBookingService`, `PayloadFingerprint` | Les trois cas d'usage, sans Spring ni MCP : tests JUnit rapides et déterministes (horloge injectée). |
| `adapter/in/mcp` | `TravelMcpTools`, `ToolResults` | Traduction pure : arguments MCP vers le domaine, résultats et erreurs vers `CallToolResult`. |
| `adapter/in/web` | `ApprovalSimulationController` | Le canal du voyageur, volontairement hors du catalogue MCP. |
| `adapter/out/memory` | `SimulatedOfferProvider`, `InMemoryIdempotencyStore`, `SimulatedApprovalService` | Remplacent l'agrégateur GDS / NDC, Postgres et le push ou CIBA. |

Versions retenues : Java 21, Spring Boot 3.5.16, Spring AI 1.1.8 (starter `spring-ai-starter-mcp-server-webmvc`), MCP Java SDK 0.18.3. La branche Spring AI 2.x vise Spring Boot 4 ; la branche 1.1.x accompagne Spring Boot 3.x.

## Les points clés dans le code

### Déclarer un outil et ses annotations

Les outils sont des méthodes annotées `@McpTool`. Le starter Spring AI les découvre et dérive le JSON Schema des paramètres.

```java
@McpTool(name = "create_booking",
        description = "Réserve une offre revalidée, au nom du voyageur. Exige l'approval explicite du voyageur, "
                + "obtenue hors de la conversation : le premier appel renvoie PENDING_APPROVAL, rappeler ensuite "
                + "avec la même idempotencyKey. [...] Ne jamais générer une nouvelle clé pour réessayer.",
        annotations = @McpTool.McpAnnotations(readOnlyHint = false, destructiveHint = true,
                idempotentHint = true, openWorldHint = true))
public CallToolResult createBooking(
        @McpToolParam(description = "offerId revalidé par reprice_offer", required = true) String offerId,
        @McpToolParam(description = "Prix total approuvé par le voyageur : amount et currency (ISO 4217)", required = true)
        PriceArgument expectedPrice,
        // passengerIds, paymentMethodId, idempotencyKey
        ...) {
    return ToolResults.run(() -> service.createBooking(new BookingRequest(...)));
}
```

- La description reprend mot pour mot celle du contrat : c'est le seul texte que le modèle lit.
- `destructiveHint = true` : le harness ne doit jamais auto-approuver l'appel.
- L'adaptateur ne contient aucune règle : il construit un `BookingRequest`, dont le constructeur valide les arguments.

### Idempotence : la clé, l'empreinte, l'état connu

```java
public BookingResult createBooking(BookingRequest request) {
    String fingerprint = PayloadFingerprint.of(request);

    // 1. Clé déjà connue : on renvoie l'état connu, sans rien rejouer.
    var known = intents.find(request.idempotencyKey());
    if (known.isPresent()) {
        return resume(known.get(), fingerprint);
    }
    // 2. Nouvelle intention : revalider le prix avant de solliciter le voyageur.
    Offer current = currentOffer(request.offerId());
    if (!current.totalPrice().sameAs(request.expectedPrice())) {
        throw new ToolException(ErrorCode.PRICE_CHANGED, ...);
    }
    // 3. Insertion atomique : si un appel concurrent a gagné, on reprend son état.
    BookingIntent intent = BookingIntent.awaitingApproval(request, fingerprint, clock.instant());
    var winner = intents.insertIfAbsent(intent);
    if (winner.isPresent()) {
        return resume(winner.get(), fingerprint);
    }
    // 4. Demande d'approval hors du modèle, liée à (clé, empreinte).
    approvals.requestApproval(request.idempotencyKey(), fingerprint, summary(request, current));
    return BookingResult.pendingApproval(intent);
}

private BookingResult resume(BookingIntent intent, String fingerprint) {
    if (!intent.payloadFingerprint().equals(fingerprint)) {
        throw new ToolException(ErrorCode.IDEMPOTENCY_CONFLICT, ...);
    }
    return switch (intent.state()) {
        case AWAITING_APPROVAL -> onApproval(intent);
        case IN_PROGRESS -> BookingResult.inProgress(intent);
        case CONFIRMED -> BookingResult.confirmed(intent);   // même PNR, aucune nouvelle réservation
        case FAILED -> throw new ToolException(intent.failure(), ...);
    };
}
```

- **L'empreinte** est un SHA-256 d'une forme canonique : montant sans zéros inutiles (`450` et `450.00` sont égaux), passagers triés. Sans forme canonique, un agent qui reformule le même payload déclencherait un faux conflit.
- **Un échec est mémorisé** (`FAILED`) : un rappel avec la même clé renvoie la même erreur, au lieu de retenter une réservation refusée.
- **Écart volontaire avec la fiche d'intégration** : le prix est revalidé *avant* l'insertion de la clé. Un écart de prix ne crée donc aucune intention ni demande d'approval. L'atomicité reste garantie par `insertIfAbsent`, l'équivalent d'une contrainte d'unicité Postgres.

### Approval : deux appels, un seul déclenchement

```java
private BookingResult onApproval(BookingIntent intent) {
    return switch (approvals.statusOf(intent.idempotencyKey(), intent.payloadFingerprint())) {
        case PENDING -> BookingResult.pendingApproval(intent);
        case DENIED -> fail(intent, ErrorCode.APPROVAL_DENIED);
        case EXPIRED -> fail(intent, ErrorCode.APPROVAL_EXPIRED);
        case APPROVED -> execute(intent);
    };
}

private BookingResult execute(BookingIntent approved) {
    BookingIntent running = approved.inProgress();
    if (!intents.replace(approved, running)) {           // compare-and-set : un seul appel démarre
        return resume(reload(approved), approved.payloadFingerprint());
    }
    CompletableFuture<BookingIntent> outcome = CompletableFuture
            .supplyAsync(() -> offers.book(running.request()), executor)
            .handle((pnr, error) -> { /* CONFIRMED avec le PNR, ou FAILED avec le code */ });
    try {
        return resume(outcome.get(bookingTimeout.toMillis(), MILLISECONDS), running.payloadFingerprint());
    } catch (TimeoutException e) {
        return BookingResult.inProgress(running);        // l'agent rappelle plus tard avec la même clé
    }
    ...
}
```

- L'approval est cherchée par (clé, empreinte) : un accord donné pour un autre payload ne vaut pas.
- Le passage `AWAITING_APPROVAL` → `IN_PROGRESS` est un **compare-and-set**. Vingt appels concurrents après l'approval produisent une seule réservation (test `appels_concurrents_avec_la_meme_cle_ne_creent_qu_une_reservation`). En production, ce rôle revient à l'`UPDATE … WHERE state = ?` dans Postgres, puis au `workflowId` Temporal.
- Le texte présenté au voyageur est construit par la plateforme à partir de l'offre et du payload, jamais à partir d'un résumé du modèle.
- Le fournisseur revérifie le prix au moment de réserver : un prix modifié entre l'approval et la réservation donne `PRICE_CHANGED`, sans débit.

### Erreurs actionnables

```java
public enum ErrorCode {
    PRICE_CHANGED(false, "Relancer reprice_offer et redemander l'accord du voyageur sur le nouveau prix."),
    IDEMPOTENCY_CONFLICT(false, "Même idempotencyKey, autre payload : bug côté agent. Ne pas réessayer avec cette clé."),
    UPSTREAM_TIMEOUT(true, "Rappeler avec les mêmes arguments ; pour une écriture, avec la même idempotencyKey."),
    // ...
}
```

L'adaptateur MCP transforme une `ToolException` en résultat d'outil `isError: true`, pas en erreur JSON-RPC : le modèle lit l'erreur et le hint dans le contenu du résultat.

```json
{"error": {"code": "IDEMPOTENCY_CONFLICT", "retryable": false,
           "hint": "Même idempotencyKey, autre payload : bug côté agent. Ne pas réessayer avec cette clé.",
           "detail": "La clé ad75c27b-… a déjà servi pour un autre payload"}}
```

Les résultats non terminaux portent aussi un `nextStep`, par exemple pour `PENDING_APPROVAL` : « Rappeler create_booking avec la même idempotencyKey et les mêmes arguments une fois l'approval donnée. »

## Contrat → test qui le prouve

Tests dans `TravelBookingServiceTest` (JUnit pur) sauf mention contraire.

| Contrat | Test |
| --- | --- |
| `reprice_offer` : un prix modifié sort en `status: PRICE_CHANGED`, avec `previousPrice` | `prix_modifie_sort_en_status_PRICE_CHANGED_et_non_en_erreur` |
| `reprice_offer` : offre expirée → `EXPIRED` ; offre inconnue → `OFFER_NOT_FOUND` | `offre_expiree_donne_EXPIRED`, `offre_inconnue_donne_OFFER_NOT_FOUND` |
| Premier `create_booking` → `PENDING_APPROVAL`, rien de réservé | `premier_appel_renvoie_PENDING_APPROVAL_sans_rien_reserver` |
| Rappel avant l'approval → toujours `PENDING_APPROVAL`, une seule demande | `rappel_avant_approval_reste_PENDING_APPROVAL_sans_nouvelle_demande` |
| Même clé après l'approval → `CONFIRMED` avec un PNR | `meme_cle_apres_approval_renvoie_CONFIRMED_avec_un_PNR` |
| Même clé, autre payload → `IDEMPOTENCY_CONFLICT` | `meme_cle_autre_payload_donne_IDEMPOTENCY_CONFLICT` |
| Rappel après succès → même résultat, une seule réservation | `rappel_apres_succes_renvoie_le_meme_resultat_et_une_seule_reservation` |
| `expectedPrice` différent du prix réel → `PRICE_CHANGED`, ni intention ni approval | `expectedPrice_different_du_prix_reel_donne_PRICE_CHANGED` |
| Prix modifié entre l'approval et la réservation → `PRICE_CHANGED`, sans débit | `prix_modifie_entre_approval_et_reservation_donne_PRICE_CHANGED_sans_debit` |
| Forme canonique : `450` = `450.00`, ordre des passagers indifférent | `montant_ecrit_differemment_et_passagers_dans_un_autre_ordre_ne_sont_pas_un_conflit`, `PayloadFingerprintTest` |
| Approval refusée → `APPROVAL_DENIED` ; jamais donnée → `APPROVAL_EXPIRED` | `approval_refusee_donne_APPROVAL_DENIED_et_rien_n_est_reserve`, `approval_jamais_donnee_donne_APPROVAL_EXPIRED` |
| `PAYMENT_DECLINED`, `OFFER_EXPIRED` | `paiement_refuse_donne_PAYMENT_DECLINED`, `offre_expiree_donne_OFFER_EXPIRED` |
| Réservation plus lente que le timeout → `IN_PROGRESS`, puis `CONFIRMED` avec la même clé | `reservation_plus_lente_que_le_timeout_renvoie_IN_PROGRESS_puis_CONFIRMED_avec_la_meme_cle` |
| Appels concurrents avec la même clé → une seule réservation | `appels_concurrents_avec_la_meme_cle_ne_creent_qu_une_reservation` |
| Validation serveur : IATA, UUID | `code_IATA_mal_forme_est_rejete_par_la_validation_serveur`, `idempotencyKey_qui_n_est_pas_un_UUID_est_rejetee` |
| `tools/list` : trois outils, annotations, champs `required` | `McpServerIntegrationTest.le_catalogue_expose_les_trois_outils_avec_leurs_annotations` |
| Parcours complet par un vrai client MCP, approval hors MCP | `McpServerIntegrationTest.parcours_complet_avec_approval_hors_du_modele` |
| Erreur métier → `isError: true` avec `code`, `retryable`, `hint` | `McpServerIntegrationTest.une_erreur_metier_revient_en_isError_avec_code_retryable_et_hint` |

## Lancer le PoC

```bash
cd poc/travel-mcp-server
mvn test              # 27 tests
mvn spring-boot:run   # MCP server en Streamable HTTP sur http://localhost:8080/mcp
```

L'approval du voyageur se simule hors du protocole MCP :

```bash
curl -X POST http://localhost:8080/simulation/approvals/<idempotencyKey>/approve
```

## Choix et compromis

| Choix | Pourquoi | Compromis |
| --- | --- | --- |
| Spring AI et `@McpTool` | Java d'abord, comme dans la fiche d'intégration ; schéma dérivé des types, annotations MCP déclarées sur la méthode | Le schéma généré ne porte ni `pattern`, ni `enum`, ni `minItems`, ni `format: uuid`, ni `additionalProperties: false` |
| Validation dans les constructeurs du domaine | Le serveur ne fait jamais confiance aux arguments, quel que soit le schéma annoncé | Le modèle découvre certaines contraintes à l'erreur plutôt qu'à la lecture du schéma |
| Prix revalidé avant l'insertion de la clé | Un `PRICE_CHANGED` ne bloque pas la clé et ne dérange pas le voyageur | Deux appels concurrents revalident tous deux le prix ; l'insertion atomique tranche ensuite |
| Échec mémorisé sur la clé | Un rappel ne retente jamais une réservation refusée | Après un échec, l'agent doit créer une nouvelle intention, donc une nouvelle clé |
| `CompletableFuture` au lieu de Temporal | Montre le contrat `IN_PROGRESS` sans infrastructure | Aucune reprise après redémarrage : l'état vit dans la JVM |
| Endpoint REST de simulation pour l'approval | Rend visible la séparation des canaux : l'approval n'est pas un outil | Non authentifié ; en production, c'est l'application du voyageur ou CIBA |

## Limites et suite

**Limites**

- Tout est en mémoire : un redémarrage perd intentions, approvals et réservations en cours. Le serveur n'est pas sans état.
- Pas de saga : la réservation est une étape unique simulée, sans PNR, paiement, émission et compensations distincts.
- Pas de sécurité : ni OAuth 2.1, ni scope par outil (`trips.read`, `trips.book`), ni token exchange.
- Pas d'expiration des clés, ni de search cache, ni de rate limiting, ni d'observabilité.

**Suite, par ordre de valeur**

1. **Postgres** pour l'idempotency store et les approvals (contrainte d'unicité, `UPDATE … WHERE state = ?`), avec Testcontainers : le serveur devient sans état.
2. **Temporal** pour la saga (`workflowId` = idempotency key), avec les tests des critères 1, 2 et 4 de l'[ADR-004](./adr-004-orchestration-durable.md) : arrêt d'un worker, compensation après paiement refusé, mesure de latence.
3. **Resource server OAuth 2.1** avec contrôle de scope par outil.
4. **Schéma d'entrée strict** : compléter le schéma généré (`pattern`, `additionalProperties: false`) ou le déclarer à la main.
5. **OpenTelemetry** : une trace de l'appel MCP jusqu'à l'adaptateur, et un audit des écritures.

## Questions d'architecte

1. **Pourquoi une empreinte du payload, et pas seulement la clé ?** Sans empreinte, une clé réutilisée par erreur pour une autre offre renverrait le résultat de la première réservation ; l'empreinte transforme ce bug silencieux en `IDEMPOTENCY_CONFLICT`.
2. **Que garantit le compare-and-set sur l'état de l'intention ?** Qu'un seul appel déclenche la réservation, même si plusieurs rappels arrivent après l'approval ; en base, c'est un `UPDATE` conditionnel.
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
- MCP Java SDK : <https://github.com/modelcontextprotocol/java-sdk>
- Alistair Cockburn, *Hexagonal architecture* : <https://alistair.cockburn.us/hexagonal-architecture/>
