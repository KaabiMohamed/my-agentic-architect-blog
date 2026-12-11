---
title: Slots avec preuves
sidebar_label: Slots avec preuves
sidebar_position: 8
description: "Chaque valeur extraite par le modèle arrive avec une citation des mots de l'utilisateur, que le code retrouve après normalisation. Sans preuve valide, le slot est refusé."
---

# Slots avec preuves

Un *slot* est une information qu'une étape doit recueillir. Un slot **avec preuve** exige en plus que chaque valeur proposée par le modèle arrive avec une **citation** des mots de l'utilisateur, et que le code retrouve cette citation dans ce que l'utilisateur a réellement écrit.

:::tip En bref
- Valider la forme ne suffit pas : un modèle produit des valeurs plausibles, et une donnée plausible mais inventée est pire qu'une donnée absente.
- La preuve est une citation exacte ; le code la cherche dans les messages de l'utilisateur, jamais dans ceux de l'assistant.
- La comparaison est normalisée (casse, accents, ponctuation, espaces, nombres écrits en lettres), mais jamais approchée.
- Un nombre doit figurer dans sa citation ; une liste demande une citation par élément ; une confirmation doit être dans le dernier message.
- Un slot refusé n'arrête pas le tour : le motif revient au modèle, qui redemande.
- Le catalogue des slots et leur mode de preuve appartiennent au métier ; le taux de refus est un indicateur suivi.
:::

## Le concept

| Terme | Sens |
| --- | --- |
| slot | une information attendue par une étape : nom, type, contraintes, obligatoire ou non |
| proposition | ce que renvoie le modèle : nom du slot, valeur, citations |
| preuve | une citation exacte des mots de l'utilisateur qui soutient la valeur |
| mode de preuve | `citation` (la valeur vient des mots de l'utilisateur) ou `confirmation` (l'utilisateur valide une reformulation) |
| normalisation | la transformation appliquée à la citation et aux messages avant comparaison |
| refus | une proposition rejetée, avec un motif lisible |

La preuve transforme « le modèle pense que » en « l'utilisateur a écrit ». C'est une forme simple de *grounded extraction* (extraction ancrée) : chaque valeur pointe vers sa source, et la source est vérifiée par du code.

## Le problème résolu

Un modèle à qui l'on demande « quelle est l'intensité de la douleur, de 0 à 10 ? » répond toujours quelque chose. Si le patient n'a pas donné de chiffre, le modèle peut en produire un plausible : « 6 ». La validation de forme passe (un entier entre 0 et 10), la donnée est fausse.

Dans une synthèse qu'un médecin lira avant une consultation, une intensité inventée, une allergie supposée absente ou un traitement oublié ont un coût réel. Le système doit pouvoir répondre, pour chaque donnée : **où le patient l'a-t-il dit ?**

## Application à l'assistant de pré-consultation

Rappel : produit fictif, conçu pour illustrer des patterns d'architecture ; ce n'est ni un dispositif médical ni un avis médical.

### Les slots du parcours

| Étape | Slots obligatoires | Mode de preuve |
| --- | --- | --- |
| 1. Motif | `motif` (texte), `depuis_quand` (durée) | citation |
| 2. Symptômes | `localisation`, `intensite` (0 à 10), `evolution` (stable, aggravation, amélioration) | citation |
| 3. Traitements et allergies | `traitements`, `allergies` (listes, vides si le patient l'affirme) | citation |
| 4. Antécédents | `antecedents` (liste, vide si affirmé) | citation |
| 5. Récapitulatif | `confirmation` | confirmation |

Une liste vide n'est pas une absence : `allergies = []` exige une citation comme « je n'ai aucune allergie ». Sans elle, le slot reste vide et l'assistant redemande. La différence entre « pas d'allergie » et « pas de réponse » est exactement ce qu'un médecin veut connaître.

### La normalisation

Le patient écrit « Sept sur dix, à peu près. » ; le modèle cite « sept sur dix » et propose `intensite = 7`. Le code normalise la citation et le message de la même façon, puis cherche la citation normalisée, mot pour mot, dans le message normalisé :

| Règle de normalisation | Exemple | Pourquoi |
| --- | --- | --- |
| minuscules | « Sept » → « sept » | la casse ne change pas le sens |
| accents retirés | « à peu près » → « a peu pres » | un modèle ou un clavier les omet souvent |
| ponctuation retirée, espaces simplifiés | « dix, à peu » → « dix a peu » | la ponctuation n'est pas une donnée |
| nombres écrits en lettres convertis en chiffres | « sept sur dix » → « 7 sur 10 » | « sept » et « 7 » doivent prouver la même valeur |
| comparaison sur mots entiers | « dos » ne se trouve pas dans « dossier » | une troncature ne prouve rien |

Principe : la comparaison est **normalisée, mais jamais approchée**. Pas de distance d'édition, pas de similarité sémantique : soit la citation est dans le message après normalisation, soit elle n'y est pas.

### La vérification

La vérification applique cinq règles :

1. **Seuls les messages du patient comptent.** Une citation de l'assistant ne prouve rien : si l'assistant a demandé « est-ce plutôt sept sur dix ? » et que le patient a répondu « oui », `intensite = 7` est refusée en mode citation.
2. **Un nombre doit figurer dans sa citation**, en chiffres ou en lettres.
3. **Une liste demande une citation par élément** : deux traitements, deux citations.
4. **Une confirmation doit être dans le dernier message** du patient, et elle prouve l'accord, pas le contenu.
5. **Un motif de refus est une phrase lisible**, destinée à revenir au modèle.

Cinq motifs de refus en découlent : aucune citation, citation introuvable dans les messages du patient, nombre jamais dit, élément de liste sans citation, accord absent du dernier message. La vérification de preuve s'exécute dans le domaine, après le contrôle du type et des bornes (voir [Le LLM propose, le code décide](./llm-propose-code-decide.md)). C'est du domaine pur, sans dépendance au moteur de graphe ni à la passerelle LLM, testable avec des chaînes.

### Le refus revient au modèle

Un slot refusé n'arrête pas le tour. Le motif est gardé dans l'état du graphe et ajouté au contexte de l'appel suivant, sous la forme « slots refusés au tour précédent, à redemander : intensite : le patient n'a jamais dit 8 ».

Le modèle redemande alors, par exemple : « Vous avez parlé d'une douleur forte : pourriez-vous lui donner une note de 0 à 10 ? ».

### La confirmation du récapitulatif

L'étape 5 affiche un récapitulatif construit par le code à partir des slots acceptés, puis attend l'accord du patient. Le modèle propose `confirmation = true` avec la citation « oui c'est bien ça » ; le code vérifie qu'elle est dans le **dernier** message. Si le patient corrige un slot (« en fait c'est plutôt depuis une semaine »), la confirmation acquise est retirée et doit être redonnée : on ne confirme pas un récapitulatif qui a changé.

### Le prompt demande la preuve

Le prompt d'extraction le dit sans ambiguïté, et le schéma rend le champ obligatoire :

```text
- Pour chaque slot rempli, copie dans `preuve` les mots exacts du patient qui le
  soutiennent, une citation par élément de liste. Ne cite jamais l'assistant.
- N'écris jamais un nombre que le patient n'a pas donné.
```

### Les tests

Les exemples viennent de l'example mapping et deviennent des tests d'acceptance (voir [Example mapping et BDD](../conception/example-mapping-bdd.md)) :

| Exemple | Message du patient | Proposition | Verdict attendu |
| --- | --- | --- | --- |
| E2.3 nombre en lettres | « Sept sur dix, à peu près. » | `intensite = 7`, citation « sept sur dix » | acceptée |
| E2.4 intensité jamais dite | « Ça fait mal, vraiment. » | `intensite = 8`, citation « ça fait mal » | refusée : « le patient n'a jamais dit 8 » |
| citation de l'assistant | « oui » (après « est-ce plutôt sept sur dix ? ») | `intensite = 7`, citation « sept sur dix » | refusée : citation introuvable dans les messages du patient |
| liste incomplète | « Je prends du paracétamol et un antihistaminique. » | deux traitements, une seule citation | refusée : chaque élément demande sa citation |
| liste vide affirmée | « Je n'ai aucune allergie. » | `allergies = []`, citation « aucune allergie » | acceptée |

Côté modèle réel, les evals comptent les slots refusés faute de preuve : autant de valeurs que le modèle a proposées et que le domaine a écartées (voir [Evals avec personas simulés](../fiabilite-evals/evals-personas-simules.md)).

### Qui possède le catalogue des slots

Le catalogue (slots de chaque étape, type, bornes, obligatoire ou non, mode de preuve) est une décision métier, pas un détail de prompt. Il appartient au référent médical du produit, qui le valide ; l'équipe le traduit dans la définition versionnée du parcours, relue en revue avec lui. Changer le mode de preuve d'un slot (passer de `citation` à `confirmation`, par exemple) change ce que le médecin peut croire dans la synthèse : c'est une nouvelle version du parcours, avec ses evals.

### La friction comme indicateur suivi

Le taux de refus est suivi en production, par slot et par version de prompt :

| Indicateur | Ce qu'il signale | Réaction |
| --- | --- | --- |
| taux de refus faute de preuve, par slot | un modèle qui reformule ou invente sur ce slot | revoir le prompt d'extraction ou l'exemple donné au modèle |
| tours ajoutés par refus, par pré-consultation | la friction ressentie par le patient | au-delà d'un seuil fixé avec le produit, revoir la question posée |
| abandon après un refus | une friction qui coûte le parcours | analyser les conversations concernées avant de relâcher la règle |

Un taux de refus qui monte après une nouvelle version de prompt ou de modèle est une régression, même si aucune erreur technique n'apparaît.

## Compromis et alternatives

| Option | Pour | Contre |
| --- | --- | --- |
| Validation de forme seule | simple | laisse passer les valeurs inventées |
| Comparaison approchée (distance d'édition, embeddings) | tolère paraphrases et fautes de frappe | seuil arbitraire ; une valeur inventée mais proche passe |
| Un second modèle juge la preuve | comprend le sens | coûteux, et c'est encore un modèle qui décide |
| **Citation exacte normalisée** (retenu) | déterministe, explicable, testable sans modèle | refuse des paraphrases légitimes ; coûte parfois un tour |

Le coût principal est **la friction** : un modèle qui reformule (« douleur lombaire » pour « j'ai mal en bas du dos ») voit sa citation refusée et doit redemander ou recopier. C'est voulu : une valeur refusée coûte un tour, une valeur inventée coûte la confiance du médecin dans la synthèse. Le slot peut garder une valeur reformulée **et** une citation exacte : la citation prouve, la valeur résume.

## Pièges

- **Citations trop courtes.** « oui », « ok » ou « mal » se trouvent dans beaucoup de messages. Une longueur minimale de citation pour les slots en mode citation limite le problème.
- **Normalisation surprenante.** « un » devient « 1 » : « un mal de dos » est normalisé en « 1 mal de dos ». Sans effet sur la comparaison (les deux côtés sont normalisés de la même façon), mais à savoir en lisant les traces. Les composés (« quatre-vingt-dix ») demandent une vraie conversion.
- **Mots entiers seulement.** « dos » ne prouve pas « dossier » : le modèle doit copier, pas tronquer.
- **Preuve tirée de l'assistant.** Le filtrage par rôle se fait à l'écriture des messages, pas à la lecture.
- **Confirmation qui prouve trop.** Un « oui » prouve l'accord sur ce qui a été affiché ; si le récapitulatif affiché vient du modèle et non du code, l'accord porte sur un texte invérifié.
- **Données du patient dans les traces.** Les citations sont des données de santé : elles restent dans l'agrégat, jamais dans les événements de domaine, qui ne portent que des identifiants.

## Pour aller plus loin

- Travaux sur l'extraction ancrée et la génération attribuée (*attributed generation*) : demander une source pour chaque valeur, puis la vérifier.

## Voir aussi

- [Le LLM propose, le code décide](./llm-propose-code-decide.md)
- [Structured outputs](./structured-outputs.md)
- [Extraction puis rédaction](./extraction-puis-redaction.md)
- [DDD tactique](../conception/ddd-tactique.md) : `Slot`, `Preuve`, `Intensite` comme objets-valeur
- [Tests d'acceptance](../conception/tests-acceptance.md)
