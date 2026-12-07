---
title: Architecture hexagonale
sidebar_label: Architecture hexagonale
sidebar_position: 6
description: "Ports et adaptateurs : un noyau qui ne connaît ni la base, ni le modèle de langage, ni l'interface. Application à l'assistant de pré-consultation, ports en typing.Protocol et faux pour les tests."
---

# Architecture hexagonale

L'architecture hexagonale, ou *ports and adapters*, place l'application au centre : elle ne connaît ni l'interface, ni la base, ni les services externes. Elle communique par des **ports**, sur lesquels des **adaptateurs** branchent une technologie.

:::tip En bref
- Les dépendances pointent vers l'intérieur : le domaine ne dépend de rien.
- Un port est posé par le noyau, dans ses propres termes : « extraire les slots », pas « appeler un LLM ».
- Pour un système agentique, le port isole ce qui est lent, coûteux et non déterministe : le modèle.
- Le chemin dégradé (que faire si le port tombe) se déclare sur le port.
- Un faux par port, une racine de composition par usage : production, tests, evals.
:::

## Le concept

L'architecture hexagonale a été décrite par Alistair Cockburn en 2005.

| Terme | Sens |
| --- | --- |
| Port | une interface posée par le noyau, dans ses propres termes : ce dont il a besoin, ou ce qu'il offre |
| Adaptateur | une implémentation d'un port pour une technologie : Postgres, LiteLLM, une CLI |
| Côté pilotant (*driving*, primaire) | ce qui appelle l'application : API, CLI, tests |
| Côté piloté (*driven*, secondaire) | ce que l'application appelle : base, modèle, notifications |
| Racine de composition | l'endroit unique où l'on choisit quels adaptateurs brancher |

La règle de dépendance : **les dépendances pointent vers l'intérieur**. Le domaine ne dépend de rien ; l'application dépend du domaine et de ses propres ports ; les adaptateurs dépendent des ports. L'hexagone n'a rien de géométrique : la forme dit seulement « plusieurs côtés équivalents, sans haut ni bas ».

Des variantes partagent cette règle : l'architecture en oignon (Jeffrey Palermo) et la *Clean Architecture* (Robert C. Martin).

## Le problème qu'il résout

Dans une architecture en couches naïve, la logique métier appelle directement la base et les API.

- **On ne teste rien sans infrastructure.** Tester la règle « une étape se termine quand ses slots ont une preuve » demande une base et un modèle.
- **On ne change pas de fournisseur sans réécrire.** Passer d'un modèle local à un modèle hébergé touche le métier.
- **Les détails techniques fuient dans le métier** : un format de réponse d'API, une exception de pilote SQL.

Pour un système agentique, un problème s'ajoute : **le modèle est lent, coûteux et non déterministe**. Sans port, chaque test appelle un modèle, et chaque échec de test peut venir du modèle plutôt que du code. On ne sait plus ce qu'on teste.

## Application à l'assistant de pré-consultation

Produit fictif, conçu pour illustrer des patterns d'architecture. Ce n'est ni un dispositif médical ni un avis médical.

### Trois couches

| Couche | Contenu | Connaît le modèle ? |
| --- | --- | --- |
| `domain/` | `PreConsultation`, `Slot`, `Preuve`, `validate_slots`, événements | non |
| `application/` | cas d'usage, ports, graphe LangGraph du tour | par des ports seulement |
| `adapters/` | LiteLLM, Postgres, mémoire, faux, CLI, rendu des prompts | oui |

Le graphe LangGraph est dans la couche application : il **est** l'orchestration du tour (voir [State graphs avec LangGraph](../fondamentaux/state-graphs-langgraph.md)). Ses nœuds n'appellent que des ports.

### Les ports

Ce sont des `typing.Protocol` : un adaptateur n'hérite de rien, il suffit qu'il ait les bonnes méthodes.

```python
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import Literal, Protocol

from preconsultation.domain import Etape, PreConsultation, Refus, Slot

Verdict = Literal["none", "ambiguous", "red_flag"]


@dataclass(frozen=True)
class ContexteTour:
    etape: Etape
    slots_manquants: tuple[str, ...]
    refus: tuple[Refus, ...]
    messages: tuple[str, ...]  # passés en messages, jamais interpolés dans un template


class InputGuard(Protocol):
    """Panne = échec fermé : l'appelant n'avance pas et oriente vers un humain."""

    async def evaluer(self, message: str) -> Verdict: ...


class SlotExtractor(Protocol):
    """Panne : aucun slot proposé ; l'étape ne progresse pas."""

    async def extraire(self, etape: Etape, messages_patient: Sequence[str]) -> list[Slot]: ...


class TurnAgent(Protocol):
    """Rédige la réponse du tour. Panne : réponse de repli fixe."""

    async def rediger(self, contexte: ContexteTour) -> str: ...


class ReplyGuard(Protocol):
    """Panne = échec fermé : la réponse est remplacée par la réponse de repli."""

    async def accepte(self, reponse: str) -> bool: ...


class SummaryWriter(Protocol):
    async def rediger(self, pc: PreConsultation) -> str: ...


class PreConsultationRepository(Protocol):
    async def get(self, id: str) -> PreConsultation: ...

    async def save(self, pc: PreConsultation) -> None:
        """Enregistre l'agrégat et ses événements dans l'outbox, ensemble."""
        ...


class Clock(Protocol):
    def now(self) -> datetime: ...
```

Trois propriétés à remarquer.

1. **Le port parle le langage du domaine.** `SlotExtractor.extraire` prend une `Etape` et rend des `Slot`. Aucun message au format d'un fournisseur, aucun JSON Schema. Le port ne dit pas « appelle un LLM », il dit « extrais les slots de cette étape ». C'est l'adaptateur qui construit le JSON Schema strict à partir des modèles Pydantic (voir [Structured outputs](../fondamentaux/structured-outputs.md)).
2. **Le chemin dégradé est déclaré sur le port.** Le docstring de chaque port de modèle dit ce qui se passe s'il tombe. L'appelant applique la règle ; le lecteur la trouve à côté du contrat.
3. **Le dépôt est un port comme un autre.** Il promet d'écrire l'agrégat et ses événements ensemble ; l'adaptateur Postgres le fait dans une transaction, l'adaptateur en mémoire dans un dictionnaire.

Deux instances d'`InputGuard` servent le triage : un guard rapide (petit classifier, temperature 0) et un guard approfondi, appelé seulement si le premier répond `ambiguous`. Même port, deux adaptateurs.

### Un nœud qui n'appelle que des ports

```python
MESSAGE_URGENCE = (
    "Ce que vous décrivez peut nécessiter une prise en charge urgente. "
    "Appelez le 15, ou le 112."
)
MESSAGE_ORIENTATION = (
    "Je ne peux pas poursuivre pour le moment. Le cabinet va reprendre contact avec vous."
)


@dataclass
class Ports:
    guard_rapide: InputGuard
    guard_approfondi: InputGuard
    extractor: SlotExtractor
    agent: TurnAgent
    reply_guard: ReplyGuard
    repo: PreConsultationRepository
    clock: Clock


async def triage(ports: Ports, message: str) -> Verdict | None:
    """Renvoie le verdict, ou None si un guard est en panne (échec fermé)."""
    try:
        verdict = await ports.guard_rapide.evaluer(message)
        if verdict == "ambiguous":
            verdict = await ports.guard_approfondi.evaluer(message)
    except Exception:
        return None
    return verdict


async def input_guard_node(ports: Ports, pc_id: str, message: str) -> str | None:
    """Renvoie un message fixe si le tour s'arrête ici, None sinon."""
    verdict = await triage(ports, message)
    if verdict is None:
        return MESSAGE_ORIENTATION
    if verdict == "red_flag":
        pc = await ports.repo.get(pc_id)
        pc.signaler_red_flag(ports.clock.now())
        await ports.repo.save(pc)
        return MESSAGE_URGENCE
    return None
```

Le message d'urgence est une constante : il n'est jamais généré. Le verdict `ambiguous` non résolu par le guard approfondi ne fait pas avancer non plus : le code ne connaît que `none` comme feu vert. Les règles de triage sont détaillées dans [Guardrails et escalade](../securite-identite/guardrails-et-escalade.md).

### Les adaptateurs

| Adaptateur | Implémente |
| --- | --- |
| `LlmSlotExtractor`, `LlmTurnAgent`, `LlmSummaryWriter` | les ports de modèle, via LiteLLM et le [registre de prompts](../fondamentaux/prompt-registry.md) |
| `LlmInputGuard`, `LlmReplyGuard` | les guards, avec un modèle et un prompt propres |
| `PostgresPreConsultationRepository` | dépôt et outbox, dans une transaction |
| `InMemoryPreConsultationRepository` | même contrat, pour les tests |
| `FakeSlotExtractor`, `FakeInputGuard`… | un faux scripté par port de modèle |
| `FixedClock` | horloge que le test avance |
| CLI | adaptateur pilotant, pour converser en local |

Un faux accepte un **script** : des réponses ou des exceptions, consommées dans l'ordre.

```python
from collections import deque


class FakeInputGuard:
    def __init__(self, script: Sequence[Verdict | Exception] = ()) -> None:
        self._script = deque(script)

    async def evaluer(self, message: str) -> Verdict:
        if not self._script:
            return "none"
        suivant = self._script.popleft()
        if isinstance(suivant, Exception):
            raise suivant
        return suivant
```

Simuler une panne du guard, c'est `FakeInputGuard([TimeoutError("guard")])`. Le test vérifie alors que le tour s'arrête sur `MESSAGE_ORIENTATION` et que l'étape n'a pas bougé.

Le dépôt en mémoire **copie** les agrégats en entrée et en sortie, comme un vrai stockage : un changement non enregistré est perdu. Sinon, un test passerait en mémoire (parce que l'objet est partagé) et échouerait sur Postgres.

### La racine de composition

```python
def ports_reels(settings: Settings) -> Ports:
    return Ports(
        guard_rapide=LlmInputGuard(model=settings.guard_rapide),
        guard_approfondi=LlmInputGuard(model=settings.guard_approfondi),
        extractor=LlmSlotExtractor(model=settings.extraction),
        agent=LlmTurnAgent(model=settings.redaction),
        reply_guard=LlmReplyGuard(model=settings.reply_guard),
        repo=PostgresPreConsultationRepository(settings.database_url),
        clock=SystemClock(),
    )
```

Les tests ont leur propre racine : faux partout, dépôt en mémoire, horloge fixe. Les [evals](../fiabilite-evals/evals-personas-simules.md) en ont une troisième : vrais modèles, dépôt en mémoire, patient simulé. Le même code d'application sert les trois.

### La règle d'import, vérifiée par un test

```python
import ast
from pathlib import Path

DOMAINE = Path(__file__).parents[2] / "src" / "preconsultation" / "domain"
INTERDITS = ("preconsultation.application", "preconsultation.adapters",
             "langgraph", "litellm", "asyncpg", "jinja2", "httpx")


def test_le_domaine_n_importe_aucune_entree_sortie() -> None:
    for fichier in DOMAINE.rglob("*.py"):
        for noeud in ast.walk(ast.parse(fichier.read_text())):
            if isinstance(noeud, ast.Import):
                modules = [alias.name for alias in noeud.names]
            elif isinstance(noeud, ast.ImportFrom) and noeud.module:
                modules = [noeud.module]
            else:
                continue
            for module in modules:
                assert not module.startswith(INTERDITS), f"{fichier.name} importe {module}"
```

Une règle d'architecture non vérifiée finit par être violée. Ce test la rend aussi solide qu'un test métier. Il est facile d'ajouter la règle symétrique : `application/` n'importe aucun adaptateur.

## Compromis et alternatives

| Choix | Avantage | Coût |
| --- | --- | --- |
| LangGraph dans la couche application | le graphe est l'orchestration ; checkpointer et reprise fournis | l'application dépend d'un framework |
| `typing.Protocol` plutôt que des classes abstraites | pas d'héritage, faux triviaux | une erreur de signature n'apparaît qu'au vérificateur de types |
| Ports par rôle (`ReplyGuard`) plutôt qu'un port « LLM » | tests lisibles, chemins dégradés par rôle | un port de plus à chaque nouvel usage du modèle |
| Model gateway unique dans les adaptateurs | métriques, timeout et retry en un seul endroit | les adaptateurs de modèle ne se testent pas sans la remplacer |

Alternatives :

- **Couches classiques** (présentation, métier, accès aux données) : le métier dépend de l'accès aux données ; le domaine n'est plus testable sans base.
- **Un port générique `LLM.complete(prompt)`** : simple, mais le prompt, le schéma et l'interprétation remontent dans l'application.
- **Conteneur d'injection de dépendances** : inutile à cette taille ; une fonction de câblage suffit.
- **Graphe dans les adaptateurs**, l'application en Python pur : plus orthodoxe, mais il faut réécrire la reprise et les points d'attente que fournit le framework.

## Pièges

- **Des ports qui fuient la technologie.** Un port qui renvoie un objet de réponse du fournisseur ou prend un `response_format` n'est plus un port.
- **Un adaptateur qui dépend d'un autre adaptateur.** Si le dépôt Postgres importe une fonction du dépôt en mémoire, c'est souvent une règle métier mal rangée : sa place est dans le domaine.
- **Des faux trop intelligents.** Un faux qui imite le modèle finit par tester le faux. Les faux vérifient le câblage et les règles du code ; la qualité du modèle se mesure par les evals.
- **L'horloge cachée.** Un adaptateur qui appelle `datetime.now()` au lieu de `Clock` fait échapper l'expiration aux tests.
- **Croire que l'hexagone suffit à la sécurité.** Le port `ReplyGuard` ne protège que si le graphe passe toujours par `reply_guard` et traite une exception comme un refus. La structure aide ; le routage garantit.

## Pour aller plus loin

- Alistair Cockburn, « Hexagonal Architecture » (2005) ; et *Hexagonal Architecture Explained* (Cockburn, Garrido de Paz, 2024).
- Robert C. Martin, *Clean Architecture* (Prentice Hall, 2017).
- Harry Percival, Bob Gregory, *Architecture Patterns with Python* (O'Reilly, 2020).
- Steve Freeman, Nat Pryce, *Growing Object-Oriented Software, Guided by Tests* (2009), pour « ne pas simuler ce qu'on ne possède pas ».

## Voir aussi

- [DDD tactique](./ddd-tactique.md)
- [Tests d'acceptance tracés](./tests-acceptance.md)
- [Structured outputs](../fondamentaux/structured-outputs.md)
- [Deterministic simulation testing](../fiabilite-evals/deterministic-simulation-testing.md), qui pousse la même idée jusqu'au temps et au réseau
- [Agent loop et harness](../fondamentaux/agent-loop-et-harness.md)
