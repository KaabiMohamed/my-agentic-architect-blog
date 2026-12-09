---
title: "Exécution durable : Temporal et les workflows d'agents"
sidebar_label: Exécution durable (Temporal)
sidebar_position: 2
description: "Workflows déterministes rejoués depuis un historique, activities, signals, timers : faire tourner agents, approvals et sagas sans perdre l'état sur une panne."
---

# Exécution durable : Temporal et les workflows d'agents

L'exécution durable (*durable execution*) garantit qu'un programme long reprend exactement où il en était après une panne : son état n'est pas sauvegardé par le développeur, il est reconstruit en rejouant l'historique des événements de l'exécution.

:::tip En bref
- Un **workflow** Temporal est du code déterministe ; chaque commande et chaque résultat sont enregistrés dans un **event history**, et une reprise rejoue ce code contre l'historique.
- Tout effet de bord est une **activity** : appel de modèle, tool call, écriture backend. Elle a ses timeouts et sa retry policy ; le workflow ne voit que le résultat final.
- Pour un agent, le gain est direct : la réponse du LLM est **enregistrée**, pas recalculée au rejeu ; le non-déterminisme du modèle est capturé.
- L'approval humaine est un **signal**, l'expiration d'une offre un **timer** durable ; le `workflowId` est l'idempotency key de l'intention.
- La saga s'écrit comme du code ordinaire, avec des compensations enregistrées au fil de l'eau ; au-delà du pivot (l'émission du billet), on ne compense plus, on réessaie.
- Le prix : des contraintes de déterminisme, un historique à borner, une brique de plus à opérer.
:::

## Le concept

| Pièce | Rôle | Règle |
| --- | --- | --- |
| **Workflow** | la logique d'orchestration, écrite dans le langage du SDK (Java, Go, Python, TypeScript…) | déterministe : pas d'horloge système, de hasard, d'I/O ni de thread |
| **Event history** | journal append-only de l'exécution : démarrage, activities planifiées et terminées, timers, signals | la source de vérité ; c'est lui qui est persisté, pas les variables |
| **Replay** | un worker reconstruit l'état d'un workflow en réexécutant son code contre l'historique | une commande produite au rejeu doit correspondre à celle de l'historique |
| **Activity** | une fonction avec effet de bord, exécutée par un worker | timeouts obligatoires, retry automatique, idempotente côté effet |
| **Signal** | message asynchrone envoyé à un workflow en cours (une approval) | enregistré dans l'historique ; aucune réponse à l'émetteur |
| **Query** | lecture synchrone de l'état d'un workflow | ne modifie rien, ne bloque pas |
| **Update** | écriture synchrone avec validation et réponse | quand l'appelant doit savoir si sa demande est acceptée |
| **Timer** | attente durable (`Workflow.sleep`, `Workflow.await` avec délai) | survit aux redémarrages ; minutes ou mois |
| **Task queue** | file nommée sur laquelle les workers interrogent le service | sépare les charges : workflows, activities LLM, activities booking |
| **Worker** | processus de l'application qui exécute workflows et activities | sans état ; on en ajoute pour monter en charge |

Le service Temporal (serveur auto-hébergé ou Temporal Cloud) ne connaît pas le code : il stocke l'historique, distribue les tâches sur les task queues et tient les timers. Le code tourne dans les workers de l'équipe.

## Le problème résolu

Un parcours d'agent d'entreprise n'est pas un appel HTTP. Une réservation enchaîne repricing, approval du voyageur, création du PNR, autorisation de paiement, émission du billet. Une proposition de rebooking attend la réponse d'un voyageur pendant des heures. Chacune de ces étapes peut échouer, et le processus qui les porte peut redémarrer à tout moment.

| Sans exécution durable | Ce qui casse |
| --- | --- |
| État en mémoire du serveur | un déploiement perd toutes les réservations en cours d'approval |
| Table d'état + scheduler maison | chaque étape réécrit la persistance, les retries, les timeouts, la reprise ; les timers longs deviennent des jobs de sondage |
| Retries dispersés dans chaque appel | pas de vue d'ensemble ; une compensation oubliée laisse un PNR orphelin et une autorisation de paiement pendante |
| Attente humaine par sondage | une approval arrivée pendant un redémarrage est perdue ou traitée deux fois |
| Boucle d'agent dans un processus | une panne au 6ᵉ tool call relance tout : le modèle est rappelé, il choisit autre chose, et les effets déjà produits sont refaits |

Le dernier point est propre aux agents : **rejouer un agent depuis le début ne reproduit pas son exécution**. Il faut enregistrer ce qu'il a décidé, pas seulement d'où il est parti.

## Comment ça marche

[![Trois zones : le Temporal Service avec l'event history et les task queues ; le worker qui exécute le workflow déterministe (reprice, proposeRebooking, attente d'approval avec timer de 2 h, saga createPnr, authorize, ticket, puis compensate) ; les workers d'activities (MCP server, model gateway, booking et PSP, compensations) ; le voyageur envoie le signal approve ; l'historique est rejoué vers le workflow après une panne](/img/schemas/temporal-workflow-agent.drawio.svg)](pathname:///img/schemas/temporal-workflow-agent.drawio.svg)

*Le workflow décide, les activities agissent, l'historique se souvient : au rejeu, la réponse du LLM est relue, pas recalculée.*

### Le rejeu

1. Un worker exécute le code du workflow. Chaque appel d'activity, timer ou attente produit une **commande** envoyée au service.
2. Le service enregistre la commande (`ActivityTaskScheduled`), puis le résultat quand une activity se termine (`ActivityTaskCompleted`).
3. Le worker tombe. Un autre worker reprend l'exécution : il réexécute le code **depuis le début**, mais chaque appel d'activity déjà terminé reçoit son résultat depuis l'historique, sans être exécuté.
4. Le code arrive au premier point sans résultat enregistré ; l'exécution réelle reprend là.

Le rejeu impose une contrainte forte : le code doit produire **les mêmes commandes dans le même ordre**. Une divergence (une branche qui dépend de l'heure système, un appel ajouté par un déploiement) provoque une erreur de non-déterminisme et bloque l'exécution.

### Les contraintes de déterminisme

| Interdit dans le workflow | À utiliser (SDK Java) | Pourquoi |
| --- | --- | --- |
| `System.currentTimeMillis()`, `Instant.now()` | `Workflow.currentTimeMillis()` | l'heure du rejeu n'est pas celle de l'exécution initiale |
| `UUID.randomUUID()`, `Random` | `Workflow.randomUUID()`, `Workflow.newRandom()` | valeurs fixées dans l'historique |
| `Thread.sleep` | `Workflow.sleep(Duration)` | timer durable, enregistré |
| Threads, `CompletableFuture` | `Async.function`, `Promise` | ordonnancement déterministe |
| I/O, appel HTTP, base, LLM | une activity | effet de bord, donc hors du code rejoué |
| Itération sur un `HashMap` non ordonné | collections ordonnées | l'ordre des commandes doit être stable |

**Faire évoluer le code.** Un workflow en cours depuis trois jours doit pouvoir être rejoué par la nouvelle version du worker. Une modification qui change la séquence de commandes se protège par `Workflow.getVersion("changeId", Workflow.DEFAULT_VERSION, 1)` : les anciennes exécutions suivent l'ancienne branche, les nouvelles la nouvelle. Le *worker versioning* (déploiements de workers épinglés par version) est l'autre approche. Le choix se formalise en ADR, car il conditionne les déploiements.

### Activities : timeouts et retries

Chaque activity a au moins un `StartToCloseTimeout` (durée d'une tentative) ou un `ScheduleToCloseTimeout` (durée totale, retries compris). La retry policy par défaut réessaie sans limite de tentatives, avec un backoff exponentiel ; pour un appel de modèle ou un backend payant, on la borne toujours.

| Activity | Timeout de départ | Retry | Erreurs non retryables |
| --- | --- | --- | --- |
| Appel de modèle | `StartToClose` de l'ordre de la minute | 3 tentatives, backoff ; `429` et `5xx` retryables | refus de contenu, structured output invalide après réparation |
| Lecture MCP (reprice, PNR) | quelques secondes | 3 tentatives | `OFFER_NOT_FOUND` |
| Écriture backend (PNR, paiement) | quelques dizaines de secondes | 5 tentatives, même idempotency key | `PAYMENT_DECLINED`, `FARE_NO_LONGER_AVAILABLE` |
| Capture du paiement (après le pivot) | quelques dizaines de secondes | sans limite, intervalle maximal long, alerte au-delà d'un seuil | aucune : elle doit finir par réussir |

Toutes ces valeurs sont des points de départ à calibrer sur les latences mesurées.

Un retry d'activity est **une nouvelle exécution de l'effet**. Si `createPnr` expire après que le backend a créé le PNR, le retry recrée un PNR, sauf si l'appel porte une idempotency key stable. La clé ne se génère pas dans l'activity : elle vient du workflow (`workflowId` + nom de l'étape), identique à chaque tentative et à chaque rejeu.

## Agents et Temporal

### La boucle d'agent comme workflow

Dans une boucle d'agent (voir [Agent loop et harness](../fondamentaux/agent-loop-et-harness.md)), le harness appelle le modèle, exécute les tool calls demandés, recommence. Placée dans un workflow :

| Élément de la boucle | Dans Temporal | Conséquence |
| --- | --- | --- |
| Appel du modèle | activity | la réponse est dans l'historique ; au rejeu, le modèle n'est pas rappelé |
| Tool call | activity, une par appel | retry et timeout par outil ; un outil déjà exécuté n'est pas refait |
| Choix du prochain outil par le modèle | branchement du workflow sur le résultat de l'activity | déterministe, car le résultat vient de l'historique |
| Nombre maximal de tours | compteur du workflow | la boucle est bornée par le code, pas par le prompt |
| Approval d'une action engageante | signal, avec timer | l'attente dure des heures sans processus bloqué |
| État visible par l'interface | query | « en attente de votre accord », « billet en cours d'émission » |

```java
public RebookingOutcome handle(DisruptionCase c) {
    for (int turn = 0; turn < MAX_TURNS; turn++) {
        // Le contexte de la conversation vit dans un store, pas dans l'historique : on passe des références.
        LlmStep step = llm.nextStep(c.caseId(), turn, c.promptVersion());
        if (step.isFinal()) {
            proposal = step.proposal();                  // structured output revalidé dans l'activity
            break;
        }
        for (ToolCall call : step.toolCalls()) {
            if (!READ_ONLY_TOOLS.contains(call.name())) {
                return RebookingOutcome.escalate("WRITE_TOOL_REQUESTED");  // le code décide, pas le modèle
            }
            tools.execute(c.caseId(), turn, call);       // activity ; résultat ajouté au store
        }
    }
    if (proposal == null) return RebookingOutcome.escalate("MAX_TURNS");
    status = Status.AWAITING_TRAVELER;
    boolean answered = Workflow.await(Duration.ofHours(2), () -> choice != null);  // signal ou timer
    ...
}
```

Trois décisions dans ce code :

- **Seuls des outils de lecture sont exécutables dans la boucle.** Une écriture demandée par le modèle sort de la boucle ; l'écriture engageante vient après l'approval, dans la saga, écrite en code.
- **`promptVersion` est une entrée du workflow.** Changer le prompt modifie l'implémentation de l'activity, pas la séquence de commandes : le rejeu ne casse pas. Mais une exécution commencée avec la version 12 doit finir avec la version 12, pour que l'audit reste lisible (voir [Prompt registry](../fondamentaux/prompt-registry.md)).
- **Le contexte passe par référence.** Chaque entrée et sortie d'activity est copiée dans l'historique. Passer toute la conversation à chaque tour fait grossir l'historique de façon quadratique.

### Les limites de l'historique

:::caution À vérifier
La documentation Temporal fixe des limites par exécution : de l'ordre de 50 000 événements et 50 Mo d'historique (avec des avertissements bien avant), et une taille maximale par payload de l'ordre de 2 Mo. Vérifier les valeurs exactes pour la version du serveur ou pour Temporal Cloud.
:::

Pour un agent, ces limites se rencontrent vite : prompts longs, résultats d'outils volumineux, conversations de plusieurs dizaines de tours. Les parades :

| Parade | Principe |
| --- | --- |
| *Claim check* | l'activity écrit le contenu volumineux dans un store (objet, base) et renvoie une référence |
| Continue-As-New | le workflow se termine et redémarre avec un état résumé et un historique vide, même `workflowId` |
| Child workflows | un sous-agent ou une sous-tâche a son propre historique |
| `PayloadCodec` | chiffrement et compression des payloads ; l'historique est lisible dans l'interface Temporal, donc les données personnelles et les prompts aussi, sans codec |

Le streaming de tokens vers l'utilisateur ne passe pas par Temporal : l'activity diffuse sur un canal annexe et ne renvoie au workflow que le résultat final.

### Approval : signal, update ou activity asynchrone

| Mécanisme | Quand | Compromis |
| --- | --- | --- |
| **Signal** `approve(decision)` + `Workflow.await(timeout, condition)` | l'approval service transmet l'accord ; personne n'attend de réponse synchrone | simple ; l'émetteur ne sait pas si l'accord a été pris en compte (une query le dit) |
| **Update** avec validateur | l'interface doit afficher tout de suite « accord refusé : le prix a changé » | réponse synchrone ; nécessite une version récente du serveur et du SDK |
| Activity à complétion asynchrone | un système externe termine l'activity avec un task token | adapté à une intégration existante (outil de ticketing, BPM) ; plus de plomberie |

Dans tous les cas, l'accord porte sur une **empreinte du payload** (offre, prix) vérifiée par le workflow, et seul l'approval service a le droit d'envoyer le signal : jamais l'agent, jamais le MCP server au nom du modèle. C'est la traduction dans Temporal de la règle « approval hors du modèle » des [interfaces agent-ready](../protocoles/interfaces-agent-ready.md).

### `workflowId` = idempotency key

Démarrer un workflow avec un `workflowId` déjà en cours échoue (`WorkflowExecutionAlreadyStarted`) : deux appels `create_booking` avec la même clé ne lancent pas deux sagas.

```java
WorkflowOptions options = WorkflowOptions.newBuilder()
    .setWorkflowId(idempotencyKey)
    .setTaskQueue("booking-workflows")
    .setWorkflowIdReusePolicy(WorkflowIdReusePolicy.WORKFLOW_ID_REUSE_POLICY_REJECT_DUPLICATE)
    .build();
BookingWorkflow wf = client.newWorkflowStub(BookingWorkflow.class, options);
try {
    WorkflowClient.start(wf::book, request);
} catch (WorkflowExecutionAlreadyStarted e) {
    // même clé : on ne relance rien, on renvoie l'état de l'exécution existante (query)
}
```

Deux nuances :

- Le refus par défaut ne vaut que pour une exécution **en cours**. Pour refuser aussi une clé déjà terminée, il faut la *reuse policy* `REJECT_DUPLICATE`.
- La garantie ne dure que pendant la **rétention** du namespace : passé ce délai, l'historique est supprimé et la clé redevient libre. L'idempotency store du MCP server reste donc la référence longue ; Temporal est la seconde barrière.

Depuis Kafka, un consumer démarre le workflow avec `workflowId` = `eventId`, ou envoie un signal à un workflow existant avec *signal-with-start* (un workflow par PNR qui reçoit les perturbations successives) : le commit de l'offset suit immédiatement, et le traitement long sort du consumer (voir [Agents et Kafka](./agents-kafka.md)).

## Application : la booking saga voyage

La [booking saga](../cas-usage-voyage/booking-saga.md) s'écrit comme un workflow : repricing, attente de l'approval bornée par l'expiration de l'offre, puis création du PNR, autorisation du paiement, émission du billet, capture.

```java
@WorkflowInterface
public interface BookingWorkflow {
    @WorkflowMethod
    BookingResult book(BookingRequest request);

    @SignalMethod
    void approve(ApprovalDecision decision);

    @QueryMethod
    BookingStatus status();
}

public class BookingWorkflowImpl implements BookingWorkflow {

    private final PricingActivities pricing = Workflow.newActivityStub(PricingActivities.class,
        ActivityOptions.newBuilder()
            .setStartToCloseTimeout(Duration.ofSeconds(10))
            .setRetryOptions(RetryOptions.newBuilder().setMaximumAttempts(3).build())
            .build());

    private final BookingActivities booking = Workflow.newActivityStub(BookingActivities.class,
        ActivityOptions.newBuilder()
            .setTaskQueue("booking-activities")
            .setStartToCloseTimeout(Duration.ofSeconds(30))
            .setRetryOptions(RetryOptions.newBuilder()
                .setInitialInterval(Duration.ofSeconds(2))
                .setMaximumAttempts(5)
                .setDoNotRetry("PaymentDeclined", "FareNoLongerAvailable")
                .build())
            .build());

    private final CaptureActivities capture = Workflow.newActivityStub(CaptureActivities.class,
        ActivityOptions.newBuilder()
            .setTaskQueue("booking-activities")
            .setStartToCloseTimeout(Duration.ofSeconds(30))
            .setRetryOptions(RetryOptions.newBuilder()
                .setMaximumInterval(Duration.ofMinutes(10))   // aucune limite de tentatives : doit réussir
                .build())
            .build());

    private ApprovalDecision decision;
    private BookingStatus status = BookingStatus.PRICING;

    @Override
    public BookingResult book(BookingRequest req) {
        String k = Workflow.getInfo().getWorkflowId();        // = idempotency key de l'intention

        Quote quote = pricing.reprice(req.offerId());
        if (!quote.price().equals(req.expectedPrice())) {
            return BookingResult.priceChanged(quote);         // résultat normal, pas une erreur
        }

        status = BookingStatus.AWAITING_APPROVAL;
        long validityMs = quote.expiresAtEpochMillis() - Workflow.currentTimeMillis();
        boolean answered = validityMs > 0
            && Workflow.await(Duration.ofMillis(validityMs), () -> decision != null);
        if (!answered) return BookingResult.approvalExpired();
        if (!decision.approved() || !decision.payloadFingerprint().equals(quote.fingerprint())) {
            return BookingResult.denied();
        }

        status = BookingStatus.BOOKING;
        Saga saga = new Saga(new Saga.Options.Builder().build());
        Ticket ticket;
        try {
            saga.addCompensation(booking::cancelPnr, k);      // avant l'appel : le résultat peut être inconnu
            Pnr pnr = booking.createPnr(k, quote);
            saga.addCompensation(booking::voidAuthorization, k);
            booking.authorizePayment(k, quote.price(), req.paymentMethodId());
            ticket = booking.issueTicket(k, pnr);             // pivot : au-delà, on ne compense plus
        } catch (ActivityFailure e) {
            Workflow.newDetachedCancellationScope(saga::compensate).run();
            status = BookingStatus.FAILED;
            throw e;
        }

        status = BookingStatus.TICKETED;
        capture.capturePayment(k);                            // retriable jusqu'au succès
        return BookingResult.confirmed(ticket);
    }

    @Override
    public void approve(ApprovalDecision d) {
        if (decision == null) decision = d;                   // un second signal ne remplace pas le premier
    }

    @Override
    public BookingStatus status() {
        return status;
    }
}
```

Les choix, et pourquoi :

| Choix | Pourquoi |
| --- | --- |
| Timer d'approval = durée de validité de l'offre | une approval après expiration engagerait un prix qui n'existe plus ; le workflow rend `approvalExpired` et l'agent relance un repricing |
| Vérification de l'empreinte dans le workflow | l'accord porte sur un payload précis ; un signal pour une autre offre est refusé |
| Compensation enregistrée **avant** l'appel | si `createPnr` expire, le PNR existe peut-être ; `cancelPnr(k)` doit être idempotent et tolérer « introuvable » |
| Compensations par clé `k`, pas par résultat | une compensation doit pouvoir s'exécuter même quand l'étape n'a pas rendu de résultat |
| `issueTicket` comme pivot | après l'émission, annuler coûte (fare rules) ; la suite (capture) est *retriable*, pas *compensable* |
| `setDoNotRetry` sur les refus métier | un paiement refusé ne se retente pas ; il déclenche la compensation |
| Compensation dans une portée détachée | elle s'exécute même si le workflow est annulé |
| `approve` ignore un second signal | deux clics, ou un signal rejoué par l'approval service, ne changent pas la décision |

**Approval avant ou dans le workflow ?** La fiche [Intégrer un MCP server](../protocoles/integration-mcp-server.md) démarre le workflow après l'approval ; ici le workflow l'attend. Le premier choix ne crée de workflows que pour des intentions approuvées ; le second donne un seul propriétaire durable à l'attente, au timer d'expiration et à l'audit. Pour la disruption, où la proposition de l'agent et l'accord du voyageur font partie du même processus, le second s'impose.

## Compromis et alternatives

| Critère | Orchestration maison | **Temporal** | AWS Step Functions | Camunda 8 | Chorégraphie Kafka | LangGraph + checkpointer |
| --- | --- | --- | --- | --- | --- | --- |
| Modèle | table d'état, scheduler, outbox | code (Java, Go, Python, TypeScript…) | JSON (Amazon States Language) | BPMN | événements entre services | graphe Python d'état |
| État durable | à écrire | historique d'événements, rejeu | géré par le service | géré par le moteur | réparti dans chaque service | checkpoint par étape |
| Timers longs, attente humaine | jobs de sondage | timers et signals natifs | callback `.waitForTaskToken` | user tasks, timers BPMN | à construire | `interrupt()` |
| Compensation | à écrire | code (`Saga`) | états `Catch` explicites | modélisée en BPMN | chaque service réagit à un événement d'échec | à écrire dans les nœuds |
| Contraintes | aucune imposée | déterminisme du code de workflow | limites de durée et d'historique par type de workflow | modèle BPMN à maintenir avec le code | aucun propriétaire de l'état global | pas d'activities avec retry policy natives |
| Visibilité | celle qu'on construit | historique de chaque exécution, interface | console, historique | Operate, modèle lisible par le métier | traces distribuées à recoller | traces de graphe |
| Exploitation | votre base | cluster Temporal ou Temporal Cloud | service managé, lié à AWS | cluster Zeebe ou SaaS | le cluster Kafka existant | votre base |
| Pour les agents | possible, coûteux | boucle d'agent, tool calls et approvals durables | possible ; boucle dynamique peu naturelle en JSON | adapté quand le métier lit le processus | diffusion de faits, pas d'état de bout en bout | conversation et streaming ; durabilité plus légère |

Quand choisir quoi :

- **Temporal** : processus longs avec effets engageants, compensations et attente humaine, équipe à l'aise avec le code et prête à opérer (ou acheter) le service.
- **Step Functions** : plateforme AWS, étapes surtout composées de services AWS ; le type *Standard* pour les processus longs (jusqu'à un an), *Express* pour les traitements courts à haut débit.
- **Camunda** : le processus est un artefact partagé avec le métier, qui le lit et le valide en BPMN.
- **Chorégraphie Kafka** : réactions indépendantes à un fait, sans état de bout en bout ni compensation coordonnée. Au-delà de deux étapes avec effet, le propriétaire de l'état manque.
- **LangGraph** : la conversation elle-même (tours, streaming, état de dialogue), voir [State graphs avec LangGraph](../fondamentaux/state-graphs-langgraph.md). Les deux se combinent : la conversation dans le graphe, la transaction dans un workflow.
- **Orchestration maison** : un seul processus court, une seule équipe, aucun timer long. Dès la deuxième saga, le moteur maison devient un produit à maintenir.

## Pièges

- **Un appel non déterministe dans le workflow.** `Instant.now()`, un `UUID` aléatoire, un appel HTTP : le rejeu diverge. Revue de code et tests de rejeu (le SDK Java fournit `WorkflowReplayer` pour rejouer des historiques réels contre le nouveau code).
- **Un déploiement qui change la séquence de commandes sans `getVersion`.** Les exécutions en cours échouent au rejeu. Rejouer en CI un échantillon d'historiques de production.
- **Une retry policy illimitée sur un appel de modèle.** Une panne du fournisseur devient une facture. Borner les tentatives, classer les erreurs.
- **Une idempotency key générée dans l'activity.** Chaque tentative a sa propre clé : double PNR. La clé vient du workflow.
- **Toute la conversation en paramètre d'activity.** L'historique explose. Références, claim check, Continue-As-New.
- **Données personnelles en clair dans l'historique.** Lisible par quiconque accède à l'interface. `PayloadCodec`, références plutôt que données.
- **Compenser après le pivot.** Annuler un billet émis parce que la capture a échoué. Après le pivot, on réessaie, puis on escalade.
- **L'agent qui peut envoyer le signal d'approval.** L'accord n'est plus hors du modèle. Seul l'approval service a ce droit.
- **Temporal comme bus d'événements.** Des signals vers des milliers de workflows pour diffuser un fait : c'est le rôle de Kafka. Temporal porte l'état d'un processus, Kafka diffuse les faits.

## Questions d'architecte

1. **Pourquoi un appel de LLM est-il une activity et non du code de workflow ?** C'est un effet non déterministe ; en activity, sa réponse est enregistrée et relue au rejeu, avec timeout et retry policy propres.
2. **Que se passe-t-il si le worker tombe pendant l'attente d'approval ?** Rien de visible : le timer et le signal sont tenus par le service ; un autre worker rejoue l'historique et reprend l'attente.
3. **Comment éviter qu'un retry de `createPnr` crée deux PNR ?** Idempotency key stable dérivée du `workflowId` et de l'étape, transmise au backend ; compensation enregistrée avant l'appel et idempotente.
4. **Temporal garantit-il seul l'idempotence de `create_booking` ?** Non : le refus d'un `workflowId` en double ne vaut que pendant la rétention et selon la reuse policy ; l'idempotency store reste la référence.
5. **Temporal, Step Functions ou chorégraphie Kafka pour la booking saga ?** Chorégraphie exclue (pas de propriétaire de l'état ni des compensations) ; Temporal si boucle d'agent et approvals en code, multi-cloud ; Step Functions si plateforme AWS et étapes surtout managées.

## Voir aussi

- [Agents et Kafka](./agents-kafka.md)
- [Booking saga (cas voyage)](../cas-usage-voyage/booking-saga.md)
- [Checkout saga (cas e-commerce)](../cas-usage-ecommerce/checkout-saga.md)
- [Intégrer un MCP server aux systèmes existants](../protocoles/integration-mcp-server.md)
- [Outbox et idempotence](../conception/outbox-idempotence.md)
- [State graphs avec LangGraph](../fondamentaux/state-graphs-langgraph.md)
- [Agent ou workflow](../fondamentaux/agent-ou-workflow.md)
- [Deterministic simulation testing](../fiabilite-evals/deterministic-simulation-testing.md)

## Sources

- Documentation Temporal (workflows, activities, event history, signals, queries, updates, versioning) : <https://docs.temporal.io>
- SDK Java Temporal (API `Workflow`, `Saga`, `WorkflowReplayer`) : <https://www.javadoc.io/doc/io.temporal/temporal-sdk/latest/index.html>
- Documentation AWS Step Functions : <https://docs.aws.amazon.com/step-functions/latest/dg/welcome.html>
- Documentation Camunda 8 : <https://docs.camunda.io>
- Chris Richardson, pattern *Saga* : <https://microservices.io/patterns/data/saga.html>
- Microsoft Azure Architecture Center, *Compensating Transaction pattern* : <https://learn.microsoft.com/en-us/azure/architecture/patterns/compensating-transaction>
- Hector Garcia-Molina, Kenneth Salem, « Sagas », ACM SIGMOD 1987.
