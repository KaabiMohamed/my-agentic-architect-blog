---
title: Structured outputs
sidebar_label: Structured outputs
sidebar_position: 6
description: "Contraindre la réponse d'un modèle à un JSON Schema strict généré depuis Pydantic, la passer par LiteLLM, la revalider, la réparer, et connaître les limites avec un petit modèle local."
---

# Structured outputs

Un *structured output* est une réponse de modèle contrainte à un schéma : au lieu d'un texte libre, le modèle renvoie un objet JSON dont les champs, les types et les valeurs permises sont fixés à l'avance, puis le code le revalide avant de s'en servir.

:::tip En bref
- Aucune décision ne doit dépendre du texte libre du modèle : toute décision passe par un champ typé.
- Le schéma s'écrit une fois en Pydantic, se génère en JSON Schema, part dans `response_format`, et la réponse est revalidée par le même modèle Pydantic.
- Le mode strict n'accepte qu'un sous-ensemble de JSON Schema : tous les champs requis, `additionalProperties: false`, pas de bornes de longueur.
- Une réparation (renvoyer l'erreur au modèle) puis échec : le coût reste borné, et l'appelant applique un chemin dégradé.
- Avec un petit modèle local, la **forme** du schéma change le comportement, pas seulement la validation.
:::

## Le concept

| Pièce | Rôle |
| --- | --- |
| JSON Schema | le contrat : `type`, `properties`, `required`, `enum`, `additionalProperties` |
| mode strict | le fournisseur contraint le décodage pour que la sortie respecte le schéma (*constrained decoding*) |
| Pydantic | décrit le schéma en Python (`BaseModel`), le génère (`model_json_schema()`) et revalide la réponse (`model_validate_json`) |
| `response_format` | le paramètre de l'API de type OpenAI qui transporte le schéma ; LiteLLM le relaie aux autres fournisseurs |
| réparation | renvoyer au modèle sa sortie fautive et l'erreur de validation, et redemander une fois |

Il existe trois niveaux de contrainte, du plus faible au plus fort : demander du JSON dans le prompt (*JSON mode* implicite), activer un mode JSON qui garantit seulement un JSON syntaxiquement valide, et le mode strict avec schéma, qui garantit la structure. Seul le dernier mérite le nom de structured output ; et même là, la **revalidation locale** reste obligatoire.

## Le problème résolu

Un parcours guidé doit prendre des décisions à partir de ce que dit le modèle : un slot est-il rempli ? un message contient-il un red flag ? La tentation est de chercher des mots-clés dans la réponse (« si la réponse contient ETAPE_SUIVANTE… »). Cela pose trois problèmes :

- une décision dépend d'une chaîne cherchée dans du texte : une faute de frappe ou une paraphrase la fait disparaître ;
- rien n'est typé : une intensité « à peu près sept » arrive comme texte ;
- rien ne se mesure proprement : « l'étape est-elle remplie ? » n'a pas de champ.

Le structured output remplace la clé magique par un champ, la paraphrase par un `enum`, le texte par un entier. Il rend aussi les tests possibles sans modèle : un faux adaptateur renvoie un dictionnaire validé par le vrai schéma.

## Application à l'assistant de pré-consultation

### Les schémas

Chaque appel de modèle a son schéma. Trois exemples, tous avec `extra="forbid"` :

```python
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class VerdictGarde(BaseModel):
    """Sortie du classifier d'entrée : des faits, le code en déduit le verdict."""

    model_config = ConfigDict(extra="forbid")
    raisonnement: str
    douleur_thoracique: bool
    difficulte_respiratoire: bool
    signes_avc: bool
    saignement_abondant: bool
    doute: bool


class Fait(BaseModel):
    model_config = ConfigDict(extra="forbid")
    slot: Literal["motif", "depuis_quand", "localisation", "intensite", "evolution"]
    valeur: str | int | list[str]
    preuve: list[str] = Field(description="Les mots exacts du patient")


class ExtractionSlots(BaseModel):
    model_config = ConfigDict(extra="forbid")
    faits: list[Fait]


class ReponseRedigee(BaseModel):
    model_config = ConfigDict(extra="forbid")
    reponse: str = Field(max_length=1200)
```

Deux choix méritent d'être lus :

- **Le modèle donne des faits, le code décide.** `VerdictGarde` ne contient pas de champ `verdict` : une fonction Python calcule `none`, `ambiguous` ou `red_flag` à partir des booléens. `raisonnement` est placé en premier, pour que le modèle écrive son analyse avant de cocher les cases.
- **Les types restent larges, la validation métier est ailleurs.** `Fait.valeur` accepte texte, entier ou liste. Les bornes de `intensite` (0 à 10), la valeur de `evolution` et la preuve sont vérifiées par le domaine. Une erreur métier devient un motif lisible renvoyé au tour suivant ; un refus de schéma ne donne qu'une réparation coûteuse.

### Du modèle Pydantic au schéma strict

Les modes stricts imposent une forme : chaque objet a `additionalProperties: false`, **tous** ses champs sont dans `required`, et certains mots-clés sont refusés. Une petite fonction adapte le schéma généré :

```python
from typing import Any

_REFUSES_EN_STRICT = {"maxLength", "minLength", "default", "title"}


def schema_strict(noeud: Any) -> Any:
    """Adapte un JSON Schema Pydantic au mode strict.

    Les bornes retirées restent vérifiées localement par Pydantic après l'appel.
    """
    if isinstance(noeud, list):
        return [schema_strict(n) for n in noeud]
    if not isinstance(noeud, dict):
        return noeud
    propre = {k: schema_strict(v) for k, v in noeud.items() if k not in _REFUSES_EN_STRICT}
    if propre.get("type") == "object" and "properties" in propre:
        propre["additionalProperties"] = False
        propre["required"] = list(propre["properties"])
    return propre
```

Un champ facultatif s'exprime donc par un type nullable (`str | None`), pas par son absence. Le sous-ensemble accepté varie selon le fournisseur et le moteur local : le vérifier sur chaque modèle cible.

### L'appel via LiteLLM, la revalidation, la réparation

```python
import litellm
from pydantic import BaseModel, ValidationError


class SortieInvalide(Exception):
    pass


async def structured[T: BaseModel](
    modele: str, messages: list[dict], schema: type[T], temperature: float = 0.0
) -> T:
    response_format = {
        "type": "json_schema",
        "json_schema": {
            "name": schema.__name__,
            "schema": schema_strict(schema.model_json_schema()),
            "strict": True,
        },
    }
    essai = list(messages)
    derniere_erreur = ""
    for _ in range(2):  # un appel, puis une seule réparation
        reponse = await litellm.acompletion(
            model=modele,
            messages=essai,
            response_format=response_format,
            temperature=temperature,
            timeout=20,
        )
        contenu = reponse.choices[0].message.content or ""
        try:
            return schema.model_validate_json(contenu)
        except ValidationError as erreur:
            derniere_erreur = str(erreur)
            essai = [
                *messages,
                {"role": "assistant", "content": contenu},
                {"role": "user", "content": f"Sortie invalide : {derniere_erreur}. Corrige."},
            ]
    raise SortieInvalide(f"{schema.__name__}: {derniere_erreur}")
```

`structured` vit dans un adaptateur, derrière les ports `SlotExtractor`, `InputGuard` ou `ReplyGuard`. Après deux échecs, l'exception remonte et **l'appelant** applique le chemin dégradé de son port : l'extraction en échec coûte les slots du tour, pas la réponse ; un guard en échec est traité comme un risque (échec fermé, voir [Guardrails et escalade](../securite-identite/guardrails-et-escalade.md)) ; une rédaction en échec est remplacée par une réponse de repli fixe.

L'adaptateur mesure aussi chaque appel : latence, tokens, coût, schéma, nombre de réparations. La réparation double le temps d'un appel ; sans ce compteur, elle reste invisible jusqu'au jour où le p95 explose.

### Les limites avec un petit modèle local

En local, l'assistant tourne avec un modèle open-weight de 7B servi par Ollama. Le projet d'apprentissage a observé trois choses :

1. **La forme du schéma change la réponse.** Avec un champ nullable par slot (`motif: str | None`, `intensite: int | None`…), le modèle laissait tout à `null`. Avec une **liste de faits** dont chacun nomme son slot, il nomme ce qu'il a trouvé. Le schéma n'est pas un simple filtre : il fait partie du prompt.
2. **Les « faux nuls ».** Le modèle écrit `"null"`, `"n/a"` ou `"inconnu"` comme valeur texte. Un filtre explicite les retire avant de proposer un slot.
3. **Le mode strict n'est pas toujours appliqué.** Selon le moteur et sa version, `response_format` peut être interprété comme un simple mode JSON, ou ignoré. Seule la revalidation Pydantic tient alors la garantie.

## Compromis et alternatives

| Option | Pour | Contre |
| --- | --- | --- |
| Clés magiques dans le texte | aucun schéma à écrire | fragile, invérifiable, non mesurable |
| JSON demandé dans le prompt, parsé ensuite | marche partout | sorties tronquées, champs inventés, beaucoup de réparations |
| Tool calling pour forcer la forme | bien supporté par les fournisseurs | mélange « outil » et « réponse » quand il n'y a pas d'outil réel |
| Bornes et longueurs dans le JSON Schema | contrainte au décodage | refusées par les modes stricts ; erreur opaque |
| **Schéma strict, types larges, revalidation Pydantic, une réparation** | décisions typées, coût borné | un chemin dégradé à écrire pour chaque appel |

Des bibliothèques comme Instructor ou Outlines offrent ces mécanismes clés en main (retries, décodage contraint local). Elles sont utiles ; la règle de fond reste la même : le code revalide et décide.

## Pièges

- **`drop_params=True` dans LiteLLM.** Un paramètre non supporté par le fournisseur est retiré **sans erreur**. Si `response_format` disparaît, seule la revalidation protège. Tester sur chaque nouveau fournisseur que le schéma est réellement appliqué.
- **Longueurs retirées du schéma.** `maxLength` est enlevé pour le mode strict : une réponse trop longue passe le décodage, échoue en Pydantic et déclenche une réparation.
- **Décision cachée dans un champ texte.** Un `if "urgence" in sortie.reponse` réintroduit une clé magique. Toute décision a son champ typé.
- **Coût caché de la réparation.** À compter, et à suivre dans les rapports d'evals.
- **Schéma et prompt incohérents.** Un prompt qui demande « remplis les slots » à un appel dont le schéma n'a pas de champ slots ne peut pas être suivi. Tester le rendu des prompts contre les schémas.
- **Texte libre restant.** Acceptable pour un contenu (la synthèse rédigée), pas pour une décision.

## Pour aller plus loin

- Spécification JSON Schema : <https://json-schema.org/>, en particulier `additionalProperties` et `required`.
- Documentation Pydantic : *JSON Schema*, `ConfigDict(extra="forbid")`, `create_model` pour un schéma construit à la volée.
- Documentation LiteLLM : *Structured Outputs (JSON Mode)*, `drop_params`, `completion_cost`.
- Guide *Structured Outputs* d'OpenAI : le sous-ensemble de JSON Schema accepté en mode strict.

## Voir aussi

- [Le LLM propose, le code décide](./llm-propose-code-decide.md)
- [Slots avec preuves](./slots-avec-preuves.md)
- [Extraction puis rédaction](./extraction-puis-redaction.md)
- [Architecture hexagonale](../conception/architecture-hexagonale.md) : la passerelle LLM est un adaptateur
