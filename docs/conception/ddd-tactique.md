---
title: DDD tactique
sidebar_label: DDD tactique
sidebar_position: 5
description: "Entités, objets-valeur, agrégats, invariants, événements de domaine : écrire le modèle dans le code. Application à l'agrégat PreConsultation de l'assistant, en Python."
---

# DDD tactique

Le DDD tactique fournit les briques pour écrire un modèle du domaine dans le code : entités, objets-valeur, agrégats, invariants, événements de domaine, dépôts.

:::tip En bref
- Un agrégat garantit ses invariants ; une transaction modifie un seul agrégat.
- Les objets-valeur sont immuables et se valident à la construction (`Intensite` entre 0 et 10).
- Le modèle de langage propose, l'agrégat dispose : toute sortie du modèle entre dans le domaine comme une proposition.
- Un slot refusé n'est pas une exception, c'est un motif rendu au tour suivant ; une commande impossible, si.
- L'agrégat enregistre ses événements avec une clé déterministe ; le dépôt les écrit dans l'outbox.
:::

## Le concept

Les briques viennent d'Eric Evans (2003) ; Vaughn Vernon en a précisé les règles d'agrégat.

| Brique | Sens | Test rapide |
| --- | --- | --- |
| Entité | un objet qui a une identité stable ; ses attributs changent | deux entités aux mêmes attributs restent distinctes |
| Objet-valeur | un objet caractérisé par ses attributs, immuable, remplaçable | deux valeurs égales sont interchangeables |
| Agrégat | un groupe d'entités et de valeurs modifié comme un tout, par une racine | une transaction modifie un seul agrégat |
| Invariant | une règle métier toujours vraie, que l'agrégat garantit | une commande qui la violerait est refusée |
| Commande | une intention adressée à un agrégat | `appliquer_tour`, `signaler_red_flag` |
| Événement de domaine | un fait passé, enregistré par l'agrégat | `step.completed` |
| Dépôt (*repository*) | ce qui charge et enregistre un agrégat entier | `PreConsultationRepository.save` |
| Service de domaine | une règle qui n'appartient à aucun agrégat | `validate_slots` |

Les quatre règles de conception d'agrégat de Vernon :

1. Protéger les **vrais invariants** à l'intérieur de la frontière de cohérence.
2. Concevoir de **petits** agrégats.
3. Référencer les autres agrégats **par identifiant**.
4. Utiliser la **cohérence à terme** hors de la frontière, par événements.

## Le problème qu'il résout

Sans ces briques, les règles métier se dispersent : un `if` dans un contrôleur, un autre dans un prompt, un troisième dans une requête SQL. On ne sait plus où une règle est garantie, ni si elle l'est partout.

Dans un assistant conversationnel, la dispersion prend une forme dangereuse : **la règle finit dans le prompt**. « Ne passe à l'étape suivante que quand tu as la localisation, l'intensité et l'évolution » est une instruction, pas une garantie. Le modèle annoncera un jour « parfait, passons à vos traitements » sans avoir l'intensité. Le DDD tactique donne un propriétaire à la règle : l'agrégat.

Principe directeur, détaillé dans [Le LLM propose, le code décide](../fondamentaux/llm-propose-code-decide.md) : toute sortie du modèle entre dans le domaine comme une **proposition**, que l'agrégat accepte ou refuse selon ses invariants.

## Application à l'assistant de pré-consultation

Produit fictif, conçu pour illustrer des patterns d'architecture. Ce n'est ni un dispositif médical ni un avis médical.

Le domaine est **pur** : aucune base, aucun réseau, aucun modèle de langage. Il n'importe ni LangGraph, ni LiteLLM, ni pilote Postgres. Un test d'architecture le vérifie (voir [Architecture hexagonale](./architecture-hexagonale.md)).

### Les objets-valeur

```python
import re
from dataclasses import dataclass
from enum import StrEnum


class Etape(StrEnum):
    MOTIF = "motif"
    SYMPTOMES = "symptomes"
    TRAITEMENTS_ALLERGIES = "traitements_allergies"
    ANTECEDENTS = "antecedents"
    RECAPITULATIF = "recapitulatif"


SLOTS_OBLIGATOIRES: dict[Etape, tuple[str, ...]] = {
    Etape.MOTIF: ("motif", "depuis_quand"),
    Etape.SYMPTOMES: ("localisation", "intensite", "evolution"),
    Etape.TRAITEMENTS_ALLERGIES: ("traitements", "allergies"),
    Etape.ANTECEDENTS: ("antecedents",),
    Etape.RECAPITULATIF: ("confirmation",),
}


@dataclass(frozen=True)
class Preuve:
    citation: str

    def __post_init__(self) -> None:
        if not self.citation.strip():
            raise ValueError("une preuve cite au moins un mot du patient")


@dataclass(frozen=True)
class Intensite:
    valeur: int

    def __post_init__(self) -> None:
        if not 0 <= self.valeur <= 10:
            raise ValueError(f"intensité hors échelle : {self.valeur}")


@dataclass(frozen=True)
class Slot:
    nom: str
    valeur: object
    preuve: Preuve
```

`Intensite(12)` lève une erreur à la construction : une valeur invalide n'existe pas. `Slot` est immuable et porte sa preuve ; corriger un slot, c'est le remplacer.

### Le service de domaine : `validate_slots`

La règle de preuve n'appartient pas à un agrégat particulier : c'est le noyau partagé (voir [DDD stratégique](./ddd-strategique.md)). Elle s'écrit comme une fonction pure.

```python
from collections.abc import Sequence

NOMBRES = {
    "zéro": "0", "un": "1", "deux": "2", "trois": "3", "quatre": "4", "cinq": "5",
    "six": "6", "sept": "7", "huit": "8", "neuf": "9", "dix": "10",
}


def normaliser(texte: str) -> str:
    """Casse, ponctuation et espaces ignorés ; nombres en lettres convertis."""
    mots = re.findall(r"\w+", texte.lower())
    return " " + " ".join(NOMBRES.get(m, m) for m in mots) + " "


@dataclass(frozen=True)
class Refus:
    slot: str
    motif: str


def validate_slots(
    etape: Etape, proposes: Sequence[Slot], messages_patient: Sequence[str]
) -> tuple[list[Slot], list[Refus]]:
    attendus = SLOTS_OBLIGATOIRES[etape]
    corpus = [normaliser(m) for m in messages_patient]
    acceptes: list[Slot] = []
    refus: list[Refus] = []
    for slot in proposes:
        if slot.nom not in attendus:
            refus.append(Refus(slot.nom, f"slot inconnu pour l'étape {etape}"))
        elif not any(normaliser(slot.preuve.citation) in m for m in corpus):
            refus.append(Refus(slot.nom, "citation absente des messages du patient"))
        else:
            acceptes.append(slot)
    return acceptes, refus
```

Les espaces ajoutés autour du texte normalisé évitent qu'une citation « 1 » soit trouvée dans « 10 ». « Sept sur dix » et « 7/10 » deviennent tous deux « 7 sur 10 »… presque : `7/10` donne « 7 10 ». C'est le genre de détail qu'un exemple d'[example mapping](./example-mapping-bdd.md) fait apparaître, et qu'un test fige. Le détail de la règle est dans [Slots avec preuves](../fondamentaux/slots-avec-preuves.md).

### L'agrégat `PreConsultation`

```python
from dataclasses import field
from datetime import datetime, timedelta
from typing import Literal, Self

REPRISE_MAX = timedelta(days=7)

EventType = Literal[
    "pre_consultation.started",
    "step.completed",
    "red_flag.detected",
    "pre_consultation.completed",
    "pre_consultation.expired",
    "summary.reviewed",
]


class Statut(StrEnum):
    EN_COURS = "en_cours"
    SUSPENDUE_RED_FLAG = "suspendue_red_flag"
    TERMINEE = "terminee"
    EXPIREE = "expiree"


class DomainError(Exception):
    """Une commande que l'agrégat refuse."""


@dataclass(frozen=True)
class DomainEvent:
    type: EventType
    pre_consultation_id: str
    key: str
    occurred_at: datetime
    data: dict[str, str]  # identifiants seulement, jamais le texte du patient

    @property
    def event_id(self) -> str:
        return f"{self.type}:{self.pre_consultation_id}:{self.key}"


@dataclass(frozen=True)
class ResultatTour:
    acceptes: tuple[Slot, ...]
    refus: tuple[Refus, ...]
    etape_terminee: Etape | None


ORDRE = list(Etape)


@dataclass
class PreConsultation:
    id: str
    rendez_vous_id: str
    derniere_activite: datetime
    etape: Etape = Etape.MOTIF
    statut: Statut = Statut.EN_COURS
    slots: dict[Etape, dict[str, Slot]] = field(default_factory=dict)
    red_flags: int = 0
    version: int = 0
    _events: list[DomainEvent] = field(default_factory=list, init=False, repr=False)

    @classmethod
    def demarrer(cls, id: str, rendez_vous_id: str, now: datetime) -> Self:
        pc = cls(id=id, rendez_vous_id=rendez_vous_id, derniere_activite=now)
        pc._record("pre_consultation.started", now, key="0")
        return pc

    def appliquer_tour(
        self, proposes: Sequence[Slot], messages_patient: Sequence[str], now: datetime
    ) -> ResultatTour:
        """Accepte ou refuse chaque slot, puis clôt l'étape si la règle passe,
        quoi que le modèle ait écrit dans sa réponse."""
        self._exiger_active(now)
        acceptes, refus = validate_slots(self.etape, proposes, messages_patient)
        remplis = self.slots.setdefault(self.etape, {})
        for slot in acceptes:
            remplis[slot.nom] = slot
        self.derniere_activite = now
        if any(nom not in remplis for nom in SLOTS_OBLIGATOIRES[self.etape]):
            return ResultatTour(tuple(acceptes), tuple(refus), None)
        terminee = self.etape
        self._terminer_etape(now)
        return ResultatTour(tuple(acceptes), tuple(refus), terminee)

    def signaler_red_flag(self, now: datetime) -> None:
        self._exiger_active(now)
        self.statut = Statut.SUSPENDUE_RED_FLAG
        self.red_flags += 1
        self._record("red_flag.detected", now, key=str(self.red_flags), etape=self.etape)

    def lever_red_flag(self, now: datetime) -> None:
        """Commande réservée à un humain du cabinet."""
        if self.statut is not Statut.SUSPENDUE_RED_FLAG:
            raise DomainError("aucun red flag ouvert")
        self.statut = Statut.EN_COURS
        self.derniere_activite = now

    def expirer(self, now: datetime) -> None:
        if self.statut in (Statut.TERMINEE, Statut.EXPIREE):
            return  # idempotent : un job rejoué n'écrit rien
        if now - self.derniere_activite <= REPRISE_MAX:
            raise DomainError("délai de reprise non écoulé")
        self.statut = Statut.EXPIREE
        self._record("pre_consultation.expired", now, key="0")

    def pull_events(self) -> list[DomainEvent]:
        events, self._events = self._events, []
        return events

    def _exiger_active(self, now: datetime) -> None:
        if self.statut is Statut.TERMINEE:
            raise DomainError("pré-consultation terminée : immuable")
        if self.statut is Statut.EXPIREE or now - self.derniere_activite > REPRISE_MAX:
            raise DomainError("pré-consultation expirée : pas de reprise")
        if self.statut is Statut.SUSPENDUE_RED_FLAG:
            raise DomainError("red flag ouvert : aucune progression")

    def _terminer_etape(self, now: datetime) -> None:
        self._record("step.completed", now, key=self.etape, etape=self.etape)
        rang = ORDRE.index(self.etape)
        if rang + 1 < len(ORDRE):
            self.etape = ORDRE[rang + 1]
        else:
            self.statut = Statut.TERMINEE
            self._record("pre_consultation.completed", now, key="0")

    def _record(self, type: EventType, now: datetime, *, key: str, **data: str) -> None:
        self._events.append(DomainEvent(type, self.id, key, now, dict(data)))
```

Les invariants et l'endroit où ils sont tenus :

| Invariant | Où |
| --- | --- |
| Une étape n'est validée que si ses slots obligatoires ont une preuve valide | `appliquer_tour` → `validate_slots` → `_terminer_etape` |
| Aucune progression tant que `suspendue_red_flag` | `_exiger_active` |
| Pas de reprise après expiration (7 jours) | `_exiger_active`, `expirer` |
| Une pré-consultation terminée est immuable | `_exiger_active` |
| Les événements ne portent que des identifiants | `_record` n'accepte que des chaînes nommées ; la revue de code fait le reste |

Deux distinctions à retenir.

- **Refus contre erreur.** Un slot refusé n'est pas une exception : c'est un `Refus` rendu dans le `ResultatTour`, que le nœud de rédaction utilise pour relancer le patient. Une commande impossible (un message après expiration) lève `DomainError`. Une proposition du modèle a le droit d'être mauvaise ; une commande de l'application, non.
- **Enregistrer contre publier.** L'agrégat accumule ses événements ; il ne les publie pas. Le dépôt les retire avec `pull_events()` et les écrit dans l'outbox dans la même transaction que l'état. La clé (`key`) rend l'`event_id` déterministe : une étape rejouée réécrit le même événement, que l'outbox ignore. Voir [Outbox et idempotence](./outbox-idempotence.md).

`expirer` est **idempotent** : un job planifié qui tourne deux fois n'écrit rien la seconde fois. L'idempotence est une propriété du domaine, pas seulement de l'infrastructure.

## Compromis et alternatives

| Choix | Avantage | Coût |
| --- | --- | --- |
| Les slots dans l'agrégat | une transaction pour toute la pré-consultation ; invariants tenus localement | l'agrégat grossit avec le nombre d'étapes |
| Agrégat en `dataclass` mutable | simple, lisible | rien n'empêche un appelant de modifier un champ sans passer par une commande |
| Événements dans une liste de l'agrégat | l'agrégat reste pur ; l'outbox est remplie au bon moment | oublier `save` perd les événements avec le changement, ce qui est voulu |
| Le red flag comme statut de l'agrégat | la règle « aucune progression » est tenue par l'agrégat lui-même | le suivi détaillé d'un signalement (qui l'a levé, quand) demandera peut-être son propre agrégat |

Alternatives :

- **Modèle anémique** : des structures de données et des services qui portent toutes les règles. C'est ce qui disperse les règles.
- **Event sourcing** : l'agrégat se reconstruit à partir de ses événements. Plus de traçabilité, plus de complexité ; le checkpointer LangGraph donne déjà un historique des états du graphe.
- **Un agrégat par étape** : chaque étape serait sa propre transaction, mais « la pré-consultation n'est terminée que quand toutes ses étapes le sont » demanderait une coordination entre agrégats.

## Pièges

- **Un invariant tenu par le routage seulement.** Si seul le graphe empêche de progresser pendant un red flag (parce qu'il route vers `escalate`), un autre point d'entrée qui oublie ce routage viole l'invariant. `_exiger_active` le tient aussi dans l'agrégat : défense en profondeur.
- **Mettre le modèle dans l'agrégat.** Le domaine reçoit des `Slot` proposés, jamais un client LLM. C'est ce qui rend les [tests d'acceptance](./tests-acceptance.md) rapides et sans réseau.
- **Des événements trop riches.** Mettre le motif du patient dans `data` est tentant pour la synthèse. C'est contraire à la règle « identifiants seulement » dès qu'un transport ou une rétention entre en jeu.
- **Une règle métier dans un adaptateur.** Si le calcul du délai de reprise vit dans le dépôt Postgres, l'agrégat ne le connaît pas et les tests en mémoire ne le voient pas.
- **Agréger par référence d'objet.** `PreConsultation` garde `rendez_vous_id`, pas un objet rendez-vous de l'Agenda (règle 3 de Vernon).
- **Une horloge cachée.** Toutes les commandes reçoivent `now`. Un `datetime.now()` dans le domaine rend l'expiration intestable.

## Pour aller plus loin

- Eric Evans, *Domain-Driven Design* (2003), partie II « The Building Blocks of a Model-Driven Design ».
- Vaughn Vernon, « Effective Aggregate Design » (essai en trois parties, 2011), et *Implementing Domain-Driven Design* (2013).
- Martin Fowler, articles « ValueObject », « AnemicDomainModel » et « DomainEvent » (martinfowler.com).
- Harry Percival, Bob Gregory, *Architecture Patterns with Python* (O'Reilly, 2020) : agrégats, dépôts et événements en Python.

## Voir aussi

- [DDD stratégique](./ddd-strategique.md)
- [Architecture hexagonale](./architecture-hexagonale.md)
- [Outbox et idempotence](./outbox-idempotence.md)
- [Le LLM propose, le code décide](../fondamentaux/llm-propose-code-decide.md)
- [Slots avec preuves](../fondamentaux/slots-avec-preuves.md)
