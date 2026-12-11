# travel-mcp-server : PoC d'un MCP server voyage en Java

PoC qui implémente les trois tool contracts du cas voyage décrits dans la fiche
[Interfaces agent-ready](../../docs/protocoles/interfaces-agent-ready.md) (`search_offers`, `reprice_offer`,
`create_booking`) et les mécanismes de la fiche
[Intégrer un MCP server aux systèmes existants](../../docs/protocoles/integration-mcp-server.md) :
idempotency store avec empreinte du payload, approval hors du modèle en deux appels avec la même clé,
erreurs actionnables (`code`, `retryable`, `hint`) et statut `IN_PROGRESS`.

Page de documentation associée : [PoC : MCP server de réservation de voyage](../../docs/portfolio/poc-travel-mcp-server.md).
Elle porte ce que le PoC prouve, ses choix et compromis, le tableau « contrat → preuve » et ce qui manque
pour accepter l'ADR-004. Ce README garde ce qui sert à lancer et à lire le code.

## Versions

| Élément | Version |
|---|---|
| Java | 21 |
| Spring Boot | 3.5.16 |
| Spring AI (BOM) | 1.1.8, starter `spring-ai-starter-mcp-server-webmvc` |
| MCP Java SDK | 0.18.3 (tiré par Spring AI) |
| Annotations MCP | `org.springaicommunity:mcp-annotations` 0.9.0 (`@McpTool`, `@McpToolParam`) |

Spring AI 2.x vise Spring Boot 4 : la branche 1.1.x est celle qui accompagne Spring Boot 3.x.

## Lancer

```bash
mvn test              # 27 tests JUnit 5, dont un test de bout en bout avec un vrai client MCP
mvn spring-boot:run   # serveur MCP en Streamable HTTP sur http://localhost:8080/mcp
```

Une fois le serveur lancé, n'importe quel client MCP en Streamable HTTP peut s'y connecter
(par exemple MCP Inspector). L'approval du voyageur se simule hors du protocole MCP :

```bash
curl http://localhost:8080/simulation/approvals/<idempotencyKey>               # voir la demande
curl -X POST http://localhost:8080/simulation/approvals/<idempotencyKey>/approve
curl -X POST http://localhost:8080/simulation/approvals/<idempotencyKey>/deny
```

Cet endpoint n'est pas un outil MCP : le modèle ne peut pas s'approuver lui-même.

## Tests

| Classe | Tests | Ce qu'elle couvre |
|---|---|---|
| `application/TravelBookingServiceTest` | 22 | Les trois cas d'usage en JUnit pur, horloge injectée : statuts, erreurs, idempotence, approval, timeout, concurrence |
| `application/PayloadFingerprintTest` | 2 | La forme canonique de l'empreinte (`450` = `450.00`, ordre des passagers) |
| `adapter/in/mcp/McpServerIntegrationTest` | 3 | Un vrai client MCP : catalogue `tools/list`, parcours complet avec approval hors MCP, erreur en `isError` |

## Architecture (hexagonale)

```
io.github.kaabimohamed.travelmcp
├── domain/              Offer, Money, BookingRequest, BookingIntent, BookingResult, ErrorCode, ToolException…
├── port/                OfferProvider, IdempotencyStore, ApprovalService   (interfaces)
├── application/         TravelBookingService (les trois cas d'usage), PayloadFingerprint
├── adapter/in/mcp/      TravelMcpTools (@McpTool), ToolResults (erreur → isError + code/retryable/hint)
├── adapter/in/web/      ApprovalSimulationController (l'« application du voyageur »)
├── adapter/out/memory/  SimulatedOfferProvider, InMemoryIdempotencyStore, SimulatedApprovalService
└── config/              TravelConfiguration (assemblage ports ↔ adaptateurs)
```

- `domain` et `application` ne dépendent ni de Spring ni de MCP : ils se testent en JUnit pur.
- L'adaptateur MCP ne contient aucune règle métier : il traduit les arguments et les résultats.
- Les arguments sont validés dans les constructeurs du domaine (`SearchCriteria`, `BookingRequest`, `Money`) :
  la validation serveur ne dépend pas du schéma annoncé au client.

## Ce que fait `create_booking`

1. Clé déjà connue : empreinte différente → `IDEMPOTENCY_CONFLICT` ; sinon, renvoi de l'état connu.
2. Clé nouvelle : revalidation du prix ; écart avec `expectedPrice` → `PRICE_CHANGED`, rien n'est enregistré.
3. Insertion atomique de l'intention (`AWAITING_APPROVAL`), demande d'approval liée à (clé, empreinte),
   réponse `PENDING_APPROVAL`.
4. Rappel avec la même clé : approval `PENDING` → `PENDING_APPROVAL` ; `DENIED` / `EXPIRED` → erreur, mémorisée ;
   `APPROVED` → passage `AWAITING_APPROVAL` → `IN_PROGRESS` par compare-and-set, puis réservation.
5. Réservation terminée avant le timeout de l'outil → `CONFIRMED` avec le PNR ; sinon → `IN_PROGRESS`,
   et un rappel ultérieur avec la même clé renvoie l'état courant sans rien relancer.

Écart volontaire avec l'ordre décrit dans la fiche d'intégration : le prix est revalidé **avant** l'insertion
de la clé. Un écart de prix ne crée donc aucune intention, et l'agent peut repartir de `reprice_offer`
sans que la clé reste bloquée sur un échec. L'atomicité reste assurée par l'insertion conditionnelle.

## Ce qui est simulé

| Composant de la fiche d'intégration | Dans le PoC |
|---|---|
| Agrégateur GDS / NDC | `SimulatedOfferProvider` : 16 aéroports, prix déterministes, offres valables 15 min, points d'injection (changement de prix, expiration, lenteur, paiement refusé avec `pm_declined`) |
| Idempotency store Postgres | `InMemoryIdempotencyStore` : `ConcurrentHashMap.putIfAbsent` et `replace(k, old, new)` à la place de la contrainte d'unicité et d'un `UPDATE … WHERE state = ?` |
| Approval service (push, CIBA) | `SimulatedApprovalService` + endpoint REST de simulation |
| Orchestrator Temporal (saga) | Un `CompletableFuture` sur un executor de virtual threads, avec un timeout d'attente (`travel.booking-timeout`, 30 s par défaut) |

Les durées (`travel.offer-ttl`, `travel.approval-ttl`, `travel.booking-timeout`) sont des points de départ à calibrer.

## Limites

- **Tout est en mémoire** : un redémarrage perd les intentions, les approvals et les réservations en cours.
  Le serveur n'est donc pas sans état et ne se multiplie pas tel quel.
- **Pas de saga** : la réservation est une seule étape simulée ; pas de PNR, paiement, émission et compensations distincts.
- **Pas de sécurité** : ni OAuth 2.1, ni contrôle de scope par outil (`trips.read`, `trips.book`), ni token exchange.
  L'endpoint de simulation d'approval n'est pas authentifié.
- **Schéma d'entrée moins strict que le contrat** : le schéma JSON généré depuis les paramètres Java porte les types,
  les descriptions et `required`, mais pas `pattern`, `enum`, `minItems`, `format: uuid` ni `additionalProperties: false`.
  La validation complète est faite côté serveur, dans le domaine ; un argument inconnu n'est pas rejeté.
- **Pas d'expiration des clés** dans l'idempotency store, ni de cache de recherche, ni de quotas.
- **Pas d'observabilité** : ni trace OpenTelemetry, ni journal d'audit des écritures.
