---
title: Structured outputs
sidebar_label: Structured outputs
sidebar_position: 6
description: "Contraindre la réponse d'un modèle à un schéma strict : un schéma unique, source du contrat envoyé au modèle et de la revalidation locale, une réparation au plus, un chemin dégradé par port, des schémas versionnés comme des contrats."
---

# Structured outputs

Un *structured output* est une réponse de modèle contrainte à un schéma : au lieu d'un texte libre, le modèle renvoie un objet JSON dont les champs, les types et les valeurs permises sont fixés à l'avance, puis le code le revalide avant de s'en servir.

:::tip En bref
- Aucune décision ne doit dépendre du texte libre du modèle : toute décision passe par un champ typé.
- Un schéma unique, écrit une fois, est la source du contrat envoyé au modèle **et** de la revalidation locale.
- Le mode strict n'accepte qu'un sous-ensemble de JSON Schema : tous les champs requis, `additionalProperties: false`, pas de bornes de longueur.
- Une réparation (renvoyer l'erreur au modèle) puis échec : le coût reste borné, et l'appelant applique un chemin dégradé.
- Avec un petit modèle local, la **forme** du schéma change le comportement, pas seulement la validation.
- Un schéma de sortie est un contrat versionné, au même titre qu'un prompt.
:::

## Le concept

| Pièce | Rôle |
| --- | --- |
| JSON Schema | le contrat : types, propriétés, champs requis, valeurs permises, propriétés supplémentaires interdites |
| mode strict | le fournisseur contraint le décodage pour que la sortie respecte le schéma (*constrained decoding*) |
| modèle de données | la description du schéma dans le langage de l'application (Pydantic dans l'assistant), qui génère le JSON Schema et revalide la réponse |
| paramètre de format de réponse | le champ de l'API qui transporte le schéma ; la passerelle multi-fournisseurs le relaie |
| réparation | renvoyer au modèle sa sortie fautive et l'erreur de validation, et redemander une fois |

Il existe trois niveaux de contrainte, du plus faible au plus fort : demander du JSON dans le prompt, activer un mode JSON qui garantit seulement un JSON syntaxiquement valide, et le mode strict avec schéma, qui garantit la structure. Seul le dernier mérite le nom de structured output ; et même là, la **revalidation locale** reste obligatoire.

## Le problème résolu

Un parcours guidé doit prendre des décisions à partir de ce que dit le modèle : un slot est-il rempli ? un message contient-il un red flag ? La tentation est de chercher des mots-clés dans la réponse (« si la réponse contient ETAPE_SUIVANTE… »). Cela pose trois problèmes :

- une décision dépend d'une chaîne cherchée dans du texte : une faute de frappe ou une paraphrase la fait disparaître ;
- rien n'est typé : une intensité « à peu près sept » arrive comme texte ;
- rien ne se mesure proprement : « l'étape est-elle remplie ? » n'a pas de champ.

Le structured output remplace la clé magique par un champ, la paraphrase par une énumération, le texte par un entier. Il rend aussi les tests possibles sans modèle : un faux adaptateur renvoie un objet validé par le vrai schéma.

## Application à l'assistant de pré-consultation

### Les contrats de sortie

Chaque appel de modèle a son schéma, et chaque schéma interdit les propriétés supplémentaires :

| Appel | Champs de sortie | Choix de conception |
| --- | --- | --- |
| guard d'entrée | un raisonnement, puis un booléen par signe d'alerte (douleur thoracique, difficulté respiratoire, signes d'AVC, saignement abondant) et un booléen de doute | **des faits plutôt qu'un verdict** : aucun champ « verdict » ; le code calcule `none`, `ambiguous` ou `red_flag` à partir des booléens |
| extraction | une liste de faits ; chaque fait nomme son slot (énumération limitée aux slots de l'étape), sa valeur et sa preuve (les mots exacts du patient) | **types larges** : la valeur accepte texte, entier ou liste ; les bornes et la preuve sont vérifiées par le domaine |
| rédaction | une réponse texte | du contenu, pas une décision ; sa longueur est vérifiée localement |

Le contrat du guard tient en quelques lignes :

```json
{
  "raisonnement": "Le patient décrit une gêne à l'effort, sans douleur au repos.",
  "douleur_thoracique": false,
  "difficulte_respiratoire": false,
  "signes_avc": false,
  "saignement_abondant": false,
  "doute": true
}
```

Trois choix méritent d'être lus :

- **Le modèle donne des faits, le code décide.** Le verdict est une fonction du code, testable sans modèle, et la règle d'escalade se modifie sans toucher au prompt.
- **Le raisonnement en premier.** L'ordre des champs est l'ordre de génération : le modèle écrit son analyse avant de cocher les cases.
- **Les types restent larges, la validation métier est ailleurs.** Les bornes de l'intensité (0 à 10), la valeur de l'évolution et la preuve sont vérifiées par le domaine. Une erreur métier devient un motif lisible renvoyé au tour suivant ; un refus de schéma ne donne qu'une réparation coûteuse.

Les modes stricts imposent une forme : chaque objet interdit les propriétés supplémentaires, **tous** ses champs sont requis, et certains mots-clés (bornes de longueur, valeurs par défaut) sont refusés. L'adaptateur dérive donc le schéma strict du schéma de l'application ; les bornes retirées restent vérifiées localement après l'appel. Un champ facultatif s'exprime par un type nullable, pas par son absence. Le sous-ensemble accepté varie selon le fournisseur et le moteur local : le vérifier sur chaque modèle cible.

### L'appel, la revalidation, la réparation

[![Diagramme dynamique d'un appel structuré, en style séquence. Éléments : les composants cas d'usage et adaptateur, et le modèle, appelé via la passerelle LLM. Relations : 1, le cas d'usage fait sa demande à l'adaptateur par un port ; 2, l'adaptateur envoie au modèle les messages et le schéma strict ; 3, le modèle renvoie la sortie JSON ; 4, l'adaptateur la revalide localement avec le même schéma, bornes comprises ; 5, si elle est valide, il renvoie l'objet typé au cas d'usage. Sinon, une seule réparation : 6, l'adaptateur renvoie au modèle la sortie fautive et l'erreur ; 7, le modèle renvoie une nouvelle sortie ; 8, l'adaptateur la revalide. Second échec : 9, l'adaptateur lève l'erreur « sortie invalide » ; 10, le cas d'usage applique le chemin dégradé de son port. Annotations : les chemins dégradés par port, et le prix d'une réparation, qui double la latence](/img/schemas/fonda-structured-reparation.drawio.svg)](pathname:///img/schemas/fonda-structured-reparation.drawio.svg)

*Diagramme dynamique C4 : un appel, une réparation au plus, puis le chemin dégradé du port appelant.*

L'appel structuré vit dans un adaptateur, derrière les ports d'extraction, de guard d'entrée et de relecture. Après deux échecs, l'erreur remonte et **l'appelant** applique le chemin dégradé de son port :

| Port | Chemin dégradé | Pourquoi |
| --- | --- | --- |
| extraction | les slots du tour sont perdus, la réponse est quand même rédigée | le patient reformulera au tour suivant |
| guard d'entrée ou de relecture | traité comme un risque (échec fermé) | un guard muet ne doit pas laisser passer (voir [Guardrails et escalade](../securite-identite/guardrails-et-escalade.md)) |
| rédaction | réponse de repli fixe | le patient reçoit toujours une réponse sûre |

### Budget de latence

L'adaptateur mesure chaque appel : latence, tokens, coût, version du schéma, nombre de réparations. Une réparation double le temps d'un appel. Le budget d'un tour se calcule donc avec la réparation, pas sans : si le tour doit répondre en moins de quelques secondes au p95, le délai maximal de chaque appel est fixé pour que « appel + réparation » tienne dans ce budget, et un taux de réparation qui dépasse quelques pour cent déclenche une alerte. Sans ce compteur, la réparation reste invisible jusqu'au jour où le p95 explose.

### Versionner les schémas comme des contrats

Un schéma de sortie est consommé par du code (le domaine, les evals, la synthèse). Il se versionne comme une API :

| Changement | Nature | Conséquence |
| --- | --- | --- |
| champ facultatif ajouté (nullable) | compatible | nouvelle version mineure ; les evals confirment que le modèle ne change pas de comportement |
| champ retiré, renommé ou retypé, énumération réduite | incompatible | nouvelle version majeure ; le prompt associé change de version en même temps |
| ordre des champs modifié | compatible pour le code, **pas pour le modèle** | l'ordre est l'ordre de génération : evals obligatoires |

La version du schéma est tracée dans chaque appel, à côté de la version du prompt et du modèle : c'est la combinaison des trois qui est validée par les evals et déployée (voir [Prompt registry](./prompt-registry.md)).

### Les limites avec un petit modèle local

En local, l'assistant tourne avec un modèle open-weight de 7B. Le projet d'apprentissage a observé trois choses :

1. **La forme du schéma change la réponse.** Avec un champ nullable par slot, le modèle laissait tout à `null`. Avec une **liste de faits** dont chacun nomme son slot, il nomme ce qu'il a trouvé. Le schéma n'est pas un simple filtre : il fait partie du prompt.
2. **Les « faux nuls ».** Le modèle écrit `"null"`, `"n/a"` ou `"inconnu"` comme valeur texte. Un filtre explicite les retire avant de proposer un slot.
3. **Le mode strict n'est pas toujours appliqué.** Selon le moteur et sa version, le format de réponse peut être interprété comme un simple mode JSON, ou ignoré. Seule la revalidation locale tient alors la garantie.

## Compromis et alternatives

| Option | Pour | Contre |
| --- | --- | --- |
| Clés magiques dans le texte | aucun schéma à écrire | fragile, invérifiable, non mesurable |
| JSON demandé dans le prompt, parsé ensuite | marche partout | sorties tronquées, champs inventés, beaucoup de réparations |
| Tool calling pour forcer la forme | bien supporté par les fournisseurs | mélange « outil » et « réponse » quand il n'y a pas d'outil réel |
| Bornes et longueurs dans le JSON Schema | contrainte au décodage | refusées par les modes stricts ; erreur opaque |
| **Schéma strict, types larges, revalidation locale (Pydantic), une réparation** (retenu) | décisions typées, coût borné | un chemin dégradé à écrire pour chaque appel |

Des bibliothèques comme Instructor ou Outlines offrent ces mécanismes clés en main (retries, décodage contraint local). Elles sont utiles ; la règle de fond reste la même : le code revalide et décide.

## Pièges

- **Paramètre retiré en silence.** Une passerelle multi-fournisseurs peut retirer silencieusement un paramètre non supporté. Si le format de réponse disparaît, seule la revalidation protège. Tester sur chaque nouveau fournisseur que le schéma est réellement appliqué.
- **Longueurs retirées du schéma.** Une borne de longueur enlevée pour le mode strict laisse passer une réponse trop longue au décodage ; elle échoue à la revalidation et déclenche une réparation.
- **Décision cachée dans un champ texte.** Tester la présence d'un mot dans la réponse rédigée réintroduit une clé magique. Toute décision a son champ typé.
- **Coût caché de la réparation.** À compter, et à suivre dans les rapports d'evals.
- **Schéma changé sans nouvelle version.** Un champ renommé casse le domaine ou les evals sans que la trace l'explique.
- **Schéma et prompt incohérents.** Un prompt qui demande « remplis les slots » à un appel dont le schéma n'a pas de champ slots ne peut pas être suivi. Tester le rendu des prompts contre les schémas.
- **Texte libre restant.** Acceptable pour un contenu (la synthèse rédigée), pas pour une décision.

## Pour aller plus loin

- Spécification JSON Schema : <https://json-schema.org/>.
- Documentation Pydantic : *JSON Schema*.
- Documentation LiteLLM : *Structured Outputs (JSON Mode)*.
- Guide *Structured Outputs* d'OpenAI : le sous-ensemble de JSON Schema accepté en mode strict.

## Voir aussi

- [Le LLM propose, le code décide](./llm-propose-code-decide.md)
- [Slots avec preuves](./slots-avec-preuves.md)
- [Extraction puis rédaction](./extraction-puis-redaction.md)
- [Prompt registry](./prompt-registry.md)
- [Architecture hexagonale](../conception/architecture-hexagonale.md) : la passerelle LLM est un adaptateur
