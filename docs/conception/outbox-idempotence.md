---
title: Outbox et idempotence
sidebar_label: Outbox et idempotence
sidebar_position: 7
description: "Transactional outbox, livraison at-least-once et réactions idempotentes : ne perdre aucun événement sans transaction distribuée. Application aux réactions de l'assistant de pré-consultation."
---

# Outbox et idempotence

Quand un changement d'état doit être suivi d'une réaction (rédiger la synthèse, notifier le cabinet), on n'appelle pas la réaction directement : on écrit l'événement dans une table *outbox*, dans la même transaction que l'état. Un relais le lit ensuite et appelle des réactions idempotentes.

:::tip En bref
- Écrire en base puis publier sont deux opérations sans transaction commune : c'est le problème du *dual write*.
- L'outbox les ramène à une seule transaction : l'état et l'événement sont écrits ensemble, ou pas du tout.
- La livraison est *at-least-once* : on accepte les doublons, jamais les pertes.
- Chaque réaction enregistre `(event_id, handler)` ; un identifiant d'événement déterministe rend la déduplication possible.
- Un effet externe (une notification) ne se dédoublonne pas par `on conflict` : on enregistre l'intention avant d'agir.
:::

## Le concept

Trois notions vont ensemble.

**La transactional outbox.** Quand un changement d'état doit produire un message, on insère le message dans une table `outbox`, **dans la même transaction** que le changement d'état. Un **relais** lit cette table et appelle les abonnés (ou publie sur un bus). Soit les deux sont écrits, soit aucun.

**La livraison at-least-once.** Le relais peut s'arrêter entre l'appel d'un abonné et le marquage « traité » ; il rappellera. On accepte donc les **doublons**, jamais les pertes. La livraison *exactly-once* n'existe pas en réseau ; on obtient un **effet** exactement une fois.

**L'idempotent consumer.** Traiter deux fois le même événement doit produire le même état que le traiter une fois. Deux moyens, souvent combinés :

| Moyen | Principe |
| --- | --- |
| Table de déduplication | on enregistre `(event_id, handler)` une fois le traitement fait ; un doublon est ignoré |
| Écritures idempotentes par construction | `insert … on conflict do nothing`, upsert sur une clé naturelle, vérification de l'état avant d'agir |

Pour que la déduplication marche, l'identifiant de l'événement doit être **déterministe** : la même étape rejouée produit le même `event_id`.

## Le problème qu'il résout

Le *dual write* : écrire en base puis publier dans une file, ou appeler un service, sont deux opérations sans transaction commune.

| Ordre | Ce qui casse |
| --- | --- |
| Base, puis réaction | arrêt entre les deux : l'état a changé, la réaction est **perdue** |
| Réaction, puis base | arrêt entre les deux : la réaction a eu lieu pour un changement qui **n'existe pas** |
| Les deux dans un `try` | ne résout rien : le processus peut s'arrêter n'importe où |

Version la plus naïve : lancer la réaction dans une tâche asyncio « fire-and-forget » après le commit. Un redéploiement au mauvais moment, et la synthèse n'est jamais rédigée. Le médecin ouvre la consultation sans rien. Pire : le red flag a été affiché au patient, mais le cabinet n'a jamais été notifié.

## Application à l'assistant de pré-consultation

Produit fictif, conçu pour illustrer des patterns d'architecture. Ce n'est ni un dispositif médical ni un avis médical.

### Les réactions

| Événement | Réaction | Ce qui la rend idempotente |
| --- | --- | --- |
| `pre_consultation.completed` | rédiger la synthèse | ne fait rien si une synthèse existe déjà pour cette pré-consultation |
| `red_flag.detected` | notifier le cabinet | intention enregistrée avec une clé unique avant l'envoi ; clé d'idempotence transmise au service de notification |
| `pre_consultation.expired` | purger les données | une suppression rejouée ne supprime rien de plus |

### 1. L'agrégat enregistre, le dépôt écrit tout ensemble

L'agrégat `PreConsultation` accumule ses événements (voir [DDD tactique](./ddd-tactique.md)). Le dépôt les retire et les écrit avec l'état, dans une transaction, avec un contrôle de version optimiste :

```python
import json

import asyncpg

from preconsultation.domain import DomainEvent, PreConsultation


class ConflitDeVersion(Exception):
    pass


class PostgresPreConsultationRepository:
    def __init__(self, pool: asyncpg.Pool) -> None:
        self.pool = pool

    async def save(self, pc: PreConsultation) -> None:
        events = pc.pull_events()
        async with self.pool.acquire() as conn, conn.transaction():
            status = await conn.execute(
                "update pre_consultations set etat = $1::jsonb, statut = $2, "
                "version = version + 1 where id = $3 and version = $4",
                serialiser(pc), pc.statut, pc.id, pc.version,
            )
            if status == "UPDATE 0":
                raise ConflitDeVersion(pc.id)
            await conn.executemany(
                "insert into outbox (event_id, type, pre_consultation_id, occurred_at, data) "
                "values ($1, $2, $3, $4, $5::jsonb) on conflict (event_id) do nothing",
                [(e.event_id, e.type, e.pre_consultation_id, e.occurred_at, json.dumps(e.data))
                 for e in events],
            )
        pc.version += 1
```

(L'insertion initiale d'une nouvelle pré-consultation et `serialiser` sont omis.)

Le `on conflict (event_id) do nothing` dédoublonne **à l'émission** : un nœud du graphe rejoué après une reprise réécrit le même événement, qui est ignoré.

### 2. L'identifiant est déterministe

```python
@property
def event_id(self) -> str:
    return f"{self.type}:{self.pre_consultation_id}:{self.key}"
```

La clé vient de l'agrégat : `"0"` pour `pre_consultation.started`, le nom de l'étape pour `step.completed`, le compteur de red flags pour `red_flag.detected`. Un `uuid4()` ici casserait toute la chaîne : chaque rejeu produirait un nouvel événement.

### 3. Le relais suit chaque abonné

```python
import logging
from collections.abc import Awaitable, Callable
from typing import Protocol

log = logging.getLogger(__name__)

Handler = Callable[[DomainEvent], Awaitable[None]]
MAX_TENTATIVES = 5


class OutboxStore(Protocol):
    async def non_distribues(self, limite: int) -> list[DomainEvent]: ...
    async def deja_traite(self, event_id: str, handler: str) -> bool: ...
    async def marquer_traite(self, event_id: str, handler: str) -> None: ...
    async def marquer_distribue(self, event_id: str) -> None: ...
    async def compter_echec(self, event_id: str) -> int: ...
    async def vers_dead_letter(self, event_id: str) -> None: ...


class Relais:
    def __init__(self, store: OutboxStore, abonnes: dict[str, list[tuple[str, Handler]]]) -> None:
        self.store = store
        self.abonnes = abonnes

    async def relayer(self, limite: int = 100) -> int:
        echecs = 0
        for event in await self.store.non_distribues(limite):
            complet = True
            for nom, handler in self.abonnes.get(event.type, []):
                if await self.store.deja_traite(event.event_id, nom):
                    continue
                try:
                    await handler(event)
                except Exception:
                    log.exception("réaction %s en échec pour %s", nom, event.event_id)
                    complet, echecs = False, echecs + 1
                    continue
                await self.store.marquer_traite(event.event_id, nom)
            if complet:
                await self.store.marquer_distribue(event.event_id)
            elif await self.store.compter_echec(event.event_id) >= MAX_TENTATIVES:
                await self.store.vers_dead_letter(event.event_id)
        return echecs
```

Quatre propriétés :

- un abonné en échec **n'empêche pas les autres** ;
- un abonné réussi **n'est pas rejoué** (`deja_traite`) ;
- l'événement **reste dans l'outbox** tant qu'un abonné n'a pas réussi ;
- au-delà de cinq échecs, l'événement part en **dead letter** : il cesse d'être rejoué, et une alerte se déclenche. Sans cette limite, un handler qui échoue toujours serait rappelé sans fin.

`marquer_traite` est appelé **après** le handler, hors de sa transaction. Un arrêt entre les deux rejoue le handler : c'est pourquoi chaque handler doit être idempotent par construction.

Avec plusieurs relais en parallèle, `non_distribues` lit avec `select … for update skip locked` : deux relais ne prennent pas la même ligne en même temps.

### 4. Des réactions idempotentes

```python
class Reactions:
    def __init__(self, repo, syntheses, notifications, writer: "SummaryWriter") -> None:
        self.repo, self.syntheses = repo, syntheses
        self.notifications, self.writer = notifications, writer

    async def rediger_synthese(self, event: DomainEvent) -> None:
        if await self.syntheses.existe(event.pre_consultation_id):
            return  # rejeu : la synthèse déjà rédigée n'est pas remplacée
        pc = await self.repo.get(event.pre_consultation_id)
        texte = await self.writer.rediger(pc)
        await self.syntheses.inserer_si_absente(pc.id, texte)

    async def notifier_cabinet(self, event: DomainEvent) -> None:
        # 1. l'intention, avec une clé unique : insert ... on conflict do nothing
        await self.notifications.enregistrer(cle=event.event_id, pre_consultation_id=event.pre_consultation_id)
        # 2. l'envoi, avec la même clé comme idempotency key côté service ;
        #    envoyer() marque la notification comme envoyée une fois l'accusé reçu
        if not await self.notifications.deja_envoyee(event.event_id):
            await self.notifications.envoyer(cle=event.event_id)
```

`rediger_synthese` mérite une remarque. Rejouée sans la vérification `existe`, elle rappellerait le modèle et **remplacerait** la synthèse par un autre texte : l'état resterait unique, mais le contenu changerait, peut-être pendant que le médecin la lit. Idempotent n'est pas déterministe. D'où la vérification avant d'agir, et `inserer_si_absente` pour le cas où deux relais passent en même temps.

### 5. Le test qui le prouve

```python
async def test_un_arret_entre_handler_et_marquage_ne_duplique_rien(monde) -> None:
    await monde.terminer_pre_consultation("pc-1")
    await monde.relais.relayer()
    # Arrêt simulé entre un handler et son marquage : tout est rejoué.
    monde.store.traites.clear()
    monde.store.distribues.clear()
    assert await monde.relais.relayer() == 0
    assert len(await monde.syntheses.pour("pc-1")) == 1
```

C'est un [test d'acceptance](./tests-acceptance.md) avec le dépôt en mémoire et un `SummaryWriter` factice. La version d'intégration fait la même chose avec Postgres et un relais arrêté brutalement.

## Compromis et alternatives

| Choix | Avantage | Coût |
| --- | --- | --- |
| Outbox en base plutôt que publication directe | aucune perte, sans transaction distribuée | une table à purger, un relais à surveiller, de la latence |
| Cohérence à terme | le tour de conversation n'attend pas les réactions | la synthèse arrive quelques secondes après la fin du parcours |
| Marquage après le handler | simple ; le handler garde ses propres transactions | handlers idempotents par construction obligatoires |
| Marquage dans la transaction du handler | effet exactement une fois pour les écritures en base | impossible pour un effet externe (notification) |
| Relais par sondage de la table | aucune brique de plus | latence de sondage, charge sur la base |

Autres options :

- **Change data capture** (Debezium) : le relais lit le journal de réplication de PostgreSQL au lieu d'interroger la table. Moins de charge, plus d'infrastructure.
- **`LISTEN / NOTIFY`** pour réveiller le relais : réduit la latence du sondage, sans remplacer l'outbox (les notifications ne sont pas durables).
- **Un bus de messages** (Redis Streams, Kafka) derrière le relais, quand d'autres équipes doivent s'abonner. L'outbox reste la source.
- **Un moteur d'exécution durable** (Temporal) si les réactions deviennent des processus longs. Voir aussi les sagas du [cas voyage](../cas-usage-voyage/booking-saga.md).

## Pièges

- **Un identifiant non déterministe.** `uuid4()` ou un horodatage pris au moment de l'écriture rendent la déduplication inopérante.
- **Une réaction idempotente mais non déterministe.** Voir `rediger_synthese` : vérifier « déjà fait ? » avant d'agir quand le contenu compte.
- **Un effet externe sans intention enregistrée.** Une notification ne se défait pas. Enregistrer l'intention avec une clé unique, puis envoyer avec cette clé comme idempotency key.
- **Pas de limite de tentatives.** Un handler toujours en échec est rejoué sans fin et bloque l'observabilité. Dead letter et alerte.
- **Deux stockages sans transaction commune.** L'état du graphe (checkpointer) et l'agrégat (dépôt) sont écrits séparément. Un arrêt entre les deux rejoue le nœud ; l'outbox absorbe l'événement en double, mais le nœud lui-même doit tolérer d'être rejoué.
- **Mettre le texte du patient dans l'événement.** Les événements ne portent que des identifiants ; l'abonné relit avec ses propres droits.
- **Compter sur l'ordre.** Deux relais peuvent traiter des événements dans le désordre. Un abonné qui suppose « `step.completed` arrive avant `pre_consultation.completed` » doit relire l'état plutôt que compter sur l'ordre.
- **Purger l'outbox trop tôt.** Un rapprochement périodique (« chaque `pre_consultation.completed` a-t-il sa synthèse ? ») a besoin de l'outbox comme preuve.

## Pour aller plus loin

- Chris Richardson, *Microservices Patterns* (Manning, 2018), chapitre 3 ; et microservices.io, patterns « Transactional outbox », « Polling publisher », « Transaction log tailing », « Idempotent consumer ».
- Martin Kleppmann, *Designing Data-Intensive Applications* (O'Reilly, 2017), chapitres 9 et 11.
- Pat Helland, « Idempotence Is Not a Medical Condition » (ACM Queue, 2012).
- Gregor Hohpe, Bobby Woolf, *Enterprise Integration Patterns* (2003) : *Idempotent Receiver*, *Dead Letter Channel*.

## Voir aussi

- [Agents et Kafka](../integration/agents-kafka.md) : outbox et déduplication côté agent.
- [Exécution durable avec Temporal](../integration/execution-durable-temporal.md) : `workflowId` comme idempotency key.
- [DDD tactique](./ddd-tactique.md)
- [Architecture hexagonale](./architecture-hexagonale.md)
- [Booking saga (cas voyage)](../cas-usage-voyage/booking-saga.md)
- [Checkout saga (cas e-commerce)](../cas-usage-ecommerce/checkout-saga.md)
- [Deterministic simulation testing](../fiabilite-evals/deterministic-simulation-testing.md)
