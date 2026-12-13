---
title: Extraction puis rédaction
sidebar_label: Extraction puis rédaction
sidebar_position: 10
description: "Séparer en deux appels de modèle ce qu'un tour doit comprendre (remplir les slots) et ce qu'il doit dire (rédiger la réponse) : retour d'expérience avec un modèle 7B, coûts, et quand ne pas le faire."
---

# Extraction puis rédaction

À chaque tour, un assistant guidé doit **comprendre** ce que l'utilisateur vient de dire (remplir des slots) et **répondre** (poser la question suivante, avec tact). Le pattern consiste à confier ces deux rôles à deux appels de modèle distincts : une extraction courte, puis une rédaction.

:::tip En bref
- Un seul appel qui extrait et rédige demande deux choses à la fois ; un petit modèle en néglige une, souvent l'extraction.
- L'extraction : prompt court, température 0, slots seuls, avec preuves. La rédaction : prompt d'étape, réponse seule.
- Retour d'expérience : avec un modèle 7B, l'appel unique suivait le script du prompt et laissait les slots vides ; deux appels ont corrigé le problème.
- Le prix : un appel de plus par tour, donc de la latence, du coût et un prompt de plus à maintenir.
- À ne pas faire quand le modèle suffit en un appel, quand la latence est critique, ou quand il n'y a rien à extraire.
- Le choix « un appel ou deux » se tranche sur les evals, avec des seuils chiffrés.
:::

## Le concept

| Appel | Entrée | Sortie | Nature |
| --- | --- | --- | --- |
| Extraction | consigne courte, objectif de l'étape, slots attendus, messages de l'utilisateur | une liste de faits, chacun avec sa citation | classification et copie, température 0 |
| Rédaction | prompt complet de l'étape, ce qui vient d'être noté, historique | la réponse à afficher | génération, température du prompt |

Le domaine décide ensuite des slots, comme toujours (voir [Le LLM propose, le code décide](./llm-propose-code-decide.md)). Les deux appels sont cachés derrière les ports : le graphe voit un nœud `extract_slots` puis un nœud `write_reply`, le domaine ne voit que des propositions.

C'est une forme de *prompt chaining*, décrite par Anthropic dans *Building effective agents* : découper une tâche en appels successifs plus simples, chacun avec une seule responsabilité, quitte à payer la latence.

## Le problème résolu

Un appel unique reçoit le prompt complet de l'étape (persona, contexte, règles, ton) et un schéma qui contient **à la fois** la réponse et les slots. Le modèle doit écrire une réponse naturelle et, dans le même JSON, recopier fidèlement des valeurs et des citations.

Un grand modèle s'en sort souvent. Un petit modèle concentre son attention sur ce qui domine le prompt : le texte à dire. Les champs de slots, eux, restent vides ou nuls. On croit avoir un problème d'extraction ; on a un problème de **charge** de l'appel.

## Application à l'assistant de pré-consultation

### Retour d'expérience

Le projet d'apprentissage qui sert de fil rouge tournait en local avec un modèle open-weight de 7B. Avec un seul appel :

- le modèle suivait fidèlement le prompt d'étape, qui disait en substance « commence par demander depuis quand dure la gêne, puis attends » ;
- un patient qui écrivait d'emblée « J'ai mal au bas du dos depuis trois jours, je dirais sept sur dix » recevait la question « Depuis quand avez-vous mal ? » ;
- les slots `depuis_quand`, `localisation` et `intensite` restaient à `null`, alors que tout était dans le message.

Deux corrections ont été essayées. Renforcer le prompt unique (« remplis chaque slot auquel le message répond déjà, même si la question portait sur autre chose ») a amélioré quelques étapes, mais restait fragile d'une étape à l'autre et d'une version de modèle à l'autre. Séparer en deux appels a corrigé le problème de façon plus stable : l'appel d'extraction, court et sans persona, n'a qu'une chose à faire.

Une précision honnête : ce constat vient d'un petit nombre de runs sur un seul modèle local. C'est une observation, pas une mesure ; les evals doivent la confirmer sur les modèles cibles.

### Le changement de schéma qui va avec

L'extraction renvoie une **liste de faits**, chacun nommant son slot, plutôt qu'un champ nullable par slot. Le schéma est construit à partir des slots de l'étape courante :

| Forme du schéma | Comportement observé avec un modèle 7B |
| --- | --- |
| un champ nullable par slot | le modèle laisse tout à `null`, même quand le message contient la réponse |
| une liste de faits, chacun avec son slot, sa valeur et sa preuve | le modèle nomme ce qu'il a trouvé et seulement cela |
| énumération des slots limitée à l'étape courante | le modèle ne peut pas proposer un slot qui n'existe pas dans cette étape |

### L'orchestration

[![Diagramme dynamique d'un tour en deux appels, en style séquence. Éléments : le graphe du tour (LangGraph), le modèle en extraction (prompt court, température 0), le domaine (agrégat PreConsultation) et le modèle en rédaction (prompt d'étape). Relations : extraction, sautée si aucun slot ne manque : 1, le graphe envoie au modèle d'extraction les messages du patient et les slots de l'étape ; 2, le modèle propose des faits avec preuves. Validation par le code : 3, le graphe applique les propositions au domaine ; 4, le domaine renvoie les slots acceptés et les refus motivés. Rédaction : 5, le graphe envoie au modèle de rédaction le contexte d'étape, les slots acceptés et les refus ; 6, le modèle rédige la réponse au patient. Annotations : si l'extraction échoue, le tour continue sans slot ; si la rédaction échoue, le graphe envoie une réponse de repli fixe](/img/schemas/fonda-extraction-redaction.drawio.svg)](pathname:///img/schemas/fonda-extraction-redaction.drawio.svg)

*Diagramme dynamique C4 : extraire, valider, rédiger ; deux appels de modèle, une décision du domaine entre les deux, deux pannes qui n'ont pas le même coût.*

Trois choix se lisent dans cette séquence :

- **L'extraction est sautée** quand l'étape n'a plus de slot manquant ou que le patient n'a encore rien écrit : un seul appel ce tour-là.
- **La rédaction sait ce qui vient d'être noté.** Le domaine valide les propositions **avant** la rédaction, qui reçoit alors les slots réellement acceptés et les refus (« ne redemande pas ces informations »). Sans cela, elle redemanderait ce que le patient vient de dire, ou remercierait pour une information refusée.
- **Les pannes sont asymétriques.** Sans extraction, le tour continue et redemandera ; sans rédaction, il n'y a rien à afficher, et le graphe passe à la réponse de repli fixe.

### Le prompt d'extraction

```text
Tu extrais des informations d'un échange de pré-consultation. Tu ne réponds pas au patient.
Slots attendus à cette étape :
- `localisation` (texte) : où se situe la gêne.
- `intensite` (entier de 0 à 10) : la note donnée par le patient.
- `evolution` : une valeur parmi stable, aggravation, amelioration.
Règles :
- Une information donnée en passant compte, même si la question portait sur autre chose.
- Ne devine pas. N'écris jamais un nombre que le patient n'a pas donné.
- Pour chaque fait, copie dans `preuve` les mots exacts du patient.
```

Il est généré par le registre de prompts à partir des slots de l'étape (voir [Prompt registry](./prompt-registry.md)). Il ne contient ni persona, ni ton, ni question à poser. Les messages du patient arrivent en messages `user`, pas dans le template.

### Les tests

Un faux adaptateur de modèle enregistre les appels : les tests vérifient, sans modèle, que l'extraction précède la rédaction avec le bon schéma, et qu'une extraction en échec laisse quand même partir une réponse.

## Compromis et coûts

| Option | Pour | Contre |
| --- | --- | --- |
| Un seul appel, réponse et slots | un appel par tour ; slots et réponse cohérents | un petit modèle laisse les slots vides |
| Un seul appel, prompt renforcé | pas d'appel en plus | dépend du modèle et du prompt ; fragile |
| Extraction après coup sur toute la conversation | un appel par pré-consultation | rien n'est vérifié en cours de route ; impossible de redemander |
| **Extraction puis rédaction** (retenu) | un rôle par appel ; schéma simple ; la rédaction sait ce qui est noté | un appel de plus ; deux prompts à maintenir |
| Rédaction puis extraction | la réponse part plus vite | la réponse ignore ce qui vient d'être noté et redemande |

Le coût s'additionne aux autres appels du tour : input guard rapide (parfois approfondi), extraction, rédaction, output guard. Sur un petit modèle local, cela fait plusieurs secondes par tour. Trois leviers le contiennent : un modèle plus petit et plus rapide pour l'extraction (c'est de la copie, pas de la rédaction), un timeout court sur l'extraction (son échec n'est pas bloquant), et le lancement de l'input guard en parallèle de l'extraction quand on accepte de jeter l'extraction si un red flag tombe.

## Un appel ou deux : le critère de décision

La séparation se décide sur les evals, modèle cible par modèle cible, et non sur l'intuition. Les deux variantes tournent sur le même jeu de personas simulés, avec les mêmes versions de prompts et de schémas :

| Mesure | Seuil qui justifie deux appels |
| --- | --- |
| taux de remplissage des slots (slots donnés par le patient et acceptés par le domaine) | au moins 10 points de mieux avec deux appels |
| slots redemandés alors que le patient les avait donnés | divisé par deux au moins |
| latence p95 d'un tour | reste sous le budget du tour (par exemple 4 s en texte), réparations comprises |
| coût par pré-consultation | hausse acceptée si elle reste sous le plafond fixé par le produit |

Si un appel unique atteint le même taux de remplissage à 2 ou 3 points près, il est retenu : le second appel est une dépense sans gain. Les seuils sont des valeurs de départ, à fixer dans l'ADR et à revoir à chaque changement de modèle.

## Quand ne pas le faire

- **Le modèle tient en un appel.** Si les evals montrent qu'un grand modèle remplit les slots aussi bien en un appel, le second est une dépense sans gain.
- **La latence est le premier critère.** Une interface vocale, par exemple, supporte mal une seconde de plus.
- **Il n'y a rien à extraire.** Une étape de pure information ou un récapitulatif construit par le code n'a besoin que d'une rédaction, voire d'aucune.
- **Extraction et réponse sont indissociables.** Une réponse qui doit citer exactement ce qu'elle vient de comprendre gagne parfois à rester dans le même appel.

## Pièges

- **Prompt de rédaction encore écrit pour un seul appel.** Une consigne « remplis les slots ci-dessous » dans un appel dont le schéma n'a pas de slots ne peut pas être suivie, et brouille le modèle.
- **« Juste noté » avant la décision.** Si la rédaction reçoit les propositions avant validation, elle peut remercier pour une information que le domaine refusera.
- **Rôle de modèle mal routé.** L'extraction prévue sur un petit modèle rapide tourne parfois, par configuration, sur le même modèle que la rédaction.
- **Evals non attribuables.** Sans version de prompt et de schéma dans les rapports, on ne peut pas affirmer, chiffres à l'appui, que la séparation améliore le remplissage.

## Pour aller plus loin

- Anthropic, *Building effective agents* (2024) : le pattern *prompt chaining*.
- Documentation LiteLLM : routage de modèles par rôle et timeouts (passerelle retenue).

## Voir aussi

- [Structured outputs](./structured-outputs.md)
- [Slots avec preuves](./slots-avec-preuves.md)
- [Prompt registry](./prompt-registry.md)
- [Evals avec personas simulés](../fiabilite-evals/evals-personas-simules.md)
- [Assistant de pré-consultation : architecture](../cas-usage-pre-consultation/architecture.md)
