---
title: State graphs avec LangGraph
sidebar_label: State graphs (LangGraph)
sidebar_position: 5
description: "StateGraph, nœuds, conditional edges, état typé, reducers, checkpointer Postgres, threads, subgraphs et interrupt() : faire tourner un parcours conversationnel comme une machine à états durable."
---

# State graphs avec LangGraph

Un *state graph* exécute un parcours comme une machine à états : des nœuds lisent un état typé et renvoient une mise à jour, des arêtes choisissent la suite, et un checkpointer enregistre l'état après chaque étape pour pouvoir reprendre.

:::tip En bref
- Un `StateGraph` est paramétré par le type de son état ; chaque nœud renvoie une mise à jour **partielle**, fusionnée dans l'état.
- Les conditional edges routent selon l'état ; le routage vit dans du code, pas dans le texte du modèle.
- Un reducer fixe la règle de fusion d'un champ (ajouter, garder le maximum) ; sans reducer, la dernière écriture gagne.
- Le checkpointer Postgres journalise l'état par `thread_id` : un thread par conversation, reprise après crash ou après plusieurs jours.
- `interrupt()` met une exécution en pause en attendant un humain ; c'est une option, pas un passage obligé.
:::

## Le concept

LangGraph est une bibliothèque Python qui exécute un graphe d'états. Le vocabulaire tient en un tableau :

| Terme | Sens |
| --- | --- |
| `StateGraph` | le constructeur du graphe, paramétré par le type de l'état (souvent un `TypedDict`) |
| nœud | une fonction, souvent `async`, `state -> dict` ; le dict renvoyé est fusionné dans l'état |
| edge | une transition fixe d'un nœud à un autre, ou depuis `START`, vers `END` |
| conditional edge | `add_conditional_edges(source, route, cibles)` : une fonction de routage lit l'état et renvoie le nom du nœud suivant |
| `Command(goto=..., update=...)` | un nœud met à jour l'état **et** choisit sa destination dans un seul retour |
| reducer | la règle de fusion d'un champ, déclarée par `Annotated[type, fonction]` |
| checkpointer | le journal d'état : un instantané après chaque étape, indexé par `thread_id` |
| thread | une suite d'exécutions qui partagent le même état journalisé |
| subgraph | un graphe compilé utilisé comme nœud d'un autre graphe |
| `interrupt()` | met l'exécution en pause au milieu d'un nœud ; `Command(resume=...)` la relance |

Le modèle mental est celui d'une machine à états durable, bien antérieure aux LLM (les *statecharts* de Harel en sont la forme hiérarchique). LangGraph apporte l'implémentation : la fusion des mises à jour, la persistance, le dessin du graphe et l'outillage autour.

## Le problème résolu

Un parcours conversationnel guidé dure plusieurs tours, parfois plusieurs jours, et un incident peut survenir à n'importe quel tour. Sans moteur d'états :

- l'étape courante vit dans des variables éparses, et la reprise après un crash est du code ad hoc ;
- le routage (« un red flag est-il ouvert ? l'étape est-elle complète ? ») se disperse en `if` imbriqués dans un gros handler ;
- rien ne permet de rejouer un tour pour comprendre ce qui s'est passé.

Le graphe rend le chemin **visible** (on le dessine), **testable** (chaque arête a une condition écrite en Python) et **durable** (le checkpointer). C'est le choix « le plan est dans le code » décrit dans [Agent ou workflow](./agent-ou-workflow.md).

## Application à l'assistant de pré-consultation

Rappel : l'assistant de pré-consultation est un produit fictif, conçu pour illustrer des patterns d'architecture ; ce n'est ni un dispositif médical ni un avis médical. Il recueille, étape par étape, ce que le médecin veut savoir avant le rendez-vous, puis produit une synthèse relue par le médecin.

### Le graphe d'un tour

Chaque message du patient déclenche **une invocation complète** d'un petit graphe :

```text
START
  -> input_guard
       |-- red_flag ou échec du guard --> escalate --> END
       '-- none / ambiguous ----------> extract_slots
                                          -> apply_turn      (le code valide les slots)
                                          -> write_reply
                                          -> reply_guard --> END
```

`input_guard` classe le message ; `escalate` affiche le message fixe et émet `red_flag.detected` ; `extract_slots` demande au modèle les valeurs et leurs preuves ; `apply_turn` appelle le cas d'usage qui fait valider les slots par l'agrégat `PreConsultation` ; `write_reply` rédige la réponse ; `reply_guard` la relit avant envoi.

### L'état typé et ses reducers

```python
from typing import Annotated, Literal, NotRequired, TypedDict

Risque = Literal["none", "ambiguous", "red_flag"]
_ORDRE: dict[Risque, int] = {"none": 0, "ambiguous": 1, "red_flag": 2}


class RisqueTour(TypedDict):
    tour: str
    niveau: Risque


def risque_max(gauche: RisqueTour, droite: RisqueTour) -> RisqueTour:
    """Dans un tour, le risque ne redescend jamais ; un nouveau tour repart de sa valeur."""
    if not gauche or gauche.get("tour") != droite["tour"]:
        return droite
    return gauche if _ORDRE[gauche["niveau"]] >= _ORDRE[droite["niveau"]] else droite


class Message(TypedDict):
    id: str
    role: Literal["patient", "assistant"]
    etape: int
    texte: str


def ajouter_messages(gauche: list[Message], droite: list[Message]) -> list[Message]:
    """Ajout en fin de liste, dédupliqué par id (un nœud rejoué n'écrit pas deux fois)."""
    connus = {m["id"] for m in gauche}
    return gauche + [m for m in droite if m["id"] not in connus]


class EtatTour(TypedDict):
    pre_consultation_id: str
    tour: str
    message_patient: str
    messages: Annotated[list[Message], ajouter_messages]
    risque: Annotated[RisqueTour, risque_max]
    refus: NotRequired[list[str]]
    reponse: NotRequired[str]
```

Trois règles de fusion coexistent : `messages` s'allonge sans doublon, `risque` garde le maximum **dans un même tour**, `refus` et `reponse` sont écrasés par la dernière écriture (pas de reducer). Le champ `tour` compte : l'état d'un thread survit d'une invocation à l'autre, et un reducer « maximum » sans notion de tour garderait un `red_flag` pour toujours. L'agrégat `PreConsultation` (étape courante, slots acceptés, statut) n'est **pas** dans l'état du graphe : il vit dans le dépôt, derrière le port `PreConsultationRepository`. L'état du graphe garde la conversation et le risque du tour ; le domaine reste testable sans LangGraph.

### Arêtes et compilation

```python
from langgraph.graph import END, START, StateGraph


def apres_input_guard(etat: EtatTour) -> str:
    return "escalate" if etat["risque"]["niveau"] == "red_flag" else "extract_slots"


def construire_graphe(noeuds: "NoeudsTour") -> StateGraph:
    graphe = StateGraph(EtatTour)
    graphe.add_node("input_guard", noeuds.input_guard)
    graphe.add_node("escalate", noeuds.escalate)
    graphe.add_node("extract_slots", noeuds.extract_slots)
    graphe.add_node("apply_turn", noeuds.apply_turn)
    graphe.add_node("write_reply", noeuds.write_reply)
    graphe.add_node("reply_guard", noeuds.reply_guard)

    graphe.add_edge(START, "input_guard")
    graphe.add_conditional_edges(
        "input_guard", apres_input_guard, ["escalate", "extract_slots"]
    )
    graphe.add_edge("escalate", END)
    graphe.add_edge("extract_slots", "apply_turn")
    graphe.add_edge("apply_turn", "write_reply")
    graphe.add_edge("write_reply", "reply_guard")
    graphe.add_edge("reply_guard", END)
    return graphe
```

La fonction de routage est une fonction pure : elle se teste avec un dictionnaire, sans modèle. `NoeudsTour` regroupe des fonctions qui reçoivent les ports par injection ; un nœud appelle un cas d'usage de la couche application, jamais un adaptateur directement (voir [Architecture hexagonale](../conception/architecture-hexagonale.md)).

Quand un nœud calcule sa destination en même temps que sa mise à jour, `Command` évite un état intermédiaire « à router ». Il faut alors déclarer les destinations possibles à `add_node(..., destinations=(...))` pour que le graphe se dessine correctement.

### Checkpointer Postgres et thread

```python
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver


async def traiter_message(
    dsn: str, noeuds: "NoeudsTour", pc_id: str, tour: str, texte: str
) -> EtatTour:
    async with AsyncPostgresSaver.from_conn_string(dsn) as checkpointer:
        await checkpointer.setup()  # crée les tables du journal, idempotent
        app = construire_graphe(noeuds).compile(checkpointer=checkpointer)
        config = {"configurable": {"thread_id": f"pre-consultation:{pc_id}"}}
        return await app.ainvoke(
            {
                "pre_consultation_id": pc_id,
                "tour": tour,
                "message_patient": texte,
                "risque": {"tour": tour, "niveau": "none"},
            },
            config,
        )
```

Un thread par pré-consultation : le patient qui revient trois jours plus tard retrouve sa conversation, relue depuis le journal. En production, le saver est construit une fois sur un pool de connexions partagé, pas à chaque message ; `setup()` s'appelle au démarrage ou dans une migration. En test, `InMemorySaver` remplace le saver Postgres sans changer le graphe.

L'expiration à 7 jours n'est pas l'affaire du graphe : c'est un invariant de l'agrégat (`expiree`), et la purge du journal est une réaction à `pre_consultation.expired`, au même titre que celle des données métier.

### Subgraphs

Un subgraph est un graphe compilé utilisé comme nœud. On pourrait isoler « une étape du parcours » dans un subgraph réutilisé pour chaque étape. Ce découpage colle à un dessin hiérarchique, mais il a un prix : un subgraph renvoie son état au parent seulement à sa fin, et sans schéma de sortie explicite il renvoie **tout** son état, ce qui duplique les champs en ajout seul comme `messages`. Pour un tour court, un graphe plat qui délègue les règles au domaine reste plus simple.

### `interrupt()` : une option pour le human-in-the-loop

`interrupt(valeur)` suspend l'exécution au milieu d'un nœud et rend `valeur` à l'appelant ; l'état est journalisé. Plus tard, `ainvoke(Command(resume=reponse), config)` relance le même thread, et `interrupt()` renvoie `reponse`.

```python
from langgraph.types import interrupt


async def lever_red_flag(etat: EtatTour) -> dict:
    decision = interrupt({"pre_consultation_id": etat["pre_consultation_id"]})
    niveau = "none" if decision == "lever" else "red_flag"
    return {"risque": {"tour": etat["tour"], "niveau": niveau}}
```

L'assistant **n'en a pas besoin** pour les red flags : aucun tour n'attend un humain. Le tour se termine sur le message fixe ; l'agrégat passe à `suspendue_red_flag` ; tant que ce statut tient, chaque nouveau message repart de `START` et le cas d'usage refuse toute progression. La levée par le cabinet est une commande métier ordinaire sur l'agrégat, pas une reprise de graphe.

`interrupt()` devient pertinent quand une exécution doit **réellement s'arrêter au milieu d'une décision** et reprendre au même endroit : une approval avant une action irréversible (envoyer la synthèse vers un système tiers, par exemple), une relecture humaine qui modifie un brouillon avant la suite. Deux conditions : l'attente est courte ou bien bornée, et le nœud interrompu supporte d'être **rejoué depuis son début** à la reprise.

## Compromis et alternatives

| Choix | Gain | Coût |
| --- | --- | --- |
| LangGraph | reducers, journal Postgres, dessin, outillage, sans les écrire | suivre les versions de la bibliothèque ; typage parfois approximatif autour des appels |
| Moteur d'états maison | aucune dépendance | réécrire la persistance, la reprise, le dessin |
| Temporal ou un moteur de workflow | exécution durable généraliste, très robuste | une brique de plus à opérer ; pas pensée pour des nœuds LLM ni le streaming |
| Une invocation par message, sans `interrupt()` | simple ; aucune exécution suspendue | pas de reprise au milieu d'un nœud ; chaque tour se reroute depuis `START` |
| Agrégat dans le dépôt, conversation dans le journal | domaine pur et testable | deux écritures qui ne sont pas dans la même transaction |

## Pièges

- **Deux sources de vérité.** Un crash entre l'enregistrement de l'agrégat et l'écriture du checkpoint laisse une pré-consultation avancée et une conversation en retard. Rendre le tour rejouable (déduplication par `id`, commandes idempotentes) et tester ce cas.
- **Reducers et thread persistant.** L'état d'un thread est relu à chaque invocation : un champ en ajout seul grossit d'un tour à l'autre, un reducer « maximum » ne redescend jamais. Borner la portée (un identifiant de tour) ou réinitialiser explicitement.
- **Écrasement silencieux.** Sans reducer, deux nœuds qui écrivent le même champ s'écrasent. Déclarer un reducer dès qu'un champ a plusieurs auteurs.
- **Subgraph sans schéma de sortie.** Les messages apparaissent deux fois dans le parent.
- **Nœud rejoué à la reprise.** Avec `interrupt()`, le nœud repart de son début : tout effet de bord placé avant la pause doit être idempotent.
- **État non sérialisable.** Tout ce qui entre dans l'état passe par le journal : des types simples, pas d'objets de domaine ni de clients HTTP.
- **Texte du patient dans le journal.** Le checkpointer stocke les messages : il entre dans la politique de rétention et de purge, comme la base métier.
- **Nettoyage des tests.** Vider aussi les tables du checkpointer entre deux tests d'intégration, sinon un thread précédent est relu.

## Pour aller plus loin

- Documentation LangGraph : *Graph API*, *Persistence* (checkpointers), *Subgraphs*, *Human-in-the-loop* (`interrupt`), et le paquet `langgraph-checkpoint-postgres`.
- David Harel, *Statecharts: A Visual Formalism for Complex Systems* (1987).
- Anthropic, *Building effective agents* (2024) : workflows et agents.

## Voir aussi

- [Exécution durable avec Temporal](../integration/execution-durable-temporal.md).
- [Agent ou workflow](./agent-ou-workflow.md)
- [Le LLM propose, le code décide](./llm-propose-code-decide.md)
- [Guardrails et escalade](../securite-identite/guardrails-et-escalade.md)
- [Assistant de pré-consultation : architecture](../cas-usage-pre-consultation/architecture.md)
- [DDD tactique](../conception/ddd-tactique.md) et [Outbox et idempotence](../conception/outbox-idempotence.md)
