---
title: Le LLM propose, le code décide
sidebar_label: Le LLM propose, le code décide
sidebar_position: 7
description: "Un principe de conception d'agents guidés : le modèle produit des propositions, du code déterministe décide de ce qui est retenu et de l'étape suivante. Le code possède le parcours."
---

# Le LLM propose, le code décide

Le modèle de langage produit des **propositions** (des valeurs extraites, une réponse rédigée, un signal) ; du code déterministe **décide** de ce qui en est retenu et de l'étape suivante. Le modèle ne choisit jamais le chemin.

:::tip En bref
- Le code possède le parcours : les étapes, leur ordre et la règle qui en termine une sont écrits en Python, pas dans un prompt.
- Le port du modèle renvoie une proposition, sans aucun champ « étape terminée ».
- `validate_slots` accepte ou refuse chaque proposition selon les invariants du domaine, puis applique la règle de complétion.
- Les textes sensibles (escalade, transitions, repli) sont fixes et écrits par le code.
- Le prix : moins de souplesse conversationnelle, des prompts qui ne peuvent plus être des scripts, et parfois des appels en plus.
:::

## Le concept

Le principe trace une **frontière** autour du modèle. D'un côté, ce que le modèle sait bien faire : comprendre une phrase, en extraire une valeur, rédiger une réponse naturelle. De l'autre, ce qu'un système doit pouvoir justifier : pourquoi on est passé à l'étape suivante, pourquoi une donnée a été retenue, pourquoi l'échange s'est interrompu.

| Le modèle propose | Le code décide |
| --- | --- |
| « le motif est : mal de dos » avec une citation | le slot `motif` est accepté si la citation figure dans les messages du patient |
| « l'intensité est 7 » | l'intensité est un entier de 0 à 10, présent dans la citation |
| une réponse rédigée | la réponse passe l'output guard, sinon elle est remplacée |
| un signal de doute | le doute déclenche le guard approfondi ; le code tranche |
| — | l'étape est terminée ; l'étape suivante et sa question d'entrée |

On peut graduer l'autonomie d'un composant : le code choisit tout (aucun modèle), le modèle transforme une donnée (un appel), le modèle choisit parmi des branches prévues, le modèle choisit ses outils et le nombre d'étapes (agent ouvert). Tout ce qui parle à un patient reste dans les niveaux bas : le modèle rédige et propose, il ne pilote pas.

## Le problème résolu

Un parcours piloté par le modèle se termine quand le modèle le dit : il écrit un mot-clé, ou un champ `status: "complete"`. Conséquences :

- une étape peut se terminer sans que l'information ait été recueillie ; un médecin reçoit une synthèse où manquent les allergies ;
- le comportement n'est pas auditable : « pourquoi est-on passé à l'étape suivante ? » n'a pas de réponse ;
- le parcours, qui est un contenu métier relu par des médecins, vit dans le texte des prompts.

Avec le principe, chaque transition a une cause lisible dans le code (« tous les slots obligatoires sont acceptés avec preuve »), testable sans modèle. C'est le même déplacement que dans [Agent ou workflow](./agent-ou-workflow.md) : le plan est dans le code.

## Application à l'assistant de pré-consultation

### La frontière : des ports en termes du domaine

Le domaine ne connaît pas le LLM ; l'application le voit par des ports ; seuls les adaptateurs l'appellent (voir [Architecture hexagonale](../conception/architecture-hexagonale.md)). Le port `SlotExtractor` renvoie des propositions, rien de plus :

```python
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class PropositionSlot:
    nom: str
    valeur: str | int | list[str]
    citations: tuple[str, ...]


class SlotExtractor(Protocol):
    async def extraire(
        self, etape: int, messages_patient: list[str]
    ) -> tuple[PropositionSlot, ...]: ...
```

Il n'y a **aucun champ** « étape terminée » ni « étape suivante ». La fin d'étape n'est pas une sortie du modèle ; ce n'est même pas une information que le modèle pourrait donner.

### `validate_slots` : le domaine dispose

Le nœud `apply_turn` du graphe appelle le cas d'usage, qui charge l'agrégat `PreConsultation` et lui passe les propositions :

```python
from dataclasses import dataclass, field


@dataclass
class ResultatTour:
    acceptes: dict[str, object] = field(default_factory=dict)
    refus: dict[str, str] = field(default_factory=dict)
    etape_terminee: bool = False


class PreConsultation:
    # ... identité, statut, version, slots par étape (voir DDD tactique)

    def appliquer_tour(
        self, propositions: tuple[PropositionSlot, ...], messages_patient: list[str]
    ) -> ResultatTour:
        if self.statut != "en_cours":
            raise ProgressionInterdite(self.statut)  # suspendue_red_flag, terminee, expiree
        resultat = validate_slots(self.etape_courante, propositions, messages_patient)
        self.slots[self.etape_courante.numero].update(resultat.acceptes)
        if not slots_manquants(self.etape_courante, self.slots[self.etape_courante.numero]):
            resultat.etape_terminee = True
            self._terminer_etape()  # émet step.completed, passe à l'étape suivante
        return resultat


def slots_manquants(etape: "Etape", acceptes: dict[str, object]) -> list[str]:
    """Règle de complétion, fonction pure : les slots obligatoires sans valeur acceptée."""
    return [s.nom for s in etape.slots if s.obligatoire and s.nom not in acceptes]
```

`validate_slots` vérifie, pour chaque proposition, le type, les bornes (`intensite` entre 0 et 10), la liste fermée (`evolution` parmi `stable`, `aggravation`, `amelioration`) et la **preuve** (voir [Slots avec preuves](./slots-avec-preuves.md)). Elle renvoie des acceptations et des refus motivés. Les refus ne sont pas des erreurs : ils reviennent au modèle au tour suivant (« `intensite` refusée : le patient n'a jamais dit 8 »), pour qu'il redemande.

Le statut `suspendue_red_flag` est un invariant : aucune progression tant qu'un humain n'a pas levé le red flag, quoi que propose le modèle.

### Ce que le code décide

| Décision | Qui | Où |
| --- | --- | --- |
| Un slot est retenu | le domaine, sur preuve | `validate_slots` |
| L'étape est terminée | le domaine, règle de complétion | `slots_manquants` |
| L'étape suivante et sa question d'entrée | le parcours, écrit dans le code ou la configuration | `_terminer_etape` |
| Un red flag interrompt le parcours | les guards, puis le code | nœuds `input_guard`, `escalate` |
| Le texte affiché en cas de red flag | le code, texte fixe | constante, jamais générée |
| La réponse au patient | le modèle rédige, l'output guard filtre | `write_reply`, `reply_guard` |
| La validation du récapitulatif | le patient, citation de son accord | slot `confirmation` |

### La transition est écrite par le code

Quand une étape se termine pendant un tour, la réponse que le modèle a rédigée est périmée : elle a été écrite avant la décision du domaine et pose souvent encore la question de l'étape précédente. Le code la remplace :

```python
QUESTIONS_ENTREE = {
    2: "Merci. Parlons de ce que vous ressentez : où se situe la gêne ?",
    3: "Prenez-vous des traitements en ce moment, et avez-vous des allergies ?",
    4: "Avez-vous des antécédents médicaux ou chirurgicaux à signaler ?",
    5: "Voici le récapitulatif de vos réponses. Est-il exact ?",
}


def reponse_du_tour(resultat: ResultatTour, etape_suivante: int, redigee: str) -> str:
    if resultat.etape_terminee:
        return QUESTIONS_ENTREE[etape_suivante]  # la réponse du modèle est jetée
    return redigee
```

Variante plus souple : une rédaction **après** la décision, à qui l'on dit « l'étape 2 commence, pose sa question ». Elle reste une proposition, relue par l'output guard ; le choix de l'étape, lui, est déjà fait.

### Le chemin dégradé

Si le modèle tombe, le code décide encore. L'extraction en échec : le tour continue sans slot, les slots déjà acceptés restent. La rédaction en échec : une réponse de repli fixe (« Je n'ai pas bien compris, pouvez-vous reformuler ? »). Le parcours ne dépend jamais de la disponibilité du modèle pour rester cohérent.

## Compromis et alternatives

| Option | Pour | Contre |
| --- | --- | --- |
| Agent ouvert avec outils | conversation souple, peu de code | non auditable ; complétude du recueil non garantie |
| Le modèle écrit `complete`, le code vérifie | une seule source d'information | le modèle et le code divergent ; deux vérités à réconcilier |
| Règles métier dans les nœuds du graphe | lisible sur le dessin | testable seulement à travers le graphe |
| **Règles dans l'agrégat, graphe qui orchestre** | règles testées sans LLM ni LangGraph | le dessin du graphe ne montre plus la logique d'étape |

Le prix du principe :

- **moins de souplesse conversationnelle** : un patient qui raconte tout dans le désordre est suivi étape par étape ;
- **des prompts qui ne peuvent pas être des scripts** : un prompt qui dit « pose d'abord cette question, puis attends » se heurte à une étape fermée par le code dès que ses slots sont valides ;
- **des appels en plus** (extraction séparée, guard approfondi), donc de la latence.

## Pièges

- **Réutiliser la réponse du modèle après une transition.** Elle répond à l'étape précédente : le code la remplace.
- **Laisser une décision se glisser dans le texte.** Un `if "merci" in reponse` réintroduit une clé magique ; toute décision passe par un champ typé (voir [Structured outputs](./structured-outputs.md)).
- **Un domaine qui « croit » le modèle.** Une valeur bien formée n'est pas une valeur dite par le patient : c'est l'objet des preuves.
- **Faire confiance à un signal du modèle seul.** Un signal de risque émis par l'appel de rédaction déclenche une vérification ; il n'ouvre ni ne ferme rien à lui seul.
- **Un chemin dégradé oublié.** Chaque port doit avoir sa réponse en cas de panne, écrite par le code.
- **Confondre « le code décide » et « le code rédige tout ».** Le modèle garde la rédaction ; le code tient le parcours et les textes sensibles.

## Pour aller plus loin

- Anthropic, *Building effective agents* (2024) : *workflows* (chemins codés) et *agents* (chemins choisis par le modèle).
- Documentation LangGraph, *Workflows and agents*.
- Eric Evans, *Domain-Driven Design* (2003) : agrégats et invariants, là où vivent les règles.

## Voir aussi

- [State graphs avec LangGraph](./state-graphs-langgraph.md)
- [Slots avec preuves](./slots-avec-preuves.md)
- [DDD tactique](../conception/ddd-tactique.md) : l'agrégat `PreConsultation` et ses invariants
- [Tests d'acceptance](../conception/tests-acceptance.md)
- [Assistant de pré-consultation : architecture](../cas-usage-pre-consultation/architecture.md)
